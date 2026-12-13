"""Diagnosa: titik terendah tiap objek GP di satu frame (satuan karakter). blender -b <file>.blend --python lowest_point.py -- <frame>"""
import bpy, sys
f = int(sys.argv[sys.argv.index('--') + 1])
sc = bpy.context.scene; sc.frame_set(f)
dg = bpy.context.evaluated_depsgraph_get()
res = []
for o in sc.objects:
    if o.type != 'GREASEPENCIL': continue
    e = o.evaluated_get(dg); mw = o.matrix_world
    zs = [(mw @ p.position).z for L in e.data.layers for fr in L.frames for s in fr.drawing.strokes for p in s.points]
    if zs: res.append((round((min(zs) + 4.05) / 3.6, 3), o.name))
for z, n in sorted(res)[:6]: print('LOW', z, n)
