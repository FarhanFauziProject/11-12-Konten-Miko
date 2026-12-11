#!/usr/bin/env python3
"""Visual regression between two rendered frame folders (G9).

Usage: python3 tools/g9_regress.py old_frames new_frames report.json --ranges 30-115,400-495 [--thr 6]

Compares every frame present in both folders (f0000.jpg naming). Frames inside --ranges are the intended corrections;
every other compared frame must be unchanged: mean absolute luma difference <= --thr (JPEG noise is ~1-2) and
no 32x32 block whose mean differs by more than 4 * thr. Prints the unchanged-range offenders and exits 1 if any.
"""
import json, os, sys
import numpy as np
from PIL import Image

a = sys.argv[1:]; old, new, rep = a[:3]
opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d
thr = float(opt('--thr', 6))
R = [tuple(map(int, r.split('-'))) for r in (opt('--ranges', '') or '').split(',') if r]
inr = lambda f: any(x <= f <= y for x, y in R)
L = lambda p: np.asarray(Image.open(p).convert('L').resize((270, 480)), dtype=np.float32)
rows = []
for n in sorted(set(os.listdir(old)) & set(os.listdir(new))):
    if not n.endswith('.jpg'): continue
    f = int(n[1:5]); A, B = L(os.path.join(old, n)), L(os.path.join(new, n)); d = np.abs(A - B)
    blk = d[:480 // 32 * 32, :270 // 30 * 30].reshape(15, 32, 9, 30).mean(axis=(1, 3)).max()
    rows.append({'f': f, 'intended': inr(f), 'mean': round(float(d.mean()), 2), 'max_block': round(float(blk), 1),
                 'changed': bool(d.mean() > thr or blk > 4 * thr)})
bad = [r for r in rows if r['changed'] and not r['intended']]
summary = {'compared': len(rows), 'intended_frames': sum(r['intended'] for r in rows), 'intended_changed': sum(r['changed'] for r in rows if r['intended']),
           'unintended_changed': len(bad), 'unintended_frames': [r['f'] for r in bad][:200], 'pass': not bad}
json.dump({'summary': summary, 'frames': rows}, open(rep, 'w'), indent=1)
print(json.dumps(summary))
sys.exit(0 if not bad else 1)
