"""G12: ringkas benchmark look final (log + frame) -> g12/bench/results.json, g12/preview/G12_look_1080p_kontak.png,
g12/preview/G12_crop_50vs100.png (detail wajah: review G08 50% vs final 100%)."""
import json, re
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
HERE = Path(__file__).resolve().parent
PRE = HERE / 'preview'; PRE.mkdir(exist_ok=True)
F = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 18)
res = {}
for log in sorted((HERE / 'logs').glob('bench_*.log')):
    prof, op = log.stem[6:].rsplit('_', 1)
    t = log.read_text(errors='replace')
    m = re.search(r'FRAME_TIMES (\[.*\])', t)
    if not m:
        continue
    ts = json.loads(m.group(1))
    res.setdefault(prof, {})[op] = dict(frame_s=ts, warm_avg_s=round(sum(ts[1:]) / len(ts[1:]), 1),
                                         shadow_buffer_full=len(re.findall('(?i)shadow buffer full', t)), errors=len(re.findall('(?i)traceback|error:', t)))
(HERE / 'bench' / 'results.json').write_text(json.dumps(res, indent=1) + '\n', encoding='utf-8', newline='\n')
fin = res['final']
SL = json.load(open(HERE.parents[1] / 'opening' / 'SHOT_LIST.json', encoding='utf-8'))
est = sum(s['frames'] * fin[s['id']]['warm_avg_s'] for s in SL)
print('final warm avg', {k: v['warm_avg_s'] for k, v in fin.items()}, f'perkiraan 720 frame (2 paralel, waktu dinding): {est / 2 / 3600:.1f} jam')
tw, th = 480, 270
sheet = Image.new('RGB', (tw * 3 + 40, (th + 8) * 8 + 50), (20, 18, 30))
d = ImageDraw.Draw(sheet); d.text((10, 12), 'G12 look final 1920x1080, EEVEE 64 sampel, shadow pool 2048 (frame 1 / 48 / akhir)', font=F, fill=(240, 230, 210))
for r, s in enumerate(SL):
    for c, f in enumerate([1, 48, s['frames']]):
        im = Image.open(HERE / 'bench' / 'final' / s['id'] / f'f{f:03d}.png').convert('RGB').resize((tw, th), Image.LANCZOS)
        x, y = 10 + c * (tw + 10), 44 + r * (th + 8)
        sheet.paste(im, (x, y)); d.text((x + 6, y + 4), f"{s['id']} f{f}  {fin[s['id']]['frame_s'][c]}s", font=F, fill=(255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0))
sheet.save(PRE / 'G12_look_1080p_kontak.png')
# detail: OP005 f48 wajah, 50% (G08, diperbesar 2x) vs 100%
a = Image.open(HERE.parent / 'g08' / 'frames' / 'OP005' / 'f048.png').convert('RGB')
b = Image.open(HERE / 'bench' / 'final' / 'OP005' / 'f048.png').convert('RGB')
box = (820, 120, 1420, 620)
ca = a.resize((1920, 1080), Image.NEAREST).crop(box); cb = b.crop(box)
cmp_ = Image.new('RGB', (1220, 540), (20, 18, 30)); cmp_.paste(ca, (0, 40)); cmp_.paste(cb, (620, 40))
d = ImageDraw.Draw(cmp_); d.text((8, 10), 'G08 review 50% / 16 sampel (diperbesar)', font=F, fill=(240, 230, 210)); d.text((628, 10), 'G12 final 100% / 64 sampel', font=F, fill=(240, 230, 210))
cmp_.save(PRE / 'G12_crop_50vs100.png')
