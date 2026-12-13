"""G05b/G06: taruh pemeran/figuran (klip akting dari engine L03) + properti sederhana di set master G05, simpan sebagai FILE SHOT baru.
Master tidak diubah (dibuka, ditambah, lalu save_as copy ke file lain).
blender -b <master.blend> --python work/g05b/place_cast.py -- <shot.json>
shot.json: {"scene", "cast":[{"name","clip_blend","clip","pos":[x,y,z_lantai],"yaw_deg","mirror","shadow","offset"}] (atau satu tokoh di level atas),
            "level":[{"name","front_y","floor_z","x"}], "render_method":{mat:method}, "props":[{"kind","name","size","loc","rot","color","attach"}],
            "cam":{"name","pos","yaw_deg","pitch_deg","lens","fstop","focus"}, "shadow_dir":[dx,dy,dz], "shadow_opacity", "frames":[a,b], "out"}"""
import bpy, json, math, sys
from mathutils import Matrix, Vector

S_ROOT = 0.243            # skala karakter -> meter (sama dengan Oliver di lobi G05)
BZ, S = -4.05, 3.6        # konstanta L03 rig_anim.py: kaki (z=0) di BZ dalam ruang rig


def all_fcurves(act):
    if hasattr(act, 'fcurves'):
        yield from act.fcurves
    for layer in getattr(act, 'layers', []):
        for strip in layer.strips:
            for cb in strip.channelbags:
                yield from cb.fcurves


def place_char(SC, C, A):
    """satu tokoh: rig + 22 GP dari klip, akar berskala, opsional cermin/geser waktu, bayangan kontak."""
    NAME = C['name'].upper()
    with bpy.data.libraries.load(C['clip_blend'], link=False) as (src, dst):
        dst.objects = [n for n in src.objects if n == 'rig' or n.startswith('gp_')]
    objs = [o for o in dst.objects if o]
    rig = next(o for o in objs if o.type == 'ARMATURE')
    if C.get('offset'):                       # geser klip: gambar klip f tampil di frame adegan f+offset
        act = rig.animation_data.action = rig.animation_data.action.copy()
        for fc in all_fcurves(act):
            for kp in fc.keyframe_points:
                kp.co.x += C['offset']; kp.handle_left.x += C['offset']; kp.handle_right.x += C['offset']
    col = bpy.data.collections.new(f'{NAME}_{C["clip"]}')
    SC.collection.children.link(col)
    root = bpy.data.objects.new(f'{NAME}_root', None)
    SC.collection.objects.link(root)
    x, y, zf = C['pos']
    root.location = (x, y, zf - BZ * S_ROOT)
    root.rotation_euler = (0, 0, math.radians(C['yaw_deg']))
    root.scale = (-S_ROOT if C.get('mirror') else S_ROOT, S_ROOT, S_ROOT)
    for o in objs:
        col.objects.link(o)
    rig.parent = root
    n_sh = 0
    if C.get('shadow', True):                 # salinan (data GP & aksi sama) direbahkan ke lantai sepanjang arah lampu, tint hitam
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
        n_sh = len(scol.objects)
    print('PLACED', NAME, 'objs', len(objs), 'shadow', n_sh)
    return root, rig


def mat(name, hexcol, emit=0.0):
    m = bpy.data.materials.new(name)
    c = tuple(int(hexcol[i:i + 2], 16) / 255 for i in (1, 3, 5)) + (1,)
    bsdf = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    bsdf.inputs['Base Color'].default_value = c
    bsdf.inputs['Roughness'].default_value = 0.6
    if emit:
        bsdf.inputs['Emission Color'].default_value = c
        bsdf.inputs['Emission Strength'].default_value = emit
    return m


def add_prop(SC, P, rigs):
    """properti sederhana (kotak/bidang/bola) — penanda storyboard; bisa menempel ke tulang tokoh (attach)."""
    kind, sz = P['kind'], P.get('size', [0.3, 0.3, 0.3])
    if kind == 'sphere':
        bpy.ops.mesh.primitive_uv_sphere_add(radius=sz[0], segments=16, ring_count=8)
    elif kind == 'plane':
        bpy.ops.mesh.primitive_plane_add(size=1)
    else:
        bpy.ops.mesh.primitive_cube_add(size=1)
    o = bpy.context.active_object
    for c in o.users_collection:
        c.objects.unlink(o)
    SC.collection.objects.link(o)
    o.name = P['name']
    if kind != 'sphere':
        o.scale = sz
    o.rotation_euler = [math.radians(r) for r in P.get('rot', [0, 0, 0])]
    o.data.materials.append(mat(P['name'] + '_mat', P.get('color', '#8A5A3A'), P.get('emit', 0.0)))
    if 'attach' in P:                          # di atas tulang tokoh pada frame tertentu (posisi dunia, tidak ikut bergerak)
        who, bone, f, off = P['attach']['char'], P['attach']['bone'], P['attach']['frame'], P['attach'].get('offset', [0, 0, 0])
        SC.frame_set(f)
        r = rigs[who]
        p = r.matrix_world @ r.pose.bones[bone].tail
        o.location = p + Vector(off)
    else:
        o.location = P['loc']
    return o


def main(A):
    SC = bpy.data.scenes[A['scene']]
    cast = A['cast'] if 'cast' in A else [A]
    roots, rigs = {}, {}
    for C in cast:
        roots[C['name']], rigs[C['name']] = place_char(SC, C, A)
    for L in A.get('level', []):        # objek diluruskan & diletakkan: depan di front_y, dasar di floor_z (di file shot saja)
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
    bpy.context.view_layer.update()
    for P in A.get('props', []):
        add_prop(SC, P, rigs)
    C = A['cam']
    cd = bpy.data.cameras.new(C['name']); cd.lens = C['lens']
    cam = bpy.data.objects.new(C['name'], cd)
    SC.collection.objects.link(cam)
    cam.location = C['pos']
    cam.rotation_euler = (math.radians(90 + C.get('pitch_deg', 0)), 0, math.radians(C['yaw_deg']))
    cd.dof.use_dof = True; cd.dof.focus_object = roots.get(C.get('focus')) or bpy.data.objects.get(C.get('focus') or '') or next(iter(roots.values()), None); cd.dof.aperture_fstop = C.get('fstop', 2.8)
    SC.camera = cam
    SC.frame_start, SC.frame_end = A['frames']
    SC.render.fps = 24
    bpy.ops.wm.save_as_mainfile(filepath=A['out'], compress=True, copy=True)
    print('SAVED', A['out'])


if __name__ == '__main__':
    main(json.load(open(sys.argv[sys.argv.index('--') + 1:][0], encoding='utf-8')))
