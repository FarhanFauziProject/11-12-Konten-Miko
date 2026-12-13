"""G14 KANDIDAT: frames/<OP>/fNNN.png (1920x1080, profil final) -> 720 frame + mock UI G06 (digambar di 1280x720, diskalakan 1,5x)
+ hitam OP008 f67-72 (kunci G09) -> MP4 H.264 1080p24 + audio master G11 (-14 LUFS).
Keluaran: preview/G14_KANDIDAT_S01_1080p.mp4, preview/G14_kandidat_kontak.png, preview/post_report.json. Bukan master final yang disetujui."""
import json, shutil, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
HERE = Path(__file__).resolve().parent
KIT = HERE.parents[1]
sys.path.insert(0, str(HERE.parent / 'g06'))
import compose as g06c  # noqa: E402
FPS, W, H = 24, 1920, 1080
LOCK = json.load(open(HERE.parent / 'g09' / 'EDIT_LOCK_S01.json', encoding='utf-8'))
UI_ON, BLACK = {'OP002': 20, 'OP008': 16}, {'OP008': 67}
PRE = HERE / 'preview'; PRE.mkdir(exist_ok=True)
TMP = HERE / 'frames' / '_seq'
_ov = {}


def ui(key):
    if key not in _ov:
        _ov[key] = g06c.overlay(key, Image.new('RGBA', (1280, 720), (0, 0, 0, 0))).resize((W, H), Image.LANCZOS)
    return _ov[key]


def main():
    shutil.rmtree(TMP, ignore_errors=True); TMP.mkdir(parents=True)
    g = 0; rep = []; kontak = []
    for s in LOCK['shots']:
        fs = {int(p.stem[1:]): p for p in (HERE / 'frames' / s['id']).glob('f*.png')}
        miss = [f for f in range(1, s['frames'] + 1) if f not in fs]
        assert not miss, f'{s["id"]} frame hilang {miss[:10]}'
        for f in range(1, s['frames'] + 1):
            g += 1
            if f >= BLACK.get(s['id'], 10 ** 9):
                im = Image.new('RGB', (W, H), (0, 0, 0))
            else:
                im = Image.open(fs[f]).convert('RGBA'); assert im.size == (W, H)
                if f >= UI_ON.get(s['id'], 10 ** 9):
                    im = Image.alpha_composite(im, ui(s['id']))
                im = im.convert('RGB')
            im.save(TMP / f'{g:04d}.png', compress_level=1)
            if f in (1, s['frames'] // 2, s['frames'] - 8):
                kontak.append(TMP / f'{g:04d}.png')
        rep.append(dict(id=s['id'], frames=s['frames'], rendered=len(fs)))
    out = PRE / 'G14_KANDIDAT_S01_1080p.mp4'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-framerate', str(FPS), '-i', str(TMP / '%04d.png'), '-i', str(HERE.parent / 'g11' / 'S01_master.wav'),
                    '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-movflags', '+faststart',
                    '-c:a', 'aac', '-b:a', '320k', '-metadata', 'title=DEBT S01 opening - KANDIDAT G14 (belum disetujui)', '-t', '30', str(out)], check=True)
    tw, th = 480, 270
    sheet = Image.new('RGB', (3 * tw + 40, 8 * (th + 10) + 60), (24, 22, 30)); d = ImageDraw.Draw(sheet)
    d.text((10, 14), 'DEBT S01 - G14 KANDIDAT 1080p (belum disetujui) - 3 frame per shot', font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 26), fill=(255, 230, 190))
    for i, p in enumerate(kontak):
        r, c = divmod(i, 3)
        sheet.paste(Image.open(p).resize((tw, th), Image.LANCZOS), (10 + c * (tw + 10), 55 + r * (th + 10)))
    sheet.save(PRE / 'G14_kandidat_kontak.png')
    json.dump(dict(total_frames=g, shots=rep, audio='work/g11/S01_master.wav'), open(PRE / 'post_report.json', 'w', encoding='utf-8', newline='\n'), indent=1)
    shutil.rmtree(TMP)
    print('OK', g, 'frame ->', out)


if __name__ == '__main__':
    main()
