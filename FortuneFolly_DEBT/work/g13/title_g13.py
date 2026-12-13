"""G13: kartu judul + thumbnail dari frame render 1080p (G12 bench/G14 kandidat). Teks EN (penonton).
Keluaran: g13/preview/G13_title_card.png (1920x1080), G13_title_card.mp4 (3 dtk, fade, tanpa suara),
G13_thumbnail_A.png / _B.png (1280x720, < 2 MB), G13_thumb_kecil.png (uji terbaca di ukuran kecil 320x180)."""
import subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance
HERE = Path(__file__).resolve().parent
W = HERE.parent
F = 'C:/Windows/Fonts/'
PRE = HERE / 'preview'
NAVY, CREAM, ORANGE, RED = (24, 22, 44), (246, 232, 206), (240, 150, 70), (232, 90, 80)


def frame(op, f):
    for d in (W / 'g14' / 'frames' / op, W / 'g12' / 'bench' / 'final' / op):
        p = d / f'f{f:03d}.png'
        if p.exists():
            return Image.open(p).convert('RGB')
    sys.exit(f'frame {op} f{f} belum ada')


def text(d, xy, s, font, fill, stroke=6, anchor='la'):
    d.text(xy, s, font=font, fill=fill, stroke_width=stroke, stroke_fill=(10, 8, 20), anchor=anchor)


def title_card():
    bg = frame('OP001', 96).filter(ImageFilter.GaussianBlur(14))
    bg = ImageEnhance.Brightness(bg).enhance(0.35)
    im = Image.blend(bg, Image.new('RGB', bg.size, NAVY), 0.35)
    d = ImageDraw.Draw(im)
    text(d, (960, 470), 'DEBT', ImageFont.truetype(F + 'ariblk.ttf', 260), CREAM, 0, 'ms')
    d.line((700, 520, 1220, 520), fill=ORANGE, width=5)
    text(d, (960, 600), 'THE TRILLION-DOLLAR JANITOR', ImageFont.truetype(F + 'arialbd.ttf', 64), ORANGE, 0, 'ms')
    im.save(PRE / 'G13_title_card.png')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-i', str(PRE / 'G13_title_card.png'), '-t', '3', '-r', '24',
                    '-vf', 'fade=in:st=0:d=0.5,fade=out:st=2.5:d=0.5', '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p',
                    str(PRE / 'G13_title_card.mp4')], check=True)


def thumb(op, f, crop, name, big, small):
    im = frame(op, f).crop(crop).resize((1280, 720), Image.LANCZOS)
    im = ImageEnhance.Contrast(im).enhance(1.12)
    sh = Image.new('L', im.size, 0); ds = ImageDraw.Draw(sh)
    for x in range(640):  # gelap di kiri agar teks terbaca
        ds.line((x, 0, x, 720), fill=int(170 * (1 - x / 640)))
    im = Image.composite(Image.new('RGB', im.size, (8, 6, 18)), im, sh)
    d = ImageDraw.Draw(im)
    text(d, (48, 70), small, ImageFont.truetype(F + 'arialbd.ttf', 54), CREAM, 5)
    text(d, (48, 150), big, ImageFont.truetype(F + 'ariblk.ttf', 112), RED, 9)
    text(d, (48, 640), 'DEBT', ImageFont.truetype(F + 'ariblk.ttf', 64), ORANGE, 6)
    im.save(PRE / f'G13_thumbnail_{name}.png', optimize=True)
    return im


title_card()
a = thumb('OP008', 1, (0, 0, 1620, 911), 'A', '$999,999,\n999,999', 'HIS BALANCE:')
b = thumb('OP002', 48, (0, 0, 1560, 878), 'B', 'RESCUE\nFEE: $48K', 'SHE SAVED THEM.')
k = Image.new('RGB', (660, 190), (30, 30, 30))
k.paste(a.resize((320, 180)), (5, 5)); k.paste(b.resize((320, 180)), (335, 5))
k.save(PRE / 'G13_thumb_kecil.png')
print('TITLE_OK')
