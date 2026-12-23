"""blender -b --factory-startup -P crop.py -- in.png out.png x y w h scale     a piece of a picture, enlarged"""
import sys, bpy, numpy as np
a = sys.argv[sys.argv.index('--') + 1:]; x, y, w, h, s = map(int, a[2:7])
im = bpy.data.images.load(a[0]); W, H = im.size; q = np.empty(W * H * 4, np.float32); im.pixels.foreach_get(q); q = q.reshape(H, W, 4)[::-1][y:y + h, x:x + w]
h, w = q.shape[:2]; o = bpy.data.images.new('o', w, h, alpha=False); o.pixels.foreach_set(q[::-1].ravel()); o.scale(w * s, h * s); o.file_format = 'PNG'; o.filepath_raw = a[1]; o.save()
