"""G07: render animatic satu file shot (review, bukan master). On 2s: render tiap 2 frame, ditahan di pasca.
blender -b <shot.blend> --python work/g07/render_anim.py -- <out_dir> [step=2] [percent=50] [samples=16]"""
import bpy, sys, time, os
a = sys.argv[sys.argv.index('--') + 1:]
out = a[0]; step = int(a[1]) if len(a) > 1 else 2; pct = int(a[2]) if len(a) > 2 else 50; smp = int(a[3]) if len(a) > 3 else 16
sc = bpy.context.scene
os.makedirs(out, exist_ok=True)
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1920, 1080, pct
try:
    sc.eevee.taa_render_samples = smp
except AttributeError:
    pass
sc.render.image_settings.file_format = 'PNG'
print('ENGINE', sc.render.engine, 'scene', sc.name, 'cam', sc.camera.name, 'frames', sc.frame_start, sc.frame_end)
t0 = time.time(); n = 0
for f in range(sc.frame_start, sc.frame_end + 1, step):
    sc.frame_set(f)
    sc.render.filepath = os.path.join(out, f'f{f:03d}.png')
    bpy.ops.render.render(write_still=True, scene=sc.name); n += 1
print(f'RENDER_OK {n} frames {time.time() - t0:.1f}s')
