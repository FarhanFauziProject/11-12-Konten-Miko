#!/usr/bin/env python3
"""Visual regression evidence: production frames rendered before vs after the lab interface (and after lab use in the same page).
usage: python3 regression.py <before_dir> <after_dir> <probe_dir> <out_dir>
before_dir: frames from golden-master-G9 (main.js without renderLabStill), after_dir: same frames with the lab branch,
probe_dir: probe__fNNNN.jpg written by the lab page (production renderFrame called after renderLabStill)."""
import sys, os, glob, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
B, A, PR, OUT = sys.argv[1:5]
os.makedirs(OUT, exist_ok=True)
rows, ok = [], True
for fb in sorted(glob.glob(os.path.join(B, 'f*.jpg'))):
    n = os.path.basename(fb); a = np.asarray(Image.open(fb)).astype(int); b = np.asarray(Image.open(os.path.join(A, n))).astype(int)
    d = np.abs(a - b); r = {'frame': n, 'max_diff': int(d.max()), 'changed_px': int((d.max(2) > 0).sum())}; rows.append(r); ok &= r['max_diff'] == 0
probes = []
for fp in sorted(glob.glob(os.path.join(PR, 'probe__f*.jpg'))):
    f = os.path.basename(fp).split('__')[1]; ref = os.path.join(B + '_q95', f)
    if os.path.exists(ref):
        d = np.abs(np.asarray(Image.open(fp)).astype(int) - np.asarray(Image.open(ref)).astype(int)); probes.append({'frame': f, 'max_diff': int(d.max()), 'changed_px': int((d.max(2) > 0).sum())}); ok &= int(d.max()) == 0
json.dump({'verdict': 'PASS (pixel-identical)' if ok else 'FAIL', 'before_vs_after': rows, 'after_lab_use_probes': probes}, open(os.path.join(OUT, 'regression_report.json'), 'w'), indent=1)
# evidence sheet: before | after | diff x10 for every frame
fs = rows; W = 270; sheet = Image.new('RGB', (60 + 3 * (W + 20), 200 + len(fs) * (480 + 50)), (244, 239, 230)); dr = ImageDraw.Draw(sheet)
T = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 30); S = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 20)
dr.text((30, 30), 'Engine regression: before (G9) | after (lab branch) | diff x10', font=T, fill=(30, 26, 24))
dr.text((30, 80), 'Verdict: ' + ('PASS: every production frame is pixel-identical' if ok else 'FAIL'), font=T, fill=(20, 120, 60) if ok else (180, 30, 30))
y = 150
for r in fs:
    a = Image.open(os.path.join(B, r['frame'])); b = Image.open(os.path.join(A, r['frame']))
    d = Image.fromarray(np.clip(np.abs(np.asarray(a).astype(int) - np.asarray(b).astype(int)) * 10, 0, 255).astype('uint8'))
    for k, im in enumerate([a, b, d]): sheet.paste(im.resize((W, 480)), (30 + k * (W + 20), y))
    dr.text((30, y + 486), f"{r['frame']}  max diff {r['max_diff']}  changed px {r['changed_px']}", font=S, fill=(30, 26, 24)); y += 530
sheet.save(os.path.join(OUT, '14_engine_regression_before_after.jpg'), quality=85)
print('verdict', 'PASS' if ok else 'FAIL', len(rows), 'frames', len(probes), 'probes')
