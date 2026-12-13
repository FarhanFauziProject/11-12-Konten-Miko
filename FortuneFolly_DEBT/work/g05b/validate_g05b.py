"""Validator G05b (pemeran di set G05, layout). python work/g05b/validate_g05b.py
Tanpa Blender: gerbang lama (G00-G05) tak berubah, master G05 tak diubah, JSON shot deterministik, file shot & preview ada, preview tidak polos."""
import hashlib, json, subprocess, sys, tempfile, os
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
HERE = Path(__file__).resolve().parent
KIT = HERE.parents[1]
OK, FAIL, NOTE = [], [], []


def check(c, m):
    (OK if c else FAIL).append(m); print(('PASS ' if c else 'FAIL ') + m)


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


ap = json.load(open(KIT / 'locks' / 'approvals.json', encoding='utf-8'))['gates']
for g in ('G00', 'G01', 'G02', 'G03', 'G04', 'G05'):
    files = ap[g]['files']
    bad = [p for p, h in files.items() if not (KIT / p).exists() or sha(KIT / p) != h]
    missing_bin = [p for p in bad if not (KIT / p).exists() and p.endswith('.blend')]
    if missing_bin and len(missing_bin) == len(bad):
        NOTE.append(g); print(f'CATATAN {g}: {len(missing_bin)} .blend tidak ada di clone ini (biner lokal)')
    else:
        check(not bad, f'{g}: {len(files)} file persis seperti saat disetujui' + (f' (beda: {bad[:3]})' if bad else ''))

SHOTS = ['OP002_victoria', 'S09a_nell', 'S09b_june', 'S08x_ledger']
tmp = Path(tempfile.mkdtemp())
src = (HERE / 'make_shots.py').read_text(encoding='utf-8').replace("HERE = Path(__file__).resolve().parent", f"HERE = Path(r'{tmp}')")
(tmp / 'src').mkdir(); (tmp / 'blend').mkdir()
(tmp / 'm.py').write_text(src, encoding='utf-8')
rc = subprocess.run([sys.executable, str(tmp / 'm.py')], capture_output=True).returncode
diff = []
for s in SHOTS:
    a = json.load(open(HERE / f'{s}.json', encoding='utf-8')); b = json.load(open(tmp / f'{s}.json', encoding='utf-8'))
    for k in ('clip_blend', 'out'):
        a.pop(k); b.pop(k)
    if a != b:
        diff.append(s)
check(rc == 0 and not diff, 'make_shots.py deterministik: JSON shot ulang identik (selain path absolut)' + (f' beda {diff}' if diff else ''))

from PIL import Image, ImageStat  # noqa: E402
for s in SHOTS:
    d = json.load(open(HERE / f'{s}.json', encoding='utf-8'))
    blend = HERE / 'blend' / Path(d['out']).name
    if blend.exists():
        check(blend.stat().st_size > 100_000, f'{s}: file shot {blend.name} ada (master tidak ditimpa)')
    else:
        NOTE.append(s); print(f'CATATAN {s}: {blend.name} tidak ada di clone ini (biner lokal)')
    k = HERE / 'preview' / f'_kontak_{s}.png'
    ok = k.exists() and ImageStat.Stat(Image.open(k).convert('L')).stddev[0] > 20
    check(ok, f'{s}: lembar kontak preview ada & tidak polos')
    check(not Path(d['out']).name.startswith('G05_'), f'{s}: keluaran bukan nama master G05')
st = subprocess.run(['git', 'diff', '--quiet', 'HEAD', '--', 'FortuneFolly_DEBT/work/g05/blend', 'L03_motion/rig_anim.py', 'L01_character_design/char_geo.py'], cwd=KIT.parent).returncode
check(st == 0, 'master G05 & engine tidak diubah (git diff kosong)')
print(f'\nG05b validator: {len(OK)} PASS, {len(FAIL)} FAIL, {len(NOTE)} CATATAN')
sys.exit(1 if FAIL else 0)
