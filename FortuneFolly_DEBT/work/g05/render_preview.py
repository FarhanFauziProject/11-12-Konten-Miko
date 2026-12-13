"""G05: render preview satu master .blend (headless, EEVEE di GPU).
blender -b <master.blend> --python work/g05/render_preview.py -- <scene> <camera> <out.png> [frame]"""
import bpy, sys, time
a = sys.argv[sys.argv.index('--') + 1:]
scene, cam, out = a[0], a[1], a[2]
frame = int(a[3]) if len(a) > 3 else 1
sc = bpy.data.scenes[scene]
sc.camera = bpy.data.objects[cam]
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1920, 1080, 100
try:
    sc.eevee.taa_render_samples = 32
except AttributeError:
    pass
sc.render.image_settings.file_format = 'PNG'
sc.render.filepath = out
sc.frame_set(frame)
print('ENGINE', sc.render.engine)
t = time.time()
bpy.ops.render.render(write_still=True, scene=sc.name)
print(f'RENDER_OK {out} {time.time() - t:.1f}s')
