"""G07: bangun file shot animatic dari master G05 (tidak diubah) -> blender/shots/<OP>.blend.
blender -b <master.blend> --python work/g07/build_shot.py -- <shot.json>
Memakai place_char/add_prop dari g05b/place_cast.py, ditambah animasi:
  hide        : koleksi master yang disembunyikan (mis. Oliver master diganti klip lain)
  oliver      : {"offset", "move":[[f,[dx,dy,dz]],...]}  geser waktu aksi Oliver master & pindahkan akarnya (dan bayangannya)
  slide       : [{"name","dir":[x,y,z],"keys":[[f,meter],...]}]  objek (mis. kereta) bergeser di ruang dunia
  prop_keys   : {"<prop>": [[f,[x,y,z],[rx,ry,rz]],...]}  posisi/rotasi dunia properti per kunci
  follow      : [{"prop","char","bone","offset_keys":[[f,[x,y,z]],...]}]  properti mengikuti tulang tokoh (dipanggang per frame)
  cam_keys    : [[f,{"pos":..,"yaw_deg":..,"pitch_deg":..,"roll_deg":..,"lens":..}],...]  kamera beranimasi
  use_cam     : nama kamera master yang dipakai (+ "cam_push": meter maju di frame akhir)
  frames      : [1, N] rentang lokal shot
"""
import bpy, json, math, sys
from pathlib import Path
from mathutils import Matrix, Vector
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
        if O.get('move'):
            for nm in ('OLIVER_root', 'OLIVER_bayangan_root'):
                o = bpy.data.objects[nm]; base = o.location.copy()
                for f, d in O['move']:
                    o.location = base + Vector(d); o.keyframe_insert('location', frame=f)
    roots, rigs = {}, {}
    for C in A.get('cast', []):
        roots[C['name']], rigs[C['name']] = pc.place_char(SC, C, A)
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
    SC.frame_start, SC.frame_end = f0, f1
    SC.render.fps = 24
    bpy.ops.wm.save_as_mainfile(filepath=A['out'], compress=True, copy=True)
    print('SAVED', A['out'])


if __name__ == '__main__':
    main(json.load(open(sys.argv[sys.argv.index('--') + 1:][0], encoding='utf-8')))
