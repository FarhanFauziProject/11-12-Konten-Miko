# DIAGNOSTIC benchmark only. Not a visual master, not a style reference.
# Run: blender -b [file.blend] -P bench_scene.py -- <scene> <profile> <out_dir> <frames>
#   scene:   gp_closeup (uses the opened engine .blend as-is) | city_stress | fx_stress
#   profile: eevee540 | eevee1080 | cycles_optix1080 | cycles_cuda1080
#   frames:  "1,7,13" or "1-28"
# The engine .blend is opened read-only: this script never saves.
import bpy, sys, time, random, math
from pathlib import Path
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
scene_kind, profile, out_dir, frames_arg = argv[:4]
ENGINE_BLEND = Path(__file__).resolve().parents[3] / 'L03_motion/frames/punch/punch.blend'

def parse_frames(a):
    if '-' in a:
        lo, hi = map(int, a.split('-')); return list(range(lo, hi + 1))
    return [int(x) for x in a.split(',')]

t_load = time.monotonic()

def append_character(target_coll):
    """Append the engine's GP character + rig (read-only from punch.blend)."""
    with bpy.data.libraries.load(str(ENGINE_BLEND), link=False) as (src, dst):
        dst.objects = [n for n in src.objects]
    char = bpy.data.collections.new('CHAR_SRC')
    for o in dst.objects:
        if o is not None and o.type != 'CAMERA':
            char.objects.link(o)
    return char

def instance(char, loc, scale=1.0, rot_z=0.0):
    e = bpy.data.objects.new('char_inst', None)
    e.instance_type = 'COLLECTION'; e.instance_collection = char
    e.location = loc; e.scale = (scale,) * 3; e.rotation_euler.z = rot_z
    bpy.context.scene.collection.objects.link(e)
    return e

def mat(name, rgb, emit=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = (*rgb, 1)
    if emit:
        b.inputs['Emission Color'].default_value = (*rgb, 1)
        b.inputs['Emission Strength'].default_value = emit
    return m

def persp_camera(loc, target, lens=35):
    bpy.ops.object.camera_add(location=loc)
    cam = bpy.context.object; cam.data.lens = lens
    cam.rotation_euler = (Vector(target) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.camera = cam

def build_city():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene; random.seed(7)
    s.frame_start, s.frame_end, s.render.fps = 1, 24, 24
    bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, -4.05))
    bpy.context.object.data.materials.append(mat('ground', (0.25, 0.25, 0.28)))
    mats = [mat(f'b{i}', (random.random()*.5+.3, random.random()*.4+.3, random.random()*.4+.3)) for i in range(8)]
    win = mat('window', (1.0, 0.8, 0.45), emit=6)
    for i in range(400):  # buildings
        x, y = random.uniform(-90, 90), random.uniform(15, 160)
        h = random.uniform(6, 45)
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, -4.05 + h / 2))
        o = bpy.context.object; o.scale = (random.uniform(4, 10), random.uniform(4, 10), h)
        o.data.materials.append(random.choice(mats))
        if i % 4 == 0:
            bpy.ops.mesh.primitive_plane_add(size=1, location=(x, y - o.scale.y / 2 - .05, -4.05 + h * .6))
            w = bpy.context.object; w.rotation_euler.x = math.pi / 2; w.scale = (o.scale.x * .7, h * .5, 1)
            w.data.materials.append(win)
    bpy.ops.object.light_add(type='SUN', location=(0, 0, 50)); sun = bpy.context.object
    sun.rotation_euler = (math.radians(50), 0, math.radians(30)); sun.data.energy = 3
    for i in range(30):  # street lights
        bpy.ops.object.light_add(type='POINT', location=(random.uniform(-40, 40), random.uniform(0, 60), 2))
        bpy.context.object.data.energy = 800
    char = append_character(None)
    for i in range(24):  # crowd: 24 instances of the engine character
        instance(char, (random.uniform(-25, 25), random.uniform(2, 40), 0), rot_z=0)
    persp_camera((0, -28, 6), (0, 20, 2), lens=28)

def build_fx():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene; random.seed(3)
    s.frame_start, s.frame_end, s.render.fps = 1, 24, 24
    bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 0, -4.05))
    bpy.context.object.data.materials.append(mat('floor', (0.2, 0.2, 0.22)))
    # volume fog in a box around the action
    bpy.ops.mesh.primitive_cube_add(size=30, location=(0, 8, 6))
    fog = bpy.context.object; fm = bpy.data.materials.new('fog'); fm.use_nodes = True
    nt = fm.node_tree; [nt.nodes.remove(n) for n in list(nt.nodes) if n.type == 'BSDF_PRINCIPLED']
    vol = nt.nodes.new('ShaderNodeVolumePrincipled'); vol.inputs['Density'].default_value = 0.04
    outn = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); nt.links.new(vol.outputs[0], outn.inputs['Volume'])
    fog.data.materials.append(fm)
    # particle burst: 20k emissive coins
    bpy.ops.mesh.primitive_ico_sphere_add(radius=0.8, location=(0, 6, 0)); em = bpy.context.object
    bpy.ops.mesh.primitive_cylinder_add(radius=0.15, depth=0.03, location=(0, -50, -50)); coin = bpy.context.object
    coin.data.materials.append(mat('coin', (1.0, 0.75, 0.2), emit=3))
    ps = em.modifiers.new('burst', 'PARTICLE_SYSTEM').particle_system.settings
    ps.count = 20000; ps.frame_start = 1; ps.frame_end = 6; ps.lifetime = 60
    ps.normal_factor = 6; ps.factor_random = 3; ps.render_type = 'OBJECT'; ps.instance_object = coin
    ps.use_rotations = True; ps.angular_velocity_factor = 6
    em.show_instancer_for_render = False  # hide emitter mesh, keep particles (hide_render would hide both)  # source coin sits at (0,-50,-50), outside the camera
    for i in range(6):
        bpy.ops.object.light_add(type='POINT', location=(random.uniform(-8, 8), random.uniform(0, 14), random.uniform(0, 6)))
        bpy.context.object.data.energy = 1500
    char = append_character(None)
    instance(char, (-3, 2, 0)); instance(char, (3, 4, 0))
    persp_camera((0, -16, 2), (0, 6, 0), lens=35)
    s.render.use_motion_blur = True

if scene_kind == 'city_stress':
    build_city()
elif scene_kind == 'fx_stress':
    build_fx()
elif scene_kind != 'gp_closeup':
    raise SystemExit('unknown scene ' + scene_kind)

s = bpy.context.scene
P = {
    'eevee540':        dict(engine='EEVEE', w=960, h=540, samples=32),
    'eevee1080':       dict(engine='EEVEE', w=1920, h=1080, samples=32),
    'cycles_optix1080': dict(engine='CYCLES', device='OPTIX', w=1920, h=1080, samples=64),
    'cycles_cuda1080':  dict(engine='CYCLES', device='CUDA', w=1920, h=1080, samples=64),
}[profile]

if P['engine'] == 'EEVEE':
    s.render.engine = 'BLENDER_EEVEE'
    s.eevee.taa_render_samples = P['samples']
    if len(argv) > 4:  # optional shadow pool test
        s.eevee.shadow_pool_size = argv[4]; print('SHADOW_POOL', s.eevee.shadow_pool_size, flush=True)
else:
    try:
        s.render.engine = 'CYCLES'
    except TypeError as e:
        raise SystemExit('CYCLES not available: ' + str(e))
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type = P['device']; prefs.refresh_devices()
    gpus = [d for d in prefs.devices if d.type == P['device']]
    if not gpus:
        raise SystemExit('NO_DEVICE ' + P['device'])
    for d in prefs.devices:
        d.use = d in gpus
    s.cycles.device = 'GPU'; s.cycles.samples = P['samples']; s.cycles.use_denoising = True
    print('GPU_DEVICES', [(d.name, d.type, d.use) for d in prefs.devices], flush=True)

s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = P['w'], P['h'], 100
s.render.image_settings.file_format = 'PNG'
out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
print('LOAD_SECONDS', round(time.monotonic() - t_load, 3), 'ENGINE', s.render.engine, flush=True)

for f in parse_frames(frames_arg):
    s.frame_set(f)
    s.render.filepath = str(out / f'{f:06d}.png')
    t = time.monotonic()
    bpy.ops.render.render(write_still=True)
    print('FRAME', f, 'SECONDS', round(time.monotonic() - t, 3), flush=True)
