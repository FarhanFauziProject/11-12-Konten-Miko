"""Validator G06 (storyboard S01 OP001-OP008 + scratch VO). python work/g06/validate_g06.py
Tanpa Blender: gerbang lama tak berubah, engine & master tak diubah, storyboard.py deterministik,
9 panel ada & tidak polos, sheet + MP4 30 s/720 frame, VO cocok naskah & muat di jendelanya,
ada suara di tiap jendela VO dan hening di luar, figuran & klip lengkap."""
import hashlib, json, re, subprocess, sys, tempfile, wave, array
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
HERE = Path(__file__).resolve().parent
KIT = HERE.parents[1]
OK, FAIL, NOTE = [], [], []


def check(c, m):
    (OK if c else FAIL).append(m); print(('PASS ' if c else 'FAIL ') + m)


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


# 1. gerbang lama
ap = json.load(open(KIT / 'locks' / 'approvals.json', encoding='utf-8'))['gates']
for g in ('G00', 'G01', 'G02', 'G03', 'G04', 'G05'):
    files = ap[g]['files']
    bad = [p for p, h in files.items() if not (KIT / p).exists() or sha(KIT / p) != h]
    if bad and all(p.endswith('.blend') and not (KIT / p).exists() for p in bad):
        NOTE.append(g); print(f'CATATAN {g}: {len(bad)} .blend tidak ada di clone ini (biner lokal)')
    else:
        check(not bad, f'{g}: {len(files)} file persis seperti saat disetujui' + (f' (beda: {bad[:3]})' if bad else ''))
st = subprocess.run(['git', 'diff', '--quiet', 'HEAD', '--', 'FortuneFolly_DEBT/work/g05/blend', 'L03_motion/rig_anim.py',
                     'L01_character_design/char_geo.py', 'tools/gp_lib.py', 'FortuneFolly_DEBT/work/g04b/make_clips_cast.py',
                     'FortuneFolly_DEBT/work/g04b/cast_geo.py'], cwd=KIT.parent).returncode
check(st == 0, 'engine, master G05, cast_geo & make_clips_cast tidak diubah (git diff kosong)')

# 2. storyboard.py deterministik
tmp = Path(tempfile.mkdtemp())
src = (HERE / 'storyboard.py').read_text(encoding='utf-8').replace(
    "HERE = Path(__file__).resolve().parent", f"HERE = Path(r'{tmp}')", 1)
(tmp / 'sb').mkdir(); (tmp / 's.py').write_text(src, encoding='utf-8')
r = subprocess.run([sys.executable, str(tmp / 's.py')], capture_output=True, cwd=HERE)
P = json.load(open(HERE / 'sb' / 'panels.json', encoding='utf-8'))


def strip(d):
    """Samakan path absolut: salinan sementara (tmp = .../g06, tmp.parent = .../work) vs path di repo."""
    t = json.dumps(d)
    t = t.replace(str(tmp).replace('\\', '/'), 'W/g06').replace(str(tmp.parent).replace('\\', '/'), 'W')
    t = re.sub(r'[^"]*FortuneFolly_DEBT/work', 'W', t)
    return json.loads(t)


diff = []
if r.returncode == 0:
    Q = json.load(open(tmp / 'sb' / 'panels.json', encoding='utf-8'))
    if strip(P) != strip(Q):
        diff.append('panels.json')
    for p in P:
        f = HERE / 'sb' / f"{p['key']}.json"
        if f.exists() and strip(json.load(open(f, encoding='utf-8'))) != strip(json.load(open(tmp / 'sb' / f.name, encoding='utf-8'))):
            diff.append(f.name)
check(r.returncode == 0 and not diff, 'storyboard.py deterministik: JSON panel ulang identik' + (f' beda {diff}' if diff else '') +
      ('' if r.returncode == 0 else ' ' + r.stderr.decode(errors='replace')[-300:]))

# 3. panel
from PIL import Image, ImageStat  # noqa: E402
S = json.load(open(KIT / 'story' / 'SCRIPT_TIMED_EN.json', encoding='utf-8'))
EV = next(s for s in S['scenes'] if s['id'] == 'S01')['events']
shots = sorted({e['shot'] for e in EV})
check(sorted({p['shot'] for p in P}) == shots == [f'OP00{i}' for i in range(1, 9)], f'9 panel menutup 8 shot naskah S01 ({len(P)} panel)')
for p in P:
    k = p['key']; png = HERE / 'preview' / f'sb_{k}.png'
    ok = png.exists() and Image.open(png).size == (1920, 1080) and ImageStat.Stat(Image.open(png).convert('L')).stddev[0] > 20
    log = HERE / 'sb' / f'{k}.log'
    rend = log.exists() and 'RENDER_OK' in log.read_text(encoding='utf-8', errors='replace')
    built = (not p['blend']) or (log.exists() and 'Traceback' not in log.read_text(encoding='utf-8', errors='replace'))
    check(ok and rend and built, f'{k}: render 1920x1080 dari set G05 + kamera {p["cam"]} frame {p["frame"]}, tidak polos, log bersih')
    if p['blend']:
        b = Path(p['blend'])
        if b.exists():
            check(not b.name.startswith('G05_'), f'{k}: file shot {b.name} terpisah dari master')
        else:
            NOTE.append(k); print(f'CATATAN {k}: {b.name} tidak ada di clone ini (biner lokal)')
    check((HERE / 'preview' / f'G06_panel_{k}.png').exists(), f'{k}: panel berkaption ada')
sheet = HERE / 'preview' / 'G06_storyboard_S01.png'
check(sheet.exists() and ImageStat.Stat(Image.open(sheet).convert('L')).stddev[0] > 20, 'lembar storyboard 3x3 ada')

# 4. VO
T = json.load(open(HERE / 'audio' / 'vo_timing.json', encoding='utf-8'))
lines = [e for e in EV if e['kind'] in ('vo', 'dialogue')]
same = [(a['line'], a['frame_start'], a['speaker']) for a in T['lines']] == [(e['line'], e['frame_start'], e['speaker']) for e in lines]
check(same, f'VO: {len(lines)} baris sama persis dengan SCRIPT_TIMED_EN S01 (teks, pembicara, frame awal)')
check(all(a['fits'] for a in T['lines']), 'VO: semua baris muat di jendela naskah (' +
      ', '.join(f"{a['shot']} {a['dur_s']}/{a['window_s']}s" for a in T['lines']) + ')')
with wave.open(str(HERE / 'audio' / 'G06_S01_scratch_vo.wav')) as w:
    sr, n, ch = w.getframerate(), w.getnframes(), w.getnchannels(); A = array.array('h', w.readframes(n))
check(sr == 48000 and ch == 1 and n == 48000 * 30, f'VO WAV 48 kHz mono tepat 30,000 s ({n / sr:.3f} s)')


def rms(f0, f1):
    a = A[int((f0 - 1) / 24 * sr): int(f1 / 24 * sr)]
    return (sum(v * v for v in a[::8]) / max(1, len(a[::8]))) ** .5


inside = [rms(e['frame_start'], e['frame_end']) for e in lines]
mask = [False] * 721
for e in lines:
    for f in range(e['frame_start'], e['frame_end'] + 1):
        mask[f] = True
out_e = max(rms(f, f) for f in range(1, 721) if not mask[f])
check(min(inside) > 300 and out_e < 5, f'VO: ada suara di tiap jendela (RMS min {min(inside):.0f}) & hening di luar (RMS maks {out_e:.1f})')

# 5. MP4
pr = subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-show_entries', 'stream=codec_type,nb_read_frames:format=duration',
                     '-of', 'json', str(HERE / 'preview' / 'G06_storyboard_S01.mp4')], capture_output=True, text=True)
j = json.loads(pr.stdout or '{}')
v = [s for s in j.get('streams', []) if s['codec_type'] == 'video']; a = [s for s in j.get('streams', []) if s['codec_type'] == 'audio']
check(v and int(v[0]['nb_read_frames']) == 720 and a and abs(float(j['format']['duration']) - 30) < 0.05,
      'MP4 storyboard berwaktu: 720 frame @24 fps, 30 s, ada audio VO')

# 6. figuran & klip
for k in ('antre1', 'antre2', 'antre3', 'antre4', 'nasabah'):
    f = HERE / 'out' / f'{k}_rig_40.json'
    check(f.exists() and len(json.load(open(f, encoding='utf-8')).get('pivots', {})) == 22, f'figuran {k}: rig 40 derajat 22 tulang')
check((HERE / 'out' / 'nasabah_rig_200.json').exists(), 'nasabah: rig tampak belakang (200 derajat) untuk OTS OP005')
for c in ('victoria_brace', 'nasabah_levitate', 'extra_idle'):
    m = json.load(open(HERE / 'clips' / f'{c}.json', encoding='utf-8'))
    check(not m.get('arm_short'), f'klip {c}: semua target tangan terjangkau (arm_short kosong)')
for t in ('victoria_brace', 'nasabah_levitate', 'nasabah_punggung', 'antre1_idle', 'antre2_idle', 'antre3_idle', 'antre4_idle'):
    d = HERE / 'preview' / f'clip_{t}'
    check(any(d.glob('*.mp4')) and any(d.glob('*_kontak.png')), f'klip {t}: MP4 + lembar kontak ada')

print(f'\nG06 validator: {len(OK)} PASS, {len(FAIL)} FAIL, {len(NOTE)} CATATAN')
sys.exit(1 if FAIL else 0)
