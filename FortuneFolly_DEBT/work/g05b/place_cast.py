"""G05b: taruh satu pemeran G04b (klip akting dari engine L03) di set master G05, simpan sebagai FILE SHOT baru.
Master tidak diubah (dibuka, ditambah, lalu save_as copy ke file lain).
blender -b <master.blend> --python work/g05b/place_cast.py -- <shot.json>
shot.json: {"scene", "level":[{"name","front_y","floor_z","x"}],"clip_blend","name","pos":[x,y,z_lantai],"yaw_deg","cam":{"name","pos":[..],"yaw_deg","pitch_deg","lens","fstop"},
            "shadow_dir":[dx,dy,dz], "render_method":{mat:method},"shadow_opacity","frames":[a,b],"out"}"""
import bpy, json, math, sys
from mathutils import Matrix, Vector

A = json.load(open(sys.argv[sys.argv.index('--') + 1:][0], encoding='utf-8'))
SC = bpy.data.scenes[A['scene']]
S_ROOT = 0.243            # skala karakter -> meter (sama dengan Oliver di lobi G05)
BZ, S = -4.05, 3.6        # konstanta L03 rig_anim.py: kaki (z=0) di BZ dalam ruang rig
NAME = A['name'].upper()

with bpy.data.libraries.load(A['clip_blend'], link=False) as (src, dst):
    dst.objects = [n for n in src.objects if n == 'rig' or n.startswith('gp_')]
objs = [o for o in dst.objects if o]
rig = next(o for o in objs if o.type == 'ARMATURE')

col = bpy.data.collections.new(f'{NAME}_{A["clip"]}')
SC.collection.children.link(col)
root = bpy.data.objects.new(f'{NAME}_root', None)
SC.collection.objects.link(root)
x, y, zf = A['pos']
root.location = (x, y, zf - BZ * S_ROOT)
root.rotation_euler = (0, 0, math.radians(A['yaw_deg']))
root.scale = (S_ROOT,) * 3
for o in objs:
    col.objects.link(o)
rig.parent = root

# bayangan kontak: salinan (data GP & aksi sama) direbahkan ke lantai sepanjang arah lampu, tint hitam
scol = bpy.data.collections.new(f'{NAME}_bayangan')
SC.collection.children.link(scol)
sroot = bpy.data.objects.new(f'{NAME}_bayangan_root', None)
scol.objects.link(sroot)
sroot.location, sroot.rotation_euler, sroot.scale = root.location.copy(), root.rotation_euler.copy(), root.scale.copy()
dx, dy, dz = A['shadow_dir']
a, b = dx / -dz, dy / -dz                    # geser per meter tinggi
e = 0.002                                     # sisa ketebalan supaya tidak z-fight
P = Matrix(((1, 0, a, -a * zf), (0, 1, b, -b * zf), (0, 0, e, (1 - e) * zf + 0.004), (0, 0, 0, 1)))
proj = bpy.data.objects.new(f'{NAME}_proyektor_bayangan', None)
scol.objects.link(proj)
sroot.parent = proj
sroot.matrix_parent_inverse = P
srig = rig.copy()
scol.objects.link(srig)
srig.parent = sroot
for o in objs:
    if o.type != 'GREASEPENCIL':
        continue
    s = o.copy()
    scol.objects.link(s)
    s.parent = srig
    s.parent_type, s.parent_bone = o.parent_type, o.parent_bone
    s.matrix_parent_inverse = o.matrix_parent_inverse.copy()
    t = s.modifiers.new('tint', 'GREASE_PENCIL_TINT'); t.color = (0, 0, 0); t.factor = 1.0
    op = s.modifiers.new('opacity', 'GREASE_PENCIL_OPACITY'); op.color_factor = A.get('shadow_opacity', 0.55)

# penyesuaian set khusus shot (di file shot saja; master tidak berubah)
for L in A.get('level', []):        # objek diluruskan & diletakkan: depan di front_y, dasar di floor_z
    o = bpy.data.objects[L['name']]
    sc = o.matrix_world.to_scale()
    o.parent = None
    o.matrix_world = Matrix.Diagonal((*sc, 1.0))
    bpy.context.view_layer.update()
    vs = [m.matrix_world @ v.co for m in o.children_recursive if m.type == 'MESH' for v in m.data.vertices]
    o.location += Vector((L.get('x', 0) - (min(v.x for v in vs) + max(v.x for v in vs)) / 2,
                          L['front_y'] - max(v.y for v in vs), L['floor_z'] - min(v.z for v in vs)))
    bpy.context.view_layer.update()
    print('LEVEL', o.name, tuple(round(c, 2) for c in o.location))

for mname, method in A.get('render_method', {}).items():   # mis. BLENDED -> DITHERED: dinding kereta tidak tembus
    bpy.data.materials[mname].surface_render_method = method
    print('RENDER_METHOD', mname, method)

# kamera shot
C = A['cam']
cd = bpy.data.cameras.new(C['name']); cd.lens = C['lens']
cam = bpy.data.objects.new(C['name'], cd)
SC.collection.objects.link(cam)
cam.location = C['pos']
cam.rotation_euler = (math.radians(90 + C.get('pitch_deg', 0)), 0, math.radians(C['yaw_deg']))
cd.dof.use_dof = True; cd.dof.focus_object = root; cd.dof.aperture_fstop = C.get('fstop', 2.8)
SC.camera = cam
SC.frame_start, SC.frame_end = A['frames']
SC.render.fps = 24
bpy.ops.wm.save_as_mainfile(filepath=A['out'], compress=True, copy=True)
print('PLACED', NAME, 'objs', len(objs), 'shadow', len(scol.objects), 'SAVED', A['out'])
