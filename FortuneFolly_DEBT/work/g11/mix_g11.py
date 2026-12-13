"""G11 (lingkup opening): stem audio S01 + master loudness untuk unggahan.
Stem VO = VO G06 (scratch SAPI, disetujui, tidak diubah); stem SFX+chime = mix G08 dikurangi VO (VO di mix G08 tidak diproses).
Master: 48 kHz stereo, kompresor ringan 3:1 + gain + limiter (oversampling 4x) ke -14 LUFS terintegrasi, true peak <= -1.5 dBTP (target YouTube).
Keluaran: g11/stems/S01_vo.wav, S01_sfx.wav, g11/S01_master.wav, g11/loudness.json, g11/preview/G11_S01_audio.mp4 (gambar kunci G09)."""
import array, json, re, subprocess, wave
from pathlib import Path
HERE = Path(__file__).resolve().parent
W = HERE.parent


def rd(p):
    with wave.open(str(p)) as w:
        assert w.getnchannels() == 1
        return w.getframerate(), array.array('h', w.readframes(w.getnframes()))


def wr(p, sr, a):
    with wave.open(str(p), 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(a.tobytes())


sr, mix = rd(W / 'g08' / 'audio' / 'G08_S01_mix.wav')
sr2, vo = rd(W / 'g06' / 'audio' / 'G06_S01_scratch_vo.wav')
assert sr == sr2 and len(mix) == len(vo)
assert max(abs(x) for x in mix) < 32767, 'mix G08 terpotong'
sfx = array.array('h', (m - v for m, v in zip(mix, vo)))
wr(HERE / 'stems' / 'S01_vo.wav', sr, vo); wr(HERE / 'stems' / 'S01_sfx.wav', sr, sfx)


def measure(src, extra=''):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(src), '-af', f'{extra}loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'],
                       capture_output=True, text=True)
    return json.loads(re.findall(r'\{[^{}]*\}', r.stderr)[-1])


m1 = measure(W / 'g08' / 'audio' / 'G08_S01_mix.wav')
gain = 13.0
for _ in range(4):  # gain + limiter (sampel puncak -2 dB), ulangi sampai I dalam 0,3 LU dari target
    af = f"aformat=sample_fmts=dbl,pan=stereo|c0=c0|c1=c0,acompressor=threshold=0.063:ratio=3:attack=5:release=120:makeup=1,aresample=192000,volume={gain:.2f}dB,alimiter=limit=0.794:attack=1:release=60:level=false,aresample=48000"
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(W / 'g08' / 'audio' / 'G08_S01_mix.wav'), '-af', af, '-c:a', 'pcm_s24le',
                    str(HERE / 'S01_master.wav')], check=True)
    m2 = measure(HERE / 'S01_master.wav')
    if abs(float(m2['input_i']) + 14) <= 0.3:
        break
    gain += -14 - float(m2['input_i'])
rep = dict(source='work/g08/audio/G08_S01_mix.wav', target=dict(I=-14, TP=-1.5), gain_db=round(gain, 2), before=dict(I=m1['input_i'], TP=m1['input_tp'], LRA=m1['input_lra']),
           after=dict(I=m2['input_i'], TP=m2['input_tp'], LRA=m2['input_lra']))
(HERE / 'loudness.json').write_text(json.dumps(rep, indent=1) + '\n', encoding='utf-8', newline='\n')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(W / 'g09' / 'preview' / 'G09_lock_S01.mp4'), '-i', str(HERE / 'S01_master.wav'),
                '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-shortest', str(HERE / 'preview' / 'G11_S01_audio.mp4')], check=True)
print('LOUDNESS', json.dumps(rep))
