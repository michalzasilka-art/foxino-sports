# montage.py: put PNG renders side by side (rows of tiles) into one JPEG.
#   blender -b --factory-startup -P montage.py -- <out.jpg> <cols> <a.png> <b.png> ...
import bpy, sys
import numpy as np
a = sys.argv[sys.argv.index('--') + 1:]
OUT, COLS, FS = a[0], int(a[1]), a[2:]
ims = []
for f in FS:
    im = bpy.data.images.load(f); w, h = im.size; ims.append(np.array(im.pixels[:]).reshape(h, w, 4)); bpy.data.images.remove(im)
h = max(x.shape[0] for x in ims); w = max(x.shape[1] for x in ims)
rows = []
for r in range(0, len(ims), COLS):
    row = [np.pad(x, ((h - x.shape[0], 0), (0, w - x.shape[1]), (0, 0)), constant_values=1.0) for x in ims[r:r + COLS]]
    while len(row) < COLS: row.append(np.ones((h, w, 4)))
    rows.append(np.concatenate([np.pad(x, ((4, 4), (4, 4), (0, 0)), constant_values=1.0) for x in row], axis=1))
big = np.concatenate(rows[::-1], axis=0)       # Blender images start at the bottom row
img = bpy.data.images.new('m', big.shape[1], big.shape[0], alpha=False); img.pixels = big.ravel()
sc = bpy.context.scene; sc.view_settings.view_transform = 'Standard'
st = sc.render.image_settings; st.file_format = 'JPEG'; st.quality = 88; st.color_mode = 'RGB'
img.save_render(OUT, scene=sc)
print('MONTAGE', OUT, big.shape)
