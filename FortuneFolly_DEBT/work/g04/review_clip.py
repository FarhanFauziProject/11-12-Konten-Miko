"""PNG alpha (on 2s) -> klip review MP4 24 fps + lembar kontak + onion skin kaki.
python review_clip.py clips/<klip>.json <frames_dir> <review_dir> <ffmpeg>
Akar (root motion) diterapkan di sini (engine merender di tempat). Garis lantai = z 0 karakter."""
import sys, os, json, subprocess, shutil
from PIL import Image, ImageDraw, ImageFont

meta_p, fdir, rdir, ffmpeg = sys.argv[1:5]
meta = json.load(open(meta_p))
name, N, rep = meta['name'], meta['n'], meta.get('repeat', 1)
PX = 768 / 11.52 * 3.6            # px per satuan karakter (sama dengan rig_anim)
OX, OY = 768 / 2 - 0.6 * 768 / 11.52, 768 / 2 + (4.05 - 0.55) * 768 / 11.52   # titik (0,0) karakter di PNG
W, H, FLOOR = 1280, 720, 640
BG = (244, 242, 247)
os.makedirs(rdir, exist_ok=True)
tmp = os.path.join(rdir, f'_{name}_seq')
shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
ims = [Image.open(os.path.join(fdir, f'{name}_{d:02d}.png')).convert('RGBA') for d in range(N)]
try:
    F = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 20); FB = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 24)
except OSError:
    F = FB = ImageFont.load_default()
travel = rep * meta['root_step'][0] * PX
x_start = W / 2 - travel / 2 - (meta['root'][-1][0] * PX if rep == 1 else 0) / 2
events = {int(k): v for k, v in meta.get('events', {}).items()}


def place(d, r):
    rx, rz = meta['root'][d]
    cx = x_start + (rx + r * meta['root_step'][0]) * PX
    cy = FLOOR - rz * PX
    return int(round(cx - OX)), int(round(cy - OY))


frames, k = [], 0
for r in range(rep):
    for d in range(N):
        cv = Image.new('RGBA', (W, H), BG + (255,))
        dr = ImageDraw.Draw(cv)
        dr.line([(0, FLOOR), (W, FLOOR)], fill=(150, 146, 165), width=2)
        cv.alpha_composite(ims[d], place(d, r))
        for j in range(2):                                 # on 2s
            f = k + 1
            c2 = cv.copy(); d2 = ImageDraw.Draw(c2)
            d2.text((24, 18), f'G04 · OLIVER · {name}', font=FB, fill=(17, 16, 20))
            d2.text((24, 50), f'frame {f:03d}/{rep * N * 2}  ·  gambar {d:02d}  ·  24 fps, on 2s  ·  rig {meta["rig"]}°  ·  kamera ortho statis',
                    font=F, fill=(95, 92, 115))
            if d in events:
                d2.text((24, 76), f'event: {events[d]}', font=F, fill=(160, 40, 50))
            c2.convert('RGB').save(os.path.join(tmp, f'{k:04d}.png'))
            k += 1
        frames.append(cv)
mp4 = os.path.join(rdir, f'{name}.mp4')
subprocess.run([ffmpeg, '-y', '-loglevel', 'error', '-framerate', '24', '-i', os.path.join(tmp, '%04d.png'),
                '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', mp4], check=True)
shutil.rmtree(tmp)
# lembar kontak (tiap gambar, 1 siklus)
cols = 8 if N > 12 else 6
rows = (N + cols - 1) // cols
tw, th = 320, 300
sheet = Image.new('RGB', (cols * tw, rows * th + 40), BG)
ds = ImageDraw.Draw(sheet)
ds.text((10, 8), f'{name} — {N} gambar on 2s ({N * 2} frame @24)', font=FB, fill=(17, 16, 20))
for d in range(N):
    c = Image.new('RGBA', (768, 768), BG + (255,))
    c.alpha_composite(ims[d])
    ImageDraw.Draw(c).line([(0, OY), (768, OY)], fill=(150, 146, 165), width=2)
    c = c.crop((84, 60, 684, 660)).resize((tw - 10, th - 20))
    x, y = (d % cols) * tw + 5, (d // cols) * th + 40
    sheet.paste(c.convert('RGB'), (x, y))
    ds.text((x + 4, y + 2), f'{d:02d}' + (f' {events[d]}' if d in events else ''), font=F, fill=(160, 40, 50) if d in events else (17, 16, 20))
sheet.save(os.path.join(rdir, f'{name}_kontak.png'))
# onion skin: semua gambar 1 siklus dengan akar diterapkan (cek kaki menapak)
on = Image.new('RGBA', (W, H), BG + (255,))
ImageDraw.Draw(on).line([(0, FLOOR), (W, FLOOR)], fill=(150, 146, 165), width=2)
for d in range(N):
    im = ims[d].copy()
    a = im.getchannel('A').point(lambda v: int(v * 0.22))
    im.putalpha(a)
    on.alpha_composite(im, place(d, 0))
on.convert('RGB').save(os.path.join(rdir, f'{name}_onion.png'))
print('OK', mp4)
