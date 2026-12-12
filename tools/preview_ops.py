"""Preview cepat JSON ops (tanpa Blender). python3 preview_ops.py in.json out.png [scale_px_per_unit]"""
import json, sys
from PIL import Image, ImageDraw

src, dst = sys.argv[1], sys.argv[2]
S = float(sys.argv[3]) if len(sys.argv) > 3 else 420
data = json.load(open(src))
n = len(data['views'])
W, H = int(S * 0.95 * n + 80), int(S * 2.25)
SS = 2
im = Image.new('RGB', (W * SS, H * SS), (244, 242, 247))
d = ImageDraw.Draw(im)
for i, v in enumerate(data['views']):
    ox = 40 + S * 0.95 * (i + 0.5)
    def T(p):
        return ((ox + p[0] * S) * SS, (H - 30 - p[1] * S) * SS)
    for op in v['ops']:
        pts = [T(p) for p in op['pts']]
        if op['t'] == 'fill':
            d.polygon(pts, fill=op['col'])
        else:
            w = max(1, int(round(op['r'] * 2 * S * SS)))
            if op['cyc']:
                pts = pts + [pts[0]]
            d.line(pts, fill=op['col'], width=w, joint='curve')
im = im.resize((W, H), Image.LANCZOS)
im.save(dst)
print(dst, im.size)
