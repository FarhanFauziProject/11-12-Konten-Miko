"""G04b — pemeran pendukung FortuneFolly DEBT: VICTORIA, LEDGER, JUNE, NELL.
Dibangun dari bahasa bentuk Oliver (G04 revisi 3, disetujui): mesin proyeksi L01 `char_geo.py` + shading gaya C dari
`work/g04/oliver_geo.py` (keduanya hanya diimpor, tidak diubah). 22 grup rig sama dengan Oliver -> L03 `rig_anim.py` bisa
menggerakkan semua pemeran tanpa perubahan mesin.

python cast_geo.py sheet <tokoh> out.json        -> 3 sudut (depan/3/4/samping)
python cast_geo.py rig <tokoh> out.json [th]     -> rig cutout 22 grup
python cast_geo.py expr <tokoh> out.json         -> ekspresi kunci tokoh (kepala 3/4)
python cast_geo.py lineup out.json               -> barisan depan 5 tokoh (Oliver + 4) untuk perbandingan skala
"""
import math, json, sys
from pathlib import Path
from types import SimpleNamespace as NS

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'g04'))
import oliver_geo as og  # noqa: E402  (G04 disetujui, hanya dibaca)
from oliver_geo import cg, Surf, leaf, polys_of, lerp, INK, R_PART, R_DET, R_HAIR  # noqa: E402
from shapely.geometry import Polygon, Point, box  # noqa: E402
from shapely.affinity import translate  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

HEAD, CAP, HAIRS, NECK, SHCOL, TORSO, BELT, PELVIS, LEG, SHOE, COAT = (og.HEAD, og.CAP, og.HAIRS, og.NECK, og.SHCOL, og.TORSO,
                                                                    og.BELT, og.PELVIS, og.LEG, og.SHOE, og.COAT)
SH, EL, WR = og.SH, og.EL, og.WR
# kubah rambut (Victoria, Ledger) dan bungkus kepala (June): sedikit di luar kepala supaya bervolume
HAIRD = Surf([(2.006, 0, -.008, .046, .052), (1.992, 0, -.008, .088, .097), (1.962, 0, -.007, .116, .127),
              (1.922, 0, -.005, .126, .137), (1.882, 0, -.003, .128, .139), (1.822, 0, -.001, .124, .136),
              (1.762, 0, .001, .110, .124)])
CURLY = Surf([(2.032, 0, -.012, .040, .046), (2.018, 0, -.012, .090, .098), (1.990, 0, -.010, .124, .134),
              (1.950, 0, -.008, .136, .147), (1.900, 0, -.005, .138, .149), (1.840, 0, -.002, .132, .144), (1.760, 0, .000, .115, .128)])
# topi kondektur: mahkota datar, sedikit melebar ke atas, tidak setinggi topi pesulap
CAPN = Surf([(2.040, 0, -.012, .120, .130), (2.034, 0, -.012, .138, .150), (2.005, 0, -.008, .131, .142),
             (1.960, 0, -.005, .124, .136), (1.927, 0, -.004, .123, .135), (1.912, 0, -.004, .123, .135)])
# jubah pendek Victoria: menggantung di belakang bahu, melebar ke bawah (tampak di sisi badan dari depan)
CAPE = Surf([(1.53, 0, -.030, .17, .09), (1.44, 0, -.050, .225, .125), (1.22, 0, -.080, .255, .160), (0.96, 0, -.105, .275, .190)])

# ================= PALET (dasar, bayangan, highlight) =================
PALS = {
    'victoria': {
        'skin': ("#C98E6A", "#9C6449", "#E4B596"), 'hair': ("#B4512C", "#7A321E", "#E27E4C"),
        'suit': ("#5C4D9C", "#3A2F6E", "#8E81D2"), 'suit_in': ("#3E3474", "#2A2250", None),
        'trim': ("#E8B33A", "#AE7C17", "#FFE08A"), 'glove': ("#283252", "#161C33", "#4A5680"),
        'boot': ("#283252", "#161C33", "#4A5680"), 'band': ("#1D2431", "#11151F", "#3A4558"),
        'screen': ("#FF8A5C", "#C9532E", "#FFE1D2"), 'metal': ("#E8B33A", "#AE7C17", "#FFF2C4"),
        'eye': ("#3E7A4E", "#24502F", None), 'scarf': ("#E8B33A", "#AE7C17", "#FFE08A"),
    },
    'ledger': {
        'skin': ("#F0D3BE", "#C69C87", "#FFF0E3"), 'hair': ("#BDBCC8", "#83819A", "#ECEBF3"),
        'suit': ("#383B48", "#22242E", "#5D6173"), 'suit_in': ("#2A2C36", "#1A1B22", None),
        'shirt': ("#F2F3F6", "#B9BCCB", "#FFFFFF"), 'tie': ("#7A2433", "#4E1521", "#A8455A"),
        'shoe': ("#1F1C20", "#0F0D10", "#4C4650"), 'metal': ("#E1B850", "#A07E25", "#FFF3C8"),
        'eye': ("#4F6A86", "#2E435B", None), 'pants': ("#383B48", "#22242E", "#5D6173"),
    },
    'june': {
        'skin': ("#8E5A3C", "#663B27", "#B27C59"), 'hair': ("#A39DA2", "#716B74", "#D2CDD1"),
        'band_h': ("#2E8C88", "#1C5F5E", "#62C2BA"), 'coat': og.PAL['o_coat'], 'coat_in': og.PAL['o_coat_in'],
        'shirt': ("#D9A441", "#A5731E", "#F3CD7C"), 'pants': ("#3A3446", "#25212F", "#575067"),
        'shoe': ("#3B302C", "#241D1D", "#5C4C46"), 'belt': og.PAL['o_belt'], 'lany': og.PAL['o_lany'],
        'card': og.PAL['o_card'], 'metal': og.PAL['o_metal'], 'tag': og.PAL['o_tag'], 'eye': ("#4A2E1E", "#2A190F", None),
        'clicker': ("#9AA0AC", "#646A78", "#D3D7DE"),
    },
    'nell': {
        'skin': ("#E3B591", "#B78163", "#F5D3B4"), 'hair': ("#5A3A26", "#36231A", "#8C6046"),
        'cap': ("#25304D", "#161D33", "#435075"), 'coat': ("#25304D", "#161D33", "#435075"),
        'coat_in': ("#1B2440", "#10162B", None), 'vest': ("#F07A22", "#B4521A", "#FFAA5E"),
        'refl': ("#DCDFE6", "#9EA2AE", "#FFFFFF"), 'shirt': ("#B9CBE0", "#8496B0", "#E2ECF6"),
        'pants': ("#25304D", "#161D33", "#435075"), 'shoe': ("#1F1C20", "#0F0D10", "#4C4650"),
        'belt': ("#1E1A1C", "#0F0D0E", None), 'metal': ("#E1B850", "#A07E25", "#FFF3C8"),
        'radio': ("#2A2C30", "#16171A", "#50535A"), 'lany': ("#C8382E", "#8A2019", None), 'eye': ("#6A4631", "#3B2418", None),
    },
}
PALS['uji'] = {m[2:]: c for m, c in og.PAL.items()}
for _k, _p in PALS.items():
    cg.P.update({f'{_k}_{m}': c for m, c in _p.items()})

# ================= SPESIFIKASI TOKOH =================
# wx/wy: lebar badan, hz: tinggi badan (di bawah leher), hx: lebar kepala, hh: tinggi kepala. Oliver = 1.
CAST = {
    # tipe badan dipilih Farhan 2026-12-13: Victoria atletis, Ledger kurus, June gendut, Nell kekar (lihat BODY_TYPES)
    'victoria': NS(name='VICTORIA', wx=1.0, wy=1.0, hz=1.05, hx=0.97, hh=1.02, sh=1.40, waist=0.80, hip=0.92, limb=1.20, legs=1.08, top='flight', head='pony', shoe='boot',
                   hem=0.95, band=1.35, lashes=True, lid0=0.16, brow="#5E2A1A", lip="#8C3B3B", glasses=False,
                   freckles=False, scarf_tail='scarf'),
    'ledger': NS(name='LEDGER', wx=1.0, wy=1.0, hz=1.09, hx=0.92, hh=1.06, sh=0.84, waist=0.72, hip=0.80, limb=0.62, legs=1.08, top='suit', head='slick', shoe='dress',
                 hem=0.86, band=0, lashes=False, lid0=0.36, brow="#8A8898", lip=None, glasses=False, freckles=False,
                 scarf_tail='tie'),
    'june': NS(name='JUNE', wx=1.0, wy=1.0, hz=0.92, hx=1.10, hh=1.0, sh=1.16, waist=1.65, hip=1.50, belly=1.0, limb=1.50, legs=0.86, top='coat', head='curly', shoe='work',
               hem=0.70, band=0, lashes=True, lid0=0.24, brow="#5E585E", lip=None, glasses=True, freckles=False,
               scarf_tail='lanyard'),
    'nell': NS(name='NELL', wx=1.0, wy=1.0, hz=0.96, hx=1.02, hh=1.0, sh=1.48, waist=1.28, hip=1.10, belly=0.2, limb=1.58, legs=0.90, top='conductor', head='conductor', shoe='dress',
               hem=0.86, band=0, lashes=True, lid0=0.20, brow="#3E2618", lip=None, glasses=False, freckles=True,
               scarf_tail='whistle'),
}


HAIRLINE = {   # (z, sudut buka wajah phi) dari atas ke bawah: rambut menutup phi di luar +-buka
    'slick': [(1.935, 0.0), (1.925, 0.55), (1.912, 0.95), (1.90, 1.25), (1.86, 1.42), (1.835, 1.75), (1.80, 2.05), (1.765, 2.25)],
    'pony': [(1.93, 0.0), (1.915, 0.70), (1.895, 1.10), (1.865, 1.35), (1.835, 1.62), (1.80, 1.95), (1.775, 2.25)],
    'curly': [(1.93, 0.0), (1.918, 0.70), (1.898, 1.10), (1.872, 1.36), (1.842, 1.62), (1.80, 1.95), (1.765, 2.3)],
}


def hair_poly(v, surf, ztop, key):
    """kubah rambut dengan garis rambut melengkung (bukan potongan lurus seperti helm)."""
    hl = HAIRLINE[key]
    zc = hl[0][0]
    parts = [Polygon(v.silhouette(surf, ztop, zc, n=16)).buffer(0)]

    def f(z):
        if z >= hl[0][0]:
            return hl[0][1]
        for (z0, a0), (z1, a1) in zip(hl, hl[1:]):
            if z1 <= z <= z0:
                return lerp(a0, a1, (z0 - z) / (z0 - z1))
        return hl[-1][1]
    for s in (1, -1):
        fa = (lambda z: f(z)) if s > 0 else (lambda z: -math.pi)
        fb = (lambda z: math.pi) if s > 0 else (lambda z: -f(z))
        bd = v.band(surf, zc + 0.004, hl[-1][0], fa, fb, off=0.0, nz=22, nf=36)
        if bd:
            parts.append(Polygon(bd).buffer(0.0015))
    return unary_union(parts).buffer(0.002).buffer(-0.002)


# ================= TIPE BADAN =================
# sh: lebar bahu, waist: pinggang, hip: pinggul, belly: perut ke depan (0..1), limb: tebal lengan/kaki,
# legs: panjang kaki (rasio), slouch: bungkuk (badan atas condong ke depan). Oliver = semua netral.
BODY0 = dict(sh=1.0, waist=1.0, hip=1.0, belly=0.0, limb=1.0, legs=1.0, slouch=0.0)
BODY_TYPES = {   # lembar contoh tipe badan (semua memakai kepala, baju & warna Oliver)
    'sedang (Oliver)': dict(),
    'kecil / mungil': dict(hz=0.80, hx=1.06, hh=1.04, sh=0.88, waist=0.90, hip=0.94, limb=0.85, legs=0.88),
    'tinggi besar': dict(hz=1.15, sh=1.32, waist=1.28, hip=1.18, belly=0.2, limb=1.32, legs=1.04),
    'gendut / montok': dict(hz=0.95, hx=1.10, sh=1.16, waist=1.65, hip=1.50, belly=1.0, limb=1.50, legs=0.86),
    'kurus': dict(hz=1.07, hx=0.90, sh=0.84, waist=0.72, hip=0.80, limb=0.62, legs=1.08),
    'kekar / gempal': dict(hz=0.96, sh=1.48, waist=1.28, hip=1.10, belly=0.2, limb=1.58, legs=0.90),
    'atletis': dict(hz=1.04, sh=1.40, waist=0.80, hip=0.92, limb=1.20, legs=1.08),
    'tua agak bungkuk': dict(hz=0.95, sh=0.90, waist=1.10, hip=1.04, belly=0.35, limb=0.90, legs=0.94, slouch=0.10),
}


def bget(C, k):
    return getattr(C, k, BODY0.get(k))


def _prof(z, sh, waist, hip):
    if z >= 1.40:
        return sh
    if z >= 1.24:
        return lerp(waist, sh, (z - 1.24) / 0.16)
    if z >= 1.05:
        return waist
    if z >= 0.95:
        return lerp(hip, waist, (z - 0.95) / 0.10)
    return hip


def _bump(z):
    return max(0.0, 1 - ((z - 1.10) / 0.24) ** 2)


def body(C):
    """permukaan badan + sendi untuk tipe badan tokoh (netral = persis Oliver)."""
    sh, wa, hp, be, lm = (bget(C, k) for k in ('sh', 'waist', 'hip', 'belly', 'limb'))

    def mod(surf, extra=0.0):
        out = []
        for z, cx, cy, a, b in surf.s:
            k, bb = _prof(z, sh, wa, hp), _bump(z) * be
            out.append((z, cx, cy + 0.07 * bb, a * k * (1 + 0.30 * bb) + extra, b * (1 + 0.60 * bb) * lerp(1, k, 0.45) + extra))
        return Surf(out)
    leg = [(z, cx, cy, a * lerp(1, lm, 1.0 if z > 0.5 else 0.75), b * lerp(1, lm, 1.0 if z > 0.5 else 0.75)) for z, cx, cy, a, b in og.LEG]
    sx = lerp(1, sh, 0.9)
    out_x = 0.055 * be + 0.02 * (lm - 1)    # lengan menjauh dari perut/otot
    return dict(TORSO=mod(og.TORSO), PELVIS=mod(og.PELVIS), BELT=mod(og.BELT), COAT=mod(og.COAT, 0.004 * be),
                SHCOL=Surf([(z, cx, cy, a * lerp(1, sh, .5), b) for z, cx, cy, a, b in og.SHCOL.s]),
                NECK=Surf([(z, cx, cy, a * lerp(1, lm, .5), b * lerp(1, lm, .5)) for z, cx, cy, a, b in og.NECK.s]),
                LEG=leg, SH=(og.SH[0] * sx, og.SH[1], og.SH[2]), EL=(og.EL[0] * sx + out_x, og.EL[1], og.EL[2]),
                WR=(og.WR[0] * sx + out_x * 1.1, og.WR[1], og.WR[2]), LIMB=lm, HX=0.082 * lerp(1, hp, 0.8))


CAST_UJI = dict(name='UJI', wx=1.0, wy=1.0, hz=1.0, hx=1.0, hh=1.0, top='coat', head='cap', shoe='work', hem=0.70, band=1.0,
                lashes=False, lid0=0.18, brow=og.BROW, lip=None, glasses=False, freckles=False, scarf_tail='lanyard')


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


class CView(og.View):
    """Proyeksi Oliver (kepala 1.5x) + proporsi per tokoh. Shading gaya C diwarisi dari og.View.part."""
    def __init__(self, name, th, C):
        super().__init__(name, th)
        self.C = C

    def pr(self, p):
        x, y, z = p
        C = self.C
        sl = bget(C, 'slouch')
        if sl:
            y += sl * max(0.0, z - 1.05)
            z -= sl * 0.20 * max(0.0, z - 1.25)
        lf = bget(C, 'legs')
        z = z * lf if z < 0.95 else 0.95 * lf + (z - 0.95)
        t = smooth((z - 1.54) / 0.10)
        s = 1 + (og.HS - 1) * t
        x, y, z = x * s, y * s, og.NZ + (z - og.NZ) * s - og.NECK_DROP * t
        f = smooth((z - 0.12) / 0.16)   # telapak (z < 0.12) tidak ikut skala badan: panjang kaki = Oliver, klip IK tetap menapak
        x *= lerp(1.0, lerp(C.wx, C.hx, t), f)
        y *= lerp(1.0, lerp(C.wy, C.hx, t), f)
        z = min(z, og.NZ) * C.hz + max(z - og.NZ, 0.0) * C.hh
        return og._View.pr(self, (x, y, z))


def open_fn(top):
    if top == 'coat':
        return og.coat_open
    if top == 'suit':      # jas: V dalam sampai kancing 1.10, lalu tertutup (sedikit membuka di bawah)
        pts = [(1.50, .40), (1.30, .30), (1.12, .10), (1.05, .06), (0.86, .16)]
    else:                  # kondektur: tertutup, kerah kecil
        pts = [(1.50, .30), (1.40, .16), (1.30, .05), (0.86, .05)]

    def f(z):
        for (z0, a0), (z1, a1) in zip(pts, pts[1:]):
            if z1 <= z <= z0:
                return lerp(a0, a1, (z0 - z) / (z0 - z1))
        return pts[0][1] if z > pts[0][0] else pts[-1][1]
    return f


def hem_mask(hz):
    pts = [(-0.7, 3.0), (-0.7, hz + 0.015)]
    for i in range(41):
        x = lerp(-0.6, 0.6, i / 40)
        pts.append((x, hz + 0.005 - 0.012 * math.cos(x * 4.0)))
    pts += [(0.7, hz + 0.015), (0.7, 3.0)]
    return Polygon(pts).buffer(0)


def caps(a, b, ra, rb, n=10):
    ax, az = a; bx, bz = b
    L = math.hypot(bx - ax, bz - az) or 1e-6
    ux, uz = (bx - ax) / L, (bz - az) / L
    px, pz = -uz, ux
    pts = [(ax + px * ra, az + pz * ra), (bx + px * rb, bz + pz * rb)]
    for i in range(1, n):
        an = math.pi * i / n
        pts.append((bx + (px * math.cos(an) + ux * math.sin(an)) * rb, bz + (pz * math.cos(an) + uz * math.sin(an)) * rb))
    pts.append((bx - px * rb, bz - pz * rb))
    pts.append((ax - px * ra, az - pz * ra))
    for i in range(1, n):
        an = math.pi * i / n
        pts.append((ax + (-px * math.cos(an) - ux * math.sin(an)) * ra, az + (-pz * math.cos(an) - uz * math.sin(an)) * ra))
    return pts, (px, pz), (ux, uz)


def at(a, b, t):
    return (lerp(a[0], b[0], t), lerp(a[1], b[1], t))


def quad(a, b, w0, w1, pv):
    px, pz = pv
    return [(a[0] + px * w0, a[1] + pz * w0), (b[0] + px * w1, b[1] + pz * w1), (b[0] - px * w1, b[1] - pz * w1), (a[0] - px * w0, a[1] - pz * w0)]


def circ(cx, cz, rx, rz, n=16):
    return [(cx + rx * math.cos(a), cz + rz * math.sin(a)) for a in [i * 2 * math.pi / n for i in range(n)]]


# ================= EKSPRESI =================
EXPR = {
    'uji': {},
    'victoria': {
        'public_smile': dict(brow_in=.004, brow_out=.004, lid=.22, mouth=(.006, -.002, .006), open=.010, smile=True),
        'smile_falters': dict(brow_in=.008, brow_out=-.004, lid=.30, look=(-.04, -.006), mouth=(-.001, .000, .003)),
        'exhausted': dict(brow_in=.006, brow_out=-.010, lid=.55, low=.004, look=(0, -.006), mouth=(-.004, -.003, -.005)),
        'clipped': dict(brow_in=-.008, brow_knit=.012, lid=.30, mouth=(-.002, .000, -.002)),
    },
    'ledger': {
        'calm': {},
        'polite_smile': dict(lid=.42, mouth=(.003, .000, .004)),
        'control_slips': dict(brow_in=-.004, brow_knit=.010, lid=.20, look=(.05, 0), mouth=(-.002, -.001, -.003)),
        'cold': dict(brow_in=-.008, brow_out=.004, lid=.48, mouth=(-.001, .000, -.001)),
    },
    'june': {
        'knowing': dict(brow_in=-.002, brow_out=.008, lid=.36, look=(.06, 0), mouth=(.000, .000, .005)),
        'deadpan': dict(lid=.42, mouth=(.000, .000, .000)),
        'singing': dict(brow_in=.010, brow_out=.010, lid=.45, mouth=(0, -.004, 0), open=.028),
        'counting': dict(brow_in=.004, lid=.28, look=(0, -.008), mouth=(-.001, .000, .001), open=.006),
    },
    'nell': {
        'alarm': dict(brow_in=.012, brow_out=.010, lid=-.08, mouth=(0, -.004, 0), open=.020),
        'shouting': dict(brow_in=-.008, brow_knit=.014, lid=.10, mouth=(0, -.006, 0), open=.034, teeth=True),
        'focused': dict(brow_in=-.008, brow_out=.003, brow_knit=.012, lid=.30, mouth=(-.002, .000, -.002)),
        'relief': dict(brow_in=.008, brow_out=-.004, lid=.40, mouth=(.003, .000, .004), sweat=True),
    },
}


# ================= MENGGAMBAR SATU SUDUT =================
def draw_char(key, name, th, per_group=False, expr=None, head_only=False, C=None):
    C = C or CAST[key]
    B_ = body(C)
    TORSO, PELVIS, BELT, COAT, SHCOL, NECK, LEG = (B_[k] for k in ('TORSO', 'PELVIS', 'BELT', 'COAT', 'SHCOL', 'NECK', 'LEG'))
    SH, EL, WR, LIMB, HX = B_['SH'], B_['EL'], B_['WR'], B_['LIMB'], B_['HX']
    M = lambda m: f'{key}_{m}'          # noqa: E731
    PL = PALS[key]
    ex = dict(og.NEUTRAL, lid=C.lid0)
    ex.update(EXPR[key].get(expr, {}) if isinstance(expr, str) else (expr or {}))
    for k_ in ('brow_in', 'brow_out', 'brow_knit'):
        ex[k_] = ex[k_] * 1.7
    ex['mouth'] = tuple(m * 3.0 for m in ex['mouth'])
    ex['open'] = ex['open'] * 1.7
    v = CView(name, th, C)
    v.per_group = per_group
    far_left = v.sn > 0.15
    mask = hem_mask(C.hem)
    sleeve = {'coat': 'coat', 'suit': 'suit', 'flight': 'suit', 'conductor': 'coat'}[C.top]
    pants = 'suit' if C.top == 'flight' else 'pants'
    shirt = 'suit' if C.top == 'flight' else 'shirt'

    # ---------- lengan ----------
    def arm(s):
        X = 'L' if s > 0 else 'R'
        p_sh, p_el, p_wr = v.pr((s * SH[0], SH[1], SH[2])), v.pr((s * EL[0], EL[1], EL[2])), v.pr((s * WR[0], WR[1], WR[2]))
        v.g = f'arm_{X}_hand'
        hd = (p_wr[0] - p_el[0], p_wr[1] - p_el[1])
        Lh = math.hypot(*hd)
        ux, uz = hd[0] / Lh, hd[1] / Lh
        px, pz = -uz, ux
        hw = 0.056 * (0.8 + 0.2 * abs(v.sn)) * (0.92 if C.lashes else 1.0) * LIMB ** 0.5

        def H(u, w):
            u *= 1.65 * (0.94 if C.lashes else 1.0)
            return (p_wr[0] + ux * u + px * w, p_wr[1] + uz * u + pz * w)
        thumb_side = 1 if (v.pr((0, 1, 0))[0] - v.pr((0, 0, 0))[0]) * s >= 0 else -1
        hand = [H(-0.005, -hw * .9), H(-0.005, hw * .9), H(0.05, hw * 1.05), H(0.095, hw * 0.95), H(0.115, hw * 0.4),
                H(0.118, -hw * 0.3), H(0.105, -hw * 0.95), H(0.05, -hw * 1.08)]
        thumb = [H(0.012, thumb_side * hw * 0.85), H(0.04, thumb_side * hw * 1.5), H(0.068, thumb_side * hw * 1.3), H(0.05, thumb_side * hw * 0.75)]
        hm = M('glove') if C.top == 'flight' else M('skin')
        v.part(hand, hm, k=0.25, dmax=0.012)
        for f in (-0.4, 0.05, 0.5):
            v.line([H(0.08, hw * f), H(0.108, hw * f * 0.95)], R_DET, cg.P[hm][1])
        v.part(thumb, hm, k=0.25, dmax=0.01)
        v.g = f'arm_{X}_up'
        up, _, _ = caps(p_sh, p_el, .054 * LIMB, .048 * LIMB)
        v.part(up, M(sleeve), k=0.22, dmax=0.022)
        v.g = f'arm_{X}_fore'
        fo, fpv, _ = caps(p_el, p_wr, .048 * LIMB, .044 * LIMB ** 0.8)
        fpx, fpz = fpv
        v.part(fo, M(sleeve), k=0.22, dmax=0.022)
        m = at(p_el, p_wr, 0.12)
        v.line([(m[0] + fpx * .03, m[1] + fpz * .03 + .01), (m[0], m[1] - .004)], R_DET, taper=(True, True))
        if C.top == 'flight':       # manset sarung tangan melebar
            v.g = f'arm_{X}_hand'
            v.part(quad(at(p_el, p_wr, 0.80), at(p_el, p_wr, 1.02), .049, .056, fpv), M('glove'), k=0.3, dmax=0.01)
            c83 = at(p_el, p_wr, 0.83)
            v.line([(c83[0] + fpx * .052, c83[1] + fpz * .052), (c83[0] - fpx * .052, c83[1] - fpz * .052)], R_PART, PL['trim'][0])
        elif C.top == 'suit':       # manset kemeja putih + kancing manset emas (kebiasaan Ledger)
            v.g = f'arm_{X}_hand'
            v.part(quad(at(p_el, p_wr, 0.93), at(p_el, p_wr, 1.05), .045, .045, fpv), M('shirt'), k=0.3, dmax=0.008)
            c = at(p_el, p_wr, 0.99)
            face = 0.016 if v.sn > 0.3 or s < 0 else -0.016
            v.part(circ(c[0] + fpx * face * 1.6, c[1] + fpz * face * 1.6, .009, .009, 10), M('metal'), k=.3, r=R_DET, sil=False, dmax=.004)
            v.g = f'arm_{X}_fore'
            v.part(quad(at(p_el, p_wr, 0.86), at(p_el, p_wr, 0.95), .049, .049, fpv), M('suit'), k=0.35, dmax=0.01)
        else:
            v.part(quad(at(p_el, p_wr, 0.82), at(p_el, p_wr, 0.98), .050, .049, fpv), M(sleeve), k=0.35, dmax=0.01)
        if s > 0 and C.band:        # gelang tagihan
            v.g = f'arm_{X}_hand'
            w = .047 * C.band ** 0.5
            b0, b1 = at(p_el, p_wr, 0.86), at(p_el, p_wr, 0.86 + 0.13 * C.band)
            v.part(quad(b0, b1, w, w, fpv), M('band'), k=0.3, dmax=0.008)
            cen = at(b0, b1, 0.5)
            face = 0.012 if v.sn > 0.3 else 0.0
            cx, cz = cen[0] + fpx * face, cen[1] + fpz * face
            sw, sz = .022 * C.band, .016 * C.band
            v.part([(cx - sw, cz - sz), (cx + sw, cz - sz), (cx + sw, cz + sz), (cx - sw, cz + sz)], M('screen'), k=0.3, dmax=0.006, r=R_DET, sil=False)

    # ---------- rambut belakang / ekor kuda / sanggul ----------
    v.g = 'hair_back'
    if C.head == 'pony':
        root = HAIRD.pt(1.955, math.pi, 0.004)
        for (dy, dz, w, bend) in [(-.055, -.42, .080, .030), (-.035, -.36, .055, -.016)]:
            tip = (root[0], root[1] + dy, root[2] + dz)
            pts, *_ = leaf(v.pr(root), v.pr(tip), w, bend)
            v.part(pts, M('hair'), k=0.25, dmax=0.02)
        tie = v.pr(root)
        v.part(circ(tie[0], tie[1] - .01, .022, .018, 12), M('trim'), k=.3, r=R_DET, dmax=.006)
    elif C.head == 'curly':   # volume belakang
        hb = v.band(CURLY, 1.90, 1.76, lambda z: 1.9, lambda z: 2 * math.pi - 1.9, off=0.0, nz=8, nf=24)
        if hb:
            v.part(hb, M('hair'), k=0.25, dmax=0.012)
    else:   # rambut pendek di bawah topi / tengkuk (Ledger, Nell)
        z_lo = 1.70 if C.head == 'conductor' else 1.76   # cap (Oliver) & slick: tengkuk pendek
        hb = v.band(HAIRS, 1.918, z_lo, lambda z: 1.75, lambda z: 2 * math.pi - 1.75, off=0.002, nz=10, nf=30)
        if hb:
            v.part(hb, M('hair'), k=0.25, dmax=0.015)

    if not head_only:
        if far_left:
            arm(+1)
        # ---------- jubah pendek (Victoria) / sisi dalam jas ----------
        v.g = 'coat_back'
        if C.top == 'flight':
            CAPE_ = Surf([(z, cx, cy, a * lerp(1, bget(C, 'sh'), .85), b) for z, cx, cy, a, b in CAPE.s])
            g = Polygon(v.silhouette(CAPE_, 1.53, 0.96, n=20)).buffer(0)
            for q in polys_of(g):
                v.part(list(q.exterior.coords), M('suit_in'), k=0.1, hl=False, dmax=0.03)
            for ph in (2.4, 2.9, 3.4, 3.9):   # lipatan jubah
                for run in v.curve(CAPE_, [(lerp(1.30, 0.98, i / 6), ph + 0.05 * math.sin(i)) for i in range(7)], 0.002):
                    v.line(run, R_DET, PL['suit_in'][1], taper=(True, True))
            for run in v.curve(CAPE_, [(0.965, lerp(1.6, 4.7, i / 24)) for i in range(25)], 0.002):
                v.line(run, R_PART, PL['trim'][0])
        else:
            back_mat = M(sleeve + '_in') if v.c > 0.5 else M(sleeve)
            v.part(v.silhouette(COAT, 1.50, C.hem - 0.02), back_mat, k=0.08, hl=False, clip=mask, dmax=0.03)

        # ---------- panggul + kaki ----------
        v.g = 'hips'
        v.part(v.silhouette(PELVIS), M(pants), k=0.15, dmax=0.02)
        legs = sorted([(+1, v.dp((HX, 0, .5))), (-1, v.dp((-HX, 0, .5)))], key=lambda r: r[1])
        for s, _ in legs:
            X = 'L' if s > 0 else 'R'
            LG = Surf(LEG, dx=s * HX, grow=-0.006 if C.lashes and key == 'victoria' else 0.0)
            v.g = f'leg_{X}_thigh' if per_group else 'hips'
            v.part(v.silhouette(LG, 0.95, 0.50 if per_group else 0.10), M(pants), k=0.25, dmax=0.025)
            for run in v.curve(LG, [(lerp(.90, .70, i / 6), s * 0.75 + 0.04 * math.sin(i)) for i in range(7)], 0.002):
                v.line(run, R_DET, taper=(True, True))
            if C.top == 'suit':     # lipatan setrika celana
                for run in v.curve(LG, [(lerp(.92, .14, i / 10), 0.0) for i in range(11)], 0.002):
                    v.line(run, R_DET, PL['pants'][2], taper=(True, True))
            v.g = f'leg_{X}_foot' if per_group else 'hips'
            sm = M('boot') if C.shoe == 'boot' else M('shoe')
            foot3 = []
            prof = [(-.062, .0, .05), (-.066, .07, .052), (-.02, .095, .056), (.06, .075, .055), (.13, .045, .05), (.165, .018, .046), (.163, .0, .046)]
            if C.shoe == 'dress':
                prof = [(-.058, .0, .046), (-.062, .065, .048), (-.02, .085, .050), (.06, .062, .048), (.13, .035, .042), (.163, .014, .036), (.161, .0, .036)]
            for (yy, zz, ww) in prof:
                for sx in (-1, 1):
                    foot3.append(v.pr((s * (HX - .002) + sx * ww, yy + .005, zz)))
            foot = Polygon(foot3).convex_hull
            v.part(list(foot.exterior.coords), sm, k=0.25, dmax=0.02)
            sole = foot.intersection(box(-5, -1, 5, 0.018))
            for q in polys_of(sole):
                v.part(list(q.exterior.coords), sm, k=0.2, hl=False, dmax=0.006, r=R_DET)
            v.g = f'leg_{X}_shin' if per_group else 'hips'
            if per_group:
                v.part(v.silhouette(LG, 0.58, 0.10), M(pants), k=0.25, dmax=0.025)
            if C.shoe == 'boot':    # sepatu bot tinggi sampai bawah lutut + garis emas
                v.part(v.silhouette(Surf(LEG, dx=s * HX, grow=0.004), 0.46, 0.09), M('boot'), k=0.25, dmax=0.022)
                for run in v.curve(Surf(LEG, dx=s * HX, grow=0.006), [(.45, lerp(-1.5, 1.5, i / 10)) for i in range(11)], 0.0):
                    v.line(run, R_PART, PL['trim'][0])
            else:
                for run in v.curve(LG, [(.13 + .01 * math.sin(i * 1.3), lerp(-1.4, 1.4, i / 10)) for i in range(11)], 0.003):
                    v.line(run, R_DET, taper=(True, True))

        # ---------- badan ----------
        v.g = 'torso'
        v.part(v.silhouette(TORSO, 1.52, 0.95), M(shirt), k=0.15, dmax=0.02)
        if C.top == 'flight':
            # chevron emas di dada + lambang mahkota HALDEN CROWN (fiktif)
            for sgn in (1, -1):
                ch = v.patch(TORSO, [(1.47, sgn * 1.25), (1.47, sgn * 0.98), (1.335, 0.0), (1.275, 0.0)], off=0.004)
                if ch:
                    v.part(ch, M('trim'), k=0.3, dmax=0.01, sil=False)
            cr = v.patch(TORSO, [(1.22, -.20), (1.18, -.20), (1.18, .20), (1.22, .20), (1.26, .24), (1.235, .10), (1.27, 0.0), (1.235, -.10), (1.26, -.24)], off=0.008)
            if cr:
                v.part(cr, M('trim'), k=0.3, dmax=0.008, r=R_DET, sil=False)
            for run in v.curve(TORSO, [(lerp(1.24, 1.02, i / 6), 1.25) for i in range(7)], 0.003):
                v.line(run, R_DET, PL['suit'][1])
            for run in v.curve(TORSO, [(lerp(1.24, 1.02, i / 6), -1.25) for i in range(7)], 0.003):
                v.line(run, R_DET, PL['suit'][1])
        elif C.top in ('coat', 'conductor'):
            for run in v.curve(TORSO, [(lerp(1.48, 1.05, i / 8), 0.0) for i in range(9)], 0.002):
                v.line(run, R_DET, PL['shirt'][1])
            if key == 'june':     # blus bermotif titik (June)
                for zz in (1.44, 1.36, 1.28, 1.20, 1.12):
                    for ph in (-.32, .32, -.62, .62):
                        dt = v.patch(TORSO, [(zz + .010 * math.sin(a), ph + .05 * math.cos(a)) for a in [i * math.pi / 5 for i in range(10)]], off=0.004)
                        if dt:
                            v.fill(dt, PL['shirt'][1])
        if C.top != 'suit':
            bm = M('trim') if C.top == 'flight' else M('belt')
            v.part(v.silhouette(BELT), bm, k=0.3, dmax=0.01)
            bk = v.patch(BELT, [(1.035, -.15), (1.035, .15), (.992, .15), (.992, -.15)], off=0.005)
            if bk:
                v.part(bk, M('metal') if C.top != 'flight' else M('suit'), k=0.3, sil=False)
        if key == 'june':      # penghitung (clicker) di sabuk kanan (S10)
            ck = v.patch(BELT, [(1.02, -.30), (1.02, -.48), (.95, -.48), (.95, -.30)], off=0.016)
            if ck:
                v.part(ck, M('clicker'), k=.3, r=R_DET, dmax=.006)

        # ---------- grup scarf_tail: syal (Victoria) / dasi (Ledger) / tali ID (June) / peluit (Nell) ----------
        v.g = 'scarf_tail'
        n_tail = len(v.ops)
        if C.scarf_tail == 'tie':
            kn = v.patch(TORSO, [(1.505, -.10), (1.505, .10), (1.465, .07), (1.465, -.07)], off=0.012)
            tie = v.patch(TORSO, [(1.465, -.075), (1.465, .075), (1.20, .13), (1.155, 0.0), (1.20, -.13)], off=0.010)
            for pp in (tie, kn):
                if pp:
                    v.part(pp, M('tie'), k=0.3, dmax=0.01)
            if tie:
                for zz in (1.40, 1.32, 1.24):
                    for run in v.curve(TORSO, [(zz, -.08), (zz - .03, .09)], 0.012):
                        v.line(run, R_DET * .8, PL['tie'][2])
        elif C.scarf_tail == 'scarf':
            sc = v.patch(TORSO, [(1.515, -.34), (1.515, .34), (1.47, .22), (1.40, .04), (1.385, -.02), (1.45, -.20)], off=0.014)
            if sc:
                v.part(sc, M('scarf'), k=0.3, dmax=0.012)

        else:
            col = PL['lany'][0]
            for s in (1, -1):
                pts = [(lerp(1.51, 1.345, i / 8), s * lerp(.62, .10, i / 8)) for i in range(9)]
                for run in v.curve(TORSO, pts, 0.008):
                    v.line(run, R_PART * 1.25, col)
            if C.scarf_tail == 'lanyard':
                cd = v.patch(TORSO, [(1.345, -.19), (1.345, .19), (1.235, .19), (1.235, -.19)], off=0.016)
                if cd:
                    v.part(cd, M('card'), k=0.25, dmax=0.008, r=R_DET)
                    xs = [p[0] for p in cd]; zs = [p[1] for p in cd]
                    x0, x1, z0, z1 = min(xs), max(xs), min(zs), max(zs)
                    v.fill([(x0 + .006, z1 - .012), (lerp(x0, x1, .45), z1 - .012), (lerp(x0, x1, .45), z0 + .018), (x0 + .006, z0 + .018)], PL['lany'][1])
            else:   # peluit kondektur
                wh = v.patch(TORSO, [(1.36, -.13), (1.36, .16), (1.31, .16), (1.30, .02), (1.27, -.04), (1.31, -.13)], off=0.022)
                if wh:
                    v.part(wh, M('metal'), k=0.3, dmax=0.006, r=R_DET)

        if not any(o['g'] == 'scarf_tail' for o in v.ops[n_tail:]):   # dari samping: ujung benda menggantung di depan dada
            tail_mat = {'tie': 'tie', 'scarf': 'scarf', 'lanyard': 'lany', 'whistle': 'lany'}[C.scarf_tail]
            pts, *_ = leaf(v.pr(TORSO.pt(1.50, 0.0, 0.012)), v.pr(TORSO.pt(1.24 if C.scarf_tail == 'tie' else 1.36, 0.0, 0.026)), 0.026, 0.004)
            v.part(pts, M(tail_mat), k=0.3, dmax=0.008)

        # ---------- panel depan ----------
        v.g = 'coat_front'
        if C.top == 'flight':
            # kerah tinggi + garis jahitan samping (panel depan pakaian terbang)
            for s in (1, -1):
                for run in v.curve(COAT, [(lerp(1.48, 1.0, i / 8), s * 1.45) for i in range(9)], -0.02):
                    v.line(run, R_DET, PL['suit'][1], taper=(True, True))
        else:
            mat = M(sleeve)
            of = open_fn(C.top)
            panels = [(+1, lambda z: of(z), lambda z: math.pi), (-1, lambda z: -math.pi, lambda z: -of(z))]
            panels.sort(key=lambda r: v.dp((r[0] * .2, 0.05, 1.0)))
            for s, fa, fb in panels:
                bd = v.band(COAT, 1.50, C.hem, fa, fb, off=0.003, nz=24, nf=40)
                if not bd:
                    continue
                v.part(bd, mat, k=0.10, dmax=0.03, clip=mask)
                lz = 1.20 if C.top == 'suit' else 1.30
                lp = v.band(COAT, 1.50, lz, (lambda z: of(z)) if s > 0 else (lambda z: -of(z) - 0.30 * (z - lz) / (1.5 - lz)),
                            (lambda z: of(z) + 0.30 * (z - lz) / (1.5 - lz)) if s > 0 else (lambda z: -of(z)), off=0.006, nz=8, nf=10)
                if lp:
                    v.part(lp, mat, k=0.35, dmax=0.012, sil=False)
                pz0, pz1 = (0.98, 0.90) if C.top != 'coat' else (.92, .76)
                pk = v.patch(COAT, [(pz0, s * 1.0), (pz0, s * 1.55), (pz1, s * 1.55), (pz1, s * 1.0)], off=0.006)
                if pk:
                    v.part(pk, mat, k=0.3, dmax=0.01, sil=False)
                    v.line(pk[:2], R_PART)
                if C.top == 'suit' and s > 0:     # saputangan saku dada
                    ps = v.patch(COAT, [(1.37, .66), (1.395, .74), (1.37, .82), (1.40, .92), (1.35, .96), (1.35, .64)], off=0.007)
                    if ps:
                        v.part(ps, M('shirt'), k=0.3, dmax=0.006, r=R_DET, sil=False)
                if C.top == 'coat' and s < 0:
                    tg = v.patch(COAT, [(1.36, -.62), (1.36, -.98), (1.325, -.98), (1.325, -.62)], off=0.006)
                    if tg:
                        v.part(tg, M('tag'), k=0.25, dmax=0.006, r=R_DET, sil=False)
                btn = (1.10,) if C.top == 'suit' else ((1.18, 1.0, 0.82) if C.top == 'coat' else (1.38, 1.24, 1.10, 0.96))
                for zz in btn:
                    ph = s * (of(zz) + (0.07 if C.top != 'conductor' else 0.10))
                    bt = v.patch(COAT, [(zz + .008 * math.sin(a), ph + .04 * math.cos(a)) for a in [i * math.pi / 6 for i in range(12)]], off=0.006)
                    if bt:
                        v.fill(bt, PL['metal'][0] if C.top == 'conductor' else cg.P[mat][1])
                for ph0 in (0.7, 1.3):
                    for run in v.curve(COAT, [(lerp(1.0, 0.80, i / 8), s * (ph0 + of(lerp(1.0, .80, i / 8))) + 0.03 * math.sin(i)) for i in range(9)], 0.004):
                        v.line(run, R_DET, taper=(True, True))
            if C.top == 'conductor':   # rompi visibilitas tinggi + strip reflektif + radio di bahu
                VS = Surf(COAT.s, grow=0.012)
                for s in (1, -1):
                    fa = (lambda z: 0.32) if s > 0 else (lambda z: -math.pi)
                    fb = (lambda z: math.pi) if s > 0 else (lambda z: -0.32)
                    vb = v.band(VS, 1.47, 0.92, fa, fb, off=0.0, nz=20, nf=40)
                    if vb:
                        v.part(vb, M('vest'), k=0.12, dmax=0.025)
                for z0 in (1.12, 1.00):
                    for s in (1, -1):
                        st = v.band(VS, z0, z0 - .04, (lambda z: 0.32) if s > 0 else (lambda z: -math.pi), (lambda z: math.pi) if s > 0 else (lambda z: -0.32), off=0.003, nz=3, nf=40)
                        if st:
                            v.part(st, M('refl'), k=0.3, dmax=0.006, sil=False, r=R_DET)
                for s in (1, -1):
                    vs = v.patch(VS, [(1.47, s * .50), (1.47, s * .62), (1.14, s * .62), (1.14, s * .50)], off=0.003)
                    if vs:
                        v.part(vs, M('refl'), k=0.3, dmax=0.006, sil=False, r=R_DET)
                rd = v.patch(VS, [(1.46, .78), (1.46, .98), (1.33, .98), (1.33, .78)], off=0.012)
                if rd:
                    v.part(rd, M('radio'), k=0.3, dmax=0.006, r=R_DET)
                    ant = v.pr(VS.pt(1.46, .82, 0.012))
                    v.line([ant, (ant[0], ant[1] + .07)], R_DET * 1.4, PL['radio'][0])

    # ---------- kerah + leher + kepala ----------
    v.g = 'collar_back'
    if C.top == 'flight':
        v.part(v.silhouette(Surf(SHCOL.s, grow=0.006), 1.60, 1.50), M('suit'), k=0.15, dmax=0.012)
    else:
        v.part(v.silhouette(SHCOL, 1.585, 1.50), M(shirt) if C.top != 'conductor' else M('shirt'), k=0.15, dmax=0.012)
    head_poly = Polygon(v.silhouette(HEAD, n=30)).buffer(0)
    v.g = 'head'
    v.part(v.silhouette(NECK), M('skin'), k=0.25, dmax=0.012, cast=translate(head_poly, 0.0, -0.03))

    def ear(s):
        a = HEAD.ell(1.79)[2]
        pts = [v.pr((s * (a - .004 + bulge), yy, zz)) for (yy, zz, bulge) in
               [(.012, 1.825, .004), (-.012, 1.827, .014), (-.028, 1.81, .02), (-.03, 1.785, .02), (-.02, 1.76, .014), (.004, 1.748, .006), (.01, 1.765, .002)]]
        return Polygon(pts).convex_hull
    ears_front = []
    for s in (1, -1):
        nde = -s * v.sn
        if nde > 0.3:
            ears_front.append(s)
        elif nde > -0.35:
            v.part(list(ear(s).exterior.coords), M('skin'), k=0.3, dmax=0.01)
    if C.head in ('pony', 'slick'):
        top_poly = hair_poly(v, HAIRD, 2.006, C.head)
    elif C.head == 'curly':   # tepi bergelombang: lingkaran-lingkaran kecil di sepanjang tepi luar
        base_ = hair_poly(v, CURLY, 2.032, 'curly')
        bumps = []
        for q in polys_of(base_):
            ring = q.exterior
            nb = max(6, int(ring.length / 0.024))
            bumps += [Point(ring.interpolate(d)).buffer(.017, 8) for d in [i * ring.length / nb for i in range(nb)]]
        face_ = Polygon(v.silhouette(HEAD, 1.90, 1.60, n=20)).buffer(0) if v.sn < 0.85 else Polygon()
        top_poly = unary_union([base_] + [b for b in bumps if not b.centroid.within(face_)])

    elif C.head == 'cap':
        top_poly = Polygon(v.silhouette(CAP, 2.049, 1.912, n=24)).buffer(0)
    else:
        top_poly = Polygon(v.silhouette(CAPN, 2.040, 1.912, n=24)).buffer(0)
    v.part(list(head_poly.exterior.coords), M('skin'), k=0.12, dmax=0.018, cast=translate(top_poly, 0.006, -0.028))
    if C.head in ('conductor', 'cap'):     # rambut di permukaan kepala bagian belakang/samping (di bawah topi)
        zl = 1.70 if C.head == 'pony' else 1.765
        hbh = v.band(HEAD, 1.916, zl, lambda z: 1.75, lambda z: 2 * math.pi - 1.75, off=0.003, nz=10, nf=30)
        if hbh:
            v.part(hbh, M('hair'), k=0.25, dmax=0.012, sil=False, clip=head_poly.difference(top_poly))
        for s in ((1, -1) if v.sn < 0.85 else ()):
            sb = v.patch(HAIRS, [(1.916, s * 1.30), (1.916, s * 1.62), (1.80 if C.head != 'pony' else 1.74, s * 1.62), (1.79, s * 1.44)], off=0.003)
            if sb:
                v.part(sb, M('hair'), k=0.3, dmax=0.008, sil=False)
    # hidung
    if 0.25 < v.sn < 0.9:
        for run in v.curve(HEAD, [(1.775, .12), (1.752, .15), (1.746, .08)], 0.006):
            v.line(run, R_DET, INK, taper=(True, False))
    elif v.sn >= 0.9:
        tip = v.pr((0, HEAD.ell(1.758)[1] + HEAD.ell(1.758)[3] + (0.030 if key == 'ledger' else 0.022), 1.752))
        b1, b2 = v.pr(HEAD.pt(1.788, 0.0)), v.pr(HEAD.pt(1.740, 0.0))
        nose = Polygon([b1, tip, (tip[0] - .004, tip[1] - .012), b2]).buffer(0)
        v.part(list(nose.exterior.coords), M('skin'), k=0.25, dmax=0.006, r=R_PART)
    else:
        for run in v.curve(HEAD, [(1.77, .05), (1.752, .03), (1.748, -.01)], 0.0):
            v.line(run, R_DET, PL['skin'][1])
    if key == 'june' and v.sn < 0.9:     # garis senyum usia
        for s in (1, -1):
            for run in v.curve(HEAD, [(1.745, s * .40), (1.725, s * .44), (1.705, s * .40)], 0.002):
                v.line(run, R_DET * .8, PL['skin'][1], taper=(True, True))
    if C.freckles and v.sn < 0.9:
        for s in (1, -1):
            for (dz, dp) in ((.0, .40), (.008, .48), (-.006, .52), (.004, .34)):
                fp = v.patch(HEAD, [(1.758 + dz + .004 * math.sin(a), s * dp + .012 * math.cos(a)) for a in [i * math.pi / 4 for i in range(8)]], off=0.003)
                if fp:
                    v.fill(fp, PL['skin'][1])
    # ---------- mata ----------
    ez0 = 1.795
    BROWC = C.brow
    eye_c = PL['eye']
    eye_pts = []
    for s in (1, -1):
        ec = s * 0.28 - (0.07 if (s > 0 and v.sn > 0.3) else 0.0)
        if v.sn > 0.85:
            if s < 0:
                fx = v.pr(HEAD.pt(ez0, 0.0))[0]
                x1, x0 = fx - 0.010, fx - 0.038
                top = .018 - ex['lid'] * .02
                lx, lz = ex['look']
                ezw = v.pr((0, 0, ez0))[1]
                n0 = len(v.ops)
                wht = [(x0, ez0 + .002), (x1 - .004, ez0 + top), (x1, ez0 + top * .6), (x1, ez0 - .010), (x0 + .006, ez0 - .008)]
                v.fill(wht, "#FFF8EE")
                wp = Polygon(wht).buffer(0)
                ir = Polygon(circ(x1 - .012 + lx * .1, ez0 + lz + .002, .009, .018, 20)).buffer(0)
                for q in polys_of(ir.intersection(wp)):
                    v.fill(list(q.exterior.coords), eye_c[0])
                v.line([(x0 - .004, ez0 + .004), (x1 - .006, ez0 + top + .002), (x1 + .002, ez0 + top * .5)], R_PART * 1.25, INK, taper=(True, True))
                if C.lashes:
                    v.line([(x1 - .006, ez0 + top + .002), (x1 + .006, ez0 + top + .010)], R_DET, INK, taper=(False, True))
                bi, bo = ex['brow_in'], ex['brow_out']
                br = [(x0 - .012, ez0 + .036 + bo), (x0 + .010, ez0 + .044 + (bi + bo) / 2), (x1 + .004, ez0 + .040 + bi)]
                up = [(x, z + (.004 if key == 'ledger' else .006)) for x, z in br]
                v.fill(up + br[::-1], BROWC)
                if C.glasses:
                    v.line(circ((x0 + x1) / 2 + .004, ez0 - .002, .024, .022, 16), R_DET * 1.2, "#2A2226", cyc=True)
                    v.line([(x0 - .02, ez0 + .004), (x0 - .07, ez0 + .010)], R_DET * 1.1, "#2A2226")
                for o in v.ops[n0:]:
                    o['pts'] = [[round(fx + (x - fx) * 1.45, 5), round(ezw + (z - ez0) * 1.45, 5)] for x, z in o['pts']]
            continue
        if v.nd(HEAD, ez0, ec) < 0.15:
            continue
        lid = ex['lid']

        def E(dz, dph):
            return (ez0 + dz * 1.5, ec + s * dph * 1.25)
        top = .020 - lid * .022
        white = v.patch(HEAD, [E(.006, -.16), E(top, -.08), E(top + .002, .05), E(top - .002, .15), E(-.006, .12), E(-.012, .0), E(-.008, -.12)], off=0.002)
        if not white:
            continue
        v.fill(white, "#FFF8EE")
        lx, lz = ex['look']
        wp = Polygon(white).buffer(0)
        iris = v.patch(HEAD, [(ez0 + lz + .021 * 1.5 * math.sin(a), ec + s * (.01 + lx) + .065 * 1.25 * math.cos(a)) for a in [i * math.pi / 10 for i in range(20)]], off=0.004)
        if iris:
            for q in polys_of(Polygon(iris).buffer(0).intersection(wp)):
                v.fill(list(q.exterior.coords), eye_c[0])
                for t_ in polys_of(q.intersection(box(-5, ez0 + lz + .006, 5, 5))):
                    v.fill(list(t_.exterior.coords), eye_c[1])
        pup = v.patch(HEAD, [(ez0 + lz + .011 * 1.5 * math.sin(a), ec + s * (.01 + lx) + .03 * 1.25 * math.cos(a)) for a in [i * math.pi / 8 for i in range(16)]], off=0.005)
        if pup:
            for q in polys_of(Polygon(pup).buffer(0).intersection(wp)):
                v.fill(list(q.exterior.coords), "#1E120C")
        hlp = v.patch(HEAD, [(ez0 + lz + .010 + .005 * math.sin(a), ec + s * (lx - .016) + .016 * math.cos(a)) for a in [i * math.pi / 6 for i in range(12)]], off=0.006)
        if hlp and lid < 0.5:
            for q in polys_of(Polygon(hlp).buffer(0).intersection(wp)):
                v.fill(list(q.exterior.coords), "#FFFFFF")
        for run in v.curve(HEAD, [E(.004, -.18), E(top, -.09), E(top + .003, .03), E(top, .14), E(top - .004, .19)], 0.004):
            v.line(run, R_PART * 1.25, INK, taper=(True, True))
        if C.lashes:
            for run in v.curve(HEAD, [E(top - .004, .19), E(top + .004, .25)], 0.004):
                v.line(run, R_DET * 1.1, INK, taper=(False, True))
        for run in v.curve(HEAD, [E(-.010 - ex['low'], .10), E(-.014 - ex['low'], .0), E(-.010 - ex['low'], -.10)], 0.003):
            v.line(run, R_DET * 0.8, INK, taper=(True, True))
        if key == 'ledger':   # kantung mata tipis: tenang, kurang tidur
            for run in v.curve(HEAD, [E(-.020, .08), E(-.023, .0), E(-.020, -.08)], 0.003):
                v.line(run, R_DET * 0.6, PL['skin'][1], taper=(True, True))
        bi, bo, kn = ex['brow_in'], ex['brow_out'], ex['brow_knit']
        EB = lambda dz, dph: (ez0 + .027 + dz, ec + s * dph * og.ESP)  # noqa: E731
        brow = [EB(.012 + bi, -.15 + kn), EB(.018 + (bi + bo) / 2 + .002, -.03), EB(.016 + bo, .09), EB(.010 + bo, .16)]
        bl = []
        for run in v.curve(HEAD, brow, 0.004):
            bl += run
        if len(bl) >= 3:
            up = [(x, z + (.007 if key == 'ledger' else .010)) for x, z in bl]
            v.fill(up + bl[::-1], BROWC)
            v.line(up + bl[::-1], R_DET * .7, BROWC, cyc=True)
        if C.glasses:
            gl = v.patch(HEAD, [E(.012 + .024 * math.sin(a), .02 + .16 * math.cos(a)) for a in [i * math.pi / 10 for i in range(20)]], off=0.02)
            if gl:
                eye_pts.append(gl)
        if ex['blush']:
            bp = v.patch(HEAD, [(ez0 - .04 + .01 * math.sin(a), ec + s * .02 + .07 * math.cos(a)) for a in [i * math.pi / 8 for i in range(16)]], off=0.003)
            if bp:
                v.fill(bp, "#E89A8A")
    for gl in eye_pts:   # kacamata baca June (bingkai bulat + jembatan)
        v.line(gl, R_DET * 1.2, "#2A2226", cyc=True)
    if len(eye_pts) == 2:
        a_, b_ = min(eye_pts, key=lambda g: g[0][0]), max(eye_pts, key=lambda g: g[0][0])
        ra = max(a_, key=lambda p: p[0]); lb = min(b_, key=lambda p: p[0])
        v.line([ra, ((ra[0] + lb[0]) / 2, (ra[1] + lb[1]) / 2 + .006), lb], R_DET * 1.1, "#2A2226")
    # mulut
    ml, mc, mr = ex['mouth']
    mz = 1.722
    mcol = C.lip or INK
    if ex['open'] > 0 and ex.get('smile'):
        o = ex['open']
        top_ = [(mz + .012, -.32), (mz + .004, -.18), (mz + .002, -.03), (mz + .004, .10), (mz + .012, .20)]
        bot_ = [(mz + .002 - o * lerp(.5, 1.25, math.sin(math.pi * i / 8)), lerp(.17, -.29, i / 8)) for i in range(1, 8)]
        mo = v.patch(HEAD, top_ + bot_, off=0.003)
        if mo:
            v.fill(mo, "#5A2A2A")
            mp = Polygon(mo).buffer(0)
            xs0, zs0, xs1, zs1 = mp.bounds
            for q in polys_of(mp.intersection(box(xs0, zs1 - (zs1 - zs0) * .38, xs1, zs1))):
                v.fill(list(q.exterior.coords), "#FFFFFF")
            tg = mp.intersection(box(xs0, zs0, xs1, zs0 + (zs1 - zs0) * .30))
            for q in polys_of(tg):
                v.fill(list(q.exterior.coords), "#C4615A")
            v.line(mo, R_DET * 1.2, INK, cyc=True)
            for c_ in (mo[0], mo[4]):   # lesung pipi di ujung senyum
                v.line([(c_[0] - .004, c_[1] + .008), (c_[0] + .002, c_[1] - .006)], R_DET, PL['skin'][1], taper=(True, True))
    elif ex['open'] > 0:
        o = ex['open']
        mo = v.patch(HEAD, [(mz - o * .55 + (o * .55 + .004) * math.sin(a), -.03 + (.10 + .4 * max(0, mr)) * math.cos(a)) for a in [i * math.pi / 10 for i in range(20)]], off=0.003)
        if mo:
            v.fill(mo, "#5A2A2A")
            if ex.get('teeth'):
                mp = Polygon(mo).buffer(0)
                xs0, zs0, xs1, zs1 = mp.bounds
                for q in polys_of(mp.intersection(box(xs0, zs1 - (zs1 - zs0) * .32, xs1, zs1))):
                    v.fill(list(q.exterior.coords), "#FFFFFF")
            v.line(mo, R_DET, INK, cyc=True)
    else:
        for run in v.curve(HEAD, [(mz + ml, -.30), (mz + mc + .001, -.15), (mz + mc, -.01), (mz + mr, .14)], 0.003):
            v.line(run, R_PART * 1.15, mcol, taper=(True, True))
    if ex['sweat']:
        sw = v.patch(HEAD, [(1.86 + .016 * math.sin(a), -.55 + .04 * math.cos(a)) for a in [i * math.pi / 8 for i in range(16)]], off=0.01)
        if sw:
            v.fill(sw, "#CFEFFF")
            v.line(sw, R_DET, "#5C8FB0", cyc=True)
    for s in ears_front:
        e = ear(s)
        v.part(list(e.exterior.coords), M('skin'), k=0.3, dmax=0.01)
        c = e.centroid
        v.line([(c.x + .004, c.y + .018), (c.x - .006, c.y + .004), (c.x + .002, c.y - .012)], R_DET, PL['skin'][1])
        if key == 'victoria':   # anting kecil
            v.part(circ(c.x, c.y - .03, .008, .008, 10), M('trim'), k=.3, r=R_DET, sil=False, dmax=.004)

    # ---------- penutup kepala ----------
    brim = None
    if C.head in ('pony', 'slick'):
        for q in polys_of(top_poly):
            v.part(list(q.exterior.coords), M('hair'), k=0.2, dmax=0.02)
        if C.head == 'slick':     # disisir ke belakang + belahan samping
            for ph in (-1.1, -0.6, -0.15, 0.35, 0.8, 1.2):
                for run in v.curve(HAIRD, [(1.90, ph), (1.955, ph * .9), (1.99, ph * .55), (2.0, ph * .2)], 0.002):
                    v.line(run, R_DET, PL['hair'][1], taper=(True, True))
            for run in v.curve(HAIRD, [(1.905, .55), (1.97, .55), (2.0, .45)], 0.003):
                v.line(run, R_PART, PL['hair'][1], taper=(True, True))
        else:                     # poni menyamping (Victoria)
            fr = v.patch(HAIRD, [(2.0, -1.45), (2.0, 1.45), (1.93, 1.40), (1.87, 1.32), (1.825, 1.10), (1.845, .70), (1.87, .30), (1.895, -.15), (1.912, -.70), (1.94, -1.30)], off=0.004)
            if fr:
                v.g = 'hair_front'
                frp = Polygon(fr).buffer(0).intersection(top_poly.buffer(0.004))
                for q in polys_of(frp):
                    v.part(list(q.exterior.coords), M('hair'), k=0.3, dmax=0.012, sil=False, r=0.0001)
                v.line(fr[3:9], R_PART, INK, taper=(True, True))
                for ph0 in (-.6, -.1, .4, .85):
                    for run in v.curve(HAIRD, [(1.95, ph0 - .25), (1.90, ph0), (1.865, ph0 + .15)], 0.006):
                        v.line(run, R_HAIR, PL['hair'][2], taper=(True, True))
                v.g = 'head'
            else:   # dari samping: sapuan poni di garis rambut sisi yang terlihat
                v.g = 'hair_front'
                sd = -1 if v.nd(HAIRD, 1.90, -1.0) > 0 else 1
                pts, *_ = leaf(v.pr(HAIRD.pt(1.95, sd * 0.55, 0.006)), v.pr(HAIRD.pt(1.845, sd * 1.15, 0.006)), 0.034, sd * 0.008)
                v.part(pts, M('hair'), k=0.3, dmax=0.008, sil=False, r=R_DET)
                v.g = 'head'
    elif C.head == 'curly':
        for q in polys_of(top_poly):
            v.part(list(q.exterior.coords), M('hair'), k=0.2, dmax=0.02)
        for (zz, ph) in ((2.0, -.5), (1.98, .3), (1.95, -1.0), (1.955, .95), (2.02, -.05), (1.93, -.2), (1.925, .55)):
            for run in v.curve(CURLY, [(zz + .012 * math.sin(a), ph + .07 * math.cos(a)) for a in [i * math.pi / 5 for i in range(7)]], 0.002):
                v.line(run, R_DET, PL['hair'][1], taper=(True, True))
    else:   # topi kondektur: mahkota datar, pita emas, lencana, lidah
        v.part(list(top_poly.exterior.coords), M('cap'), k=0.2, dmax=0.02)
        CS = CAP if C.head == 'cap' else CAPN
        if C.head == 'conductor':
            bd = v.band(CAPN, 1.958, 1.930, -math.pi, math.pi, off=0.002, nz=3, nf=60)
            if bd:
                v.part(bd, M('metal'), k=0.3, dmax=0.006, sil=False, r=R_DET)
            bg = v.patch(CAPN, [(1.99 + .020 * math.sin(a), .15 * math.cos(a)) for a in [i * math.pi / 8 for i in range(16)]], off=0.004)
            if bg:
                v.part(bg, M('metal'), k=0.3, dmax=0.006, sil=False, r=R_DET)
        else:
            for ph in (-1.0, 1.0):
                for run in v.curve(CAP, [(lerp(2.045, 1.917, i / 8), ph * lerp(.15, 1.0, i / 8)) for i in range(9)], 0.002):
                    v.line(run, R_DET, taper=(True, False))
        bz_ = 1.915
        inner, outer = [], []
        for i in range(25):
            ph = lerp(-1.25, 1.25, i / 24)
            cx_, cy_, a_, b_ = CS.ell(bz_)
            inner.append((cx_ + a_ * math.sin(ph), cy_ + b_ * math.cos(ph), bz_))
            ext = (0.085 if C.head == 'cap' else 0.060) * math.cos(ph) ** 1.4
            outer.append((cx_ + (a_ + ext * .5) * math.sin(ph), cy_ + (b_ + ext) * math.cos(ph), bz_ - 0.012 - 0.018 * math.cos(ph)))
        bot = [(x, y, z - 0.016) for x, y, z in outer]
        quads = []
        for i in range(24):
            for A_, B_ in ((inner, outer), (outer, bot)):
                q = Polygon([v.pr(A_[i]), v.pr(A_[i + 1]), v.pr(B_[i + 1]), v.pr(B_[i])])
                quads.append(q.buffer(0.0008) if q.is_valid and q.area > 1e-8 else q.buffer(0))
        brim = unary_union(quads).buffer(-0.0006)
        for q in polys_of(brim):
            v.part(list(q.exterior.coords), M('cap'), k=0.3, dmax=0.012)

    # ---------- kerah depan ----------
    v.g = 'collar_front'
    if C.top == 'flight':
        for s, fa, fb in [(+1, 0.08, math.pi * .62), (-1, -math.pi * .62, -0.08)]:
            bd = v.band(Surf(SHCOL.s, grow=0.008), 1.60, 1.50, fa, fb, off=0.002, nz=8, nf=20)
            if bd:
                v.part(bd, M('suit'), k=0.25, dmax=0.012)
        for run in v.curve(Surf(SHCOL.s, grow=0.008), [(1.598, lerp(-1.8, 1.8, i / 16)) for i in range(17)], 0.003):
            v.line(run, R_DET, PL['trim'][0])
    else:
        cm = M('shirt')
        for s, fa, fb in [(+1, lambda z: 0.25 + 0.55 * (1.585 - z) / .095, math.pi * .62), (-1, -math.pi * .62, lambda z: -(0.25 + 0.55 * (1.585 - z) / .095))]:
            bd = v.band(SHCOL, 1.585, 1.49, fa, fb, off=0.002, nz=8, nf=20)
            if bd:
                v.part(bd, cm, k=0.25, dmax=0.012)
    if not head_only:
        if not far_left:
            arm(+1)
        arm(-1)

    # ---------- rambut depan ----------
    v.g = 'hair_front'
    if C.head in ('conductor', 'cap'):    # poni pendek di bawah lidah topi
        top_ = [(1.917, lerp(-1.05, 1.05, i / 10)) for i in range(11)]
        zz_ = [(1.858, .80), (1.870, .50), (1.852, .20), (1.868, -.10), (1.850, -.42), (1.866, -.75), (1.856, -.98)]
        fr = v.patch(HEAD, top_ + zz_, off=0.007)
        if fr:
            v.part(fr, M('hair'), k=0.3, dmax=0.01, sil=False, r=R_PART, clip=head_poly.buffer(0.012).difference(top_poly.union(brim)))
        for s in (1, -1):    # jumput pelipis (seperti Oliver), terlihat dari samping
            b3 = HAIRS.pt(1.915, s * 1.75, 0.003)
            if v.nd(HAIRS, 1.85, s * 1.75) > -0.1:
                pts, *_ = leaf(v.pr(b3), v.pr((b3[0] + s * .01, b3[1] - .01, 1.79)), 0.045, -s * 0.006)
                v.part(pts, M('hair'), k=0.3, dmax=0.008, sil=False)
    elif C.head == 'pony':        # poni sudah digambar di grup hair_front (di atas)
        pass
    elif C.head == 'slick':   # gelombang sisir di atas dahi
        pts, *_ = leaf(v.pr(HAIRD.pt(1.925, -.60, 0.006)), v.pr(HAIRD.pt(1.992, .45, 0.006)), 0.026, -0.014)
        v.part(pts, M('hair'), k=0.3, dmax=0.008, sil=False, r=R_DET)
    else:                          # bando teal melengkung dari telinga ke telinga, lewat ubun-ubun
        n_ = 24
        crest = []
        for i in range(n_ + 1):
            t = lerp(-1.0, 1.0, i / n_)
            crest.append((1.875 + 0.15 * math.cos(t * math.pi / 2) ** 0.8, t * 1.62))
        hb_ = v.patch(CURLY, crest + [(z - .030, ph) for z, ph in crest[::-1]], off=0.004)
        if not hb_:   # dari samping: separuh yang terlihat saja
            sd = -1 if v.nd(CURLY, 1.90, -1.0) > 0 else 1
            half = [c for c in crest if c[1] * sd >= -0.05]
            hb_ = v.patch(CURLY, half + [(z - .030, ph) for z, ph in half[::-1]], off=0.004)
        if hb_:
            v.part(hb_, M('band_h'), k=0.3, dmax=0.006, sil=False, r=R_DET)

    v.outline()
    return og.finish_rim(v)



def rig_export(key, out, th=40):
    C = CAST[key]
    B_ = body(C)
    SH, EL, WR, HX = B_['SH'], B_['EL'], B_['WR'], B_['HX']
    v = draw_char(key, 'rig', th, per_group=True)
    pr = v.pr
    piv = {'hips': pr((0, 0, 0.95)), 'torso': pr((0, 0, 1.0)), 'coat_back': pr((0, -0.04, 1.47)),
           'coat_front': pr((0, 0.02, 1.47)), 'collar_back': pr((0, 0, 1.52)), 'collar_front': pr((0, 0, 1.52)),
           'head': pr((0, 0, 1.6)), 'hair_back': pr((0, -0.10, 1.94) if C.head == 'pony' else (0, -0.06, 1.86)),
           'hair_front': pr((0, 0.08, 1.885)), 'scarf_tail': pr((0, 0.05, 1.51))}
    for s_, X in ((1, 'L'), (-1, 'R')):
        piv[f'arm_{X}_up'] = pr((s_ * SH[0], SH[1], SH[2]))
        piv[f'arm_{X}_fore'] = pr((s_ * EL[0], EL[1], EL[2]))
        piv[f'arm_{X}_hand'] = pr((s_ * WR[0], WR[1], WR[2]))
        piv[f'leg_{X}_thigh'] = pr((s_ * HX, 0, .90))
        piv[f'leg_{X}_shin'] = pr((s_ * HX, .004, .52))
        piv[f'leg_{X}_foot'] = pr((s_ * (HX - .002), 0, .10))
    order = []
    for op in v.ops:
        if op['g'] not in order:
            order.append(op['g'])
    miss = set(piv) - set(order)
    if miss:
        raise SystemExit(f'{key}: grup tanpa gambar: {sorted(miss)}')
    json.dump({'character': C.name, 'th': th, 'pivots': {k: [round(a, 5), round(b, 5)] for k, (a, b) in piv.items()},
               'order': order, 'ops': v.ops}, open(out, 'w', encoding='utf-8', newline='\n'))
    print(key, 'rig', th, len(order), 'grup', len(v.ops), 'ops')


def sheet(key, out):
    views = [draw_char(key, "depan", 0), draw_char(key, "tiga_perempat", 40), draw_char(key, "samping", 90)]
    json.dump({'units': 'karakter (Oliver tinggi 2.0)', 'character': CAST[key].name,
               'views': [{'name': v.name, 'th': math.degrees(v.th), 'ops': v.ops} for v in views]}, open(out, 'w', encoding='utf-8', newline='\n'))
    print(key, [len(v.ops) for v in views], 'ops')


def expr_sheet(key, out):
    views = [draw_char(key, k, 25, expr=k, head_only=True) for k in EXPR[key]]
    keep = lambda o: o['g'] in ('head', 'hair_front', 'hair_back')  # noqa: E731
    low = lambda o: dict(o, pts=[[x, round(z - 1.2, 5)] for x, z in o['pts']])  # noqa: E731
    json.dump({'units': 'karakter', 'views': [{'name': v.name, 'th': 25, 'ops': [low(o) for o in v.ops if keep(o)]} for v in views]},
              open(out, 'w', encoding='utf-8', newline='\n'))
    print(key, 'ekspresi', list(EXPR[key]))


def bodytypes(out, th=0):
    views = []
    for label, bt in BODY_TYPES.items():
        C = NS(**dict(CAST_UJI, **bt))
        views.append(draw_char('uji', label, th, C=C))
    json.dump({'units': 'karakter', 'views': [{'name': v.name, 'th': th, 'ops': v.ops} for v in views]}, open(out, 'w', encoding='utf-8', newline='\n'))
    print('tipe badan', list(BODY_TYPES))


def lineup(out, th=0):
    views = [og.draw_view('OLIVER', th)] + [draw_char(k, CAST[k].name, th) for k in CAST]
    json.dump({'units': 'karakter', 'views': [{'name': v.name, 'th': th, 'ops': v.ops} for v in views]}, open(out, 'w', encoding='utf-8', newline='\n'))
    print('lineup', [v.name for v in views])


if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'bodytypes':
        bodytypes(sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 0)
    elif mode == 'lineup':
        lineup(sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 0)
    elif mode == 'rig':
        rig_export(sys.argv[2], sys.argv[3], float(sys.argv[4]) if len(sys.argv) > 4 else 40)
    elif mode == 'expr':
        expr_sheet(sys.argv[2], sys.argv[3])
    else:
        sheet(sys.argv[2], sys.argv[3])
