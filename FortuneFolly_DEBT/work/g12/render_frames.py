"""G12: render frame tertentu satu file shot pada profil tertentu (benchmark/kandidat, bukan antrean final).
blender -b <shot.blend> --python work/g12/render_frames.py -- <out_dir> <profile_json> <frames: 'all' | '1,48,96'>"""
import bpy, sys, time, os, json
a = sys.argv[sys.argv.index('--') + 1:]
out, prof, fr = a[0], json.loads(a[1]), a[2]
sc = bpy.context.scene
os.makedirs(out, exist_ok=True)
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = prof['width'], prof['height'], 100
sc.render.fps = prof['fps']
sc.eevee.taa_render_samples = prof['samples']
try:
    sc.eevee.shadow_pool_size = prof['shadow_pool_size']
except Exception as e:
    print('SHADOW_POOL_FAIL', e)
sc.render.image_settings.file_format = 'PNG'
frames = range(sc.frame_start, sc.frame_end + 1) if fr == 'all' else [int(x) for x in fr.split(',')]
print('ENGINE', sc.render.engine, 'res', prof['width'], prof['height'], 'smp', prof['samples'], 'pool', sc.eevee.shadow_pool_size, 'frames', sc.frame_start, sc.frame_end)
t0 = time.time(); ts = []
for f in frames:
    t = time.time(); sc.frame_set(f)
    sc.render.filepath = os.path.join(out, f'f{f:03d}.png')
    bpy.ops.render.render(write_still=True, scene=sc.name); ts.append(round(time.time() - t, 2))
print('FRAME_TIMES', json.dumps(ts))
print(f'RENDER_OK {len(ts)} frames {time.time() - t0:.1f}s')
