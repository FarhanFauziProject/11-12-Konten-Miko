"""G04 prop pass (tambahan, engine tidak diubah): buka .blend hasil rig_anim.py, tambah prop Grease Pencil, render ulang on 2s.
blender -b <out>/<klip>.blend --python g04_props.py -- clips/<klip>.json <out_dir>
Prop:
  mop   : tergeletak di lantai sampai gambar 'grab'; sesudahnya titik genggam mengikuti tulang tangan (pivot di genggaman),
          sudut pel dihitung supaya kepala pel tidak menembus lantai: phi = asin((z_genggam - lantai) / panjang_ke_kepala).
  chair : kursi statis di belakang tokoh, dudukan setinggi seat_z.
Laporan kontak (posisi genggam, kepala pel vs lantai) ditulis ke <out_dir>/<klip>_props.json."""
import bpy, sys, os, json, math
from mathutils import Vector
TOOLS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'tools')
sys.path.insert(0, os.path.abspath(TOOLS))
from gp_lib import Canvas  # noqa: E402

argv = sys.argv[sys.argv.index('--') + 1:]
meta = json.load(open(os.path.abspath(argv[0])))
outdir = os.path.abspath(argv[1])
S, BZ = 3.6, -4.05
sc = bpy.context.scene
rig = bpy.data.objects['rig']
N, NAME = meta['n'], meta['name']
report = {'clip': NAME, 'props': []}


def to_char(w):  # dunia -> satuan karakter
    return ((w.x) / S, (w.z - BZ) / S)


def hand_grip(bone, frame, along=0.15):   # genggaman di telapak (tangan revisi keterbacaan 1.65x)
    sc.frame_set(frame)
    pb = rig.pose.bones[bone]
    h = rig.matrix_world @ pb.head
    t = rig.matrix_world @ pb.tail
    d = (t - h).normalized()
    return h + d * (along * S)


def y_of(group):
    o = bpy.data.objects.get('gp_' + group)
    return o.location.y if o and not o.parent else (o.matrix_world.translation.y if o else 0.0)


for pr in meta['props']:
    if pr['type'] == 'mop':
        L, top = pr['length'], pr['grip_from_top']
        head_len = L - top
        C = Canvas('prop_mop', layers=('main',))
        # handle (biru plastik) dari puncak (-top) ke soket (head_len-0.1)
        hw = 0.012
        C.fill([(-top, -hw), (head_len - 0.10, -hw), (head_len - 0.10, hw), (-top, hw)], '#4C78A8', 'main')
        C.fill([(-top, hw * 0.1), (head_len - 0.10, hw * 0.1), (head_len - 0.10, hw), (-top, hw)], '#7FA6CF', 'main')
        C.stroke([(-top, -hw), (head_len - 0.10, -hw), (head_len - 0.10, hw), (-top, hw)], 'main', '#111014', 0.0055, cyclic=True)
        # soket logam
        so = [(head_len - 0.11, -0.022), (head_len - 0.06, -0.030), (head_len - 0.06, 0.030), (head_len - 0.11, 0.022)]
        C.fill(so, '#B9B6C2', 'main'); C.stroke(so, 'main', '#111014', 0.0055, cyclic=True)
        # kepala pel tali (putih kusam) melebar
        strands = []
        for i in range(9):
            a = -0.5 + i / 8
            strands.append([(head_len - 0.07, a * 0.05), (head_len + 0.03, a * 0.10), (head_len + 0.10, a * 0.13 + 0.01 * math.sin(i * 2.1))])
        body = [(head_len - 0.07, -0.032), (head_len + 0.03, -0.065), (head_len + 0.11, -0.075), (head_len + 0.12, 0.0),
                (head_len + 0.11, 0.075), (head_len + 0.03, 0.065), (head_len - 0.07, 0.032)]
        C.fill(body, '#E9E4D6', 'main')
        C.fill([(head_len - 0.02, -0.05), (head_len + 0.10, -0.072), (head_len + 0.11, -0.02), (head_len + 0.0, -0.02)], '#BDB4A0', 'main')
        for st in strands:
            C.stroke(st, 'main', '#9C947F', 0.0035, taper=(False, True))
        C.stroke(body, 'main', '#111014', 0.007, cyclic=True)
        C.obj.scale = (S, S, S)
        C.obj.rotation_mode = 'XYZ'
        mop = C.obj
        mop.location.y = y_of('arm_R_hand') + 0.01
        g = pr['grab']
        Gg = hand_grip(pr['bone'], 1 + 2 * g)
        TIP = 0.11                                  # ujung tali melewati titik head_len
        reach = head_len + TIP                       # genggam -> ujung tali
        # tergeletak: ujung atas gagang & kepala pel sama-sama menyentuh lantai -> gagang miring sedikit
        lie = math.asin((0.075 - 0.012) / L)
        rest_z = 0.012 + top * math.sin(lie)
        rows = []
        for d in range(N):
            f = 1 + 2 * d
            if d < g:
                loc, phi = Vector((Gg.x, mop.location.y, BZ + rest_z * S)), -lie
            else:
                G = hand_grip(pr['bone'], f)
                gz = to_char(G)[1]
                # kepala pel menyeret di lantai: sin(phi) = tinggi genggam / jangkauan; minimal sudut tergeletak
                phi = max(-lie, math.asin(max(-1.0, min(1.0, (gz - 0.075 * math.cos(math.asin(min(1, max(0, gz / reach))))) / reach))))
                loc = Vector((G.x, mop.location.y, G.z))
            mop.location = loc
            mop.rotation_euler = (0.0, phi, 0.0)
            mop.keyframe_insert('location', frame=f)
            mop.keyframe_insert('rotation_euler', frame=f)
            gx, gz = to_char(loc)
            headz = gz - reach * math.sin(phi) - 0.075 * math.cos(phi)   # titik terendah kepala pel
            hand = to_char(hand_grip(pr['bone'], f))
            rows.append({'d': d, 'grip': [round(gx, 4), round(gz, 4)], 'phi_deg': round(math.degrees(phi), 1),
                         'mop_head_z': round(headz, 4), 'hand_to_grip': round(math.dist(hand, (gx, gz)), 4) if d >= g else None})
        report['props'].append({'id': pr['id'], 'grab': g, 'rows': rows})
    elif pr['type'] == 'chair':
        C = Canvas('prop_chair', layers=('main',))
        sz, sx = pr['seat_z'], pr['seat_x']
        x0, x1 = sx - 0.27, sx + 0.29
        ink = '#111014'
        def shape(p, col, r=0.007):
            C.fill(p, col, 'main'); C.stroke(p, 'main', ink, r, cyclic=True)
        for lx in (x0 + 0.03, x1 - 0.05):            # kaki belakang lalu depan (tampak 3/4)
            shape([(lx, 0.0), (lx + 0.035, 0.0), (lx + 0.03, sz - 0.04), (lx + 0.005, sz - 0.04)], '#2B2321')
        shape([(x0 - 0.02, sz + 0.02), (x0 + 0.07, sz + 0.02), (x0 + 0.05, sz + 0.66), (x0 - 0.05, sz + 0.62)], '#4A3A46')   # sandaran
        shape([(x0 - 0.01, sz + 0.30), (x0 + 0.04, sz + 0.30), (x0 + 0.03, sz + 0.60), (x0 - 0.035, sz + 0.57)], '#5E4C5A', 0.004)
        shape([(x0, sz - 0.05), (x1, sz - 0.05), (x1 + 0.02, sz), (x0 + 0.04, sz + 0.03)], '#4A3A46')                     # dudukan
        shape([(x0 + 0.06, sz + 0.0), (x1 - 0.02, sz - 0.01), (x1, sz), (x0 + 0.07, sz + 0.025)], '#6A5766', 0.004)
        C.obj.scale = (S, S, S)
        C.obj.location = (0.0, 0.5, BZ)
        report['props'].append({'id': pr['id'], 'seat_z': sz, 'seat_x': sx})

# Jas kerja Oliver selutut: skala mantel otomatis engine (memendek saat pinggul turun, dibuat untuk mantel panjang tokoh tes)
# membuka kemeja di punggung saat membungkuk. Di pass G04 skala dikembalikan ke 1 (tulang mantel tetap ikut torso + pegas).
COAT_SCALE = meta.get('coat_scale', 1.0)
for g in ('coat_back', 'coat_front'):
    pb = rig.pose.bones[g]
    for d in range(N):
        pb.scale = (1, COAT_SCALE, 1)
        pb.keyframe_insert('scale', frame=1 + 2 * d)
report['coat_scale'] = COAT_SCALE

# semua kunci CONSTANT (on 2s)
for o in bpy.data.objects:
    if (o.name.startswith('prop_') or o.name == 'rig') and o.animation_data and o.animation_data.action:
        act = o.animation_data.action
        fcs = list(getattr(act, 'fcurves', []))
        for layer in getattr(act, 'layers', []):
            for strip in layer.strips:
                for cb in strip.channelbags:
                    fcs += list(cb.fcurves)
        for fc in fcs:
            for kp in fc.keyframe_points:
                kp.interpolation = 'CONSTANT'

for d in range(N):
    sc.frame_set(1 + 2 * d)
    sc.render.filepath = os.path.join(outdir, f'{NAME}_{d:02d}.png')
    bpy.ops.render.render(write_still=True)
    if not os.path.isfile(sc.render.filepath):
        raise RuntimeError('PNG tidak tersimpan: ' + sc.render.filepath)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(outdir, f'{NAME}_props.blend'))
json.dump(report, open(os.path.join(outdir, f'{NAME}_props.json'), 'w', encoding='utf-8', newline='\n'), indent=1)
print('OK props', NAME)
