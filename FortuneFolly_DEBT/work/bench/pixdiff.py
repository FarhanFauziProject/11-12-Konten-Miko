# Run in Blender (numpy available): compares two PNG folders pixel-wise.
import bpy, sys, glob, os, numpy as np
a, b = sys.argv[sys.argv.index('--')+1:]
def load(p):
    im = bpy.data.images.load(p); arr = np.array(im.pixels[:], dtype=np.float32).reshape(im.size[1], im.size[0], 4); bpy.data.images.remove(im); return arr
for f in sorted(glob.glob(os.path.join(a, 'punch_*.png'))):
    x, y = load(f), load(os.path.join(b, os.path.basename(f)))
    d = np.abs(x - y); m = d.max(axis=2)
    print('DIFF', os.path.basename(f), 'max', round(float(d.max())*255, 1), 'mean', round(float(d.mean())*255, 3), 'px>2/255: %.3f%%' % (100*float((m > 2/255).mean())), 'px>32/255: %.3f%%' % (100*float((m > 32/255).mean())))
