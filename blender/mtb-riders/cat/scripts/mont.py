# mont.py: paste PNGs into one sheet (Blender's numpy).  blender -b -P mont.py -- out.png cols img1 img2 ...
import bpy, sys, numpy as np
a = sys.argv[sys.argv.index('--') + 1:]; out, cols, files = a[0], int(a[1]), a[2:]
ims = []
for f in files:
    im = bpy.data.images.load(f); w, h = im.size; px = np.array(im.pixels[:]).reshape(h, w, 4); ims.append(px)
h = max(i.shape[0] for i in ims); w = max(i.shape[1] for i in ims); rows = (len(ims) + cols - 1) // cols
S = np.ones((rows * h, cols * w, 4))
for k, im in enumerate(ims):
    r, c = k // cols, k % cols; y0 = (rows - 1 - r) * h
    S[y0 + h - im.shape[0]:y0 + h, c * w:c * w + im.shape[1]] = im
o = bpy.data.images.new('m', cols * w, rows * h, alpha=True); o.pixels = S.ravel(); o.filepath_raw = out; o.file_format = 'PNG'; o.save()
