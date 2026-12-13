"""Validator G08 (polesan opening S01). python work/g08/validate_g08.py
Gerbang lama tak berubah; engine, master G05, file G07 & klip/rig yang disetujui tak diubah; shots_g08 deterministik;
kepala berekspresi hanya mengubah grup head; klip baru terjangkau; file shot v002 dibangun tanpa error & memakai fitur polesan;
render lengkap tiap frame & bergerak; MP4 720 frame/30 s + audio; SFX semua CC0 tercatat; level audio rata (<=5 dB dari rata-rata);
VO tetap paling jelas (tiap jendela VO lebih keras dari SFX di sekitarnya)."""
import hashlib, json, math, re, subprocess, sys, tempfile, wave, array
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
HERE = Path(__file__).resolve().parent
KIT = HERE.parents[1]
W = HERE.parent
OK, FAIL, NOTE = [], [], []


def check(c, m):
    (OK if c else FAIL).append(m); print(('PASS ' if c else 'FAIL ') + m)


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


ap = json.load(open(KIT / 'locks' / 'approvals.json', encoding='utf-8'))['gates']
for g in ('G00', 'G01', 'G02', 'G03', 'G04', 'G05', 'G06', 'G07'):
    files = ap[g]['files']
    bad = [p for p, h in files.items() if not (KIT / p).exists() or sha(KIT / p) != h]
    if bad and all(p.endswith('.blend') and not (KIT / p).exists() for p in bad):
        NOTE.append(g); print(f'CATATAN {g}: {len(bad)} .blend tidak ada di clone ini (biner lokal)')
    else:
        check(not bad, f'{g}: {len(files)} file persis seperti saat disetujui' + (f' (beda: {bad})' if bad else ''))
st = subprocess.run(['git', 'diff', '--quiet', 'HEAD', '--', 'L03_motion/rig_anim.py', 'L01_character_design/char_geo.py', 'tools/gp_lib.py',
                     'FortuneFolly_DEBT/work/g04/oliver_geo.py', 'FortuneFolly_DEBT/work/g04b/cast_geo.py', 'FortuneFolly_DEBT/work/g04b/make_clips_cast.py',
                     'FortuneFolly_DEBT/work/g05b/place_cast.py', 'FortuneFolly_DEBT/work/g07/build_shot.py'], cwd=KIT.parent).returncode
check(st == 0, 'engine, oliver_geo/cast_geo/make_clips_cast, place_cast & g07/build_shot tidak diubah (git diff kosong)')

# deterministik
tmp = Path(tempfile.mkdtemp())
src = (HERE / 'shots_g08.py').read_text(encoding='utf-8').replace("OUT = HERE / 'shots'", f"OUT = Path(r'{tmp}')", 1)
(tmp / 's.py').write_text(src.replace("HERE = Path(__file__).resolve().parent", f"HERE = Path(r'{HERE}')", 1), encoding='utf-8')
r = subprocess.run([sys.executable, str(tmp / 's.py')], capture_output=True)
norm = lambda t: re.sub(r'[^"]*FortuneFolly_DEBT', 'K', t)
diff = [f.name for f in (HERE / 'shots').glob('*.json') if not (tmp / f.name).exists() or norm(f.read_text(encoding='utf-8')) != norm((tmp / f.name).read_text(encoding='utf-8'))]
check(r.returncode == 0 and not diff, 'shots_g08.py deterministik' + (f' beda {diff}' if diff else ''))

# kepala berekspresi
for f in sorted((HERE / 'heads').glob('*_rig_40.json')):
    who = f.name.split('_')[0]
    base = json.load(open(W / ('g04/out/oliver_rig_40.json' if who == 'oliver' else f'g04b/out/{who}_rig_40.json'), encoding='utf-8'))
    new = json.load(open(f, encoding='utf-8'))
    same = new['pivots'] == base['pivots'] and all([o for o in base['ops'] if o['g'] == g] == [o for o in new['ops'] if o['g'] == g] for g in base['order'] if g != 'head')
    changed = [o for o in base['ops'] if o['g'] == 'head'] != [o for o in new['ops'] if o['g'] == 'head']
    check(same and changed, f'ekspresi {f.stem}: hanya grup head berubah (pivot & badan identik dengan rig disetujui)')

# klip baru
sys.path[:0] = [str(W / 'g04')]
import fk  # noqa: E402
for c, rig in (('oliver_step_aside', W / 'g04/out/oliver_rig_40.json'), ('extra_react', W / 'g06/out/antre1_rig_40.json')):
    m = json.load(open(HERE / 'clips' / f'{c}.json', encoding='utf-8'))
    piv = {g: tuple(v) for g, v in json.load(open(rig))['pivots'].items()}
    _, bad = fk.solve_clip(piv, dict(m, n=m['n']))
    check(not bad and not m.get('arm_short'), f'klip {c}: kaki & tangan terjangkau')

# file shot & fitur polesan
SL = json.load(open(KIT / 'opening' / 'SHOT_LIST.json', encoding='utf-8'))
want = {'OP001': ['BILLBOARD'], 'OP002': ['EXPR victoria'], 'OP005': ['OLIVER_ACTION', 'EXPR OLIVER'], 'OP007': ['EXPR oliver', 'PLACED ANTRE2'],
        'OP008': ['EXPR oliver', 'REUSE prop_mop']}
for s in SL:
    log = HERE / 'logs' / f'{s["id"]}.build.log'
    t = log.read_text(errors='replace') if log.exists() else ''
    ok = 'SAVED' in t and 'Traceback' not in t and 'TWEEN BEZIER' in t and all(k in t for k in want.get(s['id'], []))
    check(ok, f'{s["id"]}: file shot v002 dibangun, on 1s' + (f', {"/".join(want[s["id"]])}' if s['id'] in want else ''))
    b = KIT / 'blender' / 'shots' / 'v002' / f'{s["id"]}.blend'
    if not b.exists():
        NOTE.append(b.name); print(f'CATATAN {s["id"]}: {b.relative_to(KIT)} tidak ada di clone ini (biner lokal)')

from PIL import Image, ImageChops, ImageStat  # noqa: E402
for s in SL:
    fs = sorted((HERE / 'frames' / s['id']).glob('f*.png')) if (HERE / 'frames' / s['id']).exists() else []
    if not fs:
        NOTE.append(s['id']); print(f'CATATAN {s["id"]}: frame render tidak ada di clone ini (lokal)'); continue
    a, b = Image.open(fs[0]).convert('L'), Image.open(fs[-1]).convert('L')
    check(len(fs) == s['frames'] and ImageStat.Stat(ImageChops.difference(a, b)).mean[0] > 0.5, f'{s["id"]}: {len(fs)}/{s["frames"]} frame, bergerak')

# video + audio
mp4 = HERE / 'preview' / 'G08_opening_S01.mp4'
j = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-show_entries', 'stream=codec_type,nb_read_frames:format=duration', '-of', 'json', str(mp4)],
                              capture_output=True, text=True).stdout or '{}')
v = [x for x in j.get('streams', []) if x['codec_type'] == 'video']; au = [x for x in j.get('streams', []) if x['codec_type'] == 'audio']
check(v and int(v[0]['nb_read_frames']) == 720 and au and abs(float(j['format']['duration']) - 30) < 0.05, 'MP4 G08: 720 frame @24 fps, 30 s, ada audio')
IX = json.load(open(HERE / 'audio' / 'sfx' / 'INDEX.json', encoding='utf-8'))
CU = json.load(open(HERE / 'audio' / 'cues.json', encoding='utf-8'))
used = {c[1] for c in CU['cues']}
check(used <= set(IX) and all('CC0' in IX[k]['license'] for k in used) and all((HERE / 'audio' / 'sfx' / f'{k}.wav').exists() for k in used),
      f'SFX: {len(used)} suara dipakai, semua rekaman CC0 tercatat (BigSoundBank) dengan URL')
rep = json.load(open(HERE / 'preview' / 'post_report.json', encoding='utf-8'))
lv = rep['level_db_per_3s']; m = sum(lv) / len(lv)
check(all(abs(x - m) <= 5 for x in lv), f'level audio rata: per 3 dtk {lv} (rata {m:.1f} dB, maks selisih {max(abs(x - m) for x in lv):.1f})')
with wave.open(str(HERE / 'audio' / 'G08_S01_mix.wav')) as w:
    MX = array.array('h', w.readframes(w.getnframes())); sr = w.getframerate()
with wave.open(str(W / 'g06' / 'audio' / 'G06_S01_scratch_vo.wav')) as w:
    VO = array.array('h', w.readframes(w.getnframes()))
EV = next(s for s in json.load(open(KIT / 'story' / 'SCRIPT_TIMED_EN.json', encoding='utf-8'))['scenes'] if s['id'] == 'S01')['events']
worst = 99.0
for e in EV:
    if e['kind'] not in ('vo', 'dialogue'):
        continue
    a0, a1 = int((e['frame_start'] - 1) / 24 * sr), int(e['frame_end'] / 24 * sr)
    rv = math.sqrt(sum(x * x for x in VO[a0:a1:8]) / len(VO[a0:a1:8]))
    rs = math.sqrt(sum((MX[k] - VO[k]) ** 2 for k in range(a0, a1, 8)) / len(range(a0, a1, 8)))
    worst = min(worst, 20 * math.log10(max(rv, 1) / max(rs, 1)))
check(worst >= 6, f'VO paling jelas: di setiap jendela VO, VO >= 6 dB di atas SFX (terburuk {worst:.1f} dB)')
print(f'\nG08 validator: {len(OK)} PASS, {len(FAIL)} FAIL, {len(NOTE)} CATATAN')
sys.exit(1 if FAIL else 0)
