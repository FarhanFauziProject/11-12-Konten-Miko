"""L02 rig potongan (cutout) + tes animasi pukul on 2s, Blender 5.3 Grease Pencil.
blender -b --factory-startup --python rig_punch.py -- rig_34.json out_dir
- Armature: 1 tulang per sendi, potongan GP di-parent ke tulangnya (parent_type BONE).
- Gerak utama: kunci per gambar (12 gambar, on 2s di 24 fps, interpolasi CONSTANT).
- Gerak sekunder: simulasi pegas teredam (rambut, syal, mantel) dihitung per frame 24 fps lalu diambil on 2s.
"""
import bpy, sys, os, json, math
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools'))
from gp_lib import Canvas, setup_scene

argv = sys.argv[sys.argv.index('--') + 1:]
src, outdir = argv[0], argv[1]
os.makedirs(outdir, exist_ok=True)
R = json.load(open(src))
S, BX, BZ = 3.6, 0.0, -4.05
PIV = {k: Vector(v) for k, v in R['pivots'].items()}

sc = setup_scene(640, 640, ortho=9.6)
sc.camera.location = (0.7, -10, -0.25)
sc.render.fps = 24
sc.frame_start, sc.frame_end = 1, 24

def W(p2):  # titik 2D karakter -> dunia
    return Vector((BX + p2[0] * S, 0.0, BZ + p2[1] * S))

PARENT = {'torso': None, 'legs': None, 'coat_back': 'torso', 'coat_front': 'torso', 'collar_back': 'torso',
          'collar_front': 'torso', 'head': 'torso', 'hair_back': 'head', 'hair_front': 'head', 'scarf_tail': 'collar_front'}
for X in 'LR':
    PARENT.update({f'arm_{X}_up': 'torso', f'arm_{X}_fore': f'arm_{X}_up', f'arm_{X}_hand': f'arm_{X}_fore'})
TAIL = {  # arah tulang (2D karakter) dari pivot
    'torso': (0, 0.55), 'legs': (0, -0.8), 'head': (0, 0.35), 'coat_back': (0, -1.1), 'coat_front': (0, -1.1),
    'collar_back': (0, 0.12), 'collar_front': (0, 0.12), 'hair_back': (0, -0.32), 'hair_front': (0.02, -0.18),
    'scarf_tail': (-0.3, -0.38)}

# ---------- armature ----------
arm_d = bpy.data.armatures.new("rig")
rig = bpy.data.objects.new("rig", arm_d)
sc.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='EDIT')
groups = R['order']
for g in groups:
    b = arm_d.edit_bones.new(g)
    h = W(PIV[g])
    if g in TAIL:
        t = W((PIV[g][0] + TAIL[g][0], PIV[g][1] + TAIL[g][1]))
    else:
        X = g.split('_')[1]
        nxt = {'up': f'arm_{X}_fore', 'fore': f'arm_{X}_hand'}.get(g.split('_')[2])
        t = W(PIV[nxt]) if nxt else W((PIV[g][0], PIV[g][1] - 0.12))
    b.head, b.tail, b.roll = h, t, 0.0
for g in groups:
    if PARENT.get(g):
        arm_d.edit_bones[g].parent = arm_d.edit_bones[PARENT[g]]
bpy.ops.object.mode_set(mode='OBJECT')

# sumbu lokal tulang yang sejajar sumbu Y dunia (rotasi di bidang layar)
AX = {}
for g in groups:
    m = arm_d.bones[g].matrix_local.to_3x3()
    cols = [m.col[i] for i in range(3)]
    i = max(range(3), key=lambda k: abs(cols[k].y))
    AX[g] = (i, 1 if cols[i].y > 0 else -1)

# ---------- potongan GP ----------
objs = {}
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
    C.obj.location = (wl.x, -0.02 * i, wl.z)  # urutan lapisan: makin depan makin dekat kamera
    bpy.context.view_layer.update()
    mw = C.obj.matrix_world.copy()
    C.obj.parent = rig
    C.obj.parent_type = 'BONE'
    C.obj.parent_bone = g
    bpy.context.view_layer.update()
    C.obj.matrix_world = mw
    objs[g] = C.obj

# ---------- animasi ----------
N = 12  # gambar (on 2s)
KEY = {  # derajat, positif = berlawanan jarum jam di layar
    'torso':      [0, 3, 4, -2, -7, -7, -6, -5, -3, -1, 0, 0],
    'head':       [0, -1, -2, 1, 3, 3, 3, 2, 1, 0, 0, 0],
    'arm_R_up':   [0, -20, -28, 30, 80, 82, 80, 72, 50, 25, 8, 0],
    'arm_R_fore': [0, 70, 110, 60, 5, 0, 2, 10, 30, 20, 8, 0],
    'arm_R_hand': [0, 10, 15, 5, -10, -10, -8, -5, 0, 0, 0, 0],
    'arm_L_up':   [0, 8, 12, 5, -15, -15, -12, -8, -4, -2, 0, 0],
    'arm_L_fore': [0, 40, 60, 70, 80, 80, 75, 60, 40, 20, 5, 0],
}
TX = [0, -0.05, -0.08, 0.05, 0.18, 0.20, 0.20, 0.18, 0.12, 0.06, 0.02, 0.0]  # geser badan (satuan dunia)

def at(lst, f):  # nilai halus per frame 24 fps (untuk fisika)
    x = (f - 1) / 2.0
    i = min(int(x), N - 2)
    t = min(1.0, x - i)
    return lst[i] + (lst[i + 1] - lst[i]) * (t * t * (3 - 2 * t))

# pegas teredam untuk gerak sekunder
SPR = {  # grup: (frekuensi Hz, redaman, gain rotasi, gain translasi, sudut induk)
    'hair_back':  (2.2, 0.30, 1.0, 320, ('torso', 'head')),
    'hair_front': (2.8, 0.35, 0.8, 220, ('torso', 'head')),
    'scarf_tail': (1.6, 0.25, 1.2, 420, ('torso',)),
    'coat_back':  (1.8, 0.50, 0.45, 110, ('torso',)),
    'coat_front': (2.2, 0.60, 0.25, 45, ('torso',)),
}
CLAMP = {'coat_front': 5, 'coat_back': 16, 'hair_front': 14, 'hair_back': 25, 'scarf_tail': 40}
F = 24
dt = 1.0 / 24
sec = {g: [0.0] * (F + 2) for g in SPR}
for g, (hz, z, gr, gt, par) in SPR.items():
    w = 2 * math.pi * hz
    phi, vel = 0.0, 0.0
    for f in range(1, F + 1):
        th = lambda ff: sum(at(KEY[p], max(1, min(F, ff))) for p in par)
        tx = lambda ff: at(TX, max(1, min(F, ff)))
        th_acc = (th(f + 1) - 2 * th(f) + th(f - 1)) / dt ** 2
        x_acc = (tx(f + 1) - 2 * tx(f) + tx(f - 1)) / dt ** 2
        acc = -w * w * phi - 2 * z * w * vel - gr * th_acc - gt * x_acc
        vel += acc * dt
        phi += vel * dt
        lim = CLAMP.get(g, 40)
        sec[g][f] = max(-lim, min(lim, phi))

def set_rot(g, deg):
    pb = rig.pose.bones[g]
    pb.rotation_mode = 'XYZ'
    i, sgn = AX[g]
    e = [0.0, 0.0, 0.0]
    e[i] = math.radians(deg) * sgn * -1  # Y dunia menjauhi kamera -> CCW layar = rotasi negatif
    pb.rotation_euler = e

for d in range(N):
    f = 1 + 2 * d
    for g in groups:
        if g in KEY:
            set_rot(g, KEY[g][d])
        elif g in SPR:
            set_rot(g, sec[g][f])
        else:
            set_rot(g, 0.0)
        rig.pose.bones[g].keyframe_insert('rotation_euler', frame=f)
    rig.pose.bones['torso'].location = (0, 0, 0)
    # geser badan: dalam ruang tulang torso, sumbu yang sejajar X dunia
    m = arm_d.bones['torso'].matrix_local.to_3x3().inverted()
    rig.pose.bones['torso'].location = m @ Vector((TX[d], 0, 0))
    rig.pose.bones['torso'].keyframe_insert('location', frame=f)
for fc in rig.animation_data.action.fcurves if hasattr(rig.animation_data.action, 'fcurves') else []:
    for kp in fc.keyframe_points:
        kp.interpolation = 'CONSTANT'
try:  # Blender 5.x: action berlapis (layered action)
    for layer in rig.animation_data.action.layers:
        for strip in layer.strips:
            for cb in strip.channelbags:
                for fc in cb.fcurves:
                    for kp in fc.keyframe_points:
                        kp.interpolation = 'CONSTANT'
except Exception as e:
    print('interp note', e)

# ---------- render on 2s ----------
for d in range(N):
    f = 1 + 2 * d
    sc.frame_set(f)
    sc.render.filepath = os.path.join(outdir, f"punch_{d:02d}.png")
    bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(outdir, '..', 'rig_punch.blend'))
json.dump({'secondary_deg': {g: [round(sec[g][1 + 2 * d], 2) for d in range(N)] for g in SPR}},
          open(os.path.join(outdir, 'secondary.json'), 'w'), indent=1)
print("OK", outdir)
