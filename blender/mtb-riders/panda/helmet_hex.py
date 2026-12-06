# helmet_hex.py: the helmet's sRGB colour in the colour picture, sampled at the UVs of the body's helmet-top vertices (yellow samples only).
#   blender -b --factory-startup -P helmet_hex.py -- <dir with mesh_*.bin and panda_color.png>
import bpy, sys, os, json
import numpy as np
D = sys.argv[sys.argv.index('--') + 1:][0]
pos = np.fromfile(os.path.join(D, 'mesh_pos.bin'), np.float32).reshape(-1, 3)
uv = np.fromfile(os.path.join(D, 'mesh_uv.bin'), np.float32).reshape(-1, 2)
nrm = np.fromfile(os.path.join(D, 'mesh_nrm.bin'), np.float32).reshape(-1, 3)
im = bpy.data.images.load(os.path.join(D, 'panda_color.png'))
w, h = im.size; px = np.array(im.pixels[:]).reshape(h, w, 4)
print('colorspace', im.colorspace_settings.name, 'is_float', im.is_float)
ytop = pos[:, 1].max()
sel = (pos[:, 1] > ytop - 0.09) & (nrm[:, 1] > 0.5)       # the top of the helmet (glTF +Y up), facing up
cols = []
for (u, v) in uv[sel]:
    x = min(w - 1, max(0, int(u * w))); y = min(h - 1, max(0, int((1 - v) * h)))   # glTF v is flipped (v = 1 - blender v)
    cols.append(px[y, x, :3])
cols = np.array(cols); med = np.median(cols, axis=0)
hexs = '#%02X%02X%02X' % tuple(int(round(c * 255)) for c in med)
print('HELMET', len(cols), 'samples median', med.round(3), hexs, 'spread', cols.std(axis=0).round(3))
yel = cols[(cols[:, 0] > 0.5) & (cols[:, 1] > 0.4) & (cols[:, 2] < 0.4)]
m2 = np.median(yel, axis=0)
print('HELMET_YELLOW', len(yel), 'of', len(cols), m2.round(3), '#%02X%02X%02X' % tuple(int(round(c * 255)) for c in m2), 'spread', yel.std(axis=0).round(3))
