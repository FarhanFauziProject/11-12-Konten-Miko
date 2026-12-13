"""Validator G04 (Oliver + motion lab + roster H-9). python work/g04/validate_g04.py  (dari mana saja)
Tanpa Blender: cek data, kontinuitas G03, reproduksibilitas generator, dan PNG hasil render yang di-commit.
Keluar dengan kode 1 bila ada yang GAGAL."""
import hashlib, json, math, re, subprocess, sys, tempfile, shutil, os
from pathlib import Path

HERE = Path(__file__).resolve().parent
KIT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import fk  # noqa: E402

FAIL, OK = [], []
def check(cond, msg):
    (OK if cond else FAIL).append(msg)
    print(('PASS ' if cond else 'FAIL ') + msg)

def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

script = json.load(open(KIT / 'story' / 'SCRIPT_TIMED_EN.json', encoding='utf-8'))
script_txt = (KIT / 'story' / 'SCRIPT_TIMED_EN.json').read_text(encoding='utf-8')

# ---------- 1. G00–G03 yang sudah disetujui tidak berubah ----------
appr = json.load(open(KIT / 'locks' / 'approvals.json', encoding='utf-8'))
for g in ('G00', 'G01', 'G02', 'G03'):
    bad = [f for f, h in appr['gates'][g]['files'].items() if not (KIT / f).exists() or sha(KIT / f) != h]
    check(not bad, f'{g}: semua file yang disetujui masih cocok hash-nya' + (f' (beda: {bad})' if bad else ''))

# ---------- 2. Rig Oliver memakai struktur 22 tulang engine ----------
ENGINE_BONES = set(fk.PARENT)
for th in (40, 90):
    r = json.load(open(HERE / 'out' / f'oliver_rig_{th}.json'))
    check(set(r['order']) == ENGINE_BONES and set(r['pivots']) == ENGINE_BONES and len(ENGINE_BONES) == 22,
          f'rig {th}°: 22 grup = 22 tulang rig_anim.py, semua bergambar')

# ---------- 3. Klip: durasi, IK terjangkau, kaki menapak, loop ----------
CLIPS = ['walk_side', 'walk_3q', 'pickup_mop', 'freeze_hands', 'gravity_hold', 'sit_stand']
for c in CLIPS:
    m = json.load(open(HERE / 'clips' / f'{c}.json'))
    piv = {k: tuple(v) for k, v in json.load(open(HERE / 'out' / f"oliver_rig_{m['rig']}.json"))['pivots'].items()}
    secs = m['n'] * 2 * m.get('repeat', 1) / 24
    check(3 <= secs <= 8, f'{c}: durasi review {secs:.2f} dtk (3–8 dtk), {m["n"]} gambar on 2s')
    key, bad = fk.solve_clip(piv, {'n': m['n'], 'key': m['key'], 'hip': m['hip'], 'feet': m['feet']})
    check(not bad, f'{c}: target kaki terjangkau IK di semua gambar' + (f' (gagal {bad[:6]})' if bad else ''))
    slip = 0.0
    for X, ds in m['stance'].items():
        ds = sorted(ds)
        for a, b in zip(ds, ds[1:]):
            if b != a + 1:
                continue
            wa = m['root'][a][0] + m['feet'][X][a][0]
            wb = m['root'][b][0] + m['feet'][X][b][0]
            slip = max(slip, abs(wb - wa), abs(m['feet'][X][a][1]), abs(m['feet'][X][b][1]))
    check(slip < 1e-3, f'{c}: kaki menapak tidak meluncur (geser maks {slip * 240:.2f} px di 1x, toleransi 0.24 px)')
    if m['loop']:
        n, step = m['n'], m['root_step'][0]
        xs = [r[0] for r in m['root']] + [m['root'][0][0] + step]          # gambar pertama siklus berikutnya
        dx = [b - a for a, b in zip(xs, xs[1:])]
        check(max(dx) - min(dx) < 1e-3, f'{c}: akar loop kontinu & rata antar siklus (langkah {dx[0] * 240:.1f} px/gambar)')
    pngs = [HERE / 'out' / 'frames' / c / f'{c}_{d:02d}.png' for d in range(m['n'])]
    if all(p.exists() for p in pngs):
        from floorcheck import check as floor
        r = floor(str(HERE / 'out' / 'frames' / c), c, m['n'])
        check(max(r) <= 4.0, f'{c}: tidak ada yang menembus lantai di render (maks {max(r)} px, toleransi garis 4 px)')
    else:
        check(False, f'{c}: PNG render tidak lengkap di out/frames/{c}')
    mp4 = HERE / 'review' / f'{c}.mp4'
    check(mp4.exists() and mp4.stat().st_size > 10_000, f'{c}: klip review MP4 ada')

# kontak prop pel
pr = json.load(open(HERE / 'out' / 'frames' / 'pickup_mop' / 'pickup_mop_props.json'))
rows = pr['props'][0]['rows']
g = pr['props'][0]['grab']
low = min(r['mop_head_z'] for r in rows)
jump = abs(rows[g]['grip'][1] - rows[g - 1]['grip'][1]) + abs(rows[g]['grip'][0] - rows[g - 1]['grip'][0])
check(low > -4 / 240, f'pickup_mop: kepala pel tidak menembus lantai (titik terendah z={low}, toleransi garis 4 px = 0.0167)')
check(jump < 0.06, f'pickup_mop: pel tidak teleport saat digenggam (lompatan {jump * 240:.1f} px)')
check(all(r['hand_to_grip'] is not None and r['hand_to_grip'] < 0.12 for r in rows[g:]), 'pickup_mop: pel menempel di tangan setelah grab')

# ---------- 4. Kontinuitas G03: roster H-9 + S11 + angka layar ----------
R = json.load(open(HERE / 'out' / 'roster_h9.json', encoding='utf-8'))
B = R['borrowers']
check(len(B) == 41 and len({b['id'] for b in B}) == 41 and len({b['name'] for b in B}) == 41, 'roster H-9: 41 peminjam, ID & nama unik')
m5 = re.search(r'PRINCIPAL \$([\d,]+)\.00', script_txt)
principal = int(m5.group(1).replace(',', '')) if m5 else None
check(principal == 999_999_999_999 and sum(b['last_balance_usd'] for b in B) == principal,
      f'roster H-9: jumlah 41 saldo = pokok S05 ${principal:,} (dikonsolidasi ke STAFF 0417, S07)')
TH = [(1_000_000_000_000, 'REALITY'), (1_000_000_000, 'GRAVITY'), (1_000_000, 'MAJOR STRENGTH'), (100_000, 'FLIGHT'), (10_000, 'SPEED'), (100, 'STRENGTH')]
check(all(b['licensed_tier'] == next(n for t, n in TH if b['last_balance_usd'] >= t) for b in B) and all(b['last_balance_usd'] < 10**12 for b in B),
      'roster H-9: tier tiap hero sesuai ambang WORLD_RULES (tidak ada yang mencapai $1T)')
ids = {b['id'] for b in B}
check(set(R['s11_ids']) <= ids and 2 <= len(R['s11_ids']) <= 6, f"S11: figuran {R['s11_ids']} diambil dari roster S07")
check(all(b['s07_poster_recognized'] == b['s11_opens_letter'] == (b['id'] in R['s11_ids']) for b in B),
      'S07/S11: yang dikenali Oliver dari poster = yang membuka surat di S11')
s07 = 'ORIGINAL BORROWERS (41): MARKED SETTLED — BALANCE $0 — POWERS LAPSED — BORROWER NOT INFORMED'
check(s07 in script_txt and all(s07.endswith(b['status']) for b in B), 'S07: status roster = teks layar S07 persis')
s11 = 'PORTFOLIO H-9: TRANSFER REVERSED — 41 BORROWERS NOTIFIED — LOANS RESTRUCTURED UNDER SUPERVISION'
check(s11 in script_txt and s11 in (HERE / 'sheets.py').read_text(encoding='utf-8'), 'S11: teks surat di kartu figuran = teks G03 persis')
bs = json.load(open(HERE / 'out' / 'band_states.json', encoding='utf-8'))
check(all(s['text'] in script_txt for s in bs['states']), f"gelang: {len(bs['states'])} teks layar diambil verbatim dari skenario")
j = ' '.join(s['text'] for s in bs['states'])
check('$2,100,000,000' in j and 'DEFAULT IN 72:00:00' in j, 'gelang: $2,100,000,000 dan DEFAULT IN 72:00:00 persis sama dengan S09')
# tidak ada varian angka S09 yang diketik berbeda di file G04
var = re.compile(r'2[.,]1\s*(B|bn|billion|miliar|M\b)|\$2,100,000,000\.\d|\$2\.1|72:00(?!:00)|72 ?jam|72h', re.I)
hits = []
for p in list(HERE.glob('*.py')) + list(HERE.glob('*.md')) + list(HERE.glob('out/*.json')) + [KIT / 'work' / 'G04_NOTES.md']:
    if p.exists() and p.name != 'validate_g04.py':
        for i, line in enumerate(p.read_text(encoding='utf-8').splitlines(), 1):
            if var.search(line):
                hits.append(f'{p.name}:{i}')
check(not hits, 'kontinuitas: tidak ada penulisan lain untuk $2,100,000,000 / 72:00:00 di file G04' + (f' ({hits})' if hits else ''))

# ---------- 5. Reproduksibilitas: generator menghasilkan file yang sama ----------
tmp = Path(tempfile.mkdtemp())
try:
    gdir = tmp / 'a' / 'b' / 'g04'          # parents[3] dari gdir/oliver_geo.py = tmp
    shutil.copytree(HERE, gdir, ignore=shutil.ignore_patterns('frames', 'review', '*.png', '__pycache__'))
    (tmp / 'L01_character_design').mkdir()
    shutil.copy(KIT.parent / 'L01_character_design' / 'char_geo.py', tmp / 'L01_character_design' / 'char_geo.py')
    env = dict(os.environ, PYTHONIOENCODING='utf-8')
    cmds = [['oliver_geo.py', 'rig', 'out/oliver_rig_40.json', '40'], ['oliver_geo.py', 'rig', 'out/oliver_rig_90.json', '90'],
            ['oliver_geo.py', 'sheet', 'out/oliver_views.json'], ['make_clips.py'], ['roster.py']]
    okrun = all(subprocess.run([sys.executable] + c, cwd=gdir, capture_output=True, env=env).returncode == 0 for c in cmds)
    check(okrun, 'generator (geometri, rig, klip, roster) jalan ulang tanpa error')
    diff = [p.relative_to(gdir).as_posix() for p in list((gdir / 'out').glob('oliver_*.json')) + list((gdir / 'clips').glob('*')) + [gdir / 'out' / 'roster_h9.json', gdir / 'out' / 'roster_busts.json']
            if (HERE / p.relative_to(gdir)).exists() and sha(p) != sha(HERE / p.relative_to(gdir))]
    check(okrun and not diff, 'generator deterministik: hasil ulang identik byte dengan yang di-commit' + (f' (beda: {diff})' if diff else ''))
finally:
    shutil.rmtree(tmp, ignore_errors=True)

# ---------- 6. Engine & L01 tidak diubah oleh G04 ----------
try:
    st = subprocess.run(['git', 'diff', '--quiet', 'HEAD', '--', 'L01_character_design/char_geo.py', 'L03_motion/rig_anim.py', 'tools/gp_lib.py'],
                        cwd=KIT.parent).returncode
    check(st == 0, 'engine (char_geo.py, rig_anim.py, gp_lib.py) tidak diubah')
except FileNotFoundError:
    print('SKIP git tidak ada')

print(f'\nG04 validator: {len(OK)} PASS, {len(FAIL)} FAIL')
sys.exit(1 if FAIL else 0)
