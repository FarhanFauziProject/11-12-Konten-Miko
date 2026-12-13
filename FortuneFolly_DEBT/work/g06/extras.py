"""G06: figuran pembuka (nasabah bank & antrean) dibuat dengan mesin pemeran G04b (cast_geo.py, gaya C, rig 22 tulang).
cast_geo.py TIDAK diubah: tokoh baru didaftarkan ke modulnya saat dijalankan.
python extras.py rig <key> <out.json> <th>    |   python extras.py sheet <out.json>  (lineup semua figuran, 3/4)"""
import json, sys
from pathlib import Path
from types import SimpleNamespace as NS
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'g04b'))
import cast_geo as cgeo  # noqa: E402

BASE = {**cgeo.PALS['uji'], **cgeo.PALS['victoria'], **cgeo.PALS['ledger']}  # semua kunci bahan ada


def pal(suit, tie, skin, hair, shirt="#EEF0F4", eye="#4A3426"):
    sh = lambda c, k: '#%02X%02X%02X' % tuple(max(0, min(255, int(int(c[i:i + 2], 16) * k))) for i in (1, 3, 5))  # noqa: E731
    tri = lambda c: (c, sh(c, 0.68), sh(c, 1.32))  # noqa: E731
    p = dict(BASE)
    p.update(suit=tri(suit), suit_in=(sh(suit, 0.75), sh(suit, 0.5), None), pants=tri(suit), tie=tri(tie), skin=tri(skin),
             hair=tri(hair), trim=tri(tie), band_h=tri(hair), shirt=tri(shirt), eye=(eye, sh(eye, 0.6), None))
    return p


SUIT = dict(wx=1.0, wy=1.0, hx=1.0, hh=1.0, top='suit', shoe='dress', band=0, lashes=False, lid0=0.22, brow="#3A2A22",
            lip=None, glasses=False, freckles=False, scarf_tail='tie')
BT = cgeo.BODY_TYPES
EXTRAS = {   # nama, tipe badan (pilihan Farhan untuk pemeran: sama sistemnya), kepala, palet
    'nasabah': (dict(SUIT, name='NASABAH', head='slick', hem=0.86, **BT['tinggi besar']), pal("#2F4A6E", "#D9A441", "#D9A07A", "#3A2A22")),
    'antre1': (dict(SUIT, name='ANTRE 1', head='pony', hem=0.90, lashes=True, lip="#8C4B4B", **BT['atletis']), pal("#8A6A4A", "#C8382E", "#B97E5A", "#2A1E18")),
    'antre2': (dict(SUIT, name='ANTRE 2', head='curly', hem=0.86, glasses=True, **BT['gendut / montok']), pal("#5D6173", "#2E8C88", "#7A4E34", "#2A2224")),
    'antre3': (dict(SUIT, name='ANTRE 3', head='slick', hem=0.86, **BT['tua agak bungkuk']), pal("#3F5A48", "#7A2433", "#F0D3BE", "#D8D6DE")),
    'antre4': (dict(SUIT, name='ANTRE 4', head='pony', hem=0.90, lashes=True, **BT['kecil / mungil']), pal("#7A2F45", "#E8B33A", "#E3B591", "#6B3A22")),
}
for k, (spec, p) in EXTRAS.items():
    cgeo.CAST[k] = NS(**dict(dict(hz=1.0, sh=1.0, waist=1.0, hip=1.0, belly=0.0, limb=1.0, legs=1.0), **spec))
    cgeo.PALS[k] = p
    cgeo.cg.P.update({f'{k}_{m}': c for m, c in p.items()})
    cgeo.EXPR[k] = {}

if __name__ == '__main__':
    if sys.argv[1] == 'rig':
        cgeo.rig_export(sys.argv[2], sys.argv[3], float(sys.argv[4]))
    elif sys.argv[1] == 'sheet':
        views = []
        for k in EXTRAS:
            v = cgeo.draw_char(k, cgeo.CAST[k].name, 40)
            views.append({'name': cgeo.CAST[k].name, 'ops': v.ops})
        json.dump({'views': views}, open(sys.argv[2], 'w', encoding='utf-8', newline='\n'))
        print('sheet', len(views))
