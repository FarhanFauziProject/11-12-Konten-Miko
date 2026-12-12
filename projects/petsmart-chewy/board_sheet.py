#!/usr/bin/env python3
"""Storyboard pages: python3 board_sheet.py <board_dir> <out_prefix>
Reads board_dir/panels.json + p###.jpg, writes <out_prefix>_01.jpg ... (3x4 panels per page, 16:9 thumbs with VO, action, camera)."""
import sys, json, os, textwrap
from PIL import Image, ImageDraw, ImageFont

d, outp = sys.argv[1], sys.argv[2]
P = json.load(open(os.path.join(d, "panels.json")))
FD = "/usr/share/fonts/truetype/dejavu/"
def font(sz, b=False):
    for f in (["DejaVuSans-Bold.ttf"] if b else ["DejaVuSans.ttf"]):
        try: return ImageFont.truetype(FD + f, sz)
        except OSError: pass
    return ImageFont.load_default()
F_ID, F_VO, F_TX, F_H = font(26, True), font(21, True), font(18), font(40, True)
COLS, ROWS, TW, TH, PAD = 3, 4, 760, 428, 26
CH = 200  # text block under the thumb
W, H = COLS * TW + (COLS + 1) * PAD, 110 + ROWS * (TH + CH + PAD) + PAD
SETC = {"APT": "#e5c158", "WH": "#2f6fb5", "STORE": "#c8312f", "LOT": "#e8772e", "BOARD": "#6a3f8a", "EXCH": "#3f8f5a", "STREET": "#26304d", "STREETDAY": "#4f9be0"}
chap = lambda i: 1 + sum(1 for k in [0, 29, 57, 89] if i >= k) - 1
pages = [P[i:i + COLS * ROWS] for i in range(0, len(P), COLS * ROWS)]
total = P[-1]["t1"] / 30
for n, pg in enumerate(pages, 1):
    im = Image.new("RGB", (W, H), "#f0c860"); g = ImageDraw.Draw(im)
    g.text((PAD, 30), f"PetSmart × Chewy — STORYBOARD (16:9)   hal. {n}/{len(pages)} · {len(P)} panel · ±{total/60:.1f} mnt (timing perkiraan)", fill="#2e211d", font=F_H)
    for k, p in enumerate(pg):
        cx, cy = PAD + (k % COLS) * (TW + PAD), 110 + (k // COLS) * (TH + CH + PAD)
        th = Image.open(os.path.join(d, f"p{p['i']:03d}.jpg")).resize((TW, TH), Image.LANCZOS); im.paste(th, (cx, cy))
        g.rectangle([cx, cy + TH, cx + TW, cy + TH + CH], fill="#fbf6e8")
        col = SETC.get(p["set"], "#444"); g.rectangle([cx, cy, cx + 250, cy + 40], fill=col)
        g.text((cx + 10, cy + 6), f"{p['id']} · {p['set']}", fill="#ffffff", font=F_ID)
        tc = f"{p['t0']/30:5.1f}–{p['t1']/30:5.1f}s"; g.rectangle([cx + TW - 210, cy, cx + TW, cy + 40], fill="#2e211d"); g.text((cx + TW - 200, cy + 8), tc, fill="#ffffff", font=F_ID)
        y = cy + TH + 8
        for ln in textwrap.wrap("VO: " + p["vo"], 64)[:2]: g.text((cx + 10, y), ln, fill="#2e211d", font=F_VO); y += 26
        for ln in textwrap.wrap("AKSI: " + p["act"], 78)[:3]: g.text((cx + 10, y), ln, fill="#3a3a44", font=F_TX); y += 22
        for ln in textwrap.wrap("KAMERA: " + p["cam"], 78)[:2]: g.text((cx + 10, y), ln, fill="#1f4f8a", font=F_TX); y += 22
    im.save(f"{outp}_{n:02d}.jpg", quality=86); print(f"{outp}_{n:02d}.jpg")
