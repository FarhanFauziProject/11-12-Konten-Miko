"""L01 — Generator geometri karakter tes (Python biasa + shapely).
Karakter didefinisikan sebagai penampang elips 3D (satuan karakter: telapak z=0, ubun-ubun z≈2.0),
diputar sekitar sumbu z lalu diproyeksi ortografis -> bentuk 2D datar untuk Grease Pencil.
Output: JSON berisi daftar operasi (fill / line) per sudut pandang, urut belakang->depan.

Koordinat karakter: x = kiri karakter (kanan layar saat menghadap kamera), y = depan, z = atas.
th = 0 depan, th > 0 karakter berputar menghadap kanan layar (90° = profil kanan karakter).
"""
import math, json, random, sys
from shapely.geometry import Polygon, MultiPolygon, box
from shapely.affinity import translate
from shapely.ops import unary_union

# ---------------- palet terkunci L00 ----------------
INK = "#111014"
P = {
    'hair': ("#E9E7F2", "#A9A3C4", "#FFFFFF"), 'skin': ("#F2D9C4", "#D2A68F", "#FFF1E6"),
    'coat': ("#22212B", "#141319", "#4A4860"), 'lining': ("#6E1621", "#470C15", "#9A2A36"),
    'vest': ("#6B6F78", "#474A52", "#9A9EA8"), 'shirt': ("#1B1B22", "#101015", None),
    'pants': ("#3A3B33", "#26271F", "#55574B"), 'boot': ("#2B2321", "#1A1514", "#4D403C"),
    'scarf': ("#C8222E", "#8C1520", "#F0555F"), 'metal': ("#B9B6C2", "#77748A", "#FFFFFF"),
    'band': ("#E8E2D3", "#BDB4A0", None), 'gold': ("#FFC53D", "#D98A00", "#FFF6C9"),
}
STRAND = "#8E87AE"
R_OUT, R_PART, R_DET, R_HAIR = 0.0110, 0.0070, 0.0040, 0.0035


def lerp(a, b, t):
    return a + (b - a) * t


def bez(p0, p1, p2, p3, n=12):
    o = []
    for i in range(n + 1):
        t = i / n; u = 1 - t
        o.append((u**3*p0[0] + 3*u*u*t*p1[0] + 3*u*t*t*p2[0] + t**3*p3[0],
                  u**3*p0[1] + 3*u*u*t*p1[1] + 3*u*t*t*p2[1] + t**3*p3[1]))
    return o


def polys_of(g):
    if g.is_empty:
        return []
    if isinstance(g, Polygon):
        return [g]
    if isinstance(g, MultiPolygon):
        return list(g.geoms)
    return [x for x in getattr(g, 'geoms', []) if isinstance(x, Polygon)]


class Surf:
    """Permukaan dari penampang elips: list (z, cx, cy, a, b), z menurun."""
    def __init__(self, secs, dx=0.0, grow=0.0):
        self.s = sorted([(z, cx + dx, cy, a + grow, b + grow) for z, cx, cy, a, b in secs], key=lambda r: -r[0])

    def ell(self, z):
        s = self.s
        if z >= s[0][0]:
            return s[0][1:]
        if z <= s[-1][0]:
            return s[-1][1:]
        for i in range(len(s) - 1):
            z0, z1 = s[i][0], s[i + 1][0]
            if z1 <= z <= z0:
                t = (z0 - z) / (z0 - z1)
                return tuple(lerp(s[i][k], s[i + 1][k], t) for k in range(1, 5))

    def pt(self, z, phi, off=0.0):
        cx, cy, a, b = self.ell(z)
        return (cx + (a + off) * math.sin(phi), cy + (b + off) * math.cos(phi), z)

    def top(self):
        return self.s[0][0]

    def bot(self):
        return self.s[-1][0]


class View:
    def __init__(self, name, th_deg):
        self.name = name
        self.th = math.radians(th_deg)
        self.c, self.sn = math.cos(self.th), math.sin(self.th)
        self.ops = []
        self.sil = []
        self.g = 'body'
        self.gsil = {}
        self.per_group = False

    # proyeksi
    def pr(self, p):
        x, y, z = p
        return (x * self.c + y * self.sn, z)

    def dp(self, p):
        x, y, z = p
        return -x * self.sn + y * self.c

    def nd(self, surf, z, phi):
        cx, cy, a, b = surf.ell(z)
        nx, ny = math.sin(phi) / a, math.cos(phi) / b
        L = math.hypot(nx, ny)
        return (-nx * self.sn + ny * self.c) / L

    # ---- bentuk dari permukaan ----
    def silhouette(self, surf, z0=None, z1=None, n=24):
        z0 = surf.top() if z0 is None else z0
        z1 = surf.bot() if z1 is None else z1
        R, L = [], []
        for i in range(n + 1):
            z = lerp(z0, z1, i / n)
            cx, cy, a, b = surf.ell(z)
            pr = math.atan2(a * self.c, b * self.sn)
            R.append(self.pr(surf.pt(z, pr)))
            L.append(self.pr(surf.pt(z, pr + math.pi)))
        return R + L[::-1]

    def band(self, surf, z0, z1, fa, fb, off=0.0, nz=18, nf=28):
        """wilayah permukaan terlihat antara sudut fa(z)..fb(z) (busur kontinu, satu sisi)."""
        rows = []
        for i in range(nz + 1):
            z = lerp(z0, z1, i / nz)
            a_, b_ = (fa(z) if callable(fa) else fa), (fb(z) if callable(fb) else fb)
            pts = []
            for j in range(nf + 1):
                ph = lerp(a_, b_, j / nf)
                if self.nd(surf, z, ph) > 0.02:
                    pts.append(self.pr(surf.pt(z, ph, off)))
            if len(pts) >= 2:
                pts.sort(key=lambda q: q[0])
                rows.append(pts)
        if len(rows) < 2:
            return None
        poly = rows[0] + [r[-1] for r in rows[1:-1]] + rows[-1][::-1] + [r[0] for r in rows[-2:0:-1]]
        return poly

    def patch(self, surf, pts_zphi, off=0.0, need_all=False):
        """poligon di permukaan dari titik (z, phi); None kalau tidak terlihat."""
        vis = [self.nd(surf, z, ph) > 0.05 for z, ph in pts_zphi]
        if (need_all and not all(vis)) or sum(vis) < max(3, len(vis) * 0.6):
            return None
        return [self.pr(surf.pt(z, ph, off)) for z, ph in pts_zphi]

    def curve(self, surf, pts_zphi, off=0.0):
        """kurva di permukaan, dipecah jadi potongan yang terlihat."""
        runs, cur = [], []
        for z, ph in pts_zphi:
            if self.nd(surf, z, ph) > 0.03:
                cur.append(self.pr(surf.pt(z, ph, off)))
            else:
                if len(cur) > 1:
                    runs.append(cur)
                cur = []
        if len(cur) > 1:
            runs.append(cur)
        return runs

    # ---- emisi ----
    def fill(self, pts, col):
        if pts and len(pts) >= 3:
            self.ops.append({'t': 'fill', 'pts': [[round(x, 5), round(z, 5)] for x, z in pts], 'col': col, 'g': self.g})

    def line(self, pts, r=R_DET, col=INK, cyc=False, taper=(False, False)):
        if pts and len(pts) >= 2:
            self.ops.append({'t': 'line', 'pts': [[round(x, 5), round(z, 5)] for x, z in pts], 'r': r, 'col': col,
                             'cyc': cyc, 'taper': list(taper), 'g': self.g})

    def part(self, pts, mat, k=0.2, hl=True, r=R_PART, clip=None, sil=True, cast=None, dmax=0.03):
        if not pts or len(pts) < 3:
            return None
        g = Polygon(pts).buffer(0)
        if clip is not None:
            g = g.intersection(clip)
        out = []
        for poly in polys_of(g):
            if poly.area < 1e-6:
                continue
            base, sh, hi = P[mat]
            self.fill(list(poly.exterior.coords), base)
            x0, z0, x1, z1 = poly.bounds
            d = max(0.005, min(dmax, k * min(x1 - x0, z1 - z0)))
            shade = poly.difference(translate(poly, -d, d))
            if cast is not None:
                shade = shade.union(poly.intersection(cast))
            for q in polys_of(shade):
                if q.area > 2e-7:
                    self.fill(list(q.exterior.coords), sh)
            if hl and hi:
                h = d * 0.38
                hp = poly.difference(translate(poly, h, -h)).difference(shade)
                for q in polys_of(hp):
                    if q.area > 2e-7:
                        self.fill(list(q.exterior.coords), hi)
            self.line(list(poly.exterior.coords), r, INK, cyc=True)
            if sil:
                self.sil.append(poly)
                self.gsil.setdefault(self.g, []).append(poly)
            out.append(poly)
        return unary_union(out) if out else None

    def outline(self):
        if self.per_group:
            for g, ps in self.gsil.items():
                self.g = g
                u = unary_union([p.buffer(0.0015) for p in ps]).buffer(-0.0015)
                for poly in polys_of(u):
                    self.line(list(poly.exterior.coords), R_OUT, INK, cyc=True)
            return
        u = unary_union([p.buffer(0.0015) for p in self.sil]).buffer(-0.0015)
        for poly in polys_of(u):
            self.line(list(poly.exterior.coords), R_OUT, INK, cyc=True)
            for hole in poly.interiors:
                if Polygon(hole).area > 1e-4:
                    self.line(list(hole.coords), R_OUT, INK, cyc=True)


# ================= DEFINISI KARAKTER =================
HEAD = Surf([(1.965, 0, -.006, .034, .040), (1.95, 0, -.006, .068, .078), (1.92, 0, -.006, .096, .108),
             (1.87, 0, -.004, .108, .121), (1.80, 0, 0, .108, .122), (1.75, 0, .004, .102, .118),
             (1.70, 0, .010, .086, .106), (1.665, 0, .016, .064, .090), (1.64, 0, .022, .040, .070),
             (1.622, 0, .028, .014, .040)])
HAIRS = Surf([(1.997, 0, -.012, .045, .05), (1.985, 0, -.012, .082, .092), (1.95, 0, -.012, .114, .126),
              (1.90, 0, -.012, .126, .140), (1.84, 0, -.010, .128, .142), (1.78, 0, -.010, .126, .140)])
NECK = Surf([(1.67, 0, -.010, .040, .043), (1.50, 0, -.012, .047, .050)])
COLLAR = Surf([(1.655, 0, -.006, .084, .090), (1.61, 0, -.006, .081, .087), (1.53, 0, -.008, .100, .100),
               (1.49, 0, -.010, .150, .110)])
SCARF = Surf([(1.60, 0, .000, .094, .100), (1.555, 0, .003, .112, .112), (1.50, 0, .004, .124, .116)])
TORSO = Surf([(1.52, 0, -.010, .060, .055), (1.49, 0, -.010, .190, .100), (1.42, 0, -.005, .185, .110),
              (1.30, 0, .000, .160, .105), (1.16, 0, .000, .135, .090), (1.06, 0, .000, .140, .088),
              (0.93, 0, .000, .165, .095)])
VEST = Surf([(1.475, 0, -.008, .178, .106), (1.42, 0, -.004, .190, .117), (1.30, 0, .002, .166, .112),
             (1.16, 0, .002, .142, .097), (1.07, 0, .002, .146, .095)])
BELT1 = Surf([(1.088, 0, .002, .150, .098), (1.050, 0, .002, .152, .099)])
BELT2 = Surf([(1.012, 0, .002, .166, .103), (0.975, 0, .002, .170, .104)])
PELVIS = Surf([(1.05, 0, 0, .150, .090), (0.95, 0, 0, .166, .096), (0.87, 0, 0, .158, .090)])
LEG = [(0.95, 0, 0, .086, .090), (0.80, .004, 0, .080, .085), (0.62, 0, .005, .062, .068),
       (0.52, -.004, .010, .058, .064), (0.42, -.006, .005, .056, .062)]
BOOT = [(0.435, -.006, .006, .064, .070), (0.30, -.006, .010, .059, .065), (0.14, -.006, .015, .057, .063),
        (0.085, -.006, .020, .059, .070)]
COAT = Surf([(1.505, 0, -.010, .218, .122), (1.40, 0, -.010, .212, .127), (1.20, 0, -.010, .198, .122),
             (1.02, 0, -.010, .210, .127), (0.80, 0, -.020, .250, .152), (0.55, 0, -.030, .298, .182),
             (0.24, 0, -.040, .348, .210)])


def coat_open(z):  # sudut bukaan depan mantel
    pts = [(1.505, .55), (1.25, .40), (1.0, .42), (0.6, .50), (0.24, .58)]
    for (z0, a0), (z1, a1) in zip(pts, pts[1:]):
        if z1 <= z <= z0:
            return lerp(a0, a1, (z0 - z) / (z0 - z1))
    return pts[0][1] if z > pts[0][0] else pts[-1][1]


def hem_mask(view):
    """robekan ujung mantel: organik, panjang & lebar bervariasi, sisi melengkung."""
    rnd = random.Random(11)
    x, xs = -0.6, []
    while x < 0.6:
        w = rnd.uniform(0.028, 0.06)
        deep = rnd.choice([0.02, 0.035, 0.05, 0.075, 0.095]) * rnd.uniform(0.8, 1.15)
        xs.append((x, w, deep, rnd.uniform(-0.3, 0.3)))
        x += w
    pts = [(-0.7, 3.0), (-0.7, 0.30)]
    for x, w, deep, lean in xs:
        base = 0.30 - 0.012 * math.sin(x * 9)
        tip_x = x + w * (0.5 + lean * 0.5)
        pts += bez((x, base), (x + w * 0.15, base - deep * 0.4), (tip_x - w * 0.12, base - deep * 0.85), (tip_x, base - deep), 4)[:-1]
        pts += bez((tip_x, base - deep), (tip_x + w * 0.08, base - deep * 0.6), (x + w * 0.85, base - deep * 0.2), (x + w, base), 4)[:-1]
    pts += [(0.7, 0.30), (0.7, 3.0)]
    return Polygon(pts).buffer(0)


def leaf(b, t, w, bend, n=10):
    vx, vz = t[0] - b[0], t[1] - b[1]
    L = math.hypot(vx, vz) or 1e-6
    ux, uz = vx / L, vz / L
    px, pz = -uz, ux
    bl = (b[0] - px * w / 2, b[1] - pz * w / 2)
    br = (b[0] + px * w / 2, b[1] + pz * w / 2)
    def add(p, k, m):
        return (p[0] + vx * k + px * m, p[1] + vz * k + pz * m)
    left = bez(bl, add(bl, .35, bend), add(t, -.3, bend * .6 - w * .12), t, n)
    right = bez(t, add(t, -.32, bend * .6 + w * .28), add(br, .35, bend), br, n)
    return left + right[1:], (px, pz), (ux, uz), L


# rambut: (z, phi, arah(x,y,z), panjang, lebar, tekuk)
def hair_clumps():
    C = []
    for s in (1, -1):
        C += [(1.86, s * 1.85, (s * .30, -.25, -1), .30, .085, s * .012),   # samping belakang telinga
              (1.88, s * 2.35, (s * .30, -.45, -1), .34, .095, s * .010),   # belakang samping
              (1.92, s * 2.80, (s * .15, -.55, -1), .37, .10, s * .006),    # belakang
              (1.86, s * 1.30, (s * .25, .0, -1), .19, .058, -s * .010),   # pembingkai wajah
              (1.975, s * 1.25, (s * .80, -.15, .10), .10, .062, s * .012)]  # duri samping atas
    C += [(1.95, math.pi, (0, -.45, -1), .40, .12, 0.0),                    # belakang tengah (sebahu)
          (1.945, .30, (.10, .62, -1), .27, .10, -.014),                   # poni besar tutup mata kiri
          (1.955, -.18, (-.22, .55, -1), .16, .068, .010),
          (1.96, -.62, (-.48, .35, -1), .155, .062, .012),
          (1.962, .78, (.50, .30, -1), .165, .066, -.012),
          (1.995, .25, (.20, .45, .45), .075, .058, -.010)]                  # jambul depan atas
    return C


def antenna():
    return [((1.995, .10), (.03, -.02, .13), .030, .04), ((1.993, -.05), (-.04, -.035, .11), .026, -.035)]


# ================= MENGGAMBAR SATU SUDUT =================
def draw_view(name, th, per_group=False):
    v = View(name, th)
    v.per_group = per_group
    far_left = v.sn > 0.15  # sisi kiri karakter (x+) menjauh
    mask = hem_mask(v)

    # ---------- hitung rambut dulu (untuk bayangan jatuh ke wajah) ----------
    clumps_back, clumps_front = [], []
    for (z, ph, dr, ln, w, bend) in hair_clumps():
        b3 = HAIRS.pt(z, ph, -0.004)
        L = math.sqrt(sum(c * c for c in dr))
        t3 = tuple(b3[i] + dr[i] / L * ln for i in range(3))
        b2, t2 = v.pr(b3), v.pr(t3)
        if math.hypot(t2[0] - b2[0], t2[1] - b2[1]) < 0.02:
            continue
        pts, pp, uu, Ll = leaf(b2, t2, w, bend * (1 if v.c >= 0 else -1))
        item = (v.dp(b3) + 0.3 * v.dp(t3), pts, pp, uu, Ll, b2, t2, w)
        (clumps_front if v.nd(HAIRS, z, ph) > 0.0 else clumps_back).append(item)
    clumps_back.sort(key=lambda r: r[0])
    clumps_front.sort(key=lambda r: r[0])
    cap = v.band(HAIRS, 1.997, 1.835, -math.pi, math.pi, off=0.0, nz=14, nf=60)
    front_hair = unary_union([Polygon(c[1]).buffer(0) for c in clumps_front] + ([Polygon(cap).buffer(0)] if cap else []))
    hair_cast = translate(front_hair, 0.010, -0.030)

    def clump(item):
        _, pts, (px, pz), (ux, uz), L, b2, t2, w = item
        g = v.part(pts, 'hair', k=0.32, hl=True, r=R_PART, dmax=0.02)
        for f in (-0.18, 0.16):
            s = bez((b2[0] + px * w * f, b2[1] + pz * w * f), (b2[0] + px * w * f * .8 + ux * L * .35, b2[1] + pz * w * f * .8 + uz * L * .35),
                    (t2[0] - ux * L * .3 + px * w * f * .3, t2[1] - uz * L * .3 + pz * w * f * .3), (t2[0] - ux * L * .12, t2[1] - uz * L * .12), 10)
            v.line(s, R_HAIR, STRAND, taper=(True, True))

    # ---------- 1. ekor syal (di belakang) ----------
    v.g = 'scarf_tail'
    for k, (z0, ln, wid, ph) in enumerate([(1.545, .70, .066, 0.0), (1.52, .55, .056, 1.3)]):
        S = SCARF.pt(z0, math.pi * 0.92, 0.0)
        top, bot = [], []
        n = 22
        for i in range(n + 1):
            t = i / n
            wave = 0.05 * math.sin(t * 6.0 + ph) * t
            c3 = (S[0] - 0.42 * ln * t, S[1] - 0.40 * ln * t, S[2] - 0.62 * ln * t + wave)
            cw = wid * (1 - 0.35 * t) * (0.75 + 0.25 * math.cos(t * 7 + ph))
            top.append(v.pr((c3[0], c3[1], c3[2] + cw / 2)))
            bot.append(v.pr((c3[0], c3[1], c3[2] - cw / 2)))
        # ujung bertakik
        e1, e2 = top[-1], bot[-1]
        notch = ((e1[0] + e2[0]) / 2 + 0.03 * (1 if v.pr((1, 0, 0))[0] > 0 else 0.6), (e1[1] + e2[1]) / 2)
        v.part(top + [(e1[0] - 0.035, e1[1] + 0.01), notch, (e2[0] - 0.03, e2[1] - 0.012)] + bot[::-1], 'scarf', k=0.28, dmax=0.02)
        mid = [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(top, bot)][3:-3]
        v.line(mid, R_DET, INK, taper=(True, True))

    # ---------- 2. rambut belakang ----------
    v.g = 'hair_back'
    for it in clumps_back:
        clump(it)

    # ---------- lengan ----------
    def arm(side):
        s = side  # +1 kiri karakter, -1 kanan
        X = 'L' if s > 0 else 'R'
        v.g = f'arm_{X}_hand'
        sh, el, wr = (s * .205, 0, 1.465), (s * .258, -.025, 1.19), (s * .272, .018, .955)
        p_sh, p_el, p_wr = v.pr(sh), v.pr(el), v.pr(wr)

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

        # tangan + sarung tangan tanpa jari (di bawah pergelangan)
        hand_dir = (p_wr[0] - p_el[0], p_wr[1] - p_el[1])
        Lh = math.hypot(*hand_dir)
        ux, uz = hand_dir[0] / Lh, hand_dir[1] / Lh
        px, pz = -uz, ux
        hw = 0.046 * (0.8 + 0.2 * abs(v.sn))
        K = 1.3
        def H(u, w):
            u *= K
            return (p_wr[0] + ux * u + px * w, p_wr[1] + uz * u + pz * w)
        thumb_side = 1 if (v.pr((0, 1, 0))[0] - v.pr((0, 0, 0))[0]) * s >= 0 else -1
        palm = [H(0.0, -hw), H(0.0, hw), H(0.058, hw * 1.08), H(0.075, hw * 0.9), H(0.082, 0), H(0.075, -hw * 0.95), H(0.058, -hw * 1.1)]
        fingers = [H(0.055, -hw * 1.05), H(0.105, -hw * 0.95), H(0.118, -hw * 0.35), H(0.122, hw * 0.2), H(0.112, hw * 0.85), H(0.06, hw * 1.0)]
        thumb = [H(0.015, thumb_side * hw * 0.9), H(0.045, thumb_side * hw * 1.55), H(0.072, thumb_side * hw * 1.35), H(0.05, thumb_side * hw * 0.8)]
        v.part(fingers, 'skin', k=0.25, dmax=0.012)
        for f in (-0.35, 0.2):
            v.line([H(0.085, hw * f), H(0.112, hw * f * 0.95)], R_DET)
        v.part(thumb, 'skin', k=0.25, dmax=0.01)
        v.part(palm, 'coat', k=0.25, dmax=0.012)
        v.line([H(0.02, -hw * 0.95), H(0.02, hw * 0.95)], R_DET, P['metal'][1])

        up_pts, _, _ = caps(p_sh, p_el, .058, .051)
        v.g = f'arm_{X}_up'
        if s < 0:  # lengan kanan: lengan mantel penuh + ban lengan
            v.part(up_pts, 'coat', k=0.22, dmax=0.025)
            fo, (fpx, fpz), _ = caps(p_el, p_wr, .051, .047)
            v.g = 'arm_R_fore'
            v.part(fo, 'coat', k=0.22, dmax=0.025)
            # manset
            c0, c1 = at(p_el, p_wr, 0.86), at(p_el, p_wr, 1.0)
            cuff = [(c0[0] + fpx * .052, c0[1] + fpz * .052), (c1[0] + fpx * .052, c1[1] + fpz * .052),
                    (c1[0] - fpx * .052, c1[1] - fpz * .052), (c0[0] - fpx * .052, c0[1] - fpz * .052)]
            v.part(cuff, 'coat', k=0.3, dmax=0.01)
            v.part([(c0[0] + fpx * .03, c0[1] + fpz * .03 - .004), (c0[0] + fpx * .03, c0[1] + fpz * .03 - .022),
                    (c0[0] + fpx * .012, c0[1] + fpz * .012 - .022), (c0[0] + fpx * .012, c0[1] + fpz * .012 - .004)], 'metal', k=.2)
            # ban lengan + simbol original (gerhana retak)
            v.g = 'arm_R_up'
            b0, b1 = at(p_sh, p_el, 0.42), at(p_sh, p_el, 0.62)
            _, (bpx, bpz), _ = caps(p_sh, p_el, .058, .051)
            r0, r1 = .0605, .0595
            bandp = [(b0[0] + bpx * r0, b0[1] + bpz * r0), (b1[0] + bpx * r1, b1[1] + bpz * r1),
                     (b1[0] - bpx * r1, b1[1] - bpz * r1), (b0[0] - bpx * r0, b0[1] - bpz * r0)]
            v.part(bandp, 'lining', k=0.3, dmax=0.012)
            cen = at(b0, b1, 0.5)
            face = -s * v.c * 0.0 + (0.012 if v.sn > 0.3 else -0.004 * s)
            cx, cz = cen[0] + bpx * face, cen[1] + bpz * face
            rr = 0.016
            ring = [(cx + rr * math.cos(a), cz + rr * math.sin(a)) for a in [i * math.pi / 14 for i in range(29)]]
            v.line(ring, R_DET, P['metal'][0], cyc=True)
            cres = [(cx + rr * .7 * math.cos(a), cz + rr * .7 * math.sin(a)) for a in [math.pi * (0.35 + 1.3 * i / 14) for i in range(15)]]
            cres += [(cx + rr * .3 + rr * .45 * math.cos(a), cz + rr * .45 * math.sin(a)) for a in [math.pi * (1.65 - 1.3 * i / 14) for i in range(15)]]
            v.fill(cres, P['metal'][0])
            v.line([(cx + rr * .25, cz + rr * 1.15), (cx - rr * .15, cz - rr * 1.15)], R_DET, P['metal'][0])
        else:  # lengan kiri: lengan digulung ke siku + perban
            v.g = 'arm_L_fore'
            fo, (fpx, fpz), _ = caps(p_el, p_wr, .041, .035)
            v.part(fo, 'skin', k=0.25, dmax=0.015)
            # perban melilit
            for t0 in (0.18, 0.32, 0.46, 0.60, 0.74):
                a0, a1 = at(p_el, p_wr, t0), at(p_el, p_wr, t0 + 0.16)
                rw = lerp(.042, .036, t0)
                wrap = [(a0[0] + fpx * rw, a0[1] + fpz * rw + 0.012), (a1[0] + fpx * rw, a1[1] + fpz * rw + 0.004),
                        (a1[0] - fpx * rw, a1[1] - fpz * rw - 0.012), (a0[0] - fpx * rw, a0[1] - fpz * rw - 0.004)]
                v.part(wrap, 'band', k=0.3, dmax=0.008, r=R_DET)
            v.g = 'arm_L_up'
            v.part(up_pts, 'coat', k=0.22, dmax=0.025)
            g0, g1 = at(p_sh, p_el, 0.82), at(p_sh, p_el, 1.05)
            _, (gpx, gpz), _ = caps(p_sh, p_el, .058, .051)
            roll = [(g0[0] + gpx * .062, g0[1] + gpz * .062), (g1[0] + gpx * .06, g1[1] + gpz * .06),
                    (g1[0] - gpx * .06, g1[1] - gpz * .06), (g0[0] - gpx * .062, g0[1] - gpz * .062)]
            v.part(roll, 'coat', k=0.35, dmax=0.012)
            mid0 = at(g0, g1, 0.5)
            v.line([(mid0[0] + gpx * .06, mid0[1] + gpz * .06), (mid0[0] - gpx * .06, mid0[1] - gpz * .06)], R_DET)

    # ---------- 3. lengan jauh ----------
    if far_left:
        arm(+1)

    # ---------- 4. latar mantel (lapisan dalam terlihat lewat bukaan) ----------
    v.g = 'coat_back'
    back_mat = 'lining' if v.c > 0.5 else 'coat'
    v.part(v.silhouette(COAT, 1.505, 0.15), back_mat, k=0.08, hl=False, clip=mask, dmax=0.03)

    # ---------- 5. panggul + kaki + sepatu ----------
    if not per_group:
        # Lembar desain: kode kaki ASLI L01 (dikunci), tidak diubah.
        v.g = 'legs'
        v.part(v.silhouette(PELVIS), 'pants', k=0.15, dmax=0.02)
        legs = sorted([(+1, v.dp((.085, 0, .5))), (-1, v.dp((-.085, 0, .5)))], key=lambda r: r[1])
        for s, _ in legs:
            LG = Surf(LEG, dx=s * .085)
            BT = Surf(BOOT, dx=s * .085)
            v.part(v.silhouette(LG), 'pants', k=0.25, dmax=0.025)
            # lipatan celana
            for ph in (s * 0.6, -s * 0.2):
                for run in v.curve(LG, [(lerp(.9, .6, i / 8), ph + 0.05 * math.sin(i)) for i in range(9)], 0.002):
                    v.line(run, R_DET, taper=(True, True))
            # kantong kargo di paha luar
            pk = v.patch(LG, [(.80, s * 1.10), (.80, s * 1.95), (.655, s * 1.92), (.645, s * 1.13)], off=0.008)
            if pk:
                v.part(pk, 'pants', k=0.3, dmax=0.01, sil=False)
                fl = v.patch(LG, [(.805, s * 1.07), (.805, s * 1.98), (.765, s * 1.96), (.762, s * 1.09)], off=0.013)
                if fl:
                    v.part(fl, 'pants', k=0.35, dmax=0.008, sil=False)
            # sepatu bot
            foot3 = []
            for (yy, zz, ww) in [(-.065, .0, .05), (-.07, .075, .052), (-.02, .10, .056), (.07, .085, .055), (.14, .05, .05), (.17, .02, .045), (.168, .0, .045)]:
                for sx in (-1, 1):
                    foot3.append(v.pr((s * .079 + sx * ww, yy + .005, zz)))
            foot = Polygon(foot3).convex_hull
            sole = foot.intersection(box(-5, -1, 5, 0.022))
            v.part(list(foot.exterior.coords), 'boot', k=0.25, dmax=0.02)
            for q in polys_of(sole):
                v.part(list(q.exterior.coords), 'boot', k=0.2, hl=False, dmax=0.006, r=R_DET)
            v.part(v.silhouette(BT), 'boot', k=0.25, dmax=0.022)
            cuffb = v.band(BT, .435, .40, -math.pi, math.pi, off=0.006, nz=3, nf=40)
            if cuffb:
                v.part(cuffb, 'boot', k=0.3, dmax=0.008)
            # tali sepatu (silang)
            for i in range(5):
                z0 = 0.14 + i * 0.05
                for run in v.curve(BT, [(z0, -0.38), (z0 + 0.018, 0.0), (z0 + 0.036, 0.38)], 0.003):
                    v.line(run, R_DET, P['metal'][1])
                for run in v.curve(BT, [(z0 + 0.036, -0.38), (z0 + 0.018, 0.0), (z0, 0.38)], 0.003):
                    v.line(run, R_DET, P['metal'][1])
            # pelindung lutut
            kp = v.patch(LG, [(lerp(.595, .47, t), lerp(-.62, .62, u)) for t, u in
                              [(0, .2), (0, .8), (.25, 1), (.75, .95), (1, .5), (.75, .05), (.25, 0)]], off=0.014)
            if kp:
                v.part(kp, 'vest', k=0.3, dmax=0.012, sil=False)
                for run in v.curve(LG, [(.535, lerp(-.5, .5, i / 6)) for i in range(7)], 0.017):
                    v.line(run, R_DET)
            for zz in (.61, .455):
                for run in v.curve(LG, [(zz, lerp(-1.5, 1.5, i / 12)) for i in range(13)], 0.006):
                    v.line(run, R_PART)

    else:
        # Ekspor rig (L03): kaki dipecah per segmen. Buka kunci resmi dicatat di LOCKS.md.
        v.g = 'hips'
        v.part(v.silhouette(PELVIS), 'pants', k=0.15, dmax=0.02)
        legs = sorted([(+1, v.dp((.085, 0, .5))), (-1, v.dp((-.085, 0, .5)))], key=lambda r: r[1])
        for s, _ in legs:
            X = 'L' if s > 0 else 'R'
            LG = Surf(LEG, dx=s * .085)
            BT = Surf(BOOT, dx=s * .085)
            # --- paha (L03: dipisah per segmen untuk rig) ---
            v.g = f'leg_{X}_thigh'
            v.part(v.silhouette(LG, 0.95, 0.50), 'pants', k=0.25, dmax=0.025)
            for ph in (s * 0.6, -s * 0.2):
                for run in v.curve(LG, [(lerp(.9, .6, i / 8), ph + 0.05 * math.sin(i)) for i in range(9)], 0.002):
                    v.line(run, R_DET, taper=(True, True))
            pk = v.patch(LG, [(.80, s * 1.10), (.80, s * 1.95), (.655, s * 1.92), (.645, s * 1.13)], off=0.008)
            if pk:
                v.part(pk, 'pants', k=0.3, dmax=0.01, sil=False)
                fl = v.patch(LG, [(.805, s * 1.07), (.805, s * 1.98), (.765, s * 1.96), (.762, s * 1.09)], off=0.013)
                if fl:
                    v.part(fl, 'pants', k=0.35, dmax=0.008, sil=False)
            for run in v.curve(LG, [(.61, lerp(-1.5, 1.5, i / 12)) for i in range(13)], 0.006):
                v.line(run, R_PART)
            # --- telapak/kaki bot ---
            v.g = f'leg_{X}_foot'
            foot3 = []
            for (yy, zz, ww) in [(-.065, .0, .05), (-.07, .075, .052), (-.02, .10, .056), (.07, .085, .055), (.14, .05, .05), (.17, .02, .045), (.168, .0, .045)]:
                for sx in (-1, 1):
                    foot3.append(v.pr((s * .079 + sx * ww, yy + .005, zz)))
            foot = Polygon(foot3).convex_hull
            sole = foot.intersection(box(-5, -1, 5, 0.022))
            v.part(list(foot.exterior.coords), 'boot', k=0.25, dmax=0.02)
            for q in polys_of(sole):
                v.part(list(q.exterior.coords), 'boot', k=0.2, hl=False, dmax=0.006, r=R_DET)
            # --- tulang kering: celana bawah + batang bot + pelindung lutut (menutup sendi lutut) ---
            v.g = f'leg_{X}_shin'
            v.part(v.silhouette(LG, 0.58, 0.42), 'pants', k=0.25, dmax=0.025)
            v.part(v.silhouette(BT), 'boot', k=0.25, dmax=0.022)
            cuffb = v.band(BT, .435, .40, -math.pi, math.pi, off=0.006, nz=3, nf=40)
            if cuffb:
                v.part(cuffb, 'boot', k=0.3, dmax=0.008)
            for i in range(5):
                z0 = 0.14 + i * 0.05
                for run in v.curve(BT, [(z0, -0.38), (z0 + 0.018, 0.0), (z0 + 0.036, 0.38)], 0.003):
                    v.line(run, R_DET, P['metal'][1])
                for run in v.curve(BT, [(z0 + 0.036, -0.38), (z0 + 0.018, 0.0), (z0, 0.38)], 0.003):
                    v.line(run, R_DET, P['metal'][1])
            for run in v.curve(LG, [(.455, lerp(-1.5, 1.5, i / 12)) for i in range(13)], 0.006):
                v.line(run, R_PART)
            kp = v.patch(LG, [(lerp(.595, .47, t), lerp(-.62, .62, u)) for t, u in
                              [(0, .2), (0, .8), (.25, 1), (.75, .95), (1, .5), (.75, .05), (.25, 0)]], off=0.014)
            if kp:
                v.part(kp, 'vest', k=0.3, dmax=0.012, sil=False)
                for run in v.curve(LG, [(.535, lerp(-.5, .5, i / 6)) for i in range(7)], 0.017):
                    v.line(run, R_DET)

    # ---------- 6. badan: kaos, kalung, rompi, tali silang, sabuk ----------
    v.g = 'torso'
    v.part(v.silhouette(TORSO, 1.52, 1.0), 'shirt', k=0.15, dmax=0.02)
    cord = v.curve(TORSO, [(lerp(1.505, 1.405, 1 - abs(i / 10 - 0.5) * 2), lerp(-0.6, 0.6, i / 10)) for i in range(11)], 0.004)
    for run in cord:
        v.line(run, R_DET, "#3A2E2A")
    fang = v.patch(TORSO, [(1.405, -0.07), (1.40, 0.07), (1.36, 0.01)], off=0.006, need_all=True)
    if fang:
        v.part(fang, 'band', k=0.3, r=R_DET, sil=False)

    def vcut(z):
        return 0.0 if z < 1.36 else 0.48 * (z - 1.36) / (1.475 - 1.36)
    for side in (1, -1):
        if side > 0:
            bd = v.band(VEST, 1.475, 1.07, lambda z: vcut(z) + 0.001, math.pi)
        else:
            bd = v.band(VEST, 1.475, 1.07, -math.pi, lambda z: -vcut(z) - 0.001)
        if bd:
            v.part(bd, 'vest', k=0.2, dmax=0.025)
    # jahitan tengah rompi + tali silang
    for run in v.curve(VEST, [(lerp(1.36, 1.075, i / 6), 0.0) for i in range(7)], 0.002):
        v.line(run, R_DET)
    for s in (1, -1):
        A = [(lerp(1.462, 1.095, i / 14), lerp(-s * .80, s * .62, i / 14)) for i in range(15)]
        up = v.curve(VEST, [(z + .012, ph) for z, ph in A], 0.007)
        dn = v.curve(VEST, [(z - .012, ph) for z, ph in A], 0.007)
        if up and dn and len(up) == len(dn):
            for a, b in zip(up, dn):
                if len(a) == len(b):
                    v.part(a + b[::-1], 'boot', k=0.3, dmax=0.008, sil=False)
    ring = v.patch(VEST, [(1.285 + .022 * math.sin(a), .19 * math.cos(a)) for a in [i * math.pi / 8 for i in range(16)]], off=0.012)
    if ring:
        v.part(ring, 'metal', k=0.3, sil=False)
    for S_ in (BELT1, BELT2):
        v.part(v.silhouette(S_), 'boot', k=0.3, dmax=0.01)
    for zz, ph, w, h in [(1.069, 0.0, .17, .022), (0.994, 0.42, .15, .02)]:
        bk = v.patch(BELT2 if zz < 1.03 else BELT1, [(zz + h, ph - w), (zz + h, ph + w), (zz - h, ph + w), (zz - h, ph - w)], off=0.006)
        if bk:
            v.part(bk, 'metal', k=0.3, sil=False)
    # kantong kecil di sabuk
    for ph in (1.15, -1.95):
        pc = v.patch(BELT2, [(1.0, ph - .24), (1.0, ph + .24), (.925, ph + .22), (.918, ph), (.925, ph - .22)], off=0.022)
        if pc:
            v.part(pc, 'pants', k=0.3, dmax=0.012)
            fl = v.patch(BELT2, [(1.005, ph - .25), (1.005, ph + .25), (.968, ph + .2), (.962, ph - .2)], off=0.027)
            if fl:
                v.part(fl, 'pants', k=0.35, dmax=0.008)
                c = v.patch(BELT2, [(.975 + .007 * math.sin(a), ph + .035 * math.cos(a)) for a in [i * math.pi / 6 for i in range(12)]], off=0.03)
                if c:
                    v.part(c, 'metal', k=.2, r=R_DET, sil=False)
    # rantai pendek
    chain = [(lerp(.99, .99, t) - 0.07 * math.sin(math.pi * t), lerp(.52, 1.05, t)) for t in [i / 9 for i in range(10)]]
    for i, (zz, ph) in enumerate(chain):
        lk = v.patch(BELT2, [(zz + (.011 if i % 2 else .006) * math.sin(a), ph + (.04 if i % 2 else .055) * math.cos(a)) for a in [k * math.pi / 6 for k in range(12)]], off=0.02)
        if lk:
            v.line(lk, R_DET, P['metal'][1] if i % 2 else P['metal'][0], cyc=True)

    # ---------- 7. panel depan mantel ----------
    v.g = 'coat_front'
    panels = [(+1, lambda z: coat_open(z), lambda z: math.pi), (-1, lambda z: -math.pi, lambda z: -coat_open(z))]
    panels.sort(key=lambda r: v.dp((r[0] * .2, 0.05, 1.0)))
    for s, fa, fb in panels:
        bd = v.band(COAT, 1.505, 0.15, fa, fb, off=0.003, nz=26, nf=40)
        if bd:
            v.part(bd, 'coat', k=0.10, dmax=0.03, clip=mask)
            # lipatan kain
            for ph0 in (0.55, 1.05, 1.6):
                for run in v.curve(COAT, [(lerp(1.02, 0.30, i / 10), s * (ph0 + coat_open(lerp(1.02, .3, i / 10))) + 0.04 * math.sin(i * 0.9)) for i in range(11)], 0.004):
                    v.line(run, R_DET, taper=(True, False))
            # kerah balik (lapel) merah
            lp = v.band(COAT, 1.50, 1.24, (lambda z: coat_open(z)) if s > 0 else (lambda z: -coat_open(z) - 0.32 * (z - 1.24) / .26),
                        (lambda z: coat_open(z) + 0.32 * (z - 1.24) / .26) if s > 0 else (lambda z: -coat_open(z)), off=0.006, nz=10, nf=12)
            if lp:
                v.part(lp, 'lining', k=0.3, dmax=0.012, sil=False)
            # kantong mantel
            pk = v.patch(COAT, [(.92, s * 1.05), (.92, s * 1.55), (.89, s * 1.55), (.89, s * 1.05)], off=0.006)
            if pk:
                v.line(pk[:2], R_DET)

    # ---------- 8. leher, kepala, wajah ----------
    v.g = 'collar_back'
    cb = v.silhouette(COLLAR)
    v.part(cb, 'lining', k=0.15, dmax=0.012)
    head_poly = Polygon(v.silhouette(HEAD, n=30)).buffer(0)
    v.g = 'head'
    neck_cast = translate(head_poly, 0.0, -0.028)
    v.part(v.silhouette(NECK), 'skin', k=0.25, dmax=0.012, cast=neck_cast)

    def ear(s):
        a = HEAD.ell(1.765)[2]
        pts = []
        for (yy, zz, bulge) in [(.012, 1.80, .004), (-.012, 1.802, .014), (-.028, 1.785, .02), (-.03, 1.76, .02), (-.02, 1.735, .014), (.004, 1.722, .006), (.01, 1.74, .002)]:
            pts.append(v.pr((s * (a - .004 + bulge), yy, zz)))
        return Polygon(pts).convex_hull
    ears_front = []
    for s in (1, -1):
        nde = -s * v.sn
        if nde > 0.3:
            ears_front.append(s)
        elif nde > -0.35:
            v.part(list(ear(s).exterior.coords), 'skin', k=0.3, dmax=0.01)
    v.part(list(head_poly.exterior.coords), 'skin', k=0.12, dmax=0.018, cast=hair_cast)
    # hidung
    if 0.25 < v.sn < 0.9:
        for run in v.curve(HEAD, [(1.758, .10), (1.74, .13), (1.733, .07)], 0.004):
            v.line(run, R_DET, INK, taper=(True, False))
    elif v.sn >= 0.9:
        tip = v.pr((0, HEAD.ell(1.745)[1] + HEAD.ell(1.745)[3] + 0.016, 1.742))
        b1, b2 = v.pr(HEAD.pt(1.772, 0.0)), v.pr(HEAD.pt(1.728, 0.0))
        nose = Polygon([b1, tip, b2, (b1[0] - 0.01, 1.75)]).buffer(0)
        v.part(list(nose.exterior.coords), 'skin', k=0.25, dmax=0.006, r=R_PART)
        v.fill(list(nose.buffer(-0.002).exterior.coords) if not nose.buffer(-0.002).is_empty else [], P['skin'][0])
    else:
        for run in v.curve(HEAD, [(1.75, .06), (1.737, .04), (1.734, .0)], 0.0):
            v.line(run, R_DET, P['skin'][1])
    # mata
    for s in (1, -1):
        ec, ez = s * 0.40, 1.766
        if v.nd(HEAD, ez, ec) < 0.12 or (s > 0 and v.sn > 0.3):
            continue
        def E(dz, dph):
            return (ez + dz, ec + s * dph)
        white = v.patch(HEAD, [E(.012, -.17), E(.024, -.08), E(.022, .06), E(.012, .17), E(-.010, .10), E(-.014, -.02), E(-.008, -.13)], off=0.002)
        if not white:
            continue
        v.fill(white, "#FFF8EE")
        iris = v.patch(HEAD, [(ez + .003 + .025 * math.sin(a), ec + s * .005 + .085 * math.cos(a)) for a in [i * math.pi / 10 for i in range(20)]], off=0.004)
        if iris:
            ig = Polygon(iris).buffer(0).intersection(Polygon(white).buffer(0))
            for q in polys_of(ig):
                v.fill(list(q.exterior.coords), P['gold'][0])
                top = q.intersection(box(-5, ez + 0.008, 5, 5))
                for t in polys_of(top):
                    v.fill(list(t.exterior.coords), P['gold'][1])
        pup = v.patch(HEAD, [(ez + .003 + .015 * math.sin(a), ec + s * .005 + .028 * math.cos(a)) for a in [i * math.pi / 8 for i in range(16)]], off=0.005)
        if pup:
            v.fill(pup, "#3A1E00")
        hlp = v.patch(HEAD, [(ez + .011 + .005 * math.sin(a), ec - s * .02 + .014 * math.cos(a)) for a in [i * math.pi / 6 for i in range(12)]], off=0.006)
        if hlp:
            v.fill(hlp, "#FFFFFF")
        for run in v.curve(HEAD, [E(.008, -.19), E(.022, -.10), E(.026, .0), E(.022, .10), E(.016, .18), E(.022, .225)], 0.004):
            v.line(run, R_PART * 1.35, INK, taper=(True, True))
        for run in v.curve(HEAD, [E(-.010, .12), E(-.015, .0), E(-.010, -.12)], 0.003):
            v.line(run, R_DET * 0.8, INK, taper=(True, True))
        for run in v.curve(HEAD, [E(.045, -.20), E(.052, -.05), E(.05, .10), E(.044, .22)], 0.004):
            v.line(run, R_PART, P['hair'][1], taper=(True, True))
    for run in v.curve(HEAD, [(1.668, -.16), (1.665, -.05), (1.667, .07), (1.671, .15)], 0.002):
        v.line(run, R_DET, INK, taper=(True, True))
    for s in ears_front:
        e = ear(s)
        v.part(list(e.exterior.coords), 'skin', k=0.3, dmax=0.01)
        c = e.centroid
        v.line([(c.x + .004, c.y + .018), (c.x - .006, c.y + .004), (c.x + .002, c.y - .012)], R_DET, P['skin'][1])
    # anting di telinga kanan (x-)
    if True:
        if v.sn > -0.35:
            lobe = v.pr((-(HEAD.ell(1.73)[2] + .008), -.008, 1.728))
            hoop = [(lobe[0] + .009 * math.cos(a), lobe[1] - .012 + .011 * math.sin(a)) for a in [i * math.pi / 10 for i in range(21)]]
            v.line(hoop, R_DET * 1.2, P['metal'][0], cyc=True)
            v.part([(lobe[0] - .004, lobe[1] - .024), (lobe[0] + .004, lobe[1] - .024), (lobe[0], lobe[1] - .046)], 'metal', k=.3, r=R_DET, sil=False)

    # ---------- 9. kerah tinggi + syal melilit ----------
    v.g = 'collar_front'
    for s, fa, fb in [(+1, lambda z: 0.95 - 0.35 * (1.655 - z) / .155, math.pi), (-1, -math.pi, lambda z: -(0.95 - 0.35 * (1.655 - z) / .155))]:
        bd = v.band(COLLAR, 1.655, 1.50, fa, fb, off=0.002, nz=12, nf=30)
        if bd:
            v.part(bd, 'coat', k=0.18, dmax=0.015)
    v.part(v.silhouette(SCARF), 'scarf', k=0.22, dmax=0.02)
    for zz in (1.575, 1.535):
        for run in v.curve(SCARF, [(zz + 0.012 * math.sin(i), lerp(-2.6, 2.6, i / 16)) for i in range(17)], 0.003):
            v.line(run, R_DET, taper=(True, True))
    knot = v.patch(SCARF, [(1.585, .30), (1.575, .62), (1.515, .66), (1.50, .40), (1.52, .25)], off=0.02)
    if knot:
        v.part(knot, 'scarf', k=0.3, dmax=0.012)

    # ---------- 10. lengan dekat ----------
    if not far_left:
        arm(+1)
    arm(-1)

    # ---------- 11. rambut depan ----------
    v.g = 'hair_front'
    for fa, fb in [(1.62, math.pi), (-math.pi, -1.62)]:
        bk = v.band(HAIRS, 1.95, 1.70, fa, fb, off=-0.002, nz=12, nf=24)
        if bk:
            v.part(bk, 'hair', k=0.22, dmax=0.02)
    if cap:
        zz = []
        x = -0.4
        i = 0
        while x < 0.4:
            zz.append((x, 1.875 if i % 2 == 0 else 1.835 - 0.012 * (i % 3)))
            x += 0.022 if i % 2 == 0 else 0.018
            i += 1
        cmask = Polygon([(-0.5, 2.3)] + zz + [(0.5, 2.3)]).buffer(0)
        v.part(cap, 'hair', k=0.25, dmax=0.02, clip=cmask)
    for it in clumps_front:
        clump(it)
    for (zph, dr, w, bend) in antenna():
        b3 = HAIRS.pt(zph[0], zph[1], -0.004)
        t3 = (b3[0] + dr[0], b3[1] + dr[1], b3[2] + dr[2])
        pts, *_ = leaf(v.pr(b3), v.pr(t3), w, bend * (1 if v.c >= 0 else -1))
        v.part(pts, 'hair', k=0.4, dmax=0.008, r=R_HAIR, sil=False)
        v.line(pts, R_DET * 0.8, INK, cyc=True)

    v.outline()
    return v


def rig_export(out, th=40):
    """Satu sudut, op ditandai grup + pivot sendi (2D) untuk rig potongan (cutout) di L02."""
    v = draw_view('rig', th, per_group=True)
    pr = v.pr
    piv = {
        'hips': pr((0, 0, 0.95)), 'torso': pr((0, 0, 1.0)), 'coat_back': pr((0, -0.05, 1.47)),
        'coat_front': pr((0, 0.02, 1.47)), 'collar_back': pr((0, 0, 1.52)), 'collar_front': pr((0, 0, 1.52)),
        'head': pr((0, 0, 1.6)), 'hair_back': pr((0, -0.06, 1.9)), 'hair_front': pr((0, 0.04, 1.93)),
        'scarf_tail': pr(SCARF.pt(1.545, math.pi * 0.92)),
    }
    for s_, X in ((1, 'L'), (-1, 'R')):
        piv[f'arm_{X}_up'] = pr((s_ * .205, 0, 1.465))
        piv[f'arm_{X}_fore'] = pr((s_ * .258, -.025, 1.19))
        piv[f'arm_{X}_hand'] = pr((s_ * .272, .018, .955))
        piv[f'leg_{X}_thigh'] = pr((s_ * .085, 0, .90))
        piv[f'leg_{X}_shin'] = pr((s_ * .085, .004, .53))
        piv[f'leg_{X}_foot'] = pr((s_ * .079, 0, .10))
    order = []
    for op in v.ops:
        if op['g'] not in order:
            order.append(op['g'])
    json.dump({'th': th, 'pivots': {k: [round(a, 5), round(b, 5)] for k, (a, b) in piv.items()}, 'order': order, 'ops': v.ops},
              open(out, 'w'))
    print('groups', order)


def main(out):
    views = [draw_view("depan", 0), draw_view("tiga_perempat", 40), draw_view("samping", 90)]
    json.dump({'units': 'karakter (tinggi 2.0)', 'views': [{'name': v.name, 'th': math.degrees(v.th), 'ops': v.ops} for v in views]},
              open(out, 'w'))
    for v in views:
        print(v.name, len(v.ops), 'ops')


if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[2] == 'rig':
        rig_export(sys.argv[1])
    else:
        main(sys.argv[1])
