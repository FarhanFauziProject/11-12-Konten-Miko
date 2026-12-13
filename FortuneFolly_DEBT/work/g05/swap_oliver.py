"""G05: ganti data Grease Pencil Oliver di master lobi dengan hasil G04 terbaru, simpan sebagai master baru.
blender -b <master_lama.blend> --python work/g05/swap_oliver.py -- <g04 klip_props.blend> <master_baru.blend>"""
import bpy, sys
src, out = sys.argv[sys.argv.index('--') + 1:][:2]
olv = [o for o in bpy.data.objects if o.type == 'GREASEPENCIL' and o.name.startswith(('gp_', 'prop_mop')) and '.0' not in o.name]
with bpy.data.libraries.load(src) as (df, dt):
    dt.objects = [n for n in df.objects if n.startswith(('gp_', 'prop_mop'))]
new = {o.name.rsplit('.', 1)[0]: o for o in dt.objects if o}
n = 0
for o in olv:
    if o.name in new:
        old = o.data
        o.data = new[o.name].data
        for sh in bpy.data.objects:        # salinan bayangan berbagi data yang sama
            if sh.type == 'GREASEPENCIL' and sh.data == old:
                sh.data = o.data
        n += 1
for o in dt.objects:                        # objek sumber tidak ikut disimpan
    if o and o.users == 0:
        bpy.data.objects.remove(o)
print('SWAP', n, 'dari', len(olv))
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True, copy=True)
print('SAVED', out)
