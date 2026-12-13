"""Validator G07 (animatic opening S01 OP001-OP008). python work/g07/validate_g07.py
Tanpa Blender: gerbang lama tak berubah, engine/master tak diubah, shots.py deterministik & cocok SHOT_LIST,
event klip jatuh di frame yang direncanakan, render per shot lengkap (on 2s) & bergerak, MP4 720 frame/30 s + audio,
VO = VO G06 yang disetujui, mock UI & hitam di frame yang benar, job manifest cocok."""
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
for g in ('G00', 'G01', 'G02', 'G03', 'G04', 'G05', 'G06'):
    files = ap[g]['files']
    bad = [p for p, h in files.items() if not (KIT / p).exists() or sha(KIT / p) != h]
    if bad and all(p.endswith('.blend') and not (KIT / p).exists() for p in bad):
        NOTE.append(g); print(f'CATATAN {g}: {len(bad)} .blend tidak ada di clone ini (biner lokal)')
    else:
        check(not bad, f'{g}: {len(files)} file persis seperti saat disetujui' + (f' (beda: {bad})' if bad else ''))
st = subprocess.run(['git', 'diff', '--quiet', 'HEAD', '--', 'FortuneFolly_DEBT/work/g05/blend', 'L03_motion/rig_anim.py',
                     'L01_character_design/char_geo.py', 'tools/gp_lib.py', 'FortuneFolly_DEBT/work/g05b/place_cast.py'], cwd=KIT.parent).returncode
check(st == 0, 'engine, master G05 & place_cast tidak diubah (git diff kosong)')

# 2. shots.py deterministik
tmp = Path(tempfile.mkdtemp())
src = (HERE / 'shots.py').read_text(encoding='utf-8').replace("OUT = HERE / 'shots'", f"OUT = Path(r'{tmp}')", 1)
(tmp / 's.py').write_text(src.replace("HERE = Path(__file__).resolve().parent", f"HERE = Path(r'{HERE}')", 1), encoding='utf-8')
r = subprocess.run([sys.executable, str(tmp / 's.py')], capture_output=True)
norm = lambda t: re.sub(r'[^"]*FortuneFolly_DEBT', 'K', t)
diff = [f.name for f in (HERE / 'shots').glob('*.json') if not (tmp / f.name).exists() or
        norm(f.read_text(encoding='utf-8')) != norm((tmp / f.name).read_text(encoding='utf-8'))]
check(r.returncode == 0 and not diff, 'shots.py deterministik: spesifikasi ulang identik' + (f' beda {diff}' if diff else ''))

# 3. cocok SHOT_LIST & rencana event
SL = json.load(open(KIT / 'opening' / 'SHOT_LIST.json', encoding='utf-8'))
JOBS = {j['id']: j for j in json.load(open(HERE / 'shots' / 'jobs.json', encoding='utf-8'))}
check([s['id'] for s in SL] == list(JOBS) and all(JOBS[s['id']]['frames'] == s['frames'] for s in SL) and sum(s['frames'] for s in SL) == 720,
      'G07: 8 shot, panjang frame = SHOT_LIST (total 720)')
EV = next(s for s in json.load(open(KIT / 'story' / 'SCRIPT_TIMED_EN.json', encoding='utf-8'))['scenes'] if s['id'] == 'S01')['events']
start = {}; acc = 0
for s in SL:
    start[s['id']] = acc; acc += s['frames']
spec = {k: json.load(open(HERE / 'shots' / f'{k}.json', encoding='utf-8')) for k in JOBS}
vo2 = next(e for e in EV if e['shot'] == 'OP002' and e['kind'] == 'vo')['frame_start'] - start['OP002']
ping = 2 * 30 + spec['OP002']['cast'][0]['offset']      # band_ping gambar 30 (on 2s) + offset
check(abs(ping - vo2) <= 1, f'OP002: band_ping gelang di f{ping} = awal VO "It was borrowed." f{vo2}')
stop = next(k for k in spec['OP001']['slide'][0]['keys'] if k[1] == 0.0)[0]
check(stop == 2 * 30, f'OP001: kereta berhenti f{stop} = event train_stops Victoria (gambar 30)')
dl = next(e for e in EV if e['shot'] == 'OP005' and e['kind'] == 'dialogue')
mv = spec['OP005']['oliver']['move']
check(mv[1][0] >= dl['frame_end'] - start['OP005'], f'OP005: Oliver menyingkir (mulai f{mv[1][0]}) setelah "Could you move?" selesai (f{dl["frame_end"] - start["OP005"]})')
pk = spec['OP007']['prop_keys']
t_paper = min(v[1][0] for k, v in pk.items() if k.startswith('kertas')); t_key = pk['kunci'][1][0]; t_bead = pk['tetes_kopi'][1][0]
check(t_paper < t_key < t_bead, f'OP007: kertas naik dulu (f{t_paper}), lalu kunci (f{t_key}), lalu tetes kopi (f{t_bead})')
fr = 2 * 9 + spec['OP007']['cast'][0]['offset']
check(t_bead <= fr, f'OP007: Oliver membeku (f{fr}) setelah benda mulai naik')

# 4. render per shot
from PIL import Image, ImageChops, ImageStat  # noqa: E402
for s in SL:
    d = HERE / 'frames' / s['id']
    fs = sorted(d.glob('f*.png')) if d.exists() else []
    want = s['frames']                          # tiap frame (kamera/properti mulus; tokoh tetap on 2s dari klip)
    if not fs:
        NOTE.append(s['id']); print(f'CATATAN {s["id"]}: frame render tidak ada di clone ini (lokal)'); continue
    a, b = Image.open(fs[0]).convert('L'), Image.open(fs[-1]).convert('L')
    moved = ImageStat.Stat(ImageChops.difference(a, b)).mean[0]
    plain = min(ImageStat.Stat(Image.open(f).convert('L')).stddev[0] for f in (fs[0], fs[len(fs) // 2], fs[-1]))
    check(len(fs) == want and moved > 0.5 and plain > 15, f'{s["id"]}: {len(fs)}/{want} frame, bergerak (beda awal-akhir {moved:.1f}), tidak polos')
    log = HERE / 'logs' / f'{s["id"]}.build.log'
    check(log.exists() and 'SAVED' in log.read_text(errors='replace') and 'Traceback' not in log.read_text(errors='replace'),
          f'{s["id"]}: file shot dibangun dari master tanpa error')

# 5. MP4 + audio
mp4 = HERE / 'preview' / 'G07_animatic_S01.mp4'
pr = subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-show_entries', 'stream=codec_type,nb_read_frames,width,height:format=duration',
                     '-of', 'json', str(mp4)], capture_output=True, text=True)
j = json.loads(pr.stdout or '{}')
v = [x for x in j.get('streams', []) if x['codec_type'] == 'video']; au = [x for x in j.get('streams', []) if x['codec_type'] == 'audio']
check(v and int(v[0]['nb_read_frames']) == 720 and au and abs(float(j['format']['duration']) - 30) < 0.05,
      'MP4 animatic: 720 frame @24 fps, 30 s, ada audio')
with wave.open(str(HERE / 'audio' / 'G07_S01_mix.wav')) as w:
    M = array.array('h', w.readframes(w.getnframes())); sr = w.getframerate()
with wave.open(str(KIT / 'work' / 'g06' / 'audio' / 'G06_S01_scratch_vo.wav')) as w:
    V = array.array('h', w.readframes(w.getnframes()))
lines = [e for e in EV if e['kind'] in ('vo', 'dialogue')]
same = all(M[int((e['frame_start'] - 1) / 24 * sr) + 2000] == V[int((e['frame_start'] - 1) / 24 * sr) + 2000] for e in lines if e['shot'] not in ('OP002', 'OP008'))
check(len(M) == len(V) == sr * 30 and same, 'audio: VO G06 yang disetujui ada di posisi yang sama (+ chime sementara)')
def frame_at(n):
    out = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(mp4), '-vf', f'select=eq(n\\,{n - 1})', '-vframes', '1', '-f', 'image2pipe', '-vcodec', 'png', '-'],
                         capture_output=True).stdout
    import io
    return Image.open(io.BytesIO(out)).convert('L')
blk = frame_at(start['OP008'] + 70).crop((0, 40, 1280, 720))
check(ImageStat.Stat(blk).mean[0] < 3, 'OP008: berakhir hitam (potong ke hitam)')
rep = json.load(open(HERE / 'preview' / 'post_report.json', encoding='utf-8'))
check(rep['total_frames'] == 720, 'pasca: 720 frame tersusun')

# 6. job manifest
OJ = json.load(open(KIT / 'config' / 'opening_jobs.json', encoding='utf-8'))
ok = all(any(x['id'] == k and x['blend'] == f'blender/shots/{k}.blend' and x['end'] - x['start'] + 1 == JOBS[k]['frames'] for x in OJ['jobs']) for k in JOBS)
check(ok and not OJ['diagnostic'], 'config/opening_jobs.json: 8 job menunjuk blender/shots/<OP>.blend dengan rentang frame benar')
for k in JOBS:
    b = KIT / 'blender' / 'shots' / f'{k}.blend'
    if b.exists():
        check(b.stat().st_size > 100_000, f'{k}: file shot blender/shots/{k}.blend ada')
    else:
        NOTE.append(k + '.blend'); print(f'CATATAN {k}: blender/shots/{k}.blend tidak ada di clone ini (biner lokal)')

print(f'\nG07 validator: {len(OK)} PASS, {len(FAIL)} FAIL, {len(NOTE)} CATATAN')
sys.exit(1 if FAIL else 0)
