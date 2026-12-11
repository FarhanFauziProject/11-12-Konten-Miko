#!/usr/bin/env python3
"""Compose the Character Lab deliverables from raw engine stills.
usage: python3 compose.py <raw_dir> <out_dir>
Writes: 01..10 concept sheets, 11 comparison lineup, 12 silhouette sheet, 13 costume & family previews, 14 regression evidence."""
import sys, os, json
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(__file__))
RAW, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))
TITLE = os.path.join(HERE, '../../tools/fonts/LilitaOne.ttf')
BODY = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
BODYB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
F = lambda p, s: ImageFont.truetype(p if os.path.exists(p) else BODY, s)
BG, INK, MUTE, LINE = (244, 239, 230), (34, 28, 26), (110, 100, 92), (205, 196, 182)
CONCEPTS = json.load(open(os.path.join(HERE, 'concepts.json')))
CROP = {'pair': (300, 1460), 'face': (560, 1500), 'trio': (560, 1400), 'crowd': (380, 1460)}

def still(name, kind, w=None):
    im = Image.open(os.path.join(RAW, name + '.jpg')); a, b = CROP[kind]; im = im.crop((0, a, 1080, b))
    if w: im = im.resize((w, round(im.height * w / 1080)), Image.LANCZOS)
    return im

def label(d, xy, text, size=34, fill=INK, font=BODYB, anchor='la', bg=None):
    f = F(font, size)
    if bg:
        bb = d.textbbox(xy, text, font=f, anchor=anchor); d.rounded_rectangle((bb[0] - 12, bb[1] - 8, bb[2] + 12, bb[3] + 8), 10, fill=bg)
    d.text(xy, text, font=f, fill=fill, anchor=anchor)

def wrap(d, text, width, size, font=BODY):
    f = F(font, size); words, lines, cur = text.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=f) > width and cur: lines.append(cur); cur = w
        else: cur = t
    if cur: lines.append(cur)
    return lines

def section(d, y, W, text):
    label(d, (60, y + 18), text, 40, INK, TITLE); d.line((60, y + 76, W - 60, y + 76), fill=LINE, width=3); return y + 92

def panel_row(sheet, d, y, items, kind, W, captions):
    x, cw = 60, (W - 120 - 30 * (len(items) - 1)) // len(items); h = 0
    for name, cap in zip(items, captions):
        im = still(name, kind, cw); sheet.paste(im, (x, y)); h = im.height
        if cap: label(d, (x + 18, y + im.height - 22), cap, 28, (255, 255, 255), BODYB, 'ls', (20, 18, 24))
        x += cw + 30
    return y + h + 24

def concept_sheet(i, c):
    W = 3300; sheet = Image.new('RGB', (W, 7400), BG); d = ImageDraw.Draw(sheet); cid = c['id']
    label(d, (60, 50), f"{i:02d}  {c['name']}", 96, INK, TITLE)
    label(d, (60, 170), c['idn'], 40, MUTE, BODYB)
    for k, ln in enumerate(wrap(d, 'DNA visual: ' + c['dna'], 2200, 32)): label(d, (60, 230 + k * 44), ln, 32, INK, BODY)
    label(d, (W - 60, 70), 'ORIGINAL CHARACTER UNIVERSE · Character Lab', 30, MUTE, BODYB, 'ra')
    label(d, (W - 60, 116), 'Ricks Core: set, kamera, cahaya, bayangan, ink, DOF sama', 26, MUTE, BODY, 'ra')
    y = 340
    y = section(d, y, W, 'Keluarga: pria · wanita · lansia · anak · tinggi kurus · gemuk')
    y = panel_row(sheet, d, y, [f'{cid}__fam1', f'{cid}__fam2', f'{cid}__fam3'], 'pair', W, ['Pria dewasa  ·  Wanita dewasa', 'Lansia  ·  Anak', 'Warga tinggi kurus  ·  Warga gemuk'])
    y = section(d, y, W, 'Turnaround: depan · tiga-perempat · samping · belakang')
    cw = (W - 120 - 60) // 3; h = 0
    for k, (n, cap) in enumerate([(f'{cid}__turn1', 'Depan  ·  3/4'), (f'{cid}__turn2', 'Samping  ·  Belakang')]):
        im = still(n, 'pair', cw); h = im.height; x = 60 + k * (cw + 30); sheet.paste(im, (x, y)); label(d, (x + 18, y + h - 22), cap, 28, (255, 255, 255), BODYB, 'ls', (20, 18, 24))
    nx = 60 + 2 * (cw + 30); d.rounded_rectangle((nx, y, nx + cw, y + h), 16, fill=(252, 249, 243), outline=LINE, width=3)
    label(d, (nx + 40, y + 40), 'Yang tetap (DNA)', 40, INK, TITLE); yy = y + 100
    for ln in wrap(d, c['keep'], cw - 80, 30): label(d, (nx + 40, yy), ln, 30, INK, BODY); yy += 42
    yy += 30; label(d, (nx + 40, yy), 'Yang berubah per cerita', 40, INK, TITLE); yy += 60
    for ln in wrap(d, 'Pemeran, usia, tinggi dan berat badan, rambut/hijab, kostum, topi, aksesori, warna kulit, ekspresi dan pose.', cw - 80, 30): label(d, (nx + 40, yy), ln, 30, INK, BODY); yy += 42
    yy += 30; label(d, (nx + 40, yy), 'Catatan netral', 40, INK, TITLE); yy += 60
    for ln in wrap(d, c['note'], cw - 80, 30): label(d, (nx + 40, yy), ln, 30, INK, BODY); yy += 42
    y += h + 24
    y = section(d, y, W, 'Enam ekspresi (wajah + pose tubuh)')
    y = panel_row(sheet, d, y, [f'{cid}__expr1', f'{cid}__expr2', f'{cid}__expr3'], 'face', W, ['Netral  ·  Senang', 'Marah  ·  Sedih', 'Kaget  ·  Licik'])
    y = section(d, y, W, 'Kostum: sejarah dan modern (identitas tetap, kostum berganti)')
    y = panel_row(sheet, d, y, [f'{cid}__cost1', f'{cid}__cost2', f'{cid}__cost3'], 'pair', W, ['Beskap + blangkon  ·  Kebaya + sanggul', 'Jas 1900-an  ·  Blazer + hijab', 'Kostum bola #10  ·  Kaos + jins'])
    y = section(d, y, W, 'Pemeran pendukung dan kerumunan latar (satu panorama, tiga posisi kamera paralel)')
    y = panel_row(sheet, d, y, [f'{cid}__crowd1', f'{cid}__crowd2', f'{cid}__crowd3'], 'crowd', W, ['', '', ''])
    sheet = sheet.crop((0, 0, W, y + 40))
    out = os.path.join(OUT, f"{i:02d}_{c['name'].replace(' ', '-').replace('/', '-')}_concept_sheet.jpg"); sheet.save(out, quality=88); print(out, sheet.size)

def comparison():
    W = 3300; cols = 5; cw = (W - 120 - 30 * (cols - 1)) // cols
    rows = [CONCEPTS[:5], CONCEPTS[5:]]; ims = [[still(f"cmp__{c['id']}", 'pair', cw) for c in r] for r in rows]
    H = 260 + sum(r[0].height + 110 for r in ims) + 40
    sheet = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(sheet)
    label(d, (60, 50), 'Comparison lineup · 10 konsep', 90, INK, TITLE)
    label(d, (60, 165), 'Pemeran sama (pria dewasa + wanita dewasa), kostum sama, set/kamera/cahaya sama. Tidak ada pemenang yang dipilih.', 32, MUTE, BODY)
    y = 250
    for r, row in zip(rows, ims):
        for k, (c, im) in enumerate(zip(r, row)):
            x = 60 + k * (cw + 30); sheet.paste(im, (x, y)); label(d, (x, y + im.height + 18), f"{CONCEPTS.index(c) + 1:02d} {c['name']}", 40, INK, TITLE); label(d, (x, y + im.height + 70), c['idn'], 26, MUTE, BODY)
        y += row[0].height + 110
    sheet.save(os.path.join(OUT, '11_comparison_lineup.jpg'), quality=88); print('11', sheet.size)

def silhouettes():
    W = 2700; rows = []
    for c in CONCEPTS: rows.append(Image.open(os.path.join(RAW, f"sil__{c['id']}.png")).convert('RGB'))
    sc = (W - 420) / rows[0].width; rh = round(rows[0].height * sc)
    sheet = Image.new('RGB', (W, 280 + len(rows) * (rh + 20) + 60), (255, 255, 255)); d = ImageDraw.Draw(sheet)
    label(d, (60, 50), 'Silhouette comparison', 90, INK, TITLE)
    label(d, (60, 165), 'Siluet hitam penuh: pria · wanita · lansia · anak · tinggi kurus · gemuk · samping · belakang. Uji keterbacaan bentuk tanpa warna/detail.', 30, MUTE, BODY)
    y = 260
    for c, r in zip(CONCEPTS, rows):
        sheet.paste(r.resize((W - 420, rh), Image.LANCZOS), (400, y)); label(d, (60, y + rh // 2 - 26), f"{CONCEPTS.index(c) + 1:02d} {c['name']}", 40, INK, TITLE); d.line((60, y + rh + 10, W - 60, y + rh + 10), fill=LINE, width=2); y += rh + 20
    sheet.save(os.path.join(OUT, '12_silhouette_comparison.jpg'), quality=90); print('12', sheet.size)

def genre_previews():
    G = ['Sejarah', 'Bisnis', 'Komedi', 'Sepak bola', 'Modern']; W = 3300; lw = 360; cw = (W - 60 - lw - 60 - 20 * 4) // 5
    ch = still(f"{CONCEPTS[0]['id']}__genre1", 'trio', cw).height
    sheet = Image.new('RGB', (W, 330 + len(CONCEPTS) * (ch + 24) + 40), BG); d = ImageDraw.Draw(sheet)
    label(d, (60, 50), 'Costume & character family previews', 90, INK, TITLE)
    label(d, (60, 165), 'Satu DNA, lima jenis cerita. Pemeran tiap genre sama di semua konsep; usia, tubuh, rambut, kostum, aksesori dan ekspresi berubah.', 30, MUTE, BODY)
    for k, g in enumerate(G): label(d, (60 + lw + k * (cw + 20) + cw // 2, 265), g, 44, INK, TITLE, 'ma')
    y = 320
    for i, c in enumerate(CONCEPTS):
        label(d, (60, y + ch // 2 - 30), f"{i + 1:02d} {c['name']}", 40, INK, TITLE)
        for k in range(5): sheet.paste(still(f"{c['id']}__genre{k + 1}", 'trio', cw), (60 + lw + k * (cw + 20), y))
        y += ch + 24
    sheet.save(os.path.join(OUT, '13_costume_family_previews.jpg'), quality=86); print('13', sheet.size)

if __name__ == '__main__':
    for i, c in enumerate(CONCEPTS, 1): concept_sheet(i, c)
    comparison(); silhouettes(); genre_previews()
