"""G05: tulis ASSET_MANIFEST_G05.json + CREDITS_CC_BY.md dari aset yang diunduh.
python work/g05/make_manifest.py   (butuh aset lokal di assets/models/sketchfab)"""
import hashlib, json, re
from pathlib import Path

HERE = Path(__file__).resolve().parent
KIT = HERE.parents[1]
SRC = KIT / 'assets' / 'models' / 'sketchfab'
USED = {  # folder -> (lokasi, cara pakai)
    'the_bank_hall': ('lobby (OP004–OP008)', 'set utama lobi; bendera nyata disembunyikan'),
    'train_low_poly': ('viaduk (OP001)', 'gerbong kereta di bentang patah; ground plane bawaan dibuang'),
    'concrete_girder_bridges': ('viaduk (OP001)', 'pilar + bentang beton modular, skala 0.5; satu bentang dipotong jadi patah; terowongan tidak dipakai'),
    'classic_facade_01': ('eksterior bank (OP003)', 'fasad bank HALDEN CROWN + tetangga (instance); material diganti palet G05'),
    'office_interior': ('back office (OP006)', 'ruang log transfer; skala inci -> meter, objek digabung'),
}

def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()

def lic(txt, key):
    m = re.search(r'\*\s*' + key + r':\s*(.+)', txt)
    return m.group(1).strip() if m else None

assets = []
for d in sorted(p for p in SRC.iterdir() if p.is_dir()):
    t = (d / 'gltf' / 'license.txt').read_text(encoding='utf-8')
    z = next(d.glob('*_gltf.zip'))
    credit = t.split('copy paste this credit wherever you share it:')[-1].strip()
    lt = lic(t, 'license type')
    assert lt.startswith(('CC-BY-4.0', 'CC0')), (d.name, lt)
    assets.append({
        'id': d.name, 'title': lic(t, 'title'), 'source_url': lic(t, 'source'), 'author': lic(t, 'author'),
        'license': lt, 'credit_line': credit, 'zip': z.relative_to(KIT).as_posix(), 'zip_bytes': z.stat().st_size,
        'zip_sha256': sha(z), 'gltf_sha256': sha(d / 'gltf' / 'scene.gltf'), 'bin_sha256': sha(d / 'gltf' / 'scene.bin'),
        'downloaded': '2026-12-13', 'used_in': USED[d.name][0], 'usage_note': USED[d.name][1],
        'in_git': False, 'reacquire': 'unduh glTF dari source_url (akun Sketchfab, gratis) lalu cocokkan zip_sha256',
    })
gen = [{'file': p.relative_to(KIT).as_posix(), 'sha256': sha(p), 'license': 'original (dibuat oleh make_signs.py)'}
       for p in sorted((HERE / 'textures').glob('*.png'))]
blends = [{'file': p.relative_to(KIT).as_posix(), 'bytes': p.stat().st_size, 'sha256': sha(p), 'in_git': False}
          for p in sorted((HERE / 'blend').glob('*.blend'))]
man = {'gate': 'G05', 'policy': 'hanya CC0 / CC-BY-4.0; tanpa merek/logo nyata; biner besar tidak di-commit (hash dicatat)',
       'assets': assets, 'generated_textures': gen, 'master_blends': blends}
(HERE / 'ASSET_MANIFEST_G05.json').write_text(json.dumps(man, indent=1, ensure_ascii=False) + '\n', encoding='utf-8', newline='\n')
cr = ['# Kredit aset CC-BY — FortuneFolly DEBT (G05)', '', 'Wajib dicantumkan di kredit akhir film dan deskripsi unggahan.', '']
cr += [f'- {a["credit_line"]}' for a in assets]
(HERE / 'CREDITS_CC_BY.md').write_text('\n'.join(cr) + '\n', encoding='utf-8', newline='\n')
print(len(assets), 'aset,', len(gen), 'tekstur,', len(blends), 'blend')
