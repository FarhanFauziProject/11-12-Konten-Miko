"""TES KETERBACAAN (eksperimen, di luar gate & kunci). Membuat oliver_readable.py dari ../g04/oliver_geo.py
dengan perubahan tercatat di bawah (file G04 & L01 tidak diubah). python make_variant.py"""
from pathlib import Path
HERE = Path(__file__).resolve().parent
import subprocess
# sumber = oliver_geo.py G04 SEBELUM revisi (commit 0518479); g04/oliver_geo.py sekarang sudah versi revisi
src = subprocess.run(['git', 'show', '0518479:FortuneFolly_DEBT/work/g04/oliver_geo.py'], cwd=HERE,
                     capture_output=True, check=True).stdout.decode('utf-8').replace('\r\n', '\n')

WARP = '''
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
'''
ES = 1.5
ESP = 1.25
R = [
    # warp kepala
    ("cg.P.update(PAL)  # hanya di memori; file L01 tidak berubah\n", "cg.P.update(PAL)  # hanya di memori; file L01 tidak berubah\n" + WARP),
    # topi dinaikkan 0.025 agar alis & mata tidak tertutup
    ("CAP = Surf([(2.012, 0, -.006, .030, .034), (2.005, 0, -.006, .075, .082), (1.98, 0, -.006, .110, .121),\n            (1.94, 0, -.004, .121, .133), (1.89, 0, -.004, .123, .135), (1.875, 0, -.004, .123, .135)])",
     "CAP = Surf([(2.049, 0, -.006, .030, .034), (2.042, 0, -.006, .075, .082), (2.017, 0, -.006, .110, .121),\n            (1.977, 0, -.004, .121, .133), (1.927, 0, -.004, .123, .135), (1.912, 0, -.004, .123, .135)])"),
    ("Polygon(v.silhouette(CAP, 2.012, 1.875, n=24))", "Polygon(v.silhouette(CAP, 2.049, 1.912, n=24))"),
    ("lerp(2.008, 1.88, i / 8)", "lerp(2.045, 1.917, i / 8)"),
    ("v.patch(CAP, [(2.012 + .006", "v.patch(CAP, [(2.049 + .006"),
    ("bz_ = 1.878", "bz_ = 1.915"),
    # poni naik (tidak menutup alis)
    ("top_ = [(1.884, lerp(", "top_ = [(1.917, lerp("),
    ("zz_ = [(1.84, .78), (1.862, .55), (1.83, .30), (1.858, .08), (1.836, -.18), (1.862, -.42), (1.845, -.70), (1.868, -.95)]",
     "zz_ = [(1.884, .78), (1.900, .55), (1.878, .30), (1.898, .08), (1.880, -.18), (1.900, -.42), (1.886, -.70), (1.904, -.95)]"),
    ("v.curve(HEAD, [(1.88, ph0 + .05), (z0 + .006, ph0)]", "v.curve(HEAD, [(1.912, ph0 + .05), (z0 + .006, ph0)]"),
    # ekspresi lebih ekstrem
    ("AMP = 2.2", "AMP = 3.0"),
    ("ex['open'] = ex['open'] * 1.6", "ex['open'] = ex['open'] * 1.7"),
    # mata 1.3x
    ("return (ez0 + dz, ec + s * dph)", f"return (ez0 + dz * {ES}, ec + s * dph * {ESP})"),
    ("(ez0 + lz + .021 * math.sin(a), ec + s * (.01 + lx) + .065 * math.cos(a))", f"(ez0 + lz + .021 * {ES} * math.sin(a), ec + s * (.01 + lx) + .065 * {ESP} * math.cos(a))"),
    ("(ez0 + lz + .011 * math.sin(a), ec + s * (.01 + lx) + .03 * math.cos(a))", f"(ez0 + lz + .011 * {ES} * math.sin(a), ec + s * (.01 + lx) + .03 * {ESP} * math.cos(a))"),
    ("(ez0 + lz + .008 + .004 * math.sin(a), ec + s * (lx - .012) + .012 * math.cos(a))", f"(ez0 + lz + .010 + .005 * math.sin(a), ec + s * (lx - .016) + .016 * math.cos(a))"),
    # alis tebal
    ("up = [(x, z + .006) for x, z in bl]", "up = [(x, z + .011) for x, z in bl]"),
    # mulut lebih lebar & tebal
    ("mpts = [(mz + ml, -.24), (mz + mc + .001, -.12), (mz + mc, -.01), (mz + mr, .11)]",
     "mpts = [(mz + ml, -.30), (mz + mc + .001, -.15), (mz + mc, -.01), (mz + mr, .14)]"),
    ("v.line(run, R_DET * 1.1, INK, taper=(True, True))\n    if ex['sweat']", "v.line(run, R_PART * 1.15, INK, taper=(True, True))\n    if ex['sweat']"),
    # kaget terbaca: mulut O membulat, alis naik tinggi, mata melebar; alis netral sedikit naik (tidak galak)
    ("'frightened': dict(brow_in=.016, brow_out=.002, lid=-.05, look=(0, .002), mouth=(-.004, -.010, -.004), open=.016),",
     "'frightened': dict(brow_in=.013, brow_out=.011, lid=-.10, look=(0, .002), mouth=(0, -.004, 0), open=.016),"),
    ("brow = [E(.036 + bi, -.15 + kn), E(.042 + (bi + bo) / 2 + .002, -.03), E(.040 + bo, .09), E(.034 + bo, .16)]",
     "EB = lambda dz, dph: (ez0 + .027 + dz, ec + s * dph * ESP)\n        brow = [EB(.012 + bi, -.15 + kn), EB(.018 + (bi + bo) / 2 + .002, -.03), EB(.016 + bo, .09), EB(.010 + bo, .16)]"),
    ("ex[k_] = ex[k_] * AMP", "ex[k_] = ex[k_] * 1.7"),
    ("mz = 1.712", "mz = 1.722"),
    ("mo = v.patch(HEAD, [(mz + ml, -.20), (mz + mc + o * .3, -.09), (mz + mr, .07), (mz + mc - o, -.01), (mz + mc - o * .9, -.13)], off=0.003)",
     "mo = v.patch(HEAD, [(mz - o * .55 + (o * .55 + .004) * math.sin(a), -.03 + .10 * math.cos(a)) for a in [i * math.pi / 10 for i in range(20)]], off=0.003)"),
    # mata profil (2D langsung): diperbesar & dipindah ke garis mata kepala yang sudah di-warp
    ("        if v.sn > 0.85:\n            if s < 0:\n                profile_eye(ex)",
     "        if v.sn > 0.85:\n            if s < 0:\n                n0 = len(v.ops)\n                profile_eye(ex)\n                fx_ = v.pr(HEAD.pt(ez0, 0.0))[0]\n                ezw = v.pr((0, 0, ez0))[1]\n                for o in v.ops[n0:]:\n                    o['pts'] = [[round(fx_ + (x - fx_) * 1.45, 5), round(ezw + (z - ez0) * 1.45, 5)] for x, z in o['pts']]"),
    # jas lebih pendek (siluet kaki & pinggang terbaca)
    ("v.silhouette(COAT, 1.50, 0.48)", "v.silhouette(COAT, 1.50, 0.68)"),
    ("v.band(COAT, 1.50, 0.48, fa, fb", "v.band(COAT, 1.50, 0.68, fa, fb"),
    ("pts = [(-0.7, 3.0), (-0.7, 0.52)]", "pts = [(-0.7, 3.0), (-0.7, 0.72)]"),
    ("pts.append((x, 0.505 - 0.012 * math.cos(x * 4.0)))", "pts.append((x, 0.705 - 0.012 * math.cos(x * 4.0)))"),
    ("pts += [(0.7, 0.52), (0.7, 3.0)]", "pts += [(0.7, 0.72), (0.7, 3.0)]"),
    ("lerp(1.0, 0.56, i / 8), s * (ph0 + coat_open(lerp(1.0, .56, i / 8)))", "lerp(1.0, 0.76, i / 8), s * (ph0 + coat_open(lerp(1.0, .76, i / 8)))"),
    # tangan lebih besar
    ("u *= 1.3\n", "u *= 1.65\n"),
    ("hw = 0.043 * (0.8", "hw = 0.056 * (0.8"),
    # header
    ('"""G04 — Oliver (FortuneFolly DEBT).', '"""TES KETERBACAAN (dibuat otomatis oleh make_variant.py dari g04/oliver_geo.py; jangan edit tangan).\nG04 — Oliver (FortuneFolly DEBT).'),
]
for a, b in R:
    n = src.count(a)
    assert n >= 1, a
    src = src.replace(a, b)
(HERE / 'oliver_readable.py').write_text(src, encoding='utf-8', newline='\n')
print('OK', len(R), 'perubahan')
