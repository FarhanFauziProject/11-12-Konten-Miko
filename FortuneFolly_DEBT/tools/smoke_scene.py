# Run inside Blender only. Independent diagnostic, not a style reference.
import bpy, sys, math
from pathlib import Path
from mathutils import Vector
out=Path(sys.argv[sys.argv.index('--')+1]).resolve();out.parent.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
bpy.ops.mesh.primitive_cube_add(size=1,location=(-1,0,0.5));o=bpy.context.object;o.keyframe_insert(data_path='location',frame=1);o.location.x=1;o.keyframe_insert(data_path='location',frame=3)
bpy.ops.mesh.primitive_plane_add(size=20)
bpy.ops.object.camera_add(location=(5,-7,4));cam=bpy.context.object;cam.rotation_euler=(Vector((0,0,0.5))-cam.location).to_track_quat('-Z','Y').to_euler();s.camera=cam
bpy.ops.object.light_add(type='AREA',location=(1,-2,5));bpy.context.object.data.energy=900;bpy.context.object.data.shape='DISK';bpy.context.object.data.size=5
s.frame_start=1;s.frame_end=3;s.frame_set(1);s.render.fps=30
bpy.ops.wm.save_as_mainfile(filepath=str(out))
