"""L03 mesin animasi cutout (Blender 5.3 Grease Pencil). Satu rig, banyak klip.
blender -b --factory-startup --python rig_anim.py -- rig_34_v2.json clips/land.py out_dir
Klip = file python yang mendefinisikan CLIP (dict):
  name, n (jumlah gambar, on 2s), key {tulang: [derajat per gambar]} (positif = CCW di layar),
  hip [(dx, dz) per gambar]  geser pinggul dalam satuan karakter (DIRENDER),
  root [(x, z) per gambar]   gerak akar (TIDAK dirender, diekspor ke JSON untuk engine; dipakai fisika),
  feet {'L': [(dx, dz, sudut_telapak)], 'R': [...]}  target pergelangan kaki -> IK 2 tulang (kaki menapak),
  events {gambar: 'hit'}, loop (bool).
Gerak sekunder: pegas teredam dari percepatan sudut induk + percepatan pinggul/akar (x dan z) + gravitasi.
"""
import bpy, sys, os, json, math, runpy
from mathutils import Vector
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools'))
from gp_lib import Canvas, setup_scene

argv = sys.argv[sys.argv.index('--') + 1:]
src, clip_path, outdir = argv[0], argv[1], argv[2]
# Path absolut: path render relatif di Blender tidak ditafsirkan sama dengan os.path
# (di Windows PNG pernah tidak tersimpan tanpa error).
src, clip_path, outdir = (os.path.abspath(x) for x in (src, clip_path, outdir))
os.makedirs(outdir, exist_ok=True)
R = json.load(open(src))
CLIP = runpy.run_path(clip_path)['CLIP']
NAME, N = CLIP['name'], CLIP['n']
S, BZ = 3.6, -4.05
PIV = {k: Vector(v) for k, v in R['pivots'].items()}
groups = R['order']

RES, ORTHO = 768, 11.52            # 66.7 px per satuan dunia (sama dengan L02)
sc = setup_scene(RES, RES, ortho=ORTHO)
sc.camera.location = (0.6, -10, -0.55)
sc.render.fps = 24
sc.frame_start, sc.frame_end = 1, 2 * N

def W(p2):
    return Vector((p2[0] * S, 0.0, BZ + p2[1] * S))

PARENT = {'hips': None, 'torso': 'hips', 'coat_back': 'torso', 'coat_front': 'torso', 'collar_back': 'torso',
          'collar_front': 'torso', 'head': 'torso', 'hair_back': 'head', 'hair_front': 'head', 'scarf_tail': 'collar_front'}
for X in 'LR':
    PARENT.update({f'arm_{X}_up': 'torso', f'arm_{X}_fore': f'arm_{X}_up', f'arm_{X}_hand': f'arm_{X}_fore',
                   f'leg_{X}_thigh': 'hips', f'leg_{X}_shin': f'leg_{X}_thigh', f'leg_{X}_foot': f'leg_{X}_shin'})
NEXT = {}
for X in 'LR':
    NEXT.update({f'arm_{X}_up': f'arm_{X}_fore', f'arm_{X}_fore': f'arm_{X}_hand',
                 f'leg_{X}_thigh': f'leg_{X}_shin', f'leg_{X}_shin': f'leg_{X}_foot'})
TAIL = {'hips': (0, 0.3), 'torso': (0, 0.55), 'head': (0, 0.35), 'coat_back': (0, -1.1), 'coat_front': (0, -1.1),
        'collar_back': (0, 0.12), 'collar_front': (0, 0.12), 'hair_back': (0, -0.32), 'hair_front': (0.02, -0.18),
        'scarf_tail': (-0.3, -0.38), 'arm_L_hand': (0, -0.12), 'arm_R_hand': (0, -0.12),
        'leg_L_foot': (0.12, 0), 'leg_R_foot': (0.12, 0)}

# ---------- armature ----------
arm_d = bpy.data.armatures.new("rig")
rig = bpy.data.objects.new("rig", arm_d)
sc.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='EDIT')
for g in groups:
    b = arm_d.edit_bones.new(g)
    p = PIV[g]
    b.head = W(p)
    b.tail = W(PIV[NEXT[g]]) if g in NEXT else W((p[0] + TAIL[g][0], p[1] + TAIL[g][1]))
    b.roll = 0.0
for g in groups:
    if PARENT[g]:
        arm_d.edit_bones[g].parent = arm_d.edit_bones[PARENT[g]]
bpy.ops.object.mode_set(mode='OBJECT')
AX = {}
for g in groups:
    m = arm_d.bones[g].matrix_local.to_3x3()
    i = max(range(3), key=lambda k: abs(m.col[k].y))
    AX[g] = (i, 1 if m.col[i].y > 0 else -1)

for i, g in enumerate(groups):
    C = Canvas("gp_" + g, layers=("main",))
    pv = PIV[g]
    for op in R['ops']:
        if op['g'] != g:
            continue
        pts = [(x - pv[0], z - pv[1]) for x, z in op['pts']]
        if op['t'] == 'fill':
            C.fill(pts, op['col'], "main")
        else:
            C.stroke(pts, "main", op['col'], op['r'], cyclic=op['cyc'], taper=tuple(op['taper']) if any(op['taper']) else None)
    C.obj.scale = (S, S, S)
    wl = W(pv)
    C.obj.location = (wl.x, -0.02 * i, wl.z)
    bpy.context.view_layer.update()
    mw = C.obj.matrix_world.copy()
    C.obj.parent, C.obj.parent_type, C.obj.parent_bone = rig, 'BONE', g
    bpy.context.view_layer.update()
    C.obj.matrix_world = mw

# ---------- data klip ----------
KEY = {g: list(v) for g, v in CLIP['key'].items()}
HIP = CLIP.get('hip', [(0, 0)] * N)
ROOT = CLIP.get('root', [(0, 0)] * N)
FEET = CLIP.get('feet', {})

# ---------- IK kaki 2 tulang (lutut menekuk ke depan = +x layar) ----------
def ang(v):
    return math.degrees(math.atan2(v[1], v[0]))

for X in 'LR':
    if X not in FEET:
        continue
    th, sh, ft = PIV[f'leg_{X}_thigh'], PIV[f'leg_{X}_shin'], PIV[f'leg_{X}_foot']
    L1, L2 = (sh - th).length, (ft - sh).length
    r_th, r_sh = ang(sh - th), ang(ft - sh)
    tq, sq, fq = [], [], []
    for d in range(N):
        hip_rot = KEY.get('hips', [0] * N)[d]
        hp = Vector((th[0] + HIP[d][0], th[1] + HIP[d][1]))  # pinggul ikut geser (rotasi hips diabaikan kecil)
        ax_, az_, fa = FEET[X][d]
        an = Vector((ft[0] + ax_, ft[1] + az_))
        v = an - hp
        D = max(1e-6, min(v.length, L1 + L2 - 1e-6))
        a1 = math.degrees(math.acos(max(-1, min(1, (L1 * L1 + D * D - L2 * L2) / (2 * L1 * D)))))
        base = ang(v)
        thigh_abs = base + a1            # lutut di sisi depan (+x) saat kaki mengarah ke bawah
        knee = hp + L1 * Vector((math.cos(math.radians(thigh_abs)), math.sin(math.radians(thigh_abs))))
        shin_abs = ang(an - knee)
        t_rel = thigh_abs - r_th - hip_rot
        s_rel = (shin_abs - r_sh) - (thigh_abs - r_th)
        f_rel = fa - (shin_abs - r_sh)   # telapak: sudut dunia = fa
        tq.append(t_rel); sq.append(s_rel); fq.append(f_rel)
    KEY[f'leg_{X}_thigh'], KEY[f'leg_{X}_shin'], KEY[f'leg_{X}_foot'] = tq, sq, fq

def at(lst, f):  # nilai halus per frame 24 fps (untuk fisika)
    x = (f - 1) / 2.0
    i = min(int(x), N - 2)
    t = min(1.0, max(0.0, x - i))
    a, b = lst[i], lst[i + 1]
    return a + (b - a) * (t * t * (3 - 2 * t))

def chain_abs(g):  # rantai induk untuk sudut dunia
    out, p = [], g
    while p:
        out.append(p)
        p = PARENT[p]
    return out

# pegas: (Hz, redaman, gain rotasi induk, gain x, gain z, gravitasi 0..1)
SPR = {
    'hair_back':  (2.2, 0.30, 1.0, 320, 140, 0.6),
    'hair_front': (2.8, 0.35, 0.8, 220, 90, 0.5),
    'scarf_tail': (1.6, 0.25, 1.2, 420, 260, 0.8),
    'coat_back':  (1.8, 0.50, 0.45, 110, 60, 0.8),
    'coat_front': (2.2, 0.60, 0.25, 45, 25, 0.7),
}
SPR.update(CLIP.get('spring_override', {}))
DRAG = {'scarf_tail': 9.0, 'hair_back': 4.0, 'hair_front': 2.5, 'coat_back': 4.0, 'coat_front': 1.0}  # derajat per (satuan/detik)
CLAMP = {'coat_front': 8, 'coat_back': 22, 'hair_front': 16, 'hair_back': 28, 'scarf_tail': 55}
F, dt = 2 * N, 1.0 / 24
loop = CLIP.get('loop', False)
sec = {}
for g, (hz, z, gr, gx, gz, grav) in SPR.items():
    par = [p for p in chain_abs(PARENT[g]) if p in KEY]
    def th(ff):
        ff = ((ff - 1) % F) + 1 if loop else max(1, min(F, ff))
        return sum(at(KEY[p], ff) for p in par)
    def px(ff, k):
        ff = ((ff - 1) % F) + 1 if loop else max(1, min(F, ff))
        return at([HIP[d][k] + ROOT[d][k] for d in range(N)], ff)
    w = 2 * math.pi * hz
    phi = vel = 0.0
    vals = [0.0] * (F + 2)
    for rep in range(3 if loop else 1):   # klip loop: putar 3x agar pegas stabil
        for f in range(1, F + 1):
            th_acc = (th(f + 1) - 2 * th(f) + th(f - 1)) / dt ** 2
            x_acc = (px(f + 1, 0) - 2 * px(f, 0) + px(f - 1, 0)) / dt ** 2
            z_acc = (px(f + 1, 1) - 2 * px(f, 1) + px(f - 1, 1)) / dt ** 2
            vx = (px(f + 1, 0) - px(f - 1, 0)) / (2 * dt)
            target = -grav * th(f) - DRAG.get(g, 0) * vx   # gravitasi + hambatan angin saat bergerak
            acc = -w * w * (phi - target) - 2 * z * w * vel - gr * th_acc - gx * x_acc - gz * z_acc * (1 if g == 'scarf_tail' else 0.5)
            vel += acc * dt
            phi += vel * dt
            lim = CLAMP[g]
            phi = max(target - lim, min(target + lim, phi))
            vals[f] = phi
    sec[g] = vals

# ---------- kunci pose ----------
def set_rot(g, deg):
    pb = rig.pose.bones[g]
    pb.rotation_mode = 'XYZ'
    i, sgn = AX[g]
    e = [0.0, 0.0, 0.0]
    e[i] = -math.radians(deg) * sgn
    pb.rotation_euler = e

minv = arm_d.bones['hips'].matrix_local.to_3x3().inverted()
for d in range(N):
    f = 1 + 2 * d
    for g in groups:
        set_rot(g, KEY[g][d] if g in KEY else (sec[g][f] if g in sec else 0.0))
        rig.pose.bones[g].keyframe_insert('rotation_euler', frame=f)
    rig.pose.bones['hips'].location = minv @ Vector((HIP[d][0] * S, 0, HIP[d][1] * S))
    rig.pose.bones['hips'].keyframe_insert('location', frame=f)
    # mantel memendek saat pinggul turun (melipat di lantai) – skala sepanjang tulang
    drop = max(0.0, -HIP[d][1])
    sy = max(0.6, min(1.0, (1.47 - drop - 0.05) / 1.23))
    for g in ('coat_back', 'coat_front'):
        rig.pose.bones[g].scale = (1, sy, 1)
        rig.pose.bones[g].keyframe_insert('scale', frame=f)

def all_fcurves(act):
    if hasattr(act, 'fcurves'):
        yield from act.fcurves
    for layer in getattr(act, 'layers', []):
        for strip in layer.strips:
            for cb in strip.channelbags:
                yield from cb.fcurves
for fc in all_fcurves(rig.animation_data.action):
    for kp in fc.keyframe_points:
        kp.interpolation = 'CONSTANT'

# ---------- render on 2s ----------
for d in range(N):
    sc.frame_set(1 + 2 * d)
    sc.render.filepath = os.path.join(outdir, f"{NAME}_{d:02d}.png")
    bpy.ops.render.render(write_still=True)
    png = sc.render.filepath
    if not os.path.isfile(png) or os.path.getsize(png) == 0:
        raise RuntimeError(f"PNG tidak tersimpan: {png}")
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(outdir, f'{NAME}.blend'))
px_per_unit = RES / ORTHO * S   # px per satuan karakter
meta = {'clip': NAME, 'n': N, 'fps': 12, 'loop': loop, 'events': {str(k): v for k, v in CLIP.get('events', {}).items()},
        'root_motion_px': [[round(x * px_per_unit, 1), round(-z * px_per_unit, 1)] for x, z in ROOT],
        'note': 'root_motion_px = posisi akar per gambar (x kanan, y ke bawah, px), dipakai engine untuk memindah sprite',
        'secondary_deg': {g: [round(sec[g][1 + 2 * d], 1) for d in range(N)] for g in sec}}
json.dump(meta, open(os.path.join(outdir, f'{NAME}_meta.json'), 'w'), indent=1)
print("OK", NAME)
