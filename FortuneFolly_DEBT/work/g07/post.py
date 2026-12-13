"""G07 pasca: frames/<OP>/fNNN.png (on 2s) -> 720 frame 1280x720 berlabel + mock UI + hitam akhir -> MP4 dengan VO G06 + chime sintetis.
Keluaran: preview/G07_animatic_S01.mp4, preview/G07_kontak_S01.png, audio/G07_S01_mix.wav, preview/post_report.json"""
import json, math, shutil, subprocess, sys, wave, array
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
HERE = Path(__file__).resolve().parent
KIT = HERE.parents[1]
sys.path.insert(0, str(HERE.parent / 'g06'))
import compose as g06c  # noqa: E402  (overlay mock UI yang sama dengan storyboard G06 yang disetujui)

FPS, W, H = 24, 1280, 720
SL = json.load(open(KIT / 'opening' / 'SHOT_LIST.json', encoding='utf-8'))
PRE = HERE / 'preview'; PRE.mkdir(exist_ok=True)
AUD = HERE / 'audio'; AUD.mkdir(exist_ok=True)
TMP = HERE / 'frames' / '_seq'
F = 'C:/Windows/Fonts/'
UI_ON = {'OP002': 20, 'OP008': 16}      # frame lokal mock UI muncul (OP002 = band_ping / awal VO)
BLACK = {'OP008': 67}                   # potong ke hitam


def label(im, s, f_loc, f_glob):
    d = ImageDraw.Draw(im)
    t = f"{s['id']}  {f_glob / FPS:05.2f}s  f{f_glob:03d} (lokal {f_loc})  G07 ANIMATIC DRAF"
    d.rectangle((0, 0, 560, 30), fill=(0, 0, 0, 150))
    d.text((10, 6), t, font=ImageFont.truetype(F + 'arialbd.ttf', 16), fill=(255, 255, 255, 255))
    return im


def main():
    if TMP.exists():
        shutil.rmtree(TMP)
    TMP.mkdir(parents=True)
    g = 0; report = []; kontak = []
    for s in SL:
        src = sorted((HERE / 'frames' / s['id']).glob('f*.png'))
        have = {int(p.stem[1:]): p for p in src}
        used = 0
        for f in range(1, s['frames'] + 1):
            g += 1
            k = max(x for x in have if x <= f)           # tahan gambar on 2s
            if k == f:
                used += 1
            if f >= BLACK.get(s['id'], 10 ** 9):
                im = Image.new('RGBA', (W, H), (0, 0, 0, 255))
            else:
                im = Image.open(have[k]).convert('RGBA').resize((W, H), Image.LANCZOS)
                if f >= UI_ON.get(s['id'], 10 ** 9):
                    im = g06c.overlay(s['id'], im)
            im = label(im, s, f, g)
            im.convert('RGB').save(TMP / f'{g:04d}.png')
            if f in (1, s['frames'] // 2, s['frames'] - 8):
                kontak.append((s['id'], f, TMP / f'{g:04d}.png'))
        report.append({'id': s['id'], 'frames': s['frames'], 'drawings': len(src), 'first': min(have), 'last': max(have)})
    # chime sintetis (sementara): OP002 band_ping, OP006 chime detune, OP008 chime tunggal
    sr = 48000
    with wave.open(str(KIT / 'work' / 'g06' / 'audio' / 'G06_S01_scratch_vo.wav')) as w:
        mix = array.array('h', w.readframes(w.getnframes()))
    def chime(at_frame, freqs, dur=0.9, amp=5000, detune=0.0):
        st = int((at_frame - 1) / FPS * sr)
        for i in range(int(dur * sr)):
            t = i / sr; env = math.exp(-4.0 * t) * min(1.0, t * 200)
            v = sum(math.sin(2 * math.pi * (fr * (1 + detune * math.sin(9 * t))) * t) for fr in freqs) / len(freqs)
            j = st + i
            if j < len(mix):
                mix[j] = max(-32768, min(32767, mix[j] + int(amp * env * v)))
    starts = {}; acc = 0
    for s in SL:
        starts[s['id']] = acc; acc += s['frames']
    chime(starts['OP002'] + 20, [1046.5, 1318.5])                  # ramah
    chime(starts['OP006'] + 30, [1046.5, 1318.5], detune=0.03)     # sumbang
    chime(starts['OP008'] + 16, [1318.5], dur=1.2)                 # tunggal
    mixf = AUD / 'G07_S01_mix.wav'
    with wave.open(str(mixf), 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(mix.tobytes())
    out = PRE / 'G07_animatic_S01.mp4'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', str(TMP / '%04d.png'), '-i', str(mixf),
                    '-c:v', 'libx264', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-t', '30', str(out)], check=True)
    # lembar kontak: 3 frame per shot
    tw, th = 400, 225
    sheet = Image.new('RGB', (3 * tw + 40, 8 * (th + 10) + 60), (24, 22, 30))
    d = ImageDraw.Draw(sheet)
    d.text((10, 14), 'DEBT S01 - G07 animatic (DRAF) - 3 frame per shot', font=ImageFont.truetype(F + 'arialbd.ttf', 26), fill=(255, 230, 190))
    for i, (sid, f, p) in enumerate(kontak):
        r, c = divmod(i, 3)
        sheet.paste(Image.open(p).resize((tw, th)), (10 + c * (tw + 10), 55 + r * (th + 10)))
    sheet.save(PRE / 'G07_kontak_S01.png')
    json.dump({'total_frames': g, 'shots': report}, open(PRE / 'post_report.json', 'w', encoding='utf-8', newline='\n'), indent=1)
    shutil.rmtree(TMP)
    print('OK', g, 'frame ->', out)


if __name__ == '__main__':
    main()
