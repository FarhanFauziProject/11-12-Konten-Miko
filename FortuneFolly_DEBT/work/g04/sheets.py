"""Lembar review G04 (label PIL di atas render Grease Pencil). python sheets.py
Teks layar gelang diambil LANGSUNG dari story/SCRIPT_TIMED_EN.json (tidak diketik ulang) -> out/band_states.json."""
import json, re
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from roster_layout import cell_px, COLS, ROWH, TOP
import oliver_geo as og

HERE = Path(__file__).resolve().parent
OUT, REV = HERE / 'out', HERE / 'review'
REV.mkdir(exist_ok=True)
BG, INK, GREY, RED = (244, 242, 247), (17, 16, 20), (95, 92, 115), (160, 40, 50)
FD = 'C:/Windows/Fonts/'
def f(s, b=False):
    try:
        return ImageFont.truetype(FD + ('arialbd.ttf' if b else 'arial.ttf'), int(s))
    except OSError:
        return ImageFont.load_default()
def mono(s):
    try:
        return ImageFont.truetype(FD + 'consola.ttf', int(s))
    except OSError:
        return f(s)


def band_states():
    d = json.load(open(HERE / '..' / '..' / 'story' / 'SCRIPT_TIMED_EN.json', encoding='utf-8'))
    rows = []
    for s in d['scenes']:
        for e in s['events']:
            t = e.get('text') or ''
            if s['id'] >= 'S02' and re.search(r'USAGE FEE|PAID — INTERNAL|DUE NOW|DEFAULT IN|ACCOUNT: RESTRUCTURED|DECLINING IS A BREACH', t):
                rows.append({'scene': s['id'], 'tc': e['tc_start'], 'text': t})
    json.dump({'source': 'story/SCRIPT_TIMED_EN.json (G03, disetujui)', 'device': 'gelang daya Oliver (pergelangan kiri, mulai S02)',
               'states': rows}, open(OUT / 'band_states.json', 'w', encoding='utf-8', newline='\n'), indent=1, ensure_ascii=False)
    return rows


def on_bg(p, col=BG):
    im = Image.open(p).convert('RGBA')
    bg = Image.new('RGBA', im.size, col + (255,))
    bg.alpha_composite(im)
    return bg


def oliver_sheet(states):
    im = on_bg(OUT / 'oliver_views_4k.png')          # 3840x2160, view di x = 960/1920/2880 (1080p*2)
    W, H = 3840, 2600
    sh = Image.new('RGB', (W, H), BG)
    sh.paste(im.crop((0, 200, 3840, 2160)).convert('RGB'), (-380, 160))
    d = ImageDraw.Draw(sh)
    d.text((60, 40), 'G04 · OLIVER — lembar desain karakter (draf, menunggu persetujuan)', font=f(64, True), fill=INK)
    d.text((60, 120), 'Blender 5.3 Grease Pencil · gaya L00 (garis, 3 tone, cahaya kiri atas) · rig 22 tulang L03 · tinggi 2.0 satuan ≈ 6.4 kepala',
           font=f(30), fill=GREY)
    for x, t in [(580, 'DEPAN 0°'), (1540, '3/4 · 40°'), (2500, 'SAMPING 90°')]:
        w = d.textlength(t, font=f(36, True)); d.text((x - w / 2, 2130), t, font=f(36, True), fill=INK)
    # palet
    x0, y0 = 3000, 210
    d.text((x0, y0), 'PALET OLIVER (dasar / bayangan / highlight)', font=f(28, True), fill=INK)
    y = y0 + 50
    names = {'o_skin': 'kulit', 'o_hair': 'rambut', 'o_cap': 'topi kerja', 'o_coat': 'jas kerja', 'o_shirt': 'kemeja', 'o_pants': 'celana',
             'o_shoe': 'sepatu kerja', 'o_lany': 'tali ID', 'o_band': 'gelang daya', 'o_screen': 'layar gelang', 'o_eye': 'iris'}
    for k, nm in names.items():
        for j, c in enumerate(og.PAL[k]):
            if c:
                d.rectangle([x0 + j * 62, y, x0 + j * 62 + 54, y + 40], fill=c, outline=INK, width=2)
        d.text((x0 + 200, y + 6), f'{nm}  {og.PAL[k][0]}', font=f(24), fill=INK)
        y += 52
    d.text((x0, y + 10), 'KOSTUM & PROP', font=f(28, True), fill=INK)
    notes = ['Topi kerja biru tua (S04: ditarik lebih rendah)', 'Jas kerja abu-biru selutut, terbuka,', '  kantong dada + pulpen, papan nama',
             'Kemeja abu muda, sabuk, ring 40 kunci', '  di pinggul kanan (S07)', 'Tali ID + kartu staf 0417 (berayun)',
             'Gelang daya di pergelangan KIRI', '  hanya mulai S02 (kurir); tidak di S01', 'Pel (prop, lihat klip pickup_mop)',
             'Kotak bekal bertambal: G05 (prop)', 'Bahu sedikit masuk (CHARACTER_ACTING)']
    y += 50
    for t in notes:
        d.text((x0, y), t, font=f(23), fill=GREY if t.startswith('  ') else INK); y += 34
    # layar gelang
    y0 = 2240
    d.text((60, y0), 'LAYAR GELANG — teks persis dari SCRIPT_TIMED_EN.json (G03)', font=f(30, True), fill=INK)
    y = y0 + 48
    for r in states[:7]:
        d.text((60, y), f"{r['scene']} {r['tc']}", font=mono(24), fill=GREY)
        d.text((330, y), r['text'], font=mono(24), fill=(29, 85, 98)); y += 36
    sh.save(REV / 'G04_oliver_lembar_desain.png', optimize=True)


def expr_sheet():
    im = on_bg(OUT / 'oliver_expr.png')
    bb = Image.open(OUT / 'oliver_expr.png').getbbox()
    crop = im.crop((bb[0] - 30, bb[1] - 30, bb[2] + 30, bb[1] + 600)).convert('RGB')
    W = crop.width
    sh = Image.new('RGB', (W, crop.height + 260), BG)
    sh.paste(crop, (0, 150))
    d = ImageDraw.Draw(sh)
    d.text((40, 30), 'G04 · OLIVER — 7 target ekspresi (CHARACTER_ACTING) · gambar statis 3/4 (25°)', font=f(56, True), fill=INK)
    d.text((40, 100), 'Referensi desain untuk L04. Engine belum punya facial rig: ekspresi BELUM bisa dianimasikan (lihat catatan G04).', font=f(30), fill=RED)
    n = len(og.EXPR)
    lab = {'neutral': 'netral', 'skeptical': 'skeptis', 'embarrassed': 'malu', 'frightened': 'takut', 'restrained_smile': 'senyum tertahan',
           'determined': 'bertekad', 'exhausted': 'kelelahan'}
    for i, k in enumerate(og.EXPR):
        x = (i + 0.5) * W / n
        t = lab[k]; w = d.textlength(t, font=f(40, True))
        d.text((x - w / 2, crop.height + 170), t, font=f(40, True), fill=INK)
    sh.save(REV / 'G04_oliver_ekspresi.png', optimize=True)


def roster_sheets():
    R = json.load(open(OUT / 'roster_h9.json', encoding='utf-8'))
    im = on_bg(OUT / 'roster_busts.png', (236, 232, 222))
    sh = Image.new('RGB', (3840, 2160 + 120), (236, 232, 222))
    sh.paste(im.convert('RGB'), (0, 0))
    d = ImageDraw.Draw(sh)
    d.text((40, 30), 'G04 · PORTFOLIO H-9 — 41 peminjam asli (S07: "a clipped list of 41 hero names and faded license photos")', font=f(50, True), fill=INK)
    d.text((40, 100), 'Sumber tunggal: out/roster_h9.json · bingkai merah = dikenali Oliver dari poster lama (S07) DAN membuka surat yang sama di S11',
           font=f(28), fill=GREY)
    cw = 3840 / COLS
    for i, p in enumerate(R['borrowers']):
        x, y = cell_px(i)
        if p['s11_opens_letter']:
            d.rectangle([x + 20, y - 4, x + cw - 20, y + ROWH - 14], outline=RED, width=6)
            d.text((x + 34, y + 6), 'S07 + S11', font=f(24, True), fill=RED)
        d.text((x + cw / 2 - d.textlength(p['id'], font=f(24, True)) / 2, y + 252), p['id'], font=f(24, True), fill=INK)
        t = f"{p['name']} · {p['licensed_tier']}"
        d.text((x + cw / 2 - d.textlength(t, font=f(21)) / 2, y + 280), t, font=f(21), fill=INK)
    d.text((40, 2160 + 40), 'Status semua baris (teks layar S07, persis G03): ' + R['borrowers'][0]['status'], font=mono(28), fill=(29, 85, 98))
    sh.save(REV / 'G04_roster_H9_41.png', optimize=True)
    # kartu figuran S11 (diperbesar dari render roster yang sama)
    ids = R['s11_ids']
    card = Image.new('RGB', (3840, 1500), (236, 232, 222))
    dc = ImageDraw.Draw(card)
    dc.text((40, 30), 'G04 · Figuran S11 — "a few former heroes from the S07 list open the same letter"', font=f(52, True), fill=INK)
    dc.text((40, 100), 'Diambil dari roster H-9 yang sama (bukan desain baru). Wajah, warna kulit & rambut harus identik dengan foto S07; pakaian sipil mereka di S11 dirancang di G05/G06.',
            font=f(28), fill=GREY)
    for k, pid in enumerate(ids):
        i = next(j for j, p in enumerate(R['borrowers']) if p['id'] == pid)
        x, y = cell_px(i)
        c = im.crop((int(x + 60), int(y), int(x + 3840 / COLS - 60), int(y + 255))).resize((int((3840 / COLS - 120) * 3.2), int(255 * 3.2)))
        ox = 60 + k * 940
        card.paste(c.convert('RGB'), (ox, 190))
        p = R['borrowers'][i]
        dc.text((ox, 1030), p['id'], font=f(48, True), fill=RED)
        dc.text((ox, 1095), p['name'], font=f(40, True), fill=INK)
        dc.text((ox, 1150), f"tier lama: {p['licensed_tier']}", font=f(30), fill=INK)
        dc.text((ox, 1195), f"saldo terakhir: ${p['last_balance_usd']:,}", font=f(30), fill=INK)
        dc.text((ox, 1240), 'S07: dikenali Oliver (poster)', font=f(28), fill=GREY)
        dc.text((ox, 1280), 'S11: membuka surat restrukturisasi', font=f(28), fill=GREY)
    dc.text((40, 1400), 'Teks surat S11 (persis G03): PORTFOLIO H-9: TRANSFER REVERSED — 41 BORROWERS NOTIFIED — LOANS RESTRUCTURED UNDER SUPERVISION',
            font=mono(28), fill=(29, 85, 98))
    card.save(REV / 'G04_figuran_S11.png', optimize=True)


if __name__ == '__main__':
    st = band_states()
    oliver_sheet(st); expr_sheet(); roster_sheets()
    print('lembar OK', len(st), 'status gelang')
