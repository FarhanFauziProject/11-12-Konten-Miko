"""G06 scratch VO for S01 (OP001-OP008) using offline Windows SAPI voices.

Lines and timing come from story/SCRIPT_TIMED_EN.json (scene S01, kinds vo/dialogue).
Each line is synthesized, measured, and the SAPI rate raised (max +4) until it fits
its scripted window. Then all lines are placed at their start frame into a 30 s
48 kHz mono WAV (audio/G06_S01_scratch_vo.wav). Timing report: audio/vo_timing.json.
SCRATCH ONLY: not a casting choice, to be replaced by the real VO.
"""
import json, subprocess, wave, os
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
AUD = HERE / 'audio'; AUD.mkdir(exist_ok=True)
FPS = 24
VOICE = {'NARRATOR': 'Microsoft David Desktop', 'CUSTOMER': 'Microsoft Zira Desktop'}

def ascii_line(s):
    return (s.replace('’', "'").replace('‘', "'").replace('…', '...')
             .replace('—', ', ').replace('“', '"').replace('”', '"'))

def synth(text, voice, rate, out):
    t = text.replace("'", "''")
    ps = ("Add-Type -AssemblyName System.Speech;"
          "$s=New-Object System.Speech.Synthesis.SpeechSynthesizer;"
          f"$s.SelectVoice('{voice}');$s.Rate={rate};"
          "$f=New-Object System.Speech.AudioFormat.SpeechAudioFormatInfo(48000,"
          "[System.Speech.AudioFormat.AudioBitsPerSample]::Sixteen,[System.Speech.AudioFormat.AudioChannel]::Mono);"
          f"$s.SetOutputToWaveFile('{out}',$f);$s.Speak('{t}');$s.Dispose()")
    subprocess.run(['powershell', '-NoProfile', '-Command', ps], check=True)

def trimmed(path):
    """Return (frames bytes, seconds) with leading/trailing silence removed."""
    with wave.open(str(path)) as w:
        sr = w.getframerate(); raw = w.readframes(w.getnframes())
    import array
    a = array.array('h', raw)
    th = 300
    i0 = next((i for i, v in enumerate(a) if abs(v) > th), 0)
    i1 = len(a) - next((i for i, v in enumerate(reversed(a)) if abs(v) > th), 0)
    a = a[max(0, i0 - int(0.02 * sr)): min(len(a), i1 + int(0.05 * sr))]
    return a, len(a) / sr, sr

def main():
    S = json.load(open(ROOT / 'story' / 'SCRIPT_TIMED_EN.json', encoding='utf-8'))
    s01 = next(s for s in S['scenes'] if s['id'] == 'S01')
    lines = [e for e in s01['events'] if e['kind'] in ('vo', 'dialogue')]
    import array
    total = array.array('h', [0] * (48000 * 30))
    report = []
    for e in lines:
        text = ascii_line(e['line'])
        win = (e['frame_end'] - e['frame_start'] + 1) / FPS
        voice = VOICE[e['speaker']]
        tmp = AUD / f"_line_{e['shot']}.wav"
        rate = 0
        while True:
            synth(text, voice, rate, str(tmp))
            a, dur, sr = trimmed(tmp)
            if dur <= win or rate >= 4:
                break
            rate += 1
        assert sr == 48000
        start = int((e['frame_start'] - 1) / FPS * sr)
        for i, v in enumerate(a):
            j = start + i
            if j < len(total):
                total[j] = max(-32768, min(32767, total[j] + v))
        tmp.unlink()
        r = {'shot': e['shot'], 'speaker': e['speaker'], 'voice': voice, 'line': e['line'],
             'frame_start': e['frame_start'], 'frame_end_script': e['frame_end'],
             'frame_end_actual': e['frame_start'] + round(dur * FPS) - 1,
             'window_s': round(win, 3), 'dur_s': round(dur, 3), 'rate': rate, 'fits': dur <= win}
        report.append(r)
        print(f"{e['shot']} {e['speaker']:8s} rate {rate:+d}  {dur:.2f}s / {win:.2f}s  {'OK' if r['fits'] else 'LEWAT'}  {text}")
    out = AUD / 'G06_S01_scratch_vo.wav'
    with wave.open(str(out), 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(48000); w.writeframes(total.tobytes())
    json.dump({'note': 'SCRATCH VO (offline Windows SAPI), replace with real VO', 'fps': FPS,
               'sample_rate': 48000, 'duration_s': 30.0, 'lines': report},
              open(AUD / 'vo_timing.json', 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    print('->', out)

if __name__ == '__main__':
    main()
