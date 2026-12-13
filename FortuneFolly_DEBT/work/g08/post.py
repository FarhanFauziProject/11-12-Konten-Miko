"""G08 pasca: frames/<OP>/fNNN.png -> 720 frame 1280x720 + mock UI + hitam akhir -> MP4.
Audio: VO G06 (disetujui, tidak diubah) + chime sintetis (sama dengan G07) + SFX rekaman CC0 (audio/sfx, INDEX.json),
SFX di-duck -8 dB saat VO bicara. Keluaran: preview/G08_opening_S01.mp4, preview/G08_kontak_S01.png,
audio/G08_S01_mix.wav, audio/cues.json, preview/post_report.json (termasuk level per 3 dtk)."""
import json, math, shutil, subprocess, sys, wave, array
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
HERE = Path(__file__).resolve().parent
KIT = HERE.parents[1]
sys.path.insert(0, str(HERE.parent / 'g06'))
import compose as g06c  # noqa: E402

FPS, W, H, SR = 24, 1280, 720, 48000
SL = json.load(open(KIT / 'opening' / 'SHOT_LIST.json', encoding='utf-8'))
EV = next(s for s in json.load(open(KIT / 'story' / 'SCRIPT_TIMED_EN.json', encoding='utf-8'))['scenes'] if s['id'] == 'S01')['events']
PRE = HERE / 'preview'; PRE.mkdir(exist_ok=True)
AUD = HERE / 'audio'
TMP = HERE / 'frames' / '_seq'
F = 'C:/Windows/Fonts/'
UI_ON = {'OP002': 20, 'OP008': 16}
BLACK = {'OP008': 67}
START = {}; _a = 0
for s in SL:
    START[s['id']] = _a; _a += s['frames']
t = lambda op, f: (START[op] + f - 1) / FPS          # detik global dari frame lokal
# [detik, sfx, gain, durasi]  — diegetik: sumber suara terlihat di layar
CUES = [[t('OP001', 1), 'kereta_rem', 0.55, 4.0],
        [t('OP002', 1), 'tepuk_tangan', 0.40, 0.85],       # sorak terpotong di bawah chime (f20)
        [t('OP003', 1), 'jalan_kota', 0.25, 4.0],
        [t('OP004', 1), 'murmur_lobi', 0.16, 8.0],         # antre di lobi, lewat OP005
        [t('OP004', 4), 'langkah_sepatu', 0.30, 1.6],
        [t('OP004', 32), 'pel_ember', 0.50, 1.5],          # Oliver meraih pel (grab)
        [t('OP006', 6), 'keyboard', 0.32, 3.2],
        [t('OP007', 1), 'murmur_lobi', 0.10, 0.9],         # suasana ruangan mendadak turun
        [t('OP007', 6), 'kertas', 0.60, 3.4]]


def label(im, s, f_loc, f_glob):
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 560, 30), fill=(0, 0, 0, 150))
    d.text((10, 6), f"{s['id']}  {f_glob / FPS:05.2f}s  f{f_glob:03d} (lokal {f_loc})  G08 POLESAN DRAF",
           font=ImageFont.truetype(F + 'arialbd.ttf', 16), fill=(255, 255, 255, 255))
    return im


def load(p):
    with wave.open(str(p)) as w:
        assert w.getframerate() == SR and w.getnchannels() == 1
        return array.array('h', w.readframes(w.getnframes()))


def audio():
    vo = load(KIT / 'work' / 'g06' / 'audio' / 'G06_S01_scratch_vo.wav')
    n = len(vo)
    sfx = [0.0] * n
    for st, nm, g, dur in CUES:
        a = load(AUD / 'sfx' / f'{nm}.wav'); i0 = int(st * SR); L = int(dur * SR)
        fi, fo = int(0.05 * SR), int(min(0.4, dur / 3) * SR)
        for k in range(L):
            j = i0 + k
            if j >= n:
                break
            env = min(1.0, k / fi) * min(1.0, (L - k) / fo)
            sfx[j] += g * env * a[k % len(a)]
    def chime(at, freqs, dur=0.9, amp=5000, detune=0.0):
        st = int(at * SR)
        for k in range(int(dur * SR)):
            tt = k / SR; env = math.exp(-4.0 * tt) * min(1.0, tt * 200)
            v = sum(math.sin(2 * math.pi * fr * (1 + detune * math.sin(9 * tt)) * tt) for fr in freqs) / len(freqs)
            if st + k < n:
                sfx[st + k] += amp * env * v
    st, L = int(t('OP007', 1) * SR), int(4.0 * SR)          # low swell OP007 (sintetis sementara): naik pelan, berhenti tegas di potongan
    for k in range(L):
        if st + k < n:
            tt = k / SR; env = (k / L) ** 1.5 * min(1.0, (L - k) / (0.05 * SR))
            sfx[st + k] += 5200 * env * (0.6 * math.sin(2 * math.pi * 55 * tt) + 0.4 * math.sin(2 * math.pi * 82.4 * tt * (1 + 0.002 * tt)))
    chime(t('OP002', 20), [1046.5, 1318.5]); chime(t('OP006', 30), [1046.5, 1318.5], detune=0.03); chime(t('OP008', 16), [1318.5], dur=1.2)
    # duck: -8 dB saat VO bicara (jendela naskah), transisi 80 ms
    duck = [1.0] * n; g = 10 ** (-8 / 20); r = int(0.08 * SR)
    for e in EV:
        if e['kind'] in ('vo', 'dialogue'):
            a0, a1 = int((e['frame_start'] - 1) / FPS * SR), int(e['frame_end'] / FPS * SR)
            for j in range(max(0, a0 - r), min(n, a1 + r)):
                w_ = 1.0 if a0 <= j < a1 else (1 - (a0 - j) / r if j < a0 else 1 - (j - a1) / r)
                duck[j] = min(duck[j], 1 - (1 - g) * max(0.0, w_))
    mix = array.array('h', (max(-32768, min(32767, int(vo[j] + sfx[j] * duck[j]))) for j in range(n)))
    out = AUD / 'G08_S01_mix.wav'
    with wave.open(str(out), 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(mix.tobytes())
    lv = []
    for b in range(10):
        seg = mix[b * 3 * SR:(b + 1) * 3 * SR:4]
        rms = (sum(x * x for x in seg) / len(seg)) ** .5
        lv.append(round(20 * math.log10(max(rms, 1) / 32768), 1))
    (AUD / 'cues.json').write_text(json.dumps({'dur': 30, 'duck_db': -8, 'cues': CUES,
                                               'chimes_s': [t('OP002', 20), t('OP006', 30), t('OP008', 16)], 'swell_s': [t('OP007', 1), 4.0]}, indent=1), encoding='utf-8', newline='\n')
    return out, lv


def main():
    if TMP.exists():
        shutil.rmtree(TMP)
    TMP.mkdir(parents=True)
    g = 0; report = []; kontak = []
    for s in SL:
        have = {int(p.stem[1:]): p for p in (HERE / 'frames' / s['id']).glob('f*.png')}
        for f in range(1, s['frames'] + 1):
            g += 1
            k = max(x for x in have if x <= f)
            if f >= BLACK.get(s['id'], 10 ** 9):
                im = Image.new('RGBA', (W, H), (0, 0, 0, 255))
            else:
                im = Image.open(have[k]).convert('RGBA').resize((W, H), Image.LANCZOS)
                if f >= UI_ON.get(s['id'], 10 ** 9):
                    im = g06c.overlay(s['id'], im)
            label(im, s, f, g).convert('RGB').save(TMP / f'{g:04d}.png')
            if f in (1, s['frames'] // 2, s['frames'] - 8):
                kontak.append(TMP / f'{g:04d}.png')
        report.append({'id': s['id'], 'frames': s['frames'], 'rendered': len(have)})
    mixf, lv = audio()
    out = PRE / 'G08_opening_S01.mp4'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', str(TMP / '%04d.png'), '-i', str(mixf),
                    '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-t', '30', str(out)], check=True)
    tw, th = 400, 225
    sheet = Image.new('RGB', (3 * tw + 40, 8 * (th + 10) + 60), (24, 22, 30)); d = ImageDraw.Draw(sheet)
    d.text((10, 14), 'DEBT S01 - G08 polesan opening (DRAF) - 3 frame per shot', font=ImageFont.truetype(F + 'arialbd.ttf', 26), fill=(255, 230, 190))
    for i, p in enumerate(kontak):
        r, c = divmod(i, 3)
        sheet.paste(Image.open(p).resize((tw, th)), (10 + c * (tw + 10), 55 + r * (th + 10)))
    sheet.save(PRE / 'G08_kontak_S01.png')
    json.dump({'total_frames': g, 'shots': report, 'level_db_per_3s': lv}, open(PRE / 'post_report.json', 'w', encoding='utf-8', newline='\n'), indent=1)
    shutil.rmtree(TMP)
    print('OK', g, 'frame ->', out, '\nlevel dB per 3 dtk:', lv)


if __name__ == '__main__':
    main()
