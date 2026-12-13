"""lembar kontak 2x2 preview shot: python kontak.py <shot> f1 f2 f3 f4"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw
P = Path(__file__).resolve().parent / 'preview'
s, fs = sys.argv[1], [int(x) for x in sys.argv[2:6]]
o = Image.new('RGB', (1920, 1080))
for i, f in enumerate(fs):
    im = Image.open(P / f'{s}_f{f:03d}.png').convert('RGB').resize((960, 540))
    ImageDraw.Draw(im).text((12, 10), f'{s}  f{f}', fill=(255, 255, 255))
    o.paste(im, ((i % 2) * 960, (i // 2) * 540))
o.save(P / f'_kontak_{s}.png')
print('kontak', s)
