"""Validator G04b (Victoria, Ledger, June, Nell). python work/g04b/validate_g04b.py  (dari mana saja)
Tanpa Blender: gerbang lama tak berubah, rig 22 tulang, uji gerak (kaki di lantai), gaya C diwarisi, reproduksibilitas, engine utuh.
Keluar dengan kode 1 bila ada yang GAGAL."""
import hashlib, json, subprocess, sys, tempfile, os
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')

HERE = Path(__file__).resolve().parent
KIT = HERE.parents[1]
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent / 'g04'))
import fk  # noqa: E402  (G04, hanya dibaca)
from floorcheck import check as floor  # noqa: E402
import cast_geo as cgeo  # noqa: E402
import oliver_geo as og  # noqa: E402

FAIL, OK = [], []


def check(cond, msg):
    (OK if cond else FAIL).append(msg)
    print(('PASS ' if cond else 'FAIL ') + msg)


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


# ---------- 1. Gerbang yang sudah disetujui tidak berubah ----------
appr = json.load(open(KIT / 'locks' / 'approvals.json', encoding='utf-8'))
for g in ('G00', 'G01', 'G02', 'G03', 'G04', 'G05'):
    files = appr['gates'][g]['files']
    bad = [f for f, h in files.items() if not (KIT / f).exists() or sha(KIT / f) != h]
    check(not bad, f'{g}: {len(files)} file yang disetujui masih cocok hash-nya' + (f' (beda: {bad})' if bad else ''))

# ---------- 2. Pemeran sesuai naskah ----------
roles = json.load(open(KIT / 'story' / 'SCRIPT_TIMED_EN.json', encoding='utf-8'))['characters']
check(sorted(c.name for c in cgeo.CAST.values()) == ['JUNE', 'LEDGER', 'NELL', 'VICTORIA'] and all(c.name in roles for c in cgeo.CAST.values()),
      'pemeran G04b = Victoria, Ledger, June, Nell (nama persis dari SCRIPT_TIMED_EN.json)')

# ---------- 3. Gaya C diwarisi dari Oliver (bukan disalin/diubah) ----------
check(issubclass(cgeo.CView, og.View) and 'part' not in cgeo.CView.__dict__,
      'shading gaya C: CView mewarisi og.View.part (cel lebar + rim senja), tidak menimpa')
check(cgeo.og.finish_rim is og.finish_rim and 'return og.finish_rim(v)' in (HERE / 'cast_geo.py').read_text(encoding='utf-8'),
      'rim hanya di siluet luar: finish_rim Oliver dipakai di setiap sudut')

# ---------- 4. Rig 22 tulang + uji gerak ----------
BONES = set(fk.PARENT)
for k in cgeo.CAST:
    for th in (40, 90):
        r = json.load(open(HERE / 'out' / f'{k}_rig_{th}.json'))
        check(set(r['order']) == BONES and set(r['pivots']) == BONES and len(BONES) == 22,
              f'{k} rig {th}°: 22 grup = 22 tulang rig_anim.py, semua bergambar')
    fdir = HERE / 'out' / 'frames' / f'walk_{k}'
    n = json.load(open(HERE.parent / 'g04' / 'clips' / 'walk_side.json'))['n']
    if all((fdir / f'walk_side_{d:02d}.png').exists() for d in range(n)):
        fl = floor(str(fdir), 'walk_side', n)
        check(max(fl) <= 4.0, f'{k}: walk_side di engine L03 — tidak menembus lantai (maks {max(fl)} px, toleransi garis 4 px)')
        check(min(fl) >= -6.0, f'{k}: walk_side — kaki menyentuh lantai (tertinggi {min(fl)} px di atas garis)')
    else:
        check(False, f'{k}: PNG uji gerak lengkap di out/frames/walk_{k}')
    mp4 = HERE / 'out' / f'rev_{k}' / 'walk_side.mp4'
    check(mp4.exists() and mp4.stat().st_size > 10_000, f'{k}: MP4 uji gerak ada')

# ---------- 4b. Klip akting (engine L03, rig 40°) ----------
ACTS = {'victoria': 'victoria_public_wave', 'ledger': 'ledger_cuff', 'june': 'june_count', 'nell': 'nell_shout'}
for k, name in ACTS.items():
    m = json.load(open(HERE / 'clips' / f'{name}.json'))
    check(m['character'] == k and m['rig'] == 40, f'{name}: klip milik {k}, rig 40°')
    clip = {'n': m['n'], 'hip': m['hip'], 'root': m['root'], 'feet': m['feet'], 'key': m['key']}
    _, bad = fk.solve_clip({g: tuple(v) for g, v in json.load(open(HERE / 'out' / f'{k}_rig_40.json'))['pivots'].items()}, clip)
    check(not bad and not m.get('arm_short'), f'{name}: semua target kaki & lengan terjangkau (IK tidak dipaksa)')
    fdir = HERE / 'out' / 'frames' / name
    if all((fdir / f'{name}_{d:02d}.png').exists() for d in range(m['n'])):
        fl = floor(str(fdir), name, m['n'])
        check(max(fl) <= 4.0 and min(fl) >= -6.0, f'{name}: {m["n"]} gambar, kaki di lantai (maks {max(fl)} px, tertinggi {min(fl)} px)')
    else:
        check(False, f'{name}: PNG lengkap di out/frames/{name}')
    mp4 = HERE / 'review' / f'{name}.mp4'
    check(mp4.exists() and mp4.stat().st_size > 10_000 and (HERE / 'review' / f'{name}_kontak.png').exists(),
          f'{name}: MP4 + lembar kontak ada')

# ---------- 5. Lembar review ----------
from PIL import Image  # noqa: E402
for p in [f'G04b_{k}_lembar_desain.png' for k in cgeo.CAST] + ['G04b_barisan_pemeran.png']:
    q = HERE / 'review' / p
    ok = q.exists()
    if ok:
        im = Image.open(q).convert('L')
        from PIL import ImageStat
        ok = im.size[0] >= 1900 and ImageStat.Stat(im).stddev[0] > 20
    check(ok, f'lembar {p} ada, ≥1900 px, tidak polos')

# ---------- 6. Reproduksibilitas: generator menghasilkan JSON yang sama ----------
tmp = Path(tempfile.mkdtemp())
env = dict(os.environ, PYTHONIOENCODING='utf-8')
diff, okrun = [], True
for k in cgeo.CAST:
    for args, name in [(['sheet', k], f'{k}_views.json'), (['rig', k, None, '40'], f'{k}_rig_40.json'),
                       (['rig', k, None, '90'], f'{k}_rig_90.json'), (['expr', k], f'{k}_expr.json')]:
        out = str(tmp / name)
        a = [x if x is not None else out for x in args]
        if args[0] in ('sheet', 'expr'):
            a = a + [out]
        rc = subprocess.run([sys.executable, str(HERE / 'cast_geo.py')] + a, capture_output=True, env=env).returncode
        okrun &= rc == 0
        if rc == 0 and sha(tmp / name) != sha(HERE / 'out' / name):
            diff.append(name)
tc = tmp / 'clips'
rc = subprocess.run([sys.executable, str(HERE / 'make_clips_cast.py')], capture_output=True, env=dict(env, G04B_CLIPS_OUT=str(tc))).returncode
okrun &= rc == 0
for name in ACTS.values():
    for ext in ('py', 'json'):
        if rc == 0 and sha(tc / f'{name}.{ext}') != sha(HERE / 'clips' / f'{name}.{ext}'):
            diff.append(f'{name}.{ext}')
check(okrun, 'generator cast_geo.py + make_clips_cast.py jalan ulang tanpa error (16 JSON + 8 berkas klip)')
check(okrun and not diff, 'generator deterministik: JSON ulang identik byte dengan yang di-commit' + (f' (beda: {diff})' if diff else ''))

# ---------- 7. Engine & Oliver tidak diubah ----------
try:
    st = subprocess.run(['git', 'diff', '--quiet', 'HEAD', '--', 'L01_character_design/char_geo.py', 'L03_motion/rig_anim.py', 'tools/gp_lib.py',
                         'tools/gp_from_json.py', 'FortuneFolly_DEBT/work/g04/oliver_geo.py'], cwd=KIT.parent).returncode
    check(st == 0, 'engine (char_geo.py, rig_anim.py, gp_lib.py, gp_from_json.py) dan oliver_geo.py tidak diubah')
except FileNotFoundError:
    print('SKIP git tidak ada')

print(f'\nG04b validator: {len(OK)} PASS, {len(FAIL)} FAIL')
sys.exit(1 if FAIL else 0)
