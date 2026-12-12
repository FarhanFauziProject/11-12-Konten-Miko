"""Render JSON ops (dari char_geo.py) sebagai Grease Pencil di Blender 5.3.
blender -b --factory-startup --python gp_from_json.py -- in.json out.png [skala] [jarak_antar_view]"""
import bpy, sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gp_lib import Canvas, setup_scene

argv = sys.argv[sys.argv.index('--') + 1:]
src, out = argv[0], argv[1]
S = float(argv[2]) if len(argv) > 2 else 3.6
GAP = float(argv[3]) if len(argv) > 3 else 5.0
PCT = int(argv[4]) if len(argv) > 4 else 100
data = json.load(open(src))
setup_scene(1920, 1080, ortho=16.0)
n = len(data['views'])
for i, v in enumerate(data['views']):
    C = Canvas("view_" + v['name'], layers=("main",))
    C.obj.scale = (S, S, S)
    C.obj.location = ((i - (n - 1) / 2) * GAP, 0, -4.05)
    for op in v['ops']:
        pts = [tuple(p) for p in op['pts']]
        if op['t'] == 'fill':
            C.fill(pts, op['col'], "main")
        else:
            C.stroke(pts, "main", op['col'], op['r'], cyclic=op['cyc'], taper=tuple(op['taper']) if any(op['taper']) else None)
bpy.context.scene.render.resolution_percentage = PCT
bpy.context.scene.render.filepath = out
bpy.ops.render.render(write_still=True)
print("OK", out)
