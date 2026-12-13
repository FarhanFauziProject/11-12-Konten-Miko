"""G06: compose storyboard panels (preview/sb_*.png) with mock UI overlays and captions.

Outputs
  preview/G06_panel_<key>.png        panel + mock UI + shot/timecode strip (1280x720)
  preview/G06_storyboard_S01.png     3x3 sheet with action + VO captions
  preview/G06_storyboard_S01.mp4     timed slideshow, 30 s @24 fps, with scratch VO
Mock UI (OP002 wrist, OP008 balance) text comes verbatim from story/SCRIPT_TIMED_EN.json inserts (ASCII-normalized);
final UI design is a later gate (G08). Labels on the panel say MOCK.
"""
import json, subprocess, shutil
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
PRE = HERE / 'preview'
F = 'C:/Windows/Fonts/'
def font(n, s): return ImageFont.truetype(F + n, s)

def asc(s):
    return (s.replace('’', "'").replace('…', '...').replace('—', '-')
             .replace('–', '-').replace('“', '"').replace('”', '"'))

S = json.load(open(ROOT / 'story' / 'SCRIPT_TIMED_EN.json', encoding='utf-8'))
EV = next(s for s in S['scenes'] if s['id'] == 'S01')['events']
INSERT = {e['shot']: asc(e['text']) for e in EV if e['kind'] == 'insert'}
PANELS = json.load(open(HERE / 'sb' / 'panels.json', encoding='utf-8'))
SHOTS = {e['shot']: e for e in EV if e['kind'] in ('action', 'insert')}

# Panel display windows (frames, 1-based inclusive) for the slideshow.
WIN = {'OP001a': (1, 48), 'OP001b': (49, 96)}
for p in PANELS:
    if p['key'] not in WIN:
        e = SHOTS[p['shot']]; WIN[p['key']] = (e['frame_start'], e['frame_end'])

def box(d, xy, fill, outline, w=3, r=14):
    d.rounded_rectangle(xy, r, fill=fill, outline=outline, width=w)

def mock_tag(d, x, y):
    d.text((x, y), 'MOCK UI', font=font('arialbd.ttf', 14), fill=(255, 220, 120, 255))

def overlay(key, im):
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    W, H = im.size
    if key == 'OP002':  # wrist display
        t = INSERT['OP002'].split('-')
        x0, y0 = int(W * .56), int(H * .70)
        box(d, (x0, y0, x0 + 470, y0 + 130), (12, 22, 40, 225), (110, 200, 255, 255))
        d.text((x0 + 22, y0 + 16), t[0].strip(), font=font('arialbd.ttf', 30), fill=(255, 255, 255, 255))
        d.text((x0 + 22, y0 + 60), '-'.join(t[1:]).strip(), font=font('arial.ttf', 26), fill=(255, 190, 110, 255))
        d.line((x0 + 60, y0, int(W * .82), int(H * .64)), fill=(110, 200, 255, 200), width=3)
        mock_tag(d, x0 + 22, y0 + 100)
    # OP003 billboard and OP006 transfer log already exist in the G05 sets: no mock.
    elif key == 'OP008':  # debt display
        x0, y0 = int(W * .52), int(H * .62)
        box(d, (x0, y0, x0 + 540, y0 + 140), (20, 12, 30, 235), (255, 120, 120, 255))
        bal = INSERT['OP008'].split()
        d.text((x0 + 22, y0 + 14), bal[0], font=font('arialbd.ttf', 24), fill=(255, 200, 200, 255))
        d.text((x0 + 22, y0 + 48), bal[-1], font=font('arialbd.ttf', 50), fill=(255, 255, 255, 255))
        mock_tag(d, x0 + 22, y0 + 112)
    return Image.alpha_composite(im.convert('RGBA'), ov)

def strip(im, p):
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, im.size[0], 40), fill=(0, 0, 0, 170))
    d.text((14, 8), f"{p['key']}   {asc(p['tc'])}   frame {WIN[p['key']][0]}-{WIN[p['key']][1]}",
           font=font('arialbd.ttf', 22), fill=(255, 255, 255, 255))
    if p.get('vo'):
        t = asc(p['vo']); fb = font('arialbd.ttf', 26)
        w = d.textlength(t, font=fb)
        d.rectangle(((im.size[0] - w) / 2 - 14, im.size[1] - 58, (im.size[0] + w) / 2 + 14, im.size[1] - 14), fill=(0, 0, 0, 170))
        d.text(((im.size[0] - w) / 2, im.size[1] - 52), t, font=fb, fill=(255, 245, 200, 255))
    return im

def wrap(d, text, f, width):
    out, cur = [], ''
    for w in text.split():
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=f) > width: out.append(cur); cur = w
        else: cur = t
    return out + [cur]

def main():
    frames = []
    for p in PANELS:
        im = Image.open(PRE / f"sb_{p['key']}.png").convert('RGBA').resize((1280, 720), Image.LANCZOS)
        im = strip(overlay(p['key'], im), p)
        out = PRE / f"G06_panel_{p['key']}.png"; im.convert('RGB').save(out); frames.append((p, out))
    # 3x3 sheet
    TW, TH, CAP = 640, 360, 150
    sheet = Image.new('RGB', (3 * TW + 4 * 20, 90 + 3 * (TH + CAP) + 3 * 20), (24, 22, 30))
    d = ImageDraw.Draw(sheet)
    d.text((20, 22), 'DEBT - S01 opening 30 s - G06 storyboard (DRAFT, scratch VO)', font=font('arialbd.ttf', 34), fill=(255, 230, 190))
    for i, (p, f) in enumerate(frames):
        x = 20 + (i % 3) * (TW + 20); y = 90 + (i // 3) * (TH + CAP + 20)
        sheet.paste(Image.open(f).resize((TW, TH), Image.LANCZOS), (x, y))
        ty = y + TH + 8
        for ln in wrap(d, asc(p['action']), font('arial.ttf', 19), TW)[:4]:
            d.text((x, ty), ln, font=font('arial.ttf', 19), fill=(225, 225, 235)); ty += 24
        if p.get('vo'):
            d.text((x, ty + 4), asc(p['vo'])[:70], font=font('ariali.ttf', 19), fill=(255, 210, 140))
    sheet.save(PRE / 'G06_storyboard_S01.png')
    # timed slideshow
    lst = HERE / 'audio' / '_concat.txt'
    with open(lst, 'w') as fh:
        for p, f in frames:
            a, b = WIN[p['key']]
            fh.write(f"file '{f.as_posix()}'\nduration {(b - a + 1) / 24:.6f}\n")
        fh.write(f"file '{frames[-1][1].as_posix()}'\n")
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', str(lst),
                    '-i', str(HERE / 'audio' / 'G06_S01_scratch_vo.wav'),
                    '-vf', 'fps=24,format=yuv420p', '-c:v', 'libx264', '-crf', '20', '-c:a', 'aac', '-b:a', '160k',
                    '-t', '30', str(PRE / 'G06_storyboard_S01.mp4')], check=True)
    lst.unlink()
    print('ok', len(frames), 'panels; frame windows', WIN)

if __name__ == '__main__':
    main()
