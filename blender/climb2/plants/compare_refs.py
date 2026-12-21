# compare_refs.py - one picture with the kit next to the style refs (top: ref 9:16 | our 9:16 scene | our sheet; bottom: ref sheet)
#   blender -b --factory-startup -P compare_refs.py -- --ref1 toon1.png --scene scene.jpg --sheet sheet.jpg --ref2 toon2.png --out compare.jpg
import bpy, sys
import numpy as np
argv = sys.argv[sys.argv.index('--') + 1:]
arg = lambda k, d=None: argv[argv.index(k) + 1] if k in argv else d
H, GAP = 900, 12


def load(path, w=None, h=None):
    im = bpy.data.images.load(path); W0, H0 = im.size
    if h:
        w = round(W0 * h / H0)
    else:
        h = round(H0 * w / W0)
    im.scale(w, h)
    px = np.array(im.pixels[:], np.float32).reshape(h, w, 4)[::-1, :, :3]     # top row first
    return px


top = [load(arg('--ref1'), h=H), load(arg('--scene'), h=H), load(arg('--sheet'), h=H)]
W = sum(p.shape[1] for p in top) + GAP * (len(top) - 1)
bot = load(arg('--ref2'), w=W)
out = np.full((H + GAP + bot.shape[0], W, 3), 0.12, np.float32)
x = 0
for p in top:
    out[:H, x:x + p.shape[1]] = p; x += p.shape[1] + GAP
out[H + GAP:, :] = bot
img = bpy.data.images.new('cmp', W, out.shape[0], alpha=False)
rgba = np.concatenate([out[::-1], np.ones(out.shape[:2] + (1,), np.float32)], axis=2)
img.pixels.foreach_set(rgba.ravel())
img.filepath_raw = arg('--out'); img.file_format = 'JPEG'                      # raw pixels: no view transform on the way out
try:
    img.save(quality=88)
except TypeError:
    img.save()
print('COMPARE', W, out.shape[0], arg('--out'))
