"""G08: kepala berekspresi untuk head swap di file shot.
Memakai oliver_geo.py / cast_geo.py yang disetujui TANPA mengubahnya: fungsi gambar dibungkus agar menerima ekspresi,
lalu rig_export biasa dijalankan -> heads/<tokoh>_<ekspresi>_rig_40.json, dan klip diam 1 gambar (heads/head_still.py)
untuk dirender mesin L03 menjadi heads/<tokoh>_<ekspresi>/head_still.blend (berisi gp_head).
python expr_heads.py"""
import sys, json, runpy
from pathlib import Path
HERE = Path(__file__).resolve().parent
W = HERE.parent
OUT = HERE / 'heads'; OUT.mkdir(exist_ok=True)
sys.path[:0] = [str(W / 'g04'), str(W / 'g04b')]
import oliver_geo as og  # noqa: E402
import cast_geo as cg    # noqa: E402

JOBS = [('oliver', 'frightened'), ('oliver', 'restrained_smile'), ('victoria', 'public_smile'), ('victoria', 'smile_falters')]

_dv, _dc = og.draw_view, cg.draw_char
for who, ex in JOBS:
    out = OUT / f'{who}_{ex}_rig_40.json'
    if who == 'oliver':
        og.draw_view = lambda name, th, per_group=False, expr=None, **kw: _dv(name, th, per_group=per_group, expr=ex, **kw)
        og.rig_export(str(out), 40)
        og.draw_view = _dv
    else:
        cg.draw_char = lambda key, name, th, per_group=False, expr=None, **kw: _dc(key, name, th, per_group=per_group, expr=ex, **kw)
        cg.rig_export(who, str(out), 40)
        cg.draw_char = _dc
    # kepala saja yang boleh berbeda dari rig netral yang disetujui
    base = json.load(open(W / ('g04/out/oliver_rig_40.json' if who == 'oliver' else f'g04b/out/{who}_rig_40.json'), encoding='utf-8'))
    new = json.load(open(out, encoding='utf-8'))
    diff = sorted({o['g'] for o in new['ops']} ^ {o['g'] for o in base['ops']}) + \
        sorted(g for g in base['order'] if g != 'head' and [o for o in base['ops'] if o['g'] == g] != [o for o in new['ops'] if o['g'] == g])
    assert new['pivots'] == base['pivots'] and not diff, (who, ex, diff)
    print('OK', out.name, '- hanya grup head yang berubah')

C = runpy.run_path(str(W / 'g06' / 'clips' / 'extra_idle.py'))['CLIP']
still = dict(name='head_still', n=1, loop=0, events={}, hip=C['hip'][:1], root=C['root'][:1],
             feet={k: v[:1] for k, v in C['feet'].items()}, key={k: v[:1] for k, v in C['key'].items()})
(OUT / 'head_still.py').write_text('CLIP = ' + repr(still) + '\n', encoding='utf-8')
print('head_still.py')
