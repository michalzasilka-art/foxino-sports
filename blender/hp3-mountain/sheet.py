"""a check sheet of a picture: grey, tiny (64 pixels wide, shown big), and four layers of grey.   blender -b --factory-startup -P sheet.py -- <in.png> <out.png>"""
import sys
import bpy
import numpy as np
src, out = sys.argv[sys.argv.index("--") + 1:][:2]
im = bpy.data.images.load(src)
w, h = im.size
a = np.empty(w * h * 4, np.float32)
im.pixels.foreach_get(a)
a = a.reshape(h, w, 4)[..., :3]
k = max(1, w // 390)
a = a[:h // k * k, :w // k * k].reshape(h // k, k, w // k, k, 3).mean((1, 3))
lin = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
y = lin @ np.array((0.2126, 0.7152, 0.0722), np.float32)
g = np.where(y <= 0.0031308, y * 12.92, 1.055 * np.maximum(y, 1e-9) ** (1 / 2.4) - 0.055)
grey = np.repeat(g[..., None], 3, 2)
H, W = g.shape
b = W // 64
t = a[:H // b * b, :64 * b].reshape(H // b, b, 64, b, 3).mean((1, 3)).repeat(b, 0).repeat(b, 1)
tiny = np.zeros_like(a)
tiny[:t.shape[0], :t.shape[1]] = t
lay = np.repeat((np.digitize(g, (0.25, 0.45, 0.65, 0.82)) / 4)[..., None], 3, 2)
S = np.concatenate([a, grey, tiny, lay], 1)
o = bpy.data.images.new("o", S.shape[1], S.shape[0])
o.pixels.foreach_set(np.concatenate([S, np.ones(S.shape[:2] + (1,))], 2).astype(np.float32).ravel())
o.filepath_raw, o.file_format = out, "PNG"
o.save()
for name, (x0, x1, y0, y1) in dict(rider=(150, 280, 545, 695), snow_in_front=(0, 390, 720, 844), wall=(0, 150, 200, 440), right_rock=(270, 390, 400, 570), valley=(120, 340, 40, 380)).items():
    q = g[H - y1:H - y0, x0:x1]
    print("GREY %-14s mean %.2f  5%% %.2f  95%% %.2f" % (name, q.mean(), np.percentile(q, 5), np.percentile(q, 95)))
