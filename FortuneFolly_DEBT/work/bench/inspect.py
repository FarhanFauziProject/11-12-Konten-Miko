import bpy
s=bpy.context.scene
print("INSPECT",bpy.data.filepath,s.render.engine,s.frame_start,s.frame_end,s.render.fps,s.render.resolution_x,s.render.resolution_y,s.render.film_transparent,s.camera and s.camera.data.type)
from collections import Counter
print("TYPES",Counter(o.type for o in s.objects))
print("ENGINES",[i.identifier for i in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items])
