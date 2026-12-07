# p3_tile.py - tile PNG renders into one JPG sheet (Blender's own image API, no PIL on the PC).
#   blender -b --factory-startup -P p3_tile.py -- <out.jpg> <columns> <img1.png> <img2.png> ...
import bpy, sys
import numpy as np
a = sys.argv[sys.argv.index('--') + 1:]
out, cols, files = a[0], int(a[1]), a[2:]
ims = []
for f in files:
    im = bpy.data.images.load(f); w, h = im.size
    px = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(px); ims.append(px.reshape(h, w, 4))
h, w = ims[0].shape[:2]; rows = (len(ims) + cols - 1) // cols; pad = 6
S = np.ones(((h + pad) * rows - pad, (w + pad) * cols - pad, 4), np.float32)
for i, px in enumerate(ims):
    r, c = divmod(i, cols); r = rows - 1 - r          # Blender images are bottom-up
    S[r * (h + pad): r * (h + pad) + h, c * (w + pad): c * (w + pad) + w] = px[:h, :w]
o = bpy.data.images.new('sheet', S.shape[1], S.shape[0], alpha=False); o.pixels.foreach_set(S.ravel())
o.filepath_raw = out; o.file_format = 'JPEG'; bpy.context.scene.render.image_settings.quality = 90; o.save()
print('TILE_DONE', out, S.shape)
