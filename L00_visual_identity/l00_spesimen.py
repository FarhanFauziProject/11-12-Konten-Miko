"""L00 spesimen gaya — dirender di Blender 5.3 Grease Pencil.
blender -b --factory-startup --python l00_spesimen.py -- <out.png>"""
import bpy, sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools'))
from gp_lib import *

out = sys.argv[sys.argv.index('--') + 1]
setup_scene()
C = Canvas("spesimen")

PAL = [  # nama, dasar, bayangan, highlight
    ("Rambut perak", "#E9E7F2", "#A9A3C4", "#FFFFFF"),
    ("Kulit", "#F2D9C4", "#D2A68F", "#FFF1E6"),
    ("Mantel hitam", "#22212B", "#141319", "#4A4860"),
    ("Lapisan merah tua", "#6E1621", "#470C15", "#9A2A36"),
    ("Rompi abu", "#6B6F78", "#474A52", "#9A9EA8"),
    ("Kaos hitam", "#1B1B22", "#101015", None),
    ("Celana kargo", "#3A3B33", "#26271F", "#55574B"),
    ("Sepatu bot", "#2B2321", "#1A1514", "#4D403C"),
    ("Syal merah", "#C8222E", "#8C1520", "#F0555F"),
    ("Logam", "#B9B6C2", "#77748A", "#FFFFFF"),
    ("Perban", "#E8E2D3", "#BDB4A0", None),
    ("Mata emas", "#FFC53D", "#D98A00", "#FFF6C9"),
]
x0, z0 = -5.2, 3.35
for i, (_, *cols) in enumerate(PAL):
    z = z0 - i * 0.6
    for j, c in enumerate(cols):
        if c:
            C.shape(rect(x0 + j * 0.62, z - 0.45, x0 + j * 0.62 + 0.52, z), c, radius=R_PART)

# ---- 4 tebal garis ----
for k, (r, col) in enumerate([(R_OUT, INK), (R_PART, INK), (R_DET, INK), (R_HAIR, "#A9A3C4")]):
    z = 3.2 - k * 0.42
    pts = [(-2.2 + 4.4 * t / 40, z + 0.12 * math.sin(t / 40 * 2 * math.pi)) for t in range(41)]
    C.stroke(pts, radius=r, color=col)

# ---- tes rambut: 3 gumpalan berlapis ----
def clump(bx, bz, w, h, lean, layer_shift=0):
    L = (bx - w / 2, bz)
    R = (bx + w / 2, bz)
    T = (bx + lean, bz + h)
    left = bez(L, (L[0] - 0.05 * w, bz + 0.5 * h), (T[0] - 0.25 * w, T[1] - 0.25 * h), T)
    right = bez(T, (T[0] + 0.05 * w, T[1] - 0.45 * h), (R[0] + 0.15 * w, bz + 0.35 * h), R)
    outline = path(left, right)
    # tone dasar
    C.fill(outline, "#E9E7F2", "fill")
    # bayangan: separuh kanan (cahaya dari kiri atas)
    inner = bez(T, (bx + lean * 0.6 + 0.05 * w, bz + 0.6 * h), (bx + 0.1 * w, bz + 0.25 * h), (bx + 0.12 * w, bz))
    C.fill(path(right, [(bx + 0.12 * w, bz)], list(reversed(inner))), "#A9A3C4", "shade")
    # highlight tajam: irisan tipis dekat tepi kiri
    hl_a = bez((bx - 0.28 * w, bz + 0.22 * h), (bx - 0.30 * w, bz + 0.5 * h), (T[0] - 0.22 * w, T[1] - 0.35 * h), (T[0] - 0.06 * w, T[1] - 0.12 * h), 10)
    hl_b = bez((T[0] - 0.06 * w, T[1] - 0.12 * h), (T[0] - 0.12 * w, T[1] - 0.38 * h), (bx - 0.2 * w, bz + 0.45 * h), (bx - 0.2 * w, bz + 0.22 * h), 10)
    C.fill(path(hl_a, hl_b), "#FFFFFF", "hilite")
    # garis helai di dalam gumpalan
    for f in (-0.05, 0.22):
        s = bez((bx + f * w, bz + 0.05 * h), (bx + f * w + lean * 0.2, bz + 0.45 * h), (T[0] - 0.08 * w + f * 0.3 * w, T[1] - 0.3 * h), (T[0] - 0.02 * w, T[1] - 0.15 * h), 14)
        C.stroke(s, "hilite", "#8E87AE", R_HAIR, taper=(True, True))
    # garis luar: tebal, ujung runcing
    C.stroke(outline, "line", INK, R_OUT, taper=(False, False))

for (bx, w, h, lean) in [(-1.35, 1.1, 2.6, -0.55), (0.45, 1.25, 3.2, 0.25), (1.75, 1.0, 2.3, 0.75)]:
    clump(bx, -3.6, w, h, lean)

# ---- tes kain: panel mantel + lapisan merah + ujung robek ----
top_l, top_r = (3.0, 1.2), (5.6, 1.2)
hem = [(6.3, -3.2), (6.0, -3.55), (5.75, -3.25), (5.45, -3.8), (5.1, -3.35), (4.8, -3.7), (4.45, -3.3), (4.1, -3.75), (3.8, -3.3), (3.45, -3.6), (3.1, -3.25), (2.7, -3.5)]
coat = path([top_l, top_r], bez(top_r, (5.8, 0.0), (6.1, -1.8), (6.3, -3.2), 12), hem, bez((2.7, -3.5), (2.75, -1.6), (2.9, -0.2), top_l, 12))
C.fill(coat, "#22212B", "fill")
# lipatan lapisan merah yang terbuka di tepi kanan
lining = path(bez((5.6, 1.2), (5.2, 0.2), (5.4, -1.6), (5.75, -3.25), 12), [(6.0, -3.55), (6.3, -3.2)], bez((6.3, -3.2), (6.1, -1.8), (5.8, 0.0), (5.6, 1.2), 12))
C.fill(lining, "#6E1621", "shade")
C.fill(path(bez((5.68, 0.6), (5.55, -0.4), (5.7, -1.8), (5.95, -3.0), 10), bez((6.08, -3.05), (5.95, -1.8), (5.82, -0.4), (5.68, 0.6), 10)), "#470C15", "hilite")
# bayangan kain (kanan lipatan)
for fx in (3.6, 4.6):
    sh = path(bez((fx, 0.6), (fx + 0.15, -0.6), (fx + 0.05, -2.0), (fx + 0.2, -3.3), 10), bez((fx + 0.55, -3.5), (fx + 0.4, -2.0), (fx + 0.45, -0.6), (fx, 0.6), 10))
    C.fill(sh, "#141319", "shade")
    C.stroke(bez((fx - 0.02, 0.7), (fx + 0.12, -0.6), (fx + 0.0, -2.0), (fx + 0.18, -3.2), 14), "line", INK, R_DET, taper=(True, False))
# highlight dingin di bahu
C.fill(path(bez((3.1, 1.1), (3.6, 1.15), (4.3, 1.12), (5.0, 1.1), 8), bez((5.0, 1.0), (4.3, 0.95), (3.6, 0.9), (3.1, 0.75), 8)), "#4A4860", "hilite")
C.stroke(coat, "line", INK, R_OUT, cyclic=True)
C.stroke(bez((5.6, 1.2), (5.2, 0.2), (5.4, -1.6), (5.75, -3.25), 14), "line", INK, R_PART)

# ---- tes mata emas + glow ----
ex, ez = 4.6, 3.0
eye_top = bez((ex - 0.75, ez - 0.05), (ex - 0.35, ez + 0.42), (ex + 0.35, ez + 0.38), (ex + 0.8, ez + 0.02), 16)
eye_bot = bez((ex + 0.8, ez + 0.02), (ex + 0.4, ez - 0.28), (ex - 0.35, ez - 0.3), (ex - 0.75, ez - 0.05), 16)
C.fill(path(eye_top, eye_bot), "#FFF6E8", "fill")
C.fill(ellipse(ex + 0.02, ez + 0.02, 0.27, 0.3), "#FFC53D", "fill")
C.fill(ellipse(ex + 0.02, ez + 0.1, 0.27, 0.22, a0=0, a1=math.pi), "#D98A00", "shade")
C.fill(ellipse(ex + 0.02, ez + 0.0, 0.06, 0.2), "#3A1E00", "hilite")
C.fill(ellipse(ex - 0.08, ez + 0.12, 0.05, 0.05), "#FFFFFF", "hilite")
C.stroke(eye_top, "line", INK, R_OUT * 1.2, taper=(True, True))
C.stroke(eye_bot, "line", INK, R_DET, taper=(True, True))
C.fill(ellipse(ex + 0.02, ez + 0.02, 0.55, 0.5), "#FFC53D", "glow", alpha=0.22)
C.fill(ellipse(ex + 0.02, ez + 0.02, 0.9, 0.75), "#FFC53D", "glow", alpha=0.10)

bpy.context.scene.render.filepath = out
bpy.ops.render.render(write_still=True)
print("OK", out)
