"""Validator G10 (shot master animasi, lingkup opening = file shot v002). python work/g10/validate_g10.py"""
import hashlib, json, os, subprocess, sys
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
HERE = Path(__file__).resolve().parent
KIT = HERE.parents[1]
OK, FAIL, NOTE = [], [], []
NO_CHARS = {'OP006'}  # insert layar log transfer: tanpa tokoh, hanya kamera dorong


def check(c, m):
    (OK if c else FAIL).append(m); print(('PASS ' if c else 'FAIL ') + m)


sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
ap = json.load(open(KIT / 'locks' / 'approvals.json', encoding='utf-8'))['gates']
for g in ('G00', 'G01', 'G02', 'G03', 'G04', 'G05', 'G06', 'G07'):
    bad = [p for p, h in ap[g]['files'].items() if (KIT / p).exists() and sha(KIT / p) != h]
    check(not bad, f'{g}: file yang ada tetap seperti saat disetujui' + (f' (beda: {bad})' if bad else ''))
jobs = json.load(open(KIT / 'config' / 'opening_jobs_v002.json'))['jobs']
LOCK = {s['id']: s for s in json.load(open(KIT / 'work' / 'g09' / 'EDIT_LOCK_S01.json', encoding='utf-8'))['shots']}
MAN = json.load(open(HERE / 'ASSET_MANIFEST_G10.json', encoding='utf-8'))
rec = {f['path']: f['sha256'] for f in MAN['shot_blends']}
for j in jobs:
    s = LOCK[j['id']]
    check(j['start'] == 1 and j['end'] == s['frames'], f'{j["id"]}: job 1-{j["end"]} = kunci G09 ({s["frames"]} frame)')
    for d in j['dependencies']:
        check((KIT / d).exists() and d in ap['G05']['files'] and sha(KIT / d) == ap['G05']['files'][d], f'{j["id"]}: dependensi {d} ada & = versi disetujui G05')
    b = KIT / j['blend']
    if not b.exists():
        NOTE.append(j['id']); print(f'CATATAN {j["id"]}: {j["blend"]} tidak ada di clone ini (biner lokal); hash tercatat {rec.get(j["blend"], "?")[:12]}')
        continue
    check(rec.get(j['blend']) == sha(b), f'{j["id"]}: hash file shot = yang tercatat di manifest G10')
    r = json.load(open(HERE / 'inspect' / f'{j["id"]}.json', encoding='utf-8'))
    check(r['camera'] and r['start'] == 1 and r['end'] == s['frames'] and r['fps'] == 24, f'{j["id"]}: kamera {r["camera"]}, frame {r["start"]}-{r["end"]} @{r["fps"]}')
    check(not r['libraries'], f'{j["id"]}: tidak ada pustaka tertaut (semua di-append)')
    ext = sorted({os.path.relpath(i['path'], KIT).replace(os.sep, '/') for i in r['images_external'] if i['users']})
    check(all(i['exists'] for i in r['images_external'] if i['users']) and set(ext) <= set(j['dependencies']),
          f'{j["id"]}: gambar luar yang dipakai {ext or "tidak ada"} ada & tercantum di dependensi job')
    check(r['animated'] > 0 and (r['n_gp'] > 0 or j['id'] in NO_CHARS), f'{j["id"]}: {r["n_gp"]} objek GP, {r["animated"]} objek beranimasi' + (' (insert layar tanpa tokoh)' if j['id'] in NO_CHARS else ''))
r = subprocess.run([sys.executable, str(KIT / 'tools' / 'render_queue.py'), '--jobs', str(KIT / 'config' / 'opening_jobs_v002.json'), '--profile', 'final'],
                   capture_output=True, text=True, cwd=KIT)
check(r.returncode == 0 and len(r.stdout.strip().splitlines()) == 8, 'dry run render_queue (final) membaca 8 job, tanpa eksekusi')
print(f'\nG10 validator: {len(OK)} PASS, {len(FAIL)} FAIL, {len(NOTE)} CATATAN')
sys.exit(1 if FAIL else 0)
