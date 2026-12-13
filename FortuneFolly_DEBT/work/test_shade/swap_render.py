"""Tes shading: ganti data GP Oliver di master lobi dengan varian, render frame OP004. (tidak menyimpan .blend)
blender -b G05_lobby_master_v002.blend --python swap_render.py -- <varian.blend|-> <out_prefix> <tint 0..1> frames..."""
import bpy, sys
a = sys.argv[sys.argv.index('--') + 1:]
src, pref, tint, frames = a[0], a[1], float(a[2]), [int(x) for x in a[3:]]
sc = bpy.data.scenes['G05_lobby']
olv = [o for o in bpy.data.objects if o.type == 'GREASEPENCIL' and o.name.startswith(('gp_', 'prop_mop')) and '.0' not in o.name]
if src != '-':
    with bpy.data.libraries.load(src) as (df, dt):
        want = [n for n in df.objects if n.startswith(('gp_', 'prop_mop'))]
        dt.objects = want
    new = {o.name.rsplit('.', 1)[0]: o for o in dt.objects if o}
    print('NEW', sorted(new)[:3], len(new))
    n = 0
    for o in olv:
        if o.name in new:
            old = o.data; o.data = new[o.name].data; n += 1
            for sh in bpy.data.objects:   # salinan bayangan berbagi data
                if sh.type == 'GREASEPENCIL' and sh.data == old: sh.data = o.data
    print('SWAP', n, 'dari', len(olv))
if tint > 0:
    for o in olv:
        m = o.modifiers.new('tint_lampu', 'GREASE_PENCIL_TINT'); m.color = (1.0, 0.72, 0.55); m.factor = tint
        try: m.color_mode = 'BOTH'
        except Exception: pass
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
sc.eevee.taa_render_samples = 32
for f in frames:
    sc.frame_set(f); sc.render.filepath = f'{pref}_f{f:03d}.png'
    bpy.ops.render.render(write_still=True, scene=sc.name)
print('DONE')
