"""G10: periksa satu file shot (baca saja, tidak disimpan): kamera, rentang frame, engine, pustaka tertaut, gambar eksternal & hilang,
objek GP beranimasi. blender -b <shot.blend> --python work/g10/inspect_blend.py -- <out.json>"""
import bpy, sys, json, os
out = sys.argv[sys.argv.index('--') + 1]
sc = bpy.context.scene
imgs = []
for im in bpy.data.images:
    if im.source == 'FILE' and not im.packed_file and im.filepath:
        p = bpy.path.abspath(im.filepath)
        imgs.append(dict(name=im.name, path=os.path.normpath(p), exists=os.path.exists(p), users=im.users))
anim = sorted({o.name for o in bpy.data.objects if o.animation_data and o.animation_data.action})
rep = dict(scene=sc.name, camera=sc.camera.name if sc.camera else None, start=sc.frame_start, end=sc.frame_end, fps=sc.render.fps,
           engine=sc.render.engine, libraries=[l.filepath for l in bpy.data.libraries], images_external=imgs,
           n_objects=len(sc.objects), n_gp=sum(1 for o in sc.objects if o.type in ('GREASEPENCIL', 'GPENCIL')), animated=len(anim))
json.dump(rep, open(out, 'w', encoding='utf-8', newline='\n'), indent=1)
print('INSPECT_OK', json.dumps(rep)[:300])
