"""G08 uji A/B: tokoh on 2s (G07, disetujui) vs on 1s (tween BEZIER di file shot; mesin & klip tidak diubah).
python ab_tween.py spec <OP>  -> ab/<OP>_on1s.json ;  python ab_tween.py video <OP> -> preview/G08_AB_<OP>_on2s_vs_on1s.mp4"""
import json, sys, subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
HERE = Path(__file__).resolve().parent
G07 = HERE.parent / 'g07'
mode, op = sys.argv[1], sys.argv[2]
if mode == 'spec':
    A = json.load(open(G07 / 'shots' / f'{op}.json', encoding='utf-8'))
    A['tween'] = 'BEZIER'
    A['out'] = (HERE / 'ab' / f'{op}_on1s.blend').as_posix()
    (HERE / 'ab' / f'{op}_on1s.json').write_text(json.dumps(A, indent=1), encoding='utf-8')
else:
    a = sorted((G07 / 'frames' / op).glob('f*.png')); b = sorted((HERE / 'ab' / f'frames_{op}').glob('f*.png'))
    assert len(a) == len(b), (len(a), len(b))
    tmp = HERE / 'ab' / '_seq'; tmp.mkdir(exist_ok=True)
    fnt = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 26)
    for i, (x, y) in enumerate(zip(a, b)):
        im = Image.new('RGB', (1920, 540 + 50), (20, 20, 26))
        im.paste(Image.open(x).convert('RGB').resize((960, 540)), (0, 50)); im.paste(Image.open(y).convert('RGB').resize((960, 540)), (960, 50))
        d = ImageDraw.Draw(im)
        d.text((20, 12), 'A: on 2s (G07 sekarang, 12 pose/detik)', font=fnt, fill=(255, 230, 190))
        d.text((980, 12), 'B: on 1s (tween halus, 24/detik, mirip Miko)', font=fnt, fill=(190, 230, 255))
        im.save(tmp / f'{i:04d}.png')
    out = HERE / 'preview' / f'G08_AB_{op}_on2s_vs_on1s.mp4'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '24', '-i', str(tmp / '%04d.png'), '-c:v', 'libx264', '-crf', '18',
                    '-pix_fmt', 'yuv420p', str(out)], check=True)
    # versi lambat 0.5x supaya beda terlihat
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(out), '-vf', 'setpts=2*PTS', '-c:v', 'libx264', '-crf', '18',
                    str(out.with_name(out.stem + '_lambat.mp4'))], check=True)
    for f in tmp.glob('*.png'):
        f.unlink()
    tmp.rmdir()
    print('OK', out)
