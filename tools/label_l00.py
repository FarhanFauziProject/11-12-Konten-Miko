"""Tambah label ke render spesimen L00 (render GP transparan -> papan berlabel)."""
import sys
from PIL import Image, ImageDraw, ImageFont

src, dst = sys.argv[1], sys.argv[2]
im = Image.open(src).convert('RGBA')
W, H = im.size
bg = Image.new('RGBA', (W, H), (244, 242, 247, 255))
bg.alpha_composite(im)
d = ImageDraw.Draw(bg)
F = '/usr/share/fonts/truetype/dejavu/'
big = ImageFont.truetype(F + 'DejaVuSans-Bold.ttf', 34)
mid = ImageFont.truetype(F + 'DejaVuSans-Bold.ttf', 20)
sm = ImageFont.truetype(F + 'DejaVuSans.ttf', 15)
ink = (17, 16, 20)
d.text((40, 28), "L00 · Spesimen Gaya — Karakter Tes", font=big, fill=ink)
d.text((40, 72), "Dirender di Blender 5.3.1 Grease Pencil (Eevee, use_lights off) · menunggu kunci", font=sm, fill=(90, 88, 110))

names = ["Rambut perak", "Kulit", "Mantel hitam", "Lapisan merah tua", "Rompi abu", "Kaos hitam",
         "Celana kargo", "Sepatu bot", "Syal merah", "Logam", "Perban", "Mata emas (glow)"]
d.text((160, 108), "PALET  dasar · bayangan · highlight", font=mid, fill=ink)
for i, n in enumerate(names):
    d.text((160, 150 + i * 72), n, font=sm, fill=ink)

d.text((695, 108), "TEBAL GARIS", font=mid, fill=ink)
for i, t in enumerate(["luar siluet  r 0.0110", "pisah bagian  r 0.0070", "detail dalam  r 0.0040", "helai rambut  r 0.0035 (abu, bukan hitam)"]):
    d.text((1240, 146 + i * 50), t, font=sm, fill=ink)
d.text((695, 335), "Skala spesimen 120 px/unit. Di lembar karakter (450 px/unit) garis luar ±5 px.", font=sm, fill=(90, 88, 110))

d.text((1395, 60), "MATA EMAS + GLOW 2 LAPIS", font=mid, fill=ink)
d.text((700, 545), "RAMBUT 3 TONE + garis helai terang", font=mid, fill=ink)
d.text((700, 572), "cahaya kiri-atas → bayangan kanan; highlight = irisan tajam", font=sm, fill=(90, 88, 110))
d.text((1290, 355), "KAIN: mantel + lapisan merah + ujung robek", font=mid, fill=ink)
d.text((40, H - 34), "Original. Bukan karakter Miko. Frame riset tidak dipakai di video.", font=sm, fill=(90, 88, 110))
bg.convert('RGB').save(dst)
print(dst)
