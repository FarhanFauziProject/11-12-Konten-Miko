"""PNG sequence alpha -> sprite sheet + JSON (+ GIF preview).
python3 make_spritesheet.py frames_dir prefix out_base fps anchor_x anchor_y cols"""
import sys, glob, json, os
from PIL import Image

d, prefix, out, fps = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
ax, ay, cols = float(sys.argv[5]), float(sys.argv[6]), int(sys.argv[7])
fs = sorted(glob.glob(os.path.join(d, prefix + '_*.png')))
ims = [Image.open(f).convert('RGBA') for f in fs]
# kotak potong bersama (semua frame) + margin
boxes = [im.getbbox() for im in ims]
x0 = max(0, min(b[0] for b in boxes) - 6); y0 = max(0, min(b[1] for b in boxes) - 6)
x1 = min(ims[0].width, max(b[2] for b in boxes) + 6); y1 = min(ims[0].height, max(b[3] for b in boxes) + 6)
fw, fh = x1 - x0, y1 - y0
rows = (len(ims) + cols - 1) // cols
sheet = Image.new('RGBA', (fw * cols, fh * rows), (0, 0, 0, 0))
frames = []
for i, im in enumerate(ims):
    c = im.crop((x0, y0, x1, y1))
    x, y = (i % cols) * fw, (i // cols) * fh
    sheet.paste(c, (x, y))
    frames.append({'i': i, 'x': x, 'y': y, 'w': fw, 'h': fh, 'duration_ms': round(1000 / fps)})
sheet.save(out + '.png')
meta = {'image': os.path.basename(out) + '.png', 'size': [sheet.width, sheet.height], 'frame_size': [fw, fh],
        'fps': fps, 'timing': 'on 2s (12 gambar/detik di timeline 24 fps)', 'loop': False,
        'anchor': {'x': round(ax - x0, 1), 'y': round(ay - y0, 1), 'note': 'titik kaki (lantai) di dalam frame'},
        'frames': frames}
json.dump(meta, open(out + '.json', 'w'), indent=1)
# GIF preview di latar terang
gif = []
for im in ims:
    bg = Image.new('RGBA', im.size, (244, 242, 247, 255)); bg.alpha_composite(im)
    gif.append(bg.crop((x0, y0, x1, y1)).convert('RGB').convert('P', palette=Image.ADAPTIVE))
gif[0].save(out + '_preview.gif', save_all=True, append_images=gif[1:] + [gif[-1]] * 6, duration=round(1000 / fps), loop=0)
print(out, sheet.size, 'frame', fw, fh)
