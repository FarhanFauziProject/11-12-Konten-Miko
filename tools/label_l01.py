"""Lembar L01 berlabel + lembar detail (crop dari render GP 4K)."""
import sys
from PIL import Image, ImageDraw, ImageFont

src, out_sheet, out_detail = sys.argv[1:4]
im = Image.open(src).convert('RGBA')
W, H = im.size  # 3840x2160
k = W / 1920
bg = Image.new('RGBA', (W, H), (244, 242, 247, 255))
bg.alpha_composite(im)
F = '/usr/share/fonts/truetype/dejavu/'
f = lambda s, b=False: ImageFont.truetype(F + ('DejaVuSans-Bold.ttf' if b else 'DejaVuSans.ttf'), int(s * k))
ink, grey = (17, 16, 20), (95, 92, 115)
sheet = bg.copy()
d = ImageDraw.Draw(sheet)
d.text((30 * k, 22 * k), "L01 · Lembar Desain Karakter Tes", font=f(30, True), fill=ink)
d.text((30 * k, 60 * k), "Blender 5.3.1 Grease Pencil · 2D murni · palet & garis L00 · DIAJUKAN UNTUK DIKUNCI", font=f(14), fill=grey)
for x, t in [(360, "DEPAN 0°"), (960, "3/4 · 40°"), (1560, "SAMPING 90°")]:
    w = d.textlength(t, font=f(18, True))
    d.text((x * k - w / 2, 1048 * k), t, font=f(18, True), fill=ink)
notes = ["RAMBUT 16 gumpalan, 3 tone,", "  poni tutup mata kiri, 2 antena",
         "MANTEL hitam s/d betis, kerah", "  tinggi, dalam merah, ujung robek",
         "ROMPI abu + 2 tali silang + cincin", "KAOS hitam, kalung taring",
         "SABUK ganda, 2 kantong, rantai", "KARGO + kantong paha, pelindung", "  lutut, bot tinggi bertali",
         "SYAL merah, 2 ekor berkibar", "Ban lengan kanan: simbol", "  'gerhana retak' (original)",
         "Lengan kiri digulung + perban", "Sarung tangan tanpa jari", "Anting telinga kanan", "Mata emas (glow saat siap",
         "  serang → L04)"]
y = 120
d.text((1700 * k, (y - 28) * k), "KOSTUM", font=f(15, True), fill=ink)
for t in notes:
    d.text((1700 * k, y * k), t, font=f(11.5), fill=ink if not t.startswith("  ") else grey)
    y += 19
d.text((30 * k, 1048 * k), "Original — bukan karakter Miko.", font=f(12), fill=grey)
# tanda proporsi: 1 kepala = 0.343 satuan karakter = 148 px (di 1920)
feet, hd = 1026, 0.343 * 3.6 * 120
d.line([(70 * k, (feet - hd * 5.83) * k), (70 * k, feet * k)], fill=grey, width=int(2 * k))
for i in range(6):
    yy = feet - i * hd
    d.line([(62 * k, yy * k), (78 * k, yy * k)], fill=grey, width=int(2 * k))
d.text((40 * k, (feet - hd * 5.83 - 22) * k), "≈5.8 kepala", font=f(11), fill=grey)
sheet.convert('RGB').save(out_sheet, quality=95)

# ---- lembar detail ----
crops = [("Kepala depan", (250, 90, 470, 340)), ("Kepala 3/4", (820, 90, 1060, 340)), ("Kepala samping", (1410, 90, 1680, 340)),
         ("Rompi, tali silang, sabuk, kantong", (280, 370, 470, 620)), ("Ban lengan + lengan digulung/perban", (200, 420, 520, 700)),
         ("Pelindung lutut + bot bertali", (280, 740, 450, 1040))]
cw, ch = 1100, 1000
det = Image.new('RGB', (cw * 3 + 80, ch * 2 + 200), (244, 242, 247))
dd = ImageDraw.Draw(det)
dd.text((40, 30), "L01 · Detail (crop render Grease Pencil 4K)", font=ImageFont.truetype(F + 'DejaVuSans-Bold.ttf', 56), fill=ink)
for i, (name, (x0, y0, x1, y1)) in enumerate(crops):
    c = bg.crop((int(x0 * k), int(y0 * k), int(x1 * k), int(y1 * k))).convert('RGB')
    sc = min((cw - 40) / c.width, (ch - 90) / c.height)
    c = c.resize((int(c.width * sc), int(c.height * sc)), Image.LANCZOS)
    ox, oy = 40 + (i % 3) * cw, 140 + (i // 3) * ch
    det.paste(c, (ox, oy + 60))
    dd.text((ox, oy), name, font=ImageFont.truetype(F + 'DejaVuSans-Bold.ttf', 36), fill=ink)
det.save(out_detail, quality=95)
print(out_sheet, out_detail)
