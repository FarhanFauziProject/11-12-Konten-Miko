"""G08: SFX rekaman asli dari BigSoundBank.com (Joseph Sardin), lisensi CC0 1.0 — gratis, tanpa kewajiban atribusi.
python sfx.py cari <kata>                 -> daftar id + judul
python sfx.py ambil <id> <nama> [maxdtk]  -> audio/sfx/<nama>.wav (48 kHz mono, hening awal dibuang, fade out) + audio/sfx/INDEX.json"""
import json, re, subprocess, sys, tempfile
from pathlib import Path
A = Path(__file__).resolve().parent / 'audio' / 'sfx'; A.mkdir(parents=True, exist_ok=True)
get = lambda u: subprocess.run(['curl', '-sfL', '--max-time', '60', u], capture_output=True, check=True).stdout
if sys.argv[1] == 'cari':
    s = get('https://bigsoundbank.com/search?q=' + sys.argv[2]).decode('utf8', 'ignore')
    for m in re.finditer(r"<h2[^>]*><a href='/[^']*-s(\d{4})\.html'>([^<]+)</a>", s):
        print(m.group(1), m.group(2))
else:
    i, nm = sys.argv[2], sys.argv[3]; mx = float(sys.argv[4]) if len(sys.argv) > 4 else 12
    assert re.fullmatch(r'\d{4}', i) and re.fullmatch(r'[a-z0-9_]+', nm)
    raw = Path(tempfile.mkdtemp()) / f'{i}.mp3'; raw.write_bytes(get(f'https://bigsoundbank.com/UPLOAD/mp3/{i}.mp3'))
    out = A / f'{nm}.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(raw), '-af',
                    f'silenceremove=start_periods=1:start_threshold=-45dB,atrim=0:{mx},afade=t=out:st={max(0, mx - 0.4)}:d=0.4',
                    '-ar', '48000', '-ac', '1', str(out)], check=True)
    ix = A / 'INDEX.json'; d = json.loads(ix.read_text()) if ix.exists() else {}
    d[nm] = {'bigsoundbank_id': i, 'url': f'https://bigsoundbank.com/UPLOAD/mp3/{i}.mp3', 'license': 'CC0 1.0 (BigSoundBank, Joseph Sardin)', 'max_s': mx}
    ix.write_text(json.dumps(d, indent=1, sort_keys=True), encoding='utf-8', newline='\n'); print('ok', out)
