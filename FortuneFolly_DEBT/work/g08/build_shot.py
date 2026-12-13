"""G08 (turunan g07/build_shot.py yang disetujui; g07 tidak diubah): bangun file shot dari master G05 (tidak diubah) -> blender/shots/<OP>.blend.
blender -b <master.blend> --python work/g07/build_shot.py -- <shot.json>
Memakai place_char/add_prop dari g05b/place_cast.py, ditambah animasi:
  hide        : koleksi master yang disembunyikan (mis. Oliver master diganti klip lain)
  oliver      : {"offset", "action_from", "move":[[f,[dx,dy,dz]],...]}  geser waktu aksi Oliver master, ganti aksi rig, pindahkan akar (+ bayangan)
  slide       : [{"name","dir":[x,y,z],"keys":[[f,meter],...]}]  objek (mis. kereta) bergeser di ruang dunia
  prop_keys   : {"<prop>": [[f,[x,y,z],[rx,ry,rz]],...]}  posisi/rotasi dunia properti per kunci
  follow      : [{"prop","char","bone","offset_keys":[[f,[x,y,z]],...]}]  properti mengikuti tulang tokoh (dipanggang per frame)
  cam_keys    : [[f,{"pos":..,"yaw_deg":..,"pitch_deg":..,"roll_deg":..,"lens":..}],...]  kamera beranimasi
  use_cam     : nama kamera master yang dipakai (+ "cam_push": meter maju di frame akhir)
  tween       : 'BEZIER'/'LINEAR' -> pose tokoh di-tween (on 1s) alih-alih CONSTANT (on 2s)
  expr        : [{"char", "heads": [[f, head_still.blend | null]]}]  tukar kepala berekspresi mulai frame f (null = kepala netral asli)
  reuse       : [{"name", "pose_frame", "move":[[f,[dx,dy,dz]]], "tilt":[[f,deg]]}]  objek master dipindah ke adegan & dianimasi
  cast[].billboard : true -> akar tokoh diputar tiap frame agar kartu menghadap kamera
  frames      : [1, N] rentang lokal shot
"""
import bpy, json, math, sys
from pathlib import Path
from mathutils import Matrix, Vector, Euler as mathutils_euler
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'g05b'))
import place_cast as pc  # noqa: E402


def ease(t):
    return t * t * (3 - 2 * t)


def interp(keys, f):
    """kunci [[f, nilai]] -> nilai (smoothstep antar kunci, tahan di ujung). nilai = angka atau list."""
    if f <= keys[0][0]:
        return keys[0][1]
    for (f0, a), (f1, b) in zip(keys, keys[1:]):
        if f <= f1:
            t = ease((f - f0) / (f1 - f0))
            if isinstance(a, list):
                return [x + (y - x) * t for x, y in zip(a, b)]
            return a + (b - a) * t
    return keys[-1][1]


def shift_action(act, off):
    for fc in pc.all_fcurves(act):
        for kp in fc.keyframe_points:
            kp.co.x += off; kp.handle_left.x += off; kp.handle_right.x += off


def cam_rot(c):
    return (math.radians(90 + c.get('pitch_deg', 0)), math.radians(c.get('roll_deg', 0)), math.radians(c['yaw_deg']))


def main(A):
    SC = bpy.data.scenes[A['scene']]
    f0, f1 = A['frames']
    for name in A.get('hide', []):
        col = bpy.data.collections[name]
        col.hide_render = True; col.hide_viewport = True
        for o in [o for o in col.all_objects if o]:
            o.hide_render = True; o.hide_viewport = True
    if 'oliver' in A:                                   # Oliver master (klip pickup_mop): geser waktu + pindah akar
        O = A['oliver']
        if O.get('offset'):                             # semua aksi di koleksi Oliver (rig, pel, bayangan), masing-masing sekali
            acts = {o.animation_data.action for n in ('OLIVER_pickup_mop', 'OLIVER_bayangan')
                    for o in bpy.data.collections[n].all_objects if o and o.animation_data and o.animation_data.action}
            for act in acts:
                shift_action(act, O['offset'])
            print('OLIVER_SHIFT', sorted(a.name for a in acts), O['offset'])
        if O.get('action_from'):                        # ganti aksi rig Oliver (dan bayangannya) dengan klip lain
            with bpy.data.libraries.load(O['action_from'], link=False) as (src, dst):
                dst.objects = ['rig']
            tmp = dst.objects[0]; act = tmp.animation_data.action
            for n in ('OLIVER_pickup_mop', 'OLIVER_bayangan'):
                for o in bpy.data.collections[n].all_objects:
                    if o and o.type == 'ARMATURE':
                        o.animation_data.action = act
            bpy.data.objects.remove(tmp)
            print('OLIVER_ACTION', O['action_from'], act.name)
        if O.get('move'):                               # dipanggang per frame (smoothstep) agar sama dengan rencana kaki di klip
            for nm in ('OLIVER_root', 'OLIVER_bayangan_root'):
                o = bpy.data.objects[nm]; base = o.location.copy()
                for f in range(f0, f1 + 1):
                    o.location = base + Vector(interp(O['move'], f)); o.keyframe_insert('location', frame=f)
    roots, rigs = {}, {}
    for C in A.get('cast', []):
        roots[C['name']], rigs[C['name']] = pc.place_char(SC, C, A)
    for X in A.get('expr', []):                       # head swap: [{"char", "heads": [[frame, blend atau null=netral], ...]}]
        rig = rigs.get(X['char']) or next(c for c in bpy.data.objects['OLIVER_root'].children if c.type == 'ARMATURE')
        orig = next(o for o in rig.children if o.type == 'GREASEPENCIL' and o.parent_bone == 'head')
        heads = []
        for f, blend in X['heads']:
            if blend is None:
                heads.append((f, orig)); continue
            with bpy.data.libraries.load(blend, link=False) as (src, dst):
                dst.objects = ['gp_head']
            h = dst.objects[0]
            orig.users_collection[0].objects.link(h)
            h.parent = rig; h.parent_type = 'BONE'; h.parent_bone = 'head'
            h.matrix_parent_inverse = orig.matrix_parent_inverse.copy()
            h.name = f"{X['char']}_head_{Path(blend).parent.name}"
            heads.append((f, h))
        objs = [orig] + [h for _, h in heads if h is not orig]
        objs = list({id(o): o for o in objs}.values())
        def active(t):
            cur = orig
            for f, h in heads:
                if f <= t:
                    cur = h
            return cur
        for t in sorted({f0} | {f for f, _ in heads}):
            act = active(t)
            for o in objs:
                o.hide_render = o.hide_viewport = (o is not act)
                o.keyframe_insert('hide_render', frame=t); o.keyframe_insert('hide_viewport', frame=t)
        print('EXPR', X['char'], [(f, h.name) for f, h in heads])
    for L in A.get('level', []):
        o = bpy.data.objects[L['name']]
        sc = o.matrix_world.to_scale(); o.parent = None
        o.matrix_world = Matrix.Diagonal((*sc, 1.0)); bpy.context.view_layer.update()
        vs = [m.matrix_world @ v.co for m in o.children_recursive if m.type == 'MESH' for v in m.data.vertices]
        o.location += Vector((L.get('x', 0) - (min(v.x for v in vs) + max(v.x for v in vs)) / 2,
                              L['front_y'] - max(v.y for v in vs), L['floor_z'] - min(v.z for v in vs)))
        bpy.context.view_layer.update()
    for mname, method in A.get('render_method', {}).items():
        bpy.data.materials[mname].surface_render_method = method
    bpy.context.view_layer.update()
    for S in A.get('slide', []):                       # geser dunia sepanjang arah, dihitung ke ruang induk
        o = bpy.data.objects[S['name']]
        base = o.location.copy()
        M = (o.parent.matrix_world @ o.matrix_parent_inverse).to_3x3().inverted() if o.parent else Matrix.Identity(3)
        d = Vector(S['dir']).normalized()
        for f in range(f0, f1 + 1):
            o.location = base + M @ (d * interp(S['keys'], f)); o.keyframe_insert('location', frame=f)
        print('SLIDE', o.name, S['keys'])
    for R in A.get('reuse', []):                      # objek master dipakai ulang (mis. pel GP Oliver), dianimasi di ruang dunia
        o = bpy.data.objects[R['name']]
        SC.frame_set(R.get('pose_frame', f0)); M = o.matrix_world.copy()
        for c in list(o.users_collection):
            c.objects.unlink(o)
        SC.collection.objects.link(o)
        o.animation_data_clear(); o.parent = None; o.matrix_world = M
        o.hide_render = o.hide_viewport = False
        base, r0 = o.location.copy(), o.rotation_euler.copy()
        if 'loc' in R:                                 # posisi/rotasi awal absolut (dunia)
            base = Vector(R['loc'])
        if 'rot' in R:
            r0 = mathutils_euler([math.radians(v) for v in R['rot']])
        for f in range(f0, f1 + 1):
            o.location = base + Vector(interp(R['move'], f))
            o.rotation_euler = (r0.x, r0.y + math.radians(interp(R.get('tilt', [[f0, 0.0]]), f)), r0.z)
            o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
        print('REUSE', o.name, tuple(round(v, 2) for v in base))
    props = {}
    for P in A.get('props', []):
        props[P['name']] = pc.add_prop(SC, P, rigs)
    for name, keys in A.get('prop_keys', {}).items():
        o = props[name]
        for f, loc, rot in keys:
            o.location = loc; o.rotation_euler = [math.radians(r) for r in rot]
            o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
        for fc in pc.all_fcurves(o.animation_data.action):
            for kp in fc.keyframe_points:
                kp.interpolation = 'BEZIER'
    for F in A.get('follow', []):                      # dipanggang: tulang.tail + offset per frame
        o = props[F['prop']]; r = rigs[F['char']]
        for f in range(f0, f1 + 1):
            SC.frame_set(f)
            p = r.matrix_world @ r.pose.bones[F['bone']].tail
            o.location = p + Vector(interp(F['offset_keys'], f)); o.keyframe_insert('location', frame=f)
    if A.get('tween'):                                 # varian on 1s: kunci pose tokoh di-tween (bukan ditahan 2 frame)
        acts = {o.animation_data.action for o in SC.objects if o.type != 'CAMERA' and o.animation_data and o.animation_data.action
                and any(kp.interpolation == 'CONSTANT' for fc in pc.all_fcurves(o.animation_data.action) for kp in fc.keyframe_points)}
        for act in acts:
            for fc in pc.all_fcurves(act):
                if fc.data_path.startswith('hide'):
                    continue                           # visibilitas (head swap) tetap tegas
                for kp in fc.keyframe_points:
                    kp.interpolation = A['tween']
        print('TWEEN', A['tween'], sorted(a.name for a in acts))
    if A.get('use_cam'):                               # kamera master, opsional dorong maju
        cam = bpy.data.objects[A['use_cam']]
        if A.get('cam_push'):
            fwd = cam.matrix_world.to_3x3() @ Vector((0, 0, -1)); base = cam.location.copy()
            cam.keyframe_insert('location', frame=f0)
            cam.location = base + fwd * A['cam_push']; cam.keyframe_insert('location', frame=f1)
    else:
        C = A['cam']
        cd = bpy.data.cameras.new(C['name']); cd.lens = C['lens']
        cam = bpy.data.objects.new(C['name'], cd); SC.collection.objects.link(cam)
        cam.location = C['pos']; cam.rotation_euler = cam_rot(C)
        foc = C.get('focus')
        cd.dof.use_dof = True; cd.dof.aperture_fstop = C.get('fstop', 2.8)
        cd.dof.focus_object = roots.get(foc) or bpy.data.objects.get(foc or '') or next(iter(roots.values()), None)
        for f, k in A.get('cam_keys', []):
            c = dict(C, **k)
            cam.location = c['pos']; cam.rotation_euler = cam_rot(c); cd.lens = c['lens']
            cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)
            cd.keyframe_insert('lens', frame=f)
    SC.camera = cam
    for C in A.get('cast', []):                        # kartu 2D selalu menghadap kamera yang bergerak
        if C.get('billboard'):
            r = roots[C['name']]
            for f in range(f0, f1 + 1):
                SC.frame_set(f)
                c, p = cam.matrix_world.translation, r.matrix_world.translation
                r.rotation_euler[2] = math.atan2(p.y - c.y, p.x - c.x) - math.pi / 2
                r.keyframe_insert('rotation_euler', index=2, frame=f)
            print('BILLBOARD', C['name'])
    SC.frame_start, SC.frame_end = f0, f1
    SC.render.fps = 24
    bpy.ops.wm.save_as_mainfile(filepath=A['out'], compress=True, copy=True)
    print('SAVED', A['out'])


if __name__ == '__main__':
    main(json.load(open(sys.argv[sys.argv.index('--') + 1:][0], encoding='utf-8')))
