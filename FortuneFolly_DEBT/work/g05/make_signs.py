"""G05: papan iklan & papan nama HALDEN CROWN (original, dibuat dari kode)."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os, sys
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "textures")
def font(sz, bold=True):
    for f in (["arialbd.ttf", "segoeuib.ttf"] if bold else ["arial.ttf", "segoeui.ttf"]):
        try: return ImageFont.truetype(f, sz)
        except OSError: pass
    return ImageFont.load_default()
def ctext(d, y, s, f, fill, W):
    w = d.textbbox((0, 0), s, font=f)[2]; d.text(((W - w) // 2, y), s, font=f, fill=fill)
def billboard():
    W, H = 2400, 800
    im = Image.new("RGB", (W, H), (30, 32, 51))
    d = ImageDraw.Draw(im)
    for i in range(H):  # gradasi navy -> ungu
        t = i / H; d.line([(0, i), (W, i)], fill=(int(30 + 45 * t), int(32 + 31 * t), int(51 + 69 * t)))
    # lingkaran "kekuatan" oranye senja
    glow = Image.new("RGB", (W, H), 0); g = ImageDraw.Draw(glow)
    g.ellipse([1700, 80, 2340, 720], fill=(255, 150, 70)); glow = glow.filter(ImageFilter.GaussianBlur(60))
    im = Image.blend(im, Image.composite(glow, im, glow.convert("L")), 0.55); d = ImageDraw.Draw(im)
    d.ellipse([1830, 210, 2210, 590], outline=(255, 214, 160), width=14)
    d.polygon([(2040, 250), (1960, 420), (2030, 420), (1990, 560), (2110, 370), (2040, 370), (2090, 250)], fill=(255, 214, 160))
    ctext_x = 120
    d.text((ctext_x, 150), "BORROW YOUR", font=font(190), fill=(243, 236, 250))
    d.text((ctext_x, 350), "SUPERPOWER", font=font(230), fill=(255, 176, 92))
    d.text((ctext_x + 6, 630), "HALDEN CROWN  ·  Approved in minutes*", font=font(64, False), fill=(185, 173, 201))
    d.text((W - 520, H - 60), "*terms apply. clause 7.4", font=font(34, False), fill=(150, 140, 170))
    im.save(os.path.join(OUT, "billboard_borrow_superpower.png"))
def nameplate():
    W, H = 2400, 300
    im = Image.new("RGB", (W, H), (30, 32, 51)); d = ImageDraw.Draw(im)
    d.rectangle([12, 12, W - 13, H - 13], outline=(214, 180, 110), width=10)
    ctext(d, 40, "HALDEN CROWN", font(170), (232, 205, 140), W)
    im.save(os.path.join(OUT, "papan_nama_halden_crown.png"))
billboard(); nameplate(); print("ok", os.listdir(OUT))

def transfer_log():
    """OP006: layar log back office (teks on-screen dari SCREENPLAY_EN OP006)."""
    W, H = 1920, 1200
    im = Image.new("RGB", (W, H), (14, 16, 30)); d = ImageDraw.Draw(im)
    mono = lambda s: next((ImageFont.truetype(f, s) for f in ("consola.ttf", "cour.ttf") if os.path.exists(os.path.join(os.environ.get("WINDIR", "C:/Windows"), "Fonts", f))), font(s, False))
    d.rectangle([0, 0, W, 70], fill=(30, 32, 51)); d.text((30, 14), "HALDEN CROWN  ·  INTERNAL SERVICING  ·  TRANSFER LOG", font=mono(36), fill=(185, 173, 201))
    rows = [("08:13:52", "ROUTINE SWEEP", "ACCT 00-2291", "OK"), ("08:13:57", "FEE POSTING", "ACCT 00-7710", "OK"),
            ("08:14:01", "LIMIT CHECK", "POOL 7", "WARN"), ("08:14:03", "LIMIT CHECK", "POOL 7", "BREACH")]
    y = 120
    for t, a, b, s in rows:
        col = (150, 145, 175) if s == "OK" else (255, 176, 92)
        d.text((40, y), f"{t}  {a:<16} {b:<14} {s}", font=mono(40), fill=col); y += 64
    y += 30
    d.rectangle([30, y, W - 30, y + 330], outline=(255, 120, 80), width=6, fill=(48, 22, 30))
    d.text((70, y + 40), "EMERGENCY TRANSFER — CLAUSE 7.4", font=mono(78), fill=(255, 214, 160))
    d.text((70, y + 150), "TARGET: STAFF 0417 / OLIVER", font=mono(78), fill=(255, 255, 255))
    d.text((70, y + 255), "AMOUNT: 999,999,999,999.00   STATUS: EXECUTING", font=mono(40), fill=(255, 176, 92))
    y += 380
    cmd = "> confirm --designated-obligor 0417 "
    d.text((40, y), cmd, font=mono(44), fill=(160, 230, 170))
    cx = 40 + d.textlength(cmd, font=mono(44))
    d.rectangle([cx, y + 6, cx + 24, y + 50], fill=(160, 230, 170))  # kursor
    im.save(os.path.join(OUT, "layar_log_transfer_op006.png"))
transfer_log(); print("log ok")
