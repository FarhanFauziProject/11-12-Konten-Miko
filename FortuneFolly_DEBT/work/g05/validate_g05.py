"""Validator G05 (dunia & aset/lisensi, lokasi S01). python work/g05/validate_g05.py  (dari mana saja)
Tanpa Blender. Biner besar (zip Sketchfab, master .blend) tidak ada di git: bila ada lokal, hash dicocokkan;
bila tidak ada (clone baru), dicatat CATATAN dan yang dicek adalah manifest + bukti render yang di-commit.
Keluar dengan kode 1 bila ada yang GAGAL."""
import hashlib, json, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
KIT = HERE.parents[1]
FAIL, OK, NOTE = [], [], []

def check(cond, msg):
    (OK if cond else FAIL).append(msg)
    print(('PASS ' if cond else 'FAIL ') + msg)

def note(msg):
    NOTE.append(msg)
    print('CATATAN ' + msg)

def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()

# ---------- 1. Gerbang yang sudah disetujui tidak berubah ----------
appr = json.load(open(KIT / 'locks' / 'approvals.json', encoding='utf-8'))
for g in ('G00', 'G01', 'G02', 'G03'):
    files = appr['gates'][g]['files']
    bad = [f for f, h in files.items() if not (KIT / f).exists() or sha(KIT / f) != h]
    check(not bad, f'{g}: {len(files)} file yang disetujui masih cocok hash-nya' + (f' (beda: {bad})' if bad else ''))
# G04 DIBUKA ULANG untuk revisi 3 (gaya shading C, dikunci owner 2026-12-13): file yang berubah
# dicatat, bukan FAIL; G04 perlu persetujuan ulang. File G04 yang hilang tetap FAIL.
files = appr['gates']['G04']['files']
gone = [f for f in files if not (KIT / f).exists()]
changed = [f for f, h in files.items() if (KIT / f).exists() and sha(KIT / f) != h]
check(not gone, f'G04: semua {len(files)} file yang pernah disetujui masih ada' + (f' (hilang: {gone})' if gone else ''))
note(f'G04 dibuka ulang (revisi 3, menunggu persetujuan ulang): {len(changed)} dari {len(files)} file berubah sejak persetujuan 16167f5')

# ---------- 2. World bible ----------
wb = (KIT / 'work' / 'G05_WORLD_BIBLE.md').read_text(encoding='utf-8')
rows = [l for l in wb.splitlines() if l.startswith('|') and ('**dibangun**' in l or 'G05b' in l)]
built = [l for l in rows if '**dibangun**' in l]
check(len(rows) >= 13, f'world bible: peta {len(rows)} lokasi (minimal 13)')
check(len(built) == 4 and all(k in ' '.join(built) for k in ('Viaduk', 'Eksterior', 'Lobby', 'Back office')),
      'world bible: tepat 4 lokasi S01 ditandai dibangun (viaduk, eksterior, lobby, back office)')

# ---------- 3. Manifest aset & lisensi ----------
man = json.load(open(HERE / 'ASSET_MANIFEST_G05.json', encoding='utf-8'))
credits = (HERE / 'CREDITS_CC_BY.md').read_text(encoding='utf-8')
need = ('title', 'source_url', 'author', 'license', 'credit_line', 'zip_sha256', 'used_in')
for a in man['assets']:
    check(all(a.get(k) for k in need), f'aset {a["id"]}: field manifest lengkap')
    check(a['license'].startswith(('CC-BY-4.0', 'CC0')), f'aset {a["id"]}: lisensi {a["license"].split()[0]} (hanya CC0/CC-BY)')
    check(a['credit_line'] in credits, f'aset {a["id"]}: baris kredit ada di CREDITS_CC_BY.md')
    z = KIT / a['zip']
    if z.exists():
        check(sha(z) == a['zip_sha256'], f'aset {a["id"]}: zip lokal cocok SHA256 manifest')
    else:
        note(f'aset {a["id"]}: zip tidak ada lokal (tidak di-commit); unduh ulang dari {a["source_url"]}')
used = {a['used_in'].split(' (')[0] for a in man['assets']}
check({'lobby', 'viaduk', 'eksterior bank', 'back office'} <= used, f'manifest: keempat lokasi S01 punya aset sumber ({sorted(used)})')

# ---------- 4. Tekstur original: ada, cocok hash, dan bisa dibuat ulang ----------
for t in man['generated_textures']:
    p = KIT / t['file']
    check(p.exists() and sha(p) == t['sha256'], f'tekstur {p.name}: ada & cocok hash manifest')
try:
    import PIL  # noqa: F401
    tmp = HERE / 'textures'
    before = {p.name: sha(p) for p in tmp.glob('*.png')}
    subprocess.run([sys.executable, str(HERE / 'make_signs.py')], check=True, capture_output=True)
    after = {p.name: sha(p) for p in tmp.glob('*.png')}
    check(before == after, 'make_signs.py menghasilkan ulang tekstur yang identik byte-per-byte')
except ImportError:
    note('PIL tidak terpasang: uji reproduksi tekstur dilewati')

# ---------- 5. Teks on-screen sesuai naskah, tanpa merek nyata ----------
src = (HERE / 'make_signs.py').read_text(encoding='utf-8')
screen = (KIT / 'story' / 'SCREENPLAY_EN.md').read_text(encoding='utf-8')
check('EMERGENCY TRANSFER — CLAUSE 7.4' in src and 'TARGET: STAFF 0417 / OLIVER' in src
      and 'EMERGENCY TRANSFER — CLAUSE 7.4 — TARGET: STAFF 0417 / OLIVER' in screen,
      'OP006: teks layar = ON SCREEN di SCREENPLAY_EN')
check('BORROW YOUR' in src and 'SUPERPOWER' in src and 'BORROW YOUR SUPERPOWER' in screen,
      'OP003: billboard BORROW YOUR SUPERPOWER sesuai naskah')
check('HALDEN CROWN' in screen, 'nama bank di papan = HALDEN CROWN dari naskah (fiktif)')

# ---------- 6. Bukti render preview per lokasi (di-commit) ----------
from PIL import Image, ImageStat  # noqa: E402
PREV = {'OP001_viaduk.png': 'viaduk', 'OP003_eksterior.png': 'eksterior', 'OP004_lobby_f001.png': 'lobby',
        'OP004_lobby_f045.png': 'lobby', 'OP004_lobby_f075.png': 'lobby', 'OP006_backoffice.png': 'back office'}
for f, loc in PREV.items():
    p = HERE / 'preview' / f
    if not p.exists():
        check(False, f'preview {f} ({loc}) ada')
        continue
    im = Image.open(p).convert('RGB')
    sd = sum(ImageStat.Stat(im).stddev) / 3
    check(im.size == (1920, 1080) and sd > 12, f'preview {f} ({loc}): 1920x1080, tidak polos (sd {sd:.1f})')
# Oliver di lobi bergerak: frame 1 vs 75 berbeda
a, b = (Image.open(HERE / 'preview' / f'OP004_lobby_f{n:03d}.png').convert('L') for n in (1, 75))
diff = sum(abs(x - y) for x, y in zip(a.resize((192, 108)).getdata(), b.resize((192, 108)).getdata())) / (192 * 108)
check(diff > 0.5, f'OP004: Oliver 2D beranimasi di set lobi (beda rata-rata f001 vs f075 = {diff:.2f})')

# ---------- 7. Master .blend ----------
for m in man['master_blends']:
    p = KIT / m['file']
    if p.exists():
        check(sha(p) == m['sha256'], f'master {p.name}: cocok SHA256 manifest')
    else:
        note(f'master {p.name}: tidak ada lokal (tidak di-commit), hash tercatat {m["sha256"][:12]}…')
names = {Path(m['file']).name for m in man['master_blends']}
for loc in ('lobby', 'viaduk', 'eksterior', 'backoffice'):
    check(any(f'G05_{loc}_master' in n for n in names), f'master {loc} tercatat di manifest')

# ---------- 8. Biner besar tidak masuk git ----------
gi = (KIT.parent / '.gitignore').read_text(encoding='utf-8')
check('FortuneFolly_DEBT/assets/models/sketchfab/' in gi and 'FortuneFolly_DEBT/work/g05/blend/' in gi,
      '.gitignore: zip/glTF Sketchfab & master .blend tidak di-commit')

print(f'\nG05 validator: {len(OK)} PASS, {len(FAIL)} FAIL, {len(NOTE)} CATATAN')
sys.exit(1 if FAIL else 0)
