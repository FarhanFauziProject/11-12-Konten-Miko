"""Validator G11 (audio opening S01). python work/g11/validate_g11.py"""
import array, hashlib, json, re, subprocess, sys, wave
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
HERE = Path(__file__).resolve().parent
KIT = HERE.parents[1]; W = HERE.parent
OK, FAIL = [], []


def check(c, m):
    (OK if c else FAIL).append(m); print(('PASS ' if c else 'FAIL ') + m)


sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
ap = json.load(open(KIT / 'locks' / 'approvals.json', encoding='utf-8'))['gates']
for g in ('G00', 'G01', 'G02', 'G03', 'G04', 'G05', 'G06', 'G07'):
    bad = [p for p, h in ap[g]['files'].items() if (KIT / p).exists() and sha(KIT / p) != h]
    check(not bad, f'{g}: file yang ada tetap seperti saat disetujui' + (f' (beda: {bad})' if bad else ''))


def rd(p):
    with wave.open(str(p)) as w:
        return w.getframerate(), array.array('h', w.readframes(w.getnframes()))


_, vo = rd(HERE / 'stems' / 'S01_vo.wav'); _, sfx = rd(HERE / 'stems' / 'S01_sfx.wav')
_, vo6 = rd(W / 'g06' / 'audio' / 'G06_S01_scratch_vo.wav'); _, mix = rd(W / 'g08' / 'audio' / 'G08_S01_mix.wav')
check(vo == vo6, 'stem VO = VO G06 yang disetujui, sampel identik')
check(len(sfx) == len(mix) and all(a + b == c for a, b, c in zip(vo, sfx, mix)), 'stem VO + stem SFX = mix G08 persis (tanpa kehilangan)')
m8 = json.load(open(W / 'g08' / 'ASSET_MANIFEST_G08.json', encoding='utf-8'))
rec = {f['path']: f['sha256'] for f in m8['files']}
check(rec.get('work/g08/audio/G08_S01_mix.wav') == sha(W / 'g08' / 'audio' / 'G08_S01_mix.wav'), 'sumber = mix G08 yang tercatat di manifest G08')
pr = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=sample_rate,channels,bits_per_raw_sample,bits_per_sample:format=duration',
                                '-of', 'json', str(HERE / 'S01_master.wav')], capture_output=True, text=True).stdout)
st = pr['streams'][0]
check(st['sample_rate'] == '48000' and st['channels'] == 2 and abs(float(pr['format']['duration']) - 30) < 0.01, 'master: 48 kHz stereo, 30,00 dtk')
r = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(HERE / 'S01_master.wav'), '-af', 'loudnorm=print_format=json', '-f', 'null', '-'], capture_output=True, text=True)
L = json.loads(re.findall(r'\{[^{}]*\}', r.stderr)[-1])
check(abs(float(L['input_i']) + 14) <= 0.5, f'loudness terintegrasi {L["input_i"]} LUFS (target -14 ±0,5, SOUND_EDIT.md)')
check(float(L['input_tp']) <= -1.0, f'true peak {L["input_tp"]} dBTP (<= -1)')
lv = []
for i in range(0, 30, 3):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-ss', str(i), '-t', '3', '-i', str(HERE / 'S01_master.wav'), '-af',
                        'astats=measure_overall=RMS_level:measure_perchannel=none', '-f', 'null', '-'], capture_output=True, text=True)
    lv.append(float(re.findall(r'RMS level dB: (-?[\d.]+)', r.stderr)[-1]))
m = sum(lv) / len(lv)
check(max(abs(x - m) for x in lv) <= 5, f'level per 3 dtk {[round(x, 1) for x in lv]} rata {m:.1f}, maks selisih {max(abs(x - m) for x in lv):.1f} dB (<= 5)')
r = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(HERE / 'S01_master.wav'), '-af', 'pan=mono|c0=c0-c1,astats=measure_overall=Peak_level:measure_perchannel=none',
                    '-f', 'null', '-'], capture_output=True, text=True)
pk = re.findall(r'Peak level dB: (-?[\w.]+)', r.stderr)[-1]
check(pk in ('-inf', '-INF') or float(pk) < -90, f'kompatibel mono: L-R = {pk} dB (kiri = kanan)')
j = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-show_entries', 'stream=codec_type,nb_read_frames', '-of', 'json',
                               str(HERE / 'preview' / 'G11_S01_audio.mp4')], capture_output=True, text=True).stdout)
v = [x for x in j['streams'] if x['codec_type'] == 'video']
check(v and int(v[0]['nb_read_frames']) == 720 and any(x['codec_type'] == 'audio' for x in j['streams']), 'MP4 G11: 720 frame + audio master')
print(f'\nG11 validator: {len(OK)} PASS, {len(FAIL)} FAIL')
sys.exit(1 if FAIL else 0)
