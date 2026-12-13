"""TES SHADING (eksperimen, di luar gate & kunci; file G04/L01 tidak diubah).
Membungkus char_geo.View.part: bayangan bentuk lebih besar dengan arah lampu bebas + rim light di sisi lampu.
python oliver_shade.py rig <out.json> <th> --light lx,lz --d 0.08 --rim 0.014 --rimcol #FFD9A8"""
import sys, os, json, argparse
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'g04'))
import oliver_geo as og  # noqa: E402
import char_geo as cg    # noqa: E402
from shapely.affinity import translate  # noqa: E402
from shapely.geometry import Polygon     # noqa: E402
from shapely.ops import unary_union      # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('mode'); ap.add_argument('out'); ap.add_argument('th', type=float)
ap.add_argument('--light', default='0.6,0.8'); ap.add_argument('--d', type=float, default=0.08)
ap.add_argument('--k', type=float, default=0.45); ap.add_argument('--rim', type=float, default=0.014)
ap.add_argument('--rimcol', default='#FFD9A8'); ap.add_argument('--rimmix', type=float, default=0.7)
A = ap.parse_args()
lx, lz = (float(v) for v in A.light.split(','))
n = (lx * lx + lz * lz) ** 0.5; lx, lz = lx / n, lz / n

def mix(c1, c2, t):
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]; b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return '#%02X%02X%02X' % tuple(round(x + (y - x) * t) for x, y in zip(a, b))

def part(self, pts, mat, k=0.2, hl=True, r=cg.R_PART, clip=None, sil=True, cast=None, dmax=0.03):
    if not pts or len(pts) < 3:
        return None
    g = Polygon(pts).buffer(0)
    if clip is not None:
        g = g.intersection(clip)
    out = []
    for poly in cg.polys_of(g):
        if poly.area < 1e-6:
            continue
        base, sh, hi = cg.P[mat]
        self.fill(list(poly.exterior.coords), base)
        x0, z0, x1, z1 = poly.bounds
        d = max(0.008, min(A.d * (dmax / 0.03) ** 0.5, A.k * min(x1 - x0, z1 - z0)))
        # bayangan bentuk: bagian yang tidak tertutup salinan yang digeser ke arah lampu
        shade = poly.difference(translate(poly, lx * d, lz * d))
        if cast is not None:
            shade = shade.union(poly.intersection(cast))
        for q in cg.polys_of(shade):
            if q.area > 2e-7:
                self.fill(list(q.exterior.coords), sh)
        # rim light: irisan tipis di tepi yang menghadap lampu
        rw = min(A.rim, 0.3 * min(x1 - x0, z1 - z0))
        rim = poly.difference(translate(poly, -lx * rw, -lz * rw))
        rc = mix(hi or base, A.rimcol, A.rimmix)
        for q in cg.polys_of(rim):
            if q.area > 2e-7:
                self.fill(list(q.exterior.coords), rc)
        self.line(list(poly.exterior.coords), r, cg.INK, cyc=True)
        if sil:
            self.sil.append(poly)
            self.gsil.setdefault(self.g, []).append(poly)
        out.append(poly)
    return unary_union(out) if out else None

cg.View.part = part
if A.mode == 'rig':
    og.rig_export(A.out, A.th)
elif A.mode == 'sheet':
    og.sheet(A.out)
