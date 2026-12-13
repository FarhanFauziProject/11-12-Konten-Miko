"""G04 — Oliver (FortuneFolly DEBT). REVISI KETERBACAAN 2026-12-13 (disetujui arahnya oleh Farhan): kepala 1.5x (warp di View.pr),
leher -0.035, topi +0.037, mata 1.5x tinggi/1.25x lebar, alis lebih tebal & tidak tertutup topi, mulut lebar, ekspresi diperkuat,
jas pendek (keliman 0.70), tangan lebih besar, mata profil diskalakan. Asal perubahan tercatat di work/test_readable/make_variant.py. Geometri karakter dalam kode, gaya L00 (garis, 3 tone, cahaya kiri atas).
Memakai mesin proyeksi L01 (`char_geo.py`: Surf, View, part/line/fill, shading shapely) lewat impor; file L01 tidak diubah.
Palet Oliver baru (L00 mengunci palet karakter tes, bukan palet tokoh DEBT); aturan tone L00 tetap: bayangan ±35% lebih gelap
dengan hue digeser ke ungu, highlight tajam.

python oliver_geo.py sheet out.json           -> 3 sudut (depan/3/4/samping) untuk lembar desain
python oliver_geo.py rig out.json [th]        -> ekspor rig cutout 22 grup (nama tulang sama dengan L03 rig_anim.py)
python oliver_geo.py expr out.json            -> 7 ekspresi wajah (kepala 3/4), referensi L04
Satuan karakter: telapak z=0, tinggi ±2.0 (tinggi rig_anim S=3.6 tidak berubah).
"""
import math, json, sys, os
from pathlib import Path

ENGINE = Path(__file__).resolve().parents[3] / 'L01_character_design'
sys.path.insert(0, str(ENGINE))
import char_geo as cg  # noqa: E402  (mesin L01, hanya dibaca)
from char_geo import Surf, View, bez, leaf, polys_of, lerp, INK, R_OUT, R_PART, R_DET, R_HAIR  # noqa: E402
from shapely.geometry import Polygon, box  # noqa: E402
from shapely.affinity import translate  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

# ---------------- palet Oliver (dasar, bayangan, highlight) ----------------
PAL = {
    'o_skin': ("#EBC6A6", "#C4917A", "#F8E2CE"),
    'o_hair': ("#4A3328", "#2C1E22", "#7A5A48"),
    'o_cap': ("#3E4B5E", "#272F42", "#61718A"),
    'o_coat': ("#7D8E95", "#56606F", "#A9B8BE"),
    'o_coat_in': ("#5F6E76", "#414A5A", None),
    'o_shirt': ("#DCE1E6", "#A8ADBD", "#F5F7F9"),
    'o_pants': ("#2F3546", "#1E2231", "#4B536A"),
    'o_shoe': ("#3B302C", "#241D1D", "#5C4C46"),
    'o_belt': ("#2A2422", "#171214", None),
    'o_lany': ("#2E7E86", "#1D5562", None),
    'o_card': ("#F3F2EC", "#C6C3CC", None),
    'o_band': ("#1D2431", "#11151F", "#3A4558"),
    'o_screen': ("#5FE3CC", "#2FA59C", "#D9FFF7"),
    'o_metal': ("#BAB7C2", "#77748A", "#FFFFFF"),
    'o_tag': ("#F3F2EC", "#C6C3CC", None),
    'o_eye': ("#6A4631", "#3B2418", None),
}
cg.P.update(PAL)  # hanya di memori; file L01 tidak berubah

# ===== TES KETERBACAAN: kepala diperbesar 1.5x di sekitar leher (warp 3D sebelum proyeksi) =====
HS, NZ = 1.5, 1.60
NECK_DROP = 0.035   # leher dipendekkan
ESP = 1.25
_View = View


class View(_View):
    def pr(self, p):
        x, y, z = p
        t = min(1.0, max(0.0, (z - 1.54) / 0.10))
        t = t * t * (3 - 2 * t)
        s = 1 + (HS - 1) * t
        return _View.pr(self, (x * s, y * s, NZ + (z - NZ) * s - NECK_DROP * t))

    # ===== REVISI 3 (2026-12-13, gaya C dikunci Farhan): cel shade lebar + rim light senja =====
    # Bayangan bentuk = poligon dikurangi salinannya yang digeser ke arah lampu; rim = irisan tipis di sisi lampu,
    # dipotong ke siluet luar (lihat finish_rim). Arah lampu bisa diganti per lokasi: env OLIVER_LIGHT="lx,lz".
    def part(self, pts, mat, k=0.2, hl=True, r=cg.R_PART, clip=None, sil=True, cast=None, dmax=0.03):
        if not pts or len(pts) < 3:
            return None
        g = Polygon(pts).buffer(0)
        if clip is not None:
            g = g.intersection(clip)
        out = []
        self._pid = getattr(self, '_pid', 0) + 1
        lx, lz = LIGHT
        for poly in polys_of(g):
            if poly.area < 1e-6:
                continue
            base, sh, hi = cg.P[mat]
            i0 = len(self.ops)
            self.fill(list(poly.exterior.coords), base)
            x0, z0, x1, z1 = poly.bounds
            d = max(0.008, min(SHD_D * (dmax / 0.03) ** 0.5, SHD_K * min(x1 - x0, z1 - z0)))
            shade = poly.difference(translate(poly, lx * d, lz * d))
            if cast is not None:
                shade = shade.union(poly.intersection(cast))
            for q in polys_of(shade):
                if q.area > 2e-7:
                    self.fill(list(q.exterior.coords), sh)
            rw = min(RIM_W, 0.3 * min(x1 - x0, z1 - z0))
            rim = poly.difference(translate(poly, -lx * rw, -lz * rw))
            rc = _mix(hi or base, RIM_COL, RIM_MIX)
            for q in polys_of(rim):
                if q.area > 2e-7:
                    self.fill(list(q.exterior.coords), rc)
                    self.ops[-1]['_rim'] = rw
            self.line(list(poly.exterior.coords), r, INK, cyc=True)
            for op in self.ops[i0:]:
                op['_pid'] = self._pid
            if sil:
                self.sil.append(poly)
                self.gsil.setdefault(self.g, []).append(poly)
            out.append(poly)
        return unary_union(out) if out else None


LIGHT = tuple(float(a) for a in os.environ.get('OLIVER_LIGHT', '0.85,0.55').split(','))
LIGHT = (LIGHT[0] / math.hypot(*LIGHT), LIGHT[1] / math.hypot(*LIGHT))
SHD_D, SHD_K = 0.24, 0.7          # lebar bayangan bentuk (satuan karakter), batas relatif ukuran bagian
RIM_W, RIM_COL, RIM_MIX = 0.04, "#FFB46A", 0.9   # rim senja


def _mix(c1, c2, t):
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return '#%02X%02X%02X' % tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def finish_rim(v, gap=0.004):
    """Rim hanya di siluet luar: bagian rim dibuang bila tepat di luar tepinya (ke arah lampu) ada bagian lain."""
    lx, lz = LIGHT
    fills = [(op.get('_pid'), Polygon(op['pts']).buffer(0)) for op in v.ops if op['t'] == 'fill' and len(op['pts']) >= 3]
    new = []
    for op in v.ops:
        if op.get('_rim'):
            pid, s_ = op['_pid'], op['_rim'] + gap
            rim = Polygon(op['pts']).buffer(0)
            out = translate(rim, lx * s_, lz * s_)
            others = unary_union([p for q, p in fills if q != pid and p.is_valid and p.intersects(out)])
            g = rim.difference(translate(out.intersection(others), -lx * s_, -lz * s_).buffer(gap)) if not others.is_empty else rim
            for q in polys_of(g):
                if q.area > 2e-7:
                    new.append({'t': 'fill', 'pts': [[round(x, 5), round(z, 5)] for x, z in q.exterior.coords],
                                'col': op['col'], 'g': op['g']})
            continue
        new.append({k: val for k, val in op.items() if not k.startswith('_')})
    v.ops = new
    return v


BROW = "#3A2820"
PEN = "#2F5FA8"

# ================= DEFINISI OLIVER (z, cx, cy, a, b) =================
HEAD = Surf([(1.975, 0, -.004, .040, .045), (1.96, 0, -.004, .076, .084), (1.93, 0, -.004, .101, .111),
             (1.885, 0, -.002, .112, .122), (1.82, 0, 0, .113, .124), (1.77, 0, .004, .106, .120),
             (1.725, 0, .010, .092, .110), (1.69, 0, .016, .073, .094), (1.672, 0, .022, .049, .074),
             (1.660, 0, .026, .020, .045)])
CAP = Surf([(2.049, 0, -.006, .030, .034), (2.042, 0, -.006, .075, .082), (2.017, 0, -.006, .110, .121),
            (1.977, 0, -.004, .121, .133), (1.927, 0, -.004, .123, .135), (1.912, 0, -.004, .123, .135)])
HAIRS = Surf([(1.95, 0, -.006, .118, .129), (1.93, 0, -.006, .118, .129), (1.86, 0, -.004, .118, .129), (1.80, 0, -.002, .114, .125),
              (1.74, 0, -.004, .098, .110)])
NECK = Surf([(1.70, 0, -.010, .043, .046), (1.50, 0, -.010, .050, .052)])
SHCOL = Surf([(1.585, 0, -.004, .066, .066), (1.53, 0, -.006, .080, .078), (1.49, 0, -.008, .120, .095)])
TORSO = Surf([(1.52, 0, -.004, .060, .056), (1.48, 0, .010, .176, .098), (1.40, 0, .010, .172, .106),
              (1.28, 0, .006, .158, .104), (1.14, 0, .002, .146, .096), (1.04, 0, 0, .148, .094),
              (0.93, 0, 0, .160, .096)])
BELT = Surf([(1.032, 0, .002, .152, .098), (0.995, 0, .002, .155, .099)])
PELVIS = Surf([(1.05, 0, 0, .150, .090), (0.95, 0, 0, .162, .094), (0.87, 0, 0, .155, .089)])
LEG = [(0.95, 0, 0, .085, .088), (0.80, 0, 0, .078, .083), (0.60, 0, .004, .066, .070),
       (0.40, 0, .006, .061, .065), (0.20, 0, .006, .059, .063), (0.10, 0, .006, .060, .064)]
SHOE = [(0.155, 0, .006, .061, .066), (0.10, 0, .010, .062, .070), (0.06, 0, .014, .063, .072)]
COAT = Surf([(1.50, 0, .004, .198, .118), (1.40, 0, .004, .192, .122), (1.20, 0, -.002, .180, .118),
             (1.02, 0, -.006, .190, .122), (0.80, 0, -.010, .212, .134), (0.50, 0, -.014, .238, .150)])
SH, EL, WR = (.190, .012, 1.462), (.236, -.010, 1.20), (.246, .022, .965)   # bahu sedikit ke depan (bahu masuk)


def coat_open(z):
    pts = [(1.50, .46), (1.32, .34), (1.05, .30), (0.75, .34), (0.50, .40)]
    for (z0, a0), (z1, a1) in zip(pts, pts[1:]):
        if z1 <= z <= z0:
            return lerp(a0, a1, (z0 - z) / (z0 - z1))
    return pts[0][1] if z > pts[0][0] else pts[-1][1]


def hem_mask():
    pts = [(-0.7, 3.0), (-0.7, 0.72)]
    for i in range(41):
        x = lerp(-0.6, 0.6, i / 40)
        pts.append((x, 0.705 - 0.012 * math.cos(x * 4.0)))
    pts += [(0.7, 0.72), (0.7, 3.0)]
    return Polygon(pts).buffer(0)


NEUTRAL = dict(brow_in=0.0, brow_out=0.0, brow_knit=0.0, lid=0.18, low=0.0, look=(0.0, 0.0),
               mouth=(0.0, 0.0, 0.0), open=0.0, teeth=False, sweat=False, blush=False)
EXPR = {
    'neutral': {},
    'skeptical': dict(brow_in=-.004, brow_out=.006, lid=.38, look=(.05, 0), mouth=(.002, -.001, -.004)),
    'embarrassed': dict(brow_in=.010, brow_out=-.004, lid=.30, look=(-.07, -.008), mouth=(-.002, .002, .003), blush=True),
    'frightened': dict(brow_in=.013, brow_out=.011, lid=-.10, look=(0, .002), mouth=(0, -.004, 0), open=.016),
    'restrained_smile': dict(brow_in=.002, lid=.30, mouth=(.004, .000, .007)),
    'determined': dict(brow_in=-.010, brow_out=.004, brow_knit=.015, lid=.30, mouth=(-.002, .000, -.002)),
    'exhausted': dict(brow_in=.006, brow_out=-.010, lid=.55, low=.004, look=(0, -.006), mouth=(-.004, -.003, -.005), open=.004, sweat=True),
}


# ================= MENGGAMBAR SATU SUDUT =================
def draw_view(name, th, per_group=False, expr=None, band=True, head_only=False):
    ex = dict(NEUTRAL)
    ex.update(EXPR.get(expr, {}) if isinstance(expr, str) else (expr or {}))
    AMP = 3.0   # penguat ekspresi (alis & mulut) agar terbaca di ukuran layar
    for k_ in ('brow_in', 'brow_out', 'brow_knit'):
        ex[k_] = ex[k_] * 1.7
    ex['mouth'] = tuple(m * AMP for m in ex['mouth'])
    ex['open'] = ex['open'] * 1.7
    v = View(name, th)
    v.per_group = per_group
    far_left = v.sn > 0.15
    mask = hem_mask()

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

    # ---------- lengan ----------
    def arm(s):
        X = 'L' if s > 0 else 'R'
        sh, el, wr = (s * SH[0], SH[1], SH[2]), (s * EL[0], EL[1], EL[2]), (s * WR[0], WR[1], WR[2])
        p_sh, p_el, p_wr = v.pr(sh), v.pr(el), v.pr(wr)
        # tangan (kulit, telanjang)
        v.g = f'arm_{X}_hand'
        hd = (p_wr[0] - p_el[0], p_wr[1] - p_el[1])
        Lh = math.hypot(*hd)
        ux, uz = hd[0] / Lh, hd[1] / Lh
        px, pz = -uz, ux
        hw = 0.056 * (0.8 + 0.2 * abs(v.sn))

        def H(u, w):
            u *= 1.65
            return (p_wr[0] + ux * u + px * w, p_wr[1] + uz * u + pz * w)
        thumb_side = 1 if (v.pr((0, 1, 0))[0] - v.pr((0, 0, 0))[0]) * s >= 0 else -1
        hand = [H(-0.005, -hw * .9), H(-0.005, hw * .9), H(0.05, hw * 1.05), H(0.095, hw * 0.95), H(0.115, hw * 0.4),
                H(0.118, -hw * 0.3), H(0.105, -hw * 0.95), H(0.05, -hw * 1.08)]
        thumb = [H(0.012, thumb_side * hw * 0.85), H(0.04, thumb_side * hw * 1.5), H(0.068, thumb_side * hw * 1.3), H(0.05, thumb_side * hw * 0.75)]
        v.part(hand, 'o_skin', k=0.25, dmax=0.012)
        for f in (-0.4, 0.05, 0.5):
            v.line([H(0.08, hw * f), H(0.108, hw * f * 0.95)], R_DET, PAL['o_skin'][1])
        v.part(thumb, 'o_skin', k=0.25, dmax=0.01)
        # lengan atas + bawah (lengan jas kerja)
        v.g = f'arm_{X}_up'
        up, (upx, upz), _ = caps(p_sh, p_el, .054, .048)
        v.part(up, 'o_coat', k=0.22, dmax=0.022)
        v.g = f'arm_{X}_fore'
        fo, (fpx, fpz), _ = caps(p_el, p_wr, .048, .044)
        v.part(fo, 'o_coat', k=0.22, dmax=0.022)
        c0, c1 = at(p_el, p_wr, 0.82), at(p_el, p_wr, 0.98)
        cuff = [(c0[0] + fpx * .050, c0[1] + fpz * .050), (c1[0] + fpx * .049, c1[1] + fpz * .049),
                (c1[0] - fpx * .049, c1[1] - fpz * .049), (c0[0] - fpx * .050, c0[1] - fpz * .050)]
        v.part(cuff, 'o_coat', k=0.35, dmax=0.01)
        # lipatan siku
        m = at(p_el, p_wr, 0.12)
        v.line([(m[0] + fpx * .03, m[1] + fpz * .03 + .01), (m[0] + fpx * .0, m[1] + fpz * .0 - .004)], R_DET, taper=(True, True))
        if s > 0 and band:  # gelang daya di pergelangan kiri (mulai S02)
            b0, b1 = at(p_el, p_wr, 0.985), at(p_el, p_wr, 1.10)
            bp = [(b0[0] + fpx * .047, b0[1] + fpz * .047), (b1[0] + fpx * .046, b1[1] + fpz * .046),
                  (b1[0] - fpx * .046, b1[1] - fpz * .046), (b0[0] - fpx * .047, b0[1] - fpz * .047)]
            v.g = f'arm_{X}_hand'
            v.part(bp, 'o_band', k=0.3, dmax=0.008)
            cen = at(b0, b1, 0.5)
            face = 0.012 if v.sn > 0.3 else 0.0
            cx, cz = cen[0] + fpx * face, cen[1] + fpz * face
            scr = [(cx - .022, cz - .016), (cx + .022, cz - .016), (cx + .022, cz + .016), (cx - .022, cz + .016)]
            v.part(scr, 'o_screen', k=0.3, dmax=0.006, r=R_DET, sil=False)

    # ---------- rambut belakang (tengkuk, di bawah topi) ----------
    v.g = 'hair_back'
    hb = v.band(HAIRS, 1.918, 1.745, lambda z: 1.75, lambda z: 2 * math.pi - 1.75, off=0.002, nz=10, nf=30)
    if not head_only:
        pass
    if hb:
        v.part(hb, 'o_hair', k=0.25, dmax=0.015)
    # jumput tengkuk bergerigi
    for ph in (2.45, 2.85, 3.25, 3.65):
        b3 = HAIRS.pt(1.77, ph, 0.002)
        t3 = (b3[0] * 1.02, b3[1] * 1.04, 1.725)
        if v.nd(HAIRS, 1.77, ph) < -0.2:
            pts, *_ = leaf(v.pr(b3), v.pr(t3), 0.05, 0.004)
            v.part(pts, 'o_hair', k=0.3, dmax=0.01)

    if not head_only:
        if far_left:
            arm(+1)
        # ---------- latar jas (sisi dalam) ----------
        v.g = 'coat_back'
        back_mat = 'o_coat_in' if v.c > 0.5 else 'o_coat'
        v.part(v.silhouette(COAT, 1.50, 0.68), back_mat, k=0.08, hl=False, clip=mask, dmax=0.03)

        # ---------- panggul + kaki ----------
        v.g = 'hips'
        v.part(v.silhouette(PELVIS), 'o_pants', k=0.15, dmax=0.02)
        legs = sorted([(+1, v.dp((.082, 0, .5))), (-1, v.dp((-.082, 0, .5)))], key=lambda r: r[1])
        for s, _ in legs:
            X = 'L' if s > 0 else 'R'
            LG = Surf(LEG, dx=s * .082)
            SHS = Surf(SHOE, dx=s * .082)
            v.g = f'leg_{X}_thigh' if per_group else 'hips'
            v.part(v.silhouette(LG, 0.95, 0.50 if per_group else 0.10), 'o_pants', k=0.25, dmax=0.025)
            for run in v.curve(LG, [(lerp(.92, .55, i / 8), 0.02 * math.sin(i)) for i in range(9)], 0.002):
                v.line(run, R_DET, PAL['o_pants'][2], taper=(True, True))
            for run in v.curve(LG, [(lerp(.90, .70, i / 6), s * 0.75 + 0.04 * math.sin(i)) for i in range(7)], 0.002):
                v.line(run, R_DET, taper=(True, True))
            # sepatu kerja (rendah)
            v.g = f'leg_{X}_foot' if per_group else 'hips'
            foot3 = []
            for (yy, zz, ww) in [(-.062, .0, .05), (-.066, .07, .052), (-.02, .095, .056), (.06, .075, .055), (.13, .045, .05), (.165, .018, .046), (.163, .0, .046)]:
                for sx in (-1, 1):
                    foot3.append(v.pr((s * .080 + sx * ww, yy + .005, zz)))
            foot = Polygon(foot3).convex_hull
            v.part(list(foot.exterior.coords), 'o_shoe', k=0.25, dmax=0.02)
            sole = foot.intersection(box(-5, -1, 5, 0.020))
            for q in polys_of(sole):
                v.part(list(q.exterior.coords), 'o_shoe', k=0.2, hl=False, dmax=0.006, r=R_DET)
            for run in v.curve(SHS, [(.09, lerp(-.5, .5, i / 6)) for i in range(7)], 0.004):
                v.line(run, R_DET, PAL['o_metal'][1])
            # tulang kering: celana bawah (menutup sendi lutut)
            v.g = f'leg_{X}_shin' if per_group else 'hips'
            if per_group:
                v.part(v.silhouette(LG, 0.58, 0.10), 'o_pants', k=0.25, dmax=0.025)
            for run in v.curve(LG, [(lerp(.45, .14, i / 6), 0.02 * math.sin(i)) for i in range(7)], 0.002):
                v.line(run, R_DET, PAL['o_pants'][2], taper=(True, True))
            # lipatan ujung celana di atas sepatu
            for run in v.curve(LG, [(.13 + .01 * math.sin(i * 1.3), lerp(-1.4, 1.4, i / 10)) for i in range(11)], 0.003):
                v.line(run, R_DET, taper=(True, True))

        # ---------- badan: kemeja, sabuk, ring kunci ----------
        v.g = 'torso'
        v.part(v.silhouette(TORSO, 1.52, 0.95), 'o_shirt', k=0.15, dmax=0.02)
        # kancing kemeja + kantong dada
        for run in v.curve(TORSO, [(lerp(1.48, 1.05, i / 8), 0.0) for i in range(9)], 0.002):
            v.line(run, R_DET, PAL['o_shirt'][1])
        for zz in (1.42, 1.32, 1.22, 1.12):
            bt = v.patch(TORSO, [(zz + .007 * math.sin(a), .045 * math.cos(a)) for a in [i * math.pi / 6 for i in range(12)]], off=0.004)
            if bt:
                v.fill(bt, PAL['o_shirt'][1])
        v.part(v.silhouette(BELT), 'o_belt', k=0.3, dmax=0.01)
        bk = v.patch(BELT, [(1.03, -.12), (1.03, .12), (.997, .12), (.997, -.12)], off=0.005)
        if bk:
            v.part(bk, 'o_metal', k=0.3, sil=False)
        # ring 40 kunci di pinggul kanan (S07)
        kr = v.patch(BELT, [(.99 + .016 * math.sin(a), -.21 + .09 * math.cos(a)) for a in [i * math.pi / 8 for i in range(16)]], off=0.012)
        if kr:
            v.line(kr, R_DET * 1.2, PAL['o_metal'][0], cyc=True)
            cx_ = sum(p[0] for p in kr) / len(kr); cz_ = sum(p[1] for p in kr) / len(kr)
            for i in range(7):
                a = -2.2 + i * 0.28
                kx, kz = cx_ + .016 * math.cos(a), cz_ - .012 + .014 * math.sin(a)
                ln = .038 + .006 * (i % 3)
                key = [(kx - .005, kz), (kx + .005, kz), (kx + .004 + math.cos(a) * .006, kz - ln), (kx - .004 + math.cos(a) * .006, kz - ln)]
                v.part(key, 'o_metal', k=.3, r=R_DET, sil=False, dmax=0.004)

        # ---------- tali ID (lanyard, gerak sekunder) ----------
        v.g = 'scarf_tail'
        straps = []
        for s in (1, -1):
            pts = [(lerp(1.51, 1.345, i / 8), s * lerp(.62, .10, i / 8)) for i in range(9)]
            for run in v.curve(TORSO, pts, 0.008):
                straps.append(run)
                v.line(run, R_PART * 1.25, PAL['o_lany'][0])
        cd = v.patch(TORSO, [(1.345, -.19), (1.345, .19), (1.235, .19), (1.235, -.19)], off=0.016)
        if cd:
            v.part(cd, 'o_card', k=0.25, dmax=0.008, r=R_DET)
            xs = [p[0] for p in cd]; zs = [p[1] for p in cd]
            x0, x1, z0, z1 = min(xs), max(xs), min(zs), max(zs)
            v.fill([(x0 + .006, z1 - .012), (lerp(x0, x1, .45), z1 - .012), (lerp(x0, x1, .45), z0 + .018), (x0 + .006, z0 + .018)], PAL['o_lany'][1])
            for k_ in range(3):
                zz = lerp(z1 - .02, z0 + .02, k_ / 2)
                v.line([(lerp(x0, x1, .55), zz), (x1 - .008, zz)], R_DET * .7, PAL['o_card'][1])
            clip_ = v.patch(TORSO, [(1.365, -.05), (1.365, .05), (1.338, .05), (1.338, -.05)], off=0.018)
            if clip_:
                v.part(clip_, 'o_metal', k=.3, r=R_DET, sil=False)

        # ---------- panel depan jas kerja ----------
        v.g = 'coat_front'
        panels = [(+1, lambda z: coat_open(z), lambda z: math.pi), (-1, lambda z: -math.pi, lambda z: -coat_open(z))]
        panels.sort(key=lambda r: v.dp((r[0] * .2, 0.05, 1.0)))
        for s, fa, fb in panels:
            bd = v.band(COAT, 1.50, 0.68, fa, fb, off=0.003, nz=24, nf=40)
            if bd:
                v.part(bd, 'o_coat', k=0.10, dmax=0.03, clip=mask)
                # kerah balik jas (sewarna, garis lipat)
                lp = v.band(COAT, 1.50, 1.30, (lambda z: coat_open(z)) if s > 0 else (lambda z: -coat_open(z) - 0.30 * (z - 1.30) / .20),
                            (lambda z: coat_open(z) + 0.30 * (z - 1.30) / .20) if s > 0 else (lambda z: -coat_open(z)), off=0.006, nz=8, nf=10)
                if lp:
                    v.part(lp, 'o_coat', k=0.35, dmax=0.012, sil=False)
                # kantong samping
                pk = v.patch(COAT, [(.92, s * 1.0), (.92, s * 1.55), (.76, s * 1.55), (.76, s * 1.0)], off=0.006)
                if pk:
                    v.part(pk, 'o_coat', k=0.3, dmax=0.01, sil=False)
                    v.line(pk[:2], R_PART)
                # kantong dada + pulpen (kiri karakter) ; papan nama (kanan karakter)
                if s > 0:
                    cp = v.patch(COAT, [(1.37, .62), (1.37, .98), (1.27, .98), (1.27, .62)], off=0.006)
                    if cp:
                        v.part(cp, 'o_coat', k=0.3, dmax=0.008, sil=False)
                        pen = v.patch(COAT, [(1.405, .70), (1.405, .74), (1.36, .74), (1.36, .70)], off=0.009)
                        if pen:
                            v.fill(pen, PEN)
                            v.line(pen, R_DET * .8, INK, cyc=True)
                else:
                    tg = v.patch(COAT, [(1.36, -.62), (1.36, -.98), (1.325, -.98), (1.325, -.62)], off=0.006)
                    if tg:
                        v.part(tg, 'o_tag', k=0.25, dmax=0.006, r=R_DET, sil=False)
                # kancing jas
                for zz in (1.18, 1.0, 0.82):
                    ph = s * (coat_open(zz) + 0.07)
                    bt = v.patch(COAT, [(zz + .008 * math.sin(a), ph + .04 * math.cos(a)) for a in [i * math.pi / 6 for i in range(12)]], off=0.006)
                    if bt:
                        v.fill(bt, PAL['o_coat'][1])
                # lipatan kain
                for ph0 in (0.7, 1.3):
                    for run in v.curve(COAT, [(lerp(1.0, 0.76, i / 8), s * (ph0 + coat_open(lerp(1.0, .76, i / 8))) + 0.03 * math.sin(i)) for i in range(9)], 0.004):
                        v.line(run, R_DET, taper=(True, True))

    # ---------- kerah kemeja (belakang) + leher + kepala ----------
    v.g = 'collar_back'
    v.part(v.silhouette(SHCOL, 1.585, 1.50), 'o_shirt', k=0.15, dmax=0.012)
    head_poly = Polygon(v.silhouette(HEAD, n=30)).buffer(0)
    v.g = 'head'
    v.part(v.silhouette(NECK), 'o_skin', k=0.25, dmax=0.012, cast=translate(head_poly, 0.0, -0.03))

    def ear(s):
        a = HEAD.ell(1.79)[2]
        pts = []
        for (yy, zz, bulge) in [(.012, 1.825, .004), (-.012, 1.827, .014), (-.028, 1.81, .02), (-.03, 1.785, .02),
                                (-.02, 1.76, .014), (.004, 1.748, .006), (.01, 1.765, .002)]:
            pts.append(v.pr((s * (a - .004 + bulge), yy, zz)))
        return Polygon(pts).convex_hull
    ears_front = []
    for s in (1, -1):
        nde = -s * v.sn
        if nde > 0.3:
            ears_front.append(s)
        elif nde > -0.35:
            v.part(list(ear(s).exterior.coords), 'o_skin', k=0.3, dmax=0.01)
    cap_poly = Polygon(v.silhouette(CAP, 2.049, 1.912, n=24)).buffer(0)
    v.part(list(head_poly.exterior.coords), 'o_skin', k=0.12, dmax=0.018, cast=translate(cap_poly, 0.006, -0.028))
    # revisi 2: rambut belakang di PERMUKAAN kepala (dulu hanya di belakang kepala: dari samping tampak botak, dari 3/4
    # tampak menempel di luar kepala); mulai tepat di bawah topi
    hbh = v.band(HEAD, 1.916, 1.765, lambda z: 1.85, lambda z: 2 * math.pi - 1.85, off=0.003, nz=10, nf=30)
    if hbh:
        v.part(hbh, 'o_hair', k=0.25, dmax=0.012, sil=False, clip=head_poly.difference(cap_poly))
    # rambut samping (cambang) di depan telinga
    for s in ((1, -1) if v.sn < 0.85 else ()):
        sb = v.patch(HAIRS, [(1.916, s * 1.30), (1.916, s * 1.62), (1.80, s * 1.62), (1.79, s * 1.44)], off=0.003)
        if sb:
            v.part(sb, 'o_hair', k=0.3, dmax=0.008, sil=False)
    # hidung
    if 0.25 < v.sn < 0.9:
        for run in v.curve(HEAD, [(1.775, .12), (1.752, .15), (1.746, .08)], 0.006):
            v.line(run, R_DET, INK, taper=(True, False))
    elif v.sn >= 0.9:
        tip = v.pr((0, HEAD.ell(1.758)[1] + HEAD.ell(1.758)[3] + 0.026, 1.752))
        b1, b2 = v.pr(HEAD.pt(1.788, 0.0)), v.pr(HEAD.pt(1.740, 0.0))
        nose = Polygon([b1, tip, (tip[0] - .004, tip[1] - .012), b2]).buffer(0)
        v.part(list(nose.exterior.coords), 'o_skin', k=0.25, dmax=0.006, r=R_PART)
    else:
        for run in v.curve(HEAD, [(1.77, .05), (1.752, .03), (1.748, -.01)], 0.0):
            v.line(run, R_DET, PAL['o_skin'][1])
    # mata
    ez0 = 1.795

    def profile_eye(ex):
        fx = v.pr(HEAD.pt(ez0, 0.0))[0]           # tepi depan wajah di garis mata
        x1, x0 = fx - 0.010, fx - 0.038
        top = .018 - ex['lid'] * .02
        lx, lz = ex['look']
        wht = [(x0, ez0 + .002), (x1 - .004, ez0 + top), (x1, ez0 + top * .6), (x1, ez0 - .010), (x0 + .006, ez0 - .008)]
        v.fill(wht, "#FFF8EE")
        wp = Polygon(wht).buffer(0)
        ir = Polygon([(x1 - .012 + lx * .1 + .009 * math.cos(a), ez0 + lz + .002 + .018 * math.sin(a)) for a in [i * math.pi / 10 for i in range(20)]]).buffer(0)
        for q in polys_of(ir.intersection(wp)):
            v.fill(list(q.exterior.coords), PAL['o_eye'][0])
        pp = Polygon([(x1 - .009 + .005 * math.cos(a), ez0 + lz + .002 + .010 * math.sin(a)) for a in [i * math.pi / 8 for i in range(16)]]).buffer(0)
        for q in polys_of(pp.intersection(wp)):
            v.fill(list(q.exterior.coords), "#1E120C")
        v.line([(x0 - .004, ez0 + .004), (x1 - .006, ez0 + top + .002), (x1 + .002, ez0 + top * .5)], R_PART * 1.25, INK, taper=(True, True))
        v.line([(x0 + .006, ez0 - .009), (x1 - .002, ez0 - .011)], R_DET * .8, INK, taper=(True, True))
        bi, bo = ex['brow_in'], ex['brow_out']
        br = [(x0 - .012, ez0 + .036 + bo), (x0 + .010, ez0 + .044 + (bi + bo) / 2), (x1 + .004, ez0 + .040 + bi)]
        up = [(x, z + .006) for x, z in br]
        v.fill(up + br[::-1], BROW)
        v.line(up + br[::-1], R_DET * .7, BROW, cyc=True)
    for s in (1, -1):
        ec = s * 0.28 - (0.07 if (s > 0 and v.sn > 0.3) else 0.0)  # 3/4: mata jauh digeser ke dalam (cheat gambar)
        if v.sn > 0.85:
            if s < 0:
                n0 = len(v.ops)
                profile_eye(ex)
                fx_ = v.pr(HEAD.pt(ez0, 0.0))[0]
                ezw = v.pr((0, 0, ez0))[1]
                for o in v.ops[n0:]:
                    o['pts'] = [[round(fx_ + (x - fx_) * 1.45, 5), round(ezw + (z - ez0) * 1.45, 5)] for x, z in o['pts']]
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
        iris = v.patch(HEAD, [(ez0 + lz + .021 * 1.5 * math.sin(a), ec + s * (.01 + lx) + .065 * 1.25 * math.cos(a)) for a in [i * math.pi / 10 for i in range(20)]], off=0.004)
        wp = Polygon(white).buffer(0)
        if iris:
            ig = Polygon(iris).buffer(0).intersection(wp)
            for q in polys_of(ig):
                v.fill(list(q.exterior.coords), PAL['o_eye'][0])
                tp = q.intersection(box(-5, ez0 + lz + .006, 5, 5))
                for t in polys_of(tp):
                    v.fill(list(t.exterior.coords), PAL['o_eye'][1])
        pup = v.patch(HEAD, [(ez0 + lz + .011 * 1.5 * math.sin(a), ec + s * (.01 + lx) + .03 * 1.25 * math.cos(a)) for a in [i * math.pi / 8 for i in range(16)]], off=0.005)
        if pup:
            pg = Polygon(pup).buffer(0).intersection(wp)
            for q in polys_of(pg):
                v.fill(list(q.exterior.coords), "#1E120C")
        hlp = v.patch(HEAD, [(ez0 + lz + .010 + .005 * math.sin(a), ec + s * (lx - .016) + .016 * math.cos(a)) for a in [i * math.pi / 6 for i in range(12)]], off=0.006)
        if hlp and lid < 0.5:
            hg = Polygon(hlp).buffer(0).intersection(wp)
            for q in polys_of(hg):
                v.fill(list(q.exterior.coords), "#FFFFFF")
        # kelopak atas (tebal) + bawah
        for run in v.curve(HEAD, [E(.004, -.18), E(top, -.09), E(top + .003, .03), E(top, .14), E(top - .004, .19)], 0.004):
            v.line(run, R_PART * 1.25, INK, taper=(True, True))
        for run in v.curve(HEAD, [E(-.010 - ex['low'], .10), E(-.014 - ex['low'], .0), E(-.010 - ex['low'], -.10)], 0.003):
            v.line(run, R_DET * 0.8, INK, taper=(True, True))
        if ex['low'] > 0:
            for run in v.curve(HEAD, [E(-.022, .08), E(-.025, .0), E(-.022, -.08)], 0.003):
                v.line(run, R_DET * 0.7, PAL['o_skin'][1], taper=(True, True))
        # alis tebal pendek
        bi, bo, kn = ex['brow_in'], ex['brow_out'], ex['brow_knit']
        EB = lambda dz, dph: (ez0 + .027 + dz, ec + s * dph * ESP)
        brow = [EB(.012 + bi, -.15 + kn), EB(.018 + (bi + bo) / 2 + .002, -.03), EB(.016 + bo, .09), EB(.010 + bo, .16)]
        bl = []
        for run in v.curve(HEAD, brow, 0.004):
            bl += run
        if len(bl) >= 3:
            up = [(x, z + .011) for x, z in bl]
            v.fill(up + bl[::-1], BROW)
            v.line(up + bl[::-1], R_DET * .7, BROW, cyc=True)
        if ex['blush']:
            bp = v.patch(HEAD, [(ez0 - .04 + .01 * math.sin(a), ec + s * .02 + .07 * math.cos(a)) for a in [i * math.pi / 8 for i in range(16)]], off=0.003)
            if bp:
                v.fill(bp, "#E89A8A")
                for k_ in range(3):
                    x0, z0 = bp[k_ * 4]
                    v.line([(x0, z0 + .006), (x0 + .008, z0 - .006)], R_DET * .7, "#C4615A")
    # mulut
    ml, mc, mr = ex['mouth']
    mz = 1.722
    mpts = [(mz + ml, -.30), (mz + mc + .001, -.15), (mz + mc, -.01), (mz + mr, .14)]
    if ex['open'] > 0:
        o = ex['open']
        mo = v.patch(HEAD, [(mz - o * .55 + (o * .55 + .004) * math.sin(a), -.03 + .10 * math.cos(a)) for a in [i * math.pi / 10 for i in range(20)]], off=0.003)
        if mo:
            v.fill(mo, "#5A2A2A")
            v.line(mo, R_DET, INK, cyc=True)
    else:
        for run in v.curve(HEAD, mpts, 0.003):
            v.line(run, R_PART * 1.15, INK, taper=(True, True))
    if ex['sweat']:
        sw = v.patch(HEAD, [(1.86 + .016 * math.sin(a), -.55 + .04 * math.cos(a)) for a in [i * math.pi / 8 for i in range(16)]], off=0.01)
        if sw:
            v.fill(sw, "#CFEFFF")
            v.line(sw, R_DET, "#5C8FB0", cyc=True)
    for s in ears_front:
        e = ear(s)
        v.part(list(e.exterior.coords), 'o_skin', k=0.3, dmax=0.01)
        c = e.centroid
        v.line([(c.x + .004, c.y + .018), (c.x - .006, c.y + .004), (c.x + .002, c.y - .012)], R_DET, PAL['o_skin'][1])
    # topi kerja: kubah + panel + kancing + lidah
    v.part(list(cap_poly.exterior.coords), 'o_cap', k=0.2, dmax=0.02)
    for ph in (-1.0, 1.0):
        for run in v.curve(CAP, [(lerp(2.045, 1.917, i / 8), ph * lerp(.15, 1.0, i / 8)) for i in range(9)], 0.002):
            v.line(run, R_DET, taper=(True, False))
    tb = v.patch(CAP, [(2.049 + .006 * math.sin(a), .25 * math.cos(a)) for a in [i * math.pi / 6 for i in range(12)]], off=0.004)
    if tb and v.sn < 0.9:
        v.fill(tb, PAL['o_cap'][1])
    # lidah topi (3D): busur depan
    bz_ = 1.915
    inner, outer = [], []
    for i in range(25):
        ph = lerp(-1.25, 1.25, i / 24)
        cx_, cy_, a_, b_ = CAP.ell(bz_)
        inner.append((cx_ + a_ * math.sin(ph), cy_ + b_ * math.cos(ph), bz_))
        ext = 0.085 * math.cos(ph * 1.0) ** 1.4
        outer.append((cx_ + (a_ + ext * .5) * math.sin(ph), cy_ + (b_ + ext) * math.cos(ph), bz_ - 0.008 - 0.016 * math.cos(ph)))
    bot = [(x, y, z - 0.020) for x, y, z in outer]
    quads = []
    for i in range(24):
        for A_, B_ in ((inner, outer), (outer, bot)):
            q = Polygon([v.pr(A_[i]), v.pr(A_[i + 1]), v.pr(B_[i + 1]), v.pr(B_[i])])
            if q.is_valid and q.area > 1e-8:
                quads.append(q.buffer(0.0008))
            elif not q.is_valid:
                quads.append(q.buffer(0))
    brim = unary_union(quads).buffer(-0.0006)
    for q in polys_of(brim):
        v.part(list(q.exterior.coords), 'o_cap', k=0.3, dmax=0.012)

    # ---------- kerah kemeja depan ----------
    v.g = 'collar_front'
    for s, fa, fb in [(+1, lambda z: 0.25 + 0.55 * (1.585 - z) / .095, math.pi * .62), (-1, -math.pi * .62, lambda z: -(0.25 + 0.55 * (1.585 - z) / .095))]:
        bd = v.band(SHCOL, 1.585, 1.49, fa, fb, off=0.002, nz=8, nf=20)
        if bd:
            v.part(bd, 'o_shirt', k=0.25, dmax=0.012)
    if not head_only:
        # lengan dekat
        if not far_left:
            arm(+1)
        arm(-1)

    # ---------- rambut depan: jumput pendek di bawah lidah topi ----------
    v.g = 'hair_front'
    top_ = [(1.917, lerp(-1.05, 1.05, i / 10)) for i in range(11)]
    # revisi 2: poni hanya terlihat DI BAWAH lidah topi (dipotong topi+lidah), ujungnya turun melewati tepi lidah
    zz_ = [(1.848, .78), (1.864, .55), (1.845, .30), (1.862, .08), (1.846, -.18), (1.864, -.42), (1.850, -.70), (1.866, -.95)]
    fr = v.patch(HEAD, top_ + zz_, off=0.007)
    if fr:
        fr_clip = head_poly.buffer(0.012).difference(cap_poly.union(brim))
        v.part(fr, 'o_hair', k=0.3, dmax=0.01, sil=False, r=R_PART, clip=fr_clip)
        for (z0, ph0) in zz_[1::2]:
            for run in v.curve(HEAD, [(1.874, ph0 + .03), (z0 + .006, ph0)], 0.009):
                v.line(run, R_HAIR, PAL['o_hair'][2], taper=(True, True))
    for s in (1, -1):
        b3 = HAIRS.pt(1.915, s * 1.75, 0.003)
        if v.nd(HAIRS, 1.85, s * 1.75) > -0.1:
            t3 = (b3[0] + s * .01, b3[1] - .01, 1.80)
            pts, *_ = leaf(v.pr(b3), v.pr(t3), 0.045, -s * 0.006)
            v.part(pts, 'o_hair', k=0.3, dmax=0.008, sil=False)

    v.outline()
    return finish_rim(v)


PIVOTS = None


def rig_export(out, th=40):
    v = draw_view('rig', th, per_group=True)
    pr = v.pr
    piv = {'hips': pr((0, 0, 0.95)), 'torso': pr((0, 0, 1.0)), 'coat_back': pr((0, -0.04, 1.47)),
           'coat_front': pr((0, 0.02, 1.47)), 'collar_back': pr((0, 0, 1.52)), 'collar_front': pr((0, 0, 1.52)),
           'head': pr((0, 0, 1.6)), 'hair_back': pr((0, -0.06, 1.86)), 'hair_front': pr((0, 0.08, 1.885)),
           'scarf_tail': pr((0, 0.05, 1.51))}
    for s_, X in ((1, 'L'), (-1, 'R')):
        piv[f'arm_{X}_up'] = pr((s_ * SH[0], SH[1], SH[2]))
        piv[f'arm_{X}_fore'] = pr((s_ * EL[0], EL[1], EL[2]))
        piv[f'arm_{X}_hand'] = pr((s_ * WR[0], WR[1], WR[2]))
        piv[f'leg_{X}_thigh'] = pr((s_ * .082, 0, .90))
        piv[f'leg_{X}_shin'] = pr((s_ * .082, .004, .52))
        piv[f'leg_{X}_foot'] = pr((s_ * .080, 0, .10))
    order = []
    for op in v.ops:
        if op['g'] not in order:
            order.append(op['g'])
    need = set(piv)
    miss = need - set(order)
    if miss:
        raise SystemExit(f'grup tanpa gambar: {sorted(miss)}')
    json.dump({'character': 'OLIVER', 'th': th, 'pivots': {k: [round(a, 5), round(b, 5)] for k, (a, b) in piv.items()},
               'order': order, 'ops': v.ops}, open(out, 'w', encoding='utf-8', newline='\n'))
    print('rig', th, len(order), 'grup', len(v.ops), 'ops')


def sheet(out):
    views = [draw_view("depan", 0), draw_view("tiga_perempat", 40), draw_view("samping", 90)]
    json.dump({'units': 'karakter (tinggi 2.0)', 'views': [{'name': v.name, 'th': math.degrees(v.th), 'ops': v.ops} for v in views]}, open(out, 'w', encoding='utf-8', newline='\n'))
    for v in views:
        print(v.name, len(v.ops), 'ops')


def expr_sheet(out):
    views = [draw_view(k, 25, expr=k, head_only=True) for k in EXPR]
    def keep(o):
        return o['g'] in ('head', 'hair_front', 'hair_back')
    def low(o):  # geser ke bawah supaya kepala di tengah bingkai lembar
        return dict(o, pts=[[x, round(z - 1.2, 5)] for x, z in o['pts']])
    json.dump({'units': 'karakter', 'views': [{'name': v.name, 'th': 25, 'ops': [low(o) for o in v.ops if keep(o)]} for v in views]}, open(out, 'w', encoding='utf-8', newline='\n'))
    print('ekspresi', list(EXPR))


if __name__ == '__main__':
    mode, out = sys.argv[1], sys.argv[2]
    if mode == 'rig':
        rig_export(out, float(sys.argv[3]) if len(sys.argv) > 3 else 40)
    elif mode == 'expr':
        expr_sheet(out)
    else:
        sheet(out)
