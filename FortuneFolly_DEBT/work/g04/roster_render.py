"""Render 41 foto lisensi (Grease Pencil) dalam grid 7x6 4K. blender -b --factory-startup --python roster_render.py -- out/roster_busts.json out/roster_busts.png"""
import bpy, sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'tools'))
from gp_lib import Canvas, setup_scene
a = sys.argv[sys.argv.index('--') + 1:]
data = json.load(open(os.path.abspath(a[0])))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from roster_layout import cell, S
sc = setup_scene(3840, 2160, ortho=16.0)
for i, b in enumerate(data['busts']):
    C = Canvas('bust_' + b['id'], layers=('main',))
    for op in b['ops']:
        pts = [tuple(p) for p in op['pts']]
        if op['t'] == 'fill':
            C.fill(pts, op['col'], 'main')
        else:
            C.stroke(pts, 'main', op['col'], op['r'], cyclic=op['cyc'], taper=tuple(op['taper']) if any(op['taper']) else None)
    x, z = cell(i)
    C.obj.scale = (S, S, S)
    C.obj.location = (x, 0, z - 1.30 * S)
sc.render.filepath = os.path.abspath(a[1])
bpy.ops.render.render(write_still=True)
print('OK roster')
