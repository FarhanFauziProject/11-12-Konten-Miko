"""Lembar review G04b (label PIL di atas render Grease Pencil). python sheets_g04b.py
Peran tokoh diambil LANGSUNG dari story/SCRIPT_TIMED_EN.json (tidak diketik ulang)."""
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import cast_geo as cgeo

HERE = Path(__file__).resolve().parent
OUT, REV = HERE / 'out', HERE / 'review'
REV.mkdir(exist_ok=True)
BG, INK, GREY = (244, 242, 247), (17, 16, 20), (95, 92, 115)
FD = 'C:/Windows/Fonts/'


def f(s, b=False):
    try:
        return ImageFont.truetype(FD + ('arialbd.ttf' if b else 'arial.ttf'), int(s))
    except OSError:
        return ImageFont.load_default()


def on_bg(p):
    im = Image.open(p).convert('RGBA')
    bg = Image.new('RGBA', im.size, BG + (255,))
    bg.alpha_composite(im)
    return bg.convert('RGB')


ROLES = json.load(open(HERE / '..' / '..' / 'story' / 'SCRIPT_TIMED_EN.json', encoding='utf-8'))['characters']
NOTES = {
    'victoria': ['Pakaian terbang sponsor HALDEN CROWN (fiktif): chevron + mahkota emas', 'Jubah pendek (gerak sekunder), syal emas, ekor kuda',
                 'Gelang tagihan besar di pergelangan kiri (OP002: USAGE FEE)', 'Sarung tangan + bot navy; publik tegak, privat lelah'],
    'ledger': ['Jas arang satu kancing, saputangan saku, dasi merah anggur (gerak sekunder)', 'Manset kemeja putih + kancing manset emas: kebiasaan merapikan manset',
               'Rambut perak disisir ke belakang, kelopak sedikit turun (tenang)', 'Tertinggi di pemeran: kuasa lewat postur, bukan teriak'],
    'june': ['Seragam petugas kebersihan sama dengan Oliver (rekan kerja)', 'Uban keriting pendek + bando teal, kacamata baca bulat',
             'Blus mustard bermotif; penghitung (clicker) di sabuk kanan (S10)', 'Lebih pendek & berisi: veteran, memperhatikan segalanya'],
    'nell': ['Kondektur: topi bermahkota datar, pita & lencana emas', 'Rompi visibilitas tinggi oranye + strip reflektif',
             'Radio di bahu, peluit di tali merah (gerak sekunder)', 'Bintik di pipi; tegas saat darurat (S10)'],
}


def sheet(key):
    C = cgeo.CAST[key]
    W, H = 2400, 1600
    sh = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(sh)
    d.text((50, 30), f'G04b · {C.name} — lembar desain karakter (draf, menunggu persetujuan)', font=f(52, True), fill=INK)
    d.text((50, 96), f'Naskah: "{ROLES[C.name]}"', font=f(28), fill=GREY)
    d.text((50, 134), 'Grease Pencil Blender 5.3 · gaya shading C (cel lebar + rim senja) · rig 22 tulang L03 (sama dengan Oliver)',
           font=f(24), fill=GREY)
    views = on_bg(OUT / f'{key}_views.png').crop((230, 40, 1700, 1060)).resize((1294, 898))
    sh.paste(views, (40, 175))
    for x, t in [(40 + 290 * 0.88, 'DEPAN 0°'), (40 + 830 * 0.88, '3/4 · 40°'), (40 + 1370 * 0.88, 'SAMPING 90°')]:
        w = d.textlength(t, font=f(28, True)); d.text((x - w / 2, 1080), t, font=f(28, True), fill=INK)
    # palet
    x0, y = 1560, 190
    d.text((x0, y), 'PALET (dasar / bayangan / highlight)', font=f(26, True), fill=INK); y += 44
    for m, cols in cgeo.PALS[key].items():
        for i, c in enumerate(cols):
            if c:
                d.rectangle([x0 + i * 54, y, x0 + i * 54 + 46, y + 30], fill=c, outline=INK)
        d.text((x0 + 175, y + 2), m, font=f(22), fill=INK)
        y += 38
        if y > 800:
            break
    y += 16
    d.text((x0, y), 'CATATAN DESAIN', font=f(26, True), fill=INK); y += 40
    for t in NOTES[key]:
        words, line = t.split(), ''
        for w_ in words:
            if d.textlength(line + ' ' + w_, font=f(22)) > 800:
                d.text((x0, y), '· ' + line.strip(), font=f(22), fill=INK); y += 30; line = ''
            line += ' ' + w_
        d.text((x0, y), '· ' + line.strip(), font=f(22), fill=INK); y += 34
    # ekspresi
    d.text((40, 1135), 'EKSPRESI KUNCI (kepala 3/4)', font=f(26, True), fill=INK)
    ex = on_bg(OUT / f'{key}_expr.png').crop((150, 160, 1780, 770)).resize((1060, 397))
    sh.paste(ex, (40, 1172))
    names = list(cgeo.EXPR[key])
    for i, n in enumerate(names):
        cx = 40 + int((i + 0.5) * 1060 / len(names))
        w = d.textlength(n, font=f(24, True)); d.text((cx - w / 2, 1560), n, font=f(24, True), fill=INK)
    # uji gerak
    k_ = Image.open(OUT / f'rev_{key}' / 'walk_side_kontak.png').convert('RGB')
    strip = k_.crop((0, 40, 1920, 310)).resize((1290, 181))
    sh.paste(strip, (1100, 1250))
    d.text((1100, 1135), 'UJI RIG: klip walk_side Oliver dijalankan di rig ini', font=f(26, True), fill=INK)
    d.text((1100, 1172), '(engine L03 tidak diubah; kaki menapak, cek validator)', font=f(22), fill=GREY)
    d.text((1100, 1445), f'MP4: out/rev_{key}/walk_side.mp4', font=f(20), fill=GREY)
    sh.save(REV / f'G04b_{key}_lembar_desain.png', optimize=True)
    print('lembar', key)


def lineup():
    im = on_bg(OUT / 'lineup.png')
    W, H = im.size
    sh = Image.new('RGB', (W, H + 150), BG)
    sh.paste(im, (0, 90))
    d = ImageDraw.Draw(sh)
    d.text((40, 24), 'G04b · barisan pemeran (depan, skala sama): Oliver (G04) + Victoria, Ledger, June, Nell', font=f(40, True), fill=INK)
    n = 5
    for i, name in enumerate(['OLIVER', 'VICTORIA', 'LEDGER', 'JUNE', 'NELL']):
        cx = W / 2 + (i - (n - 1) / 2) * 3.1 * W / 16
        w = d.textlength(name, font=f(30, True)); d.text((cx - w / 2, H + 100), name, font=f(30, True), fill=INK)
    sh.save(REV / 'G04b_barisan_pemeran.png', optimize=True)
    print('barisan')


if __name__ == '__main__':
    for k in cgeo.CAST:
        sheet(k)
    lineup()
