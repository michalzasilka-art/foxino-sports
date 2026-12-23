"""blender -b --factory-startup -P fx_tex.py -- <folder> <out folder>: face2.npy, face-shut.npy -> face.webp (1024), face-low.webp (512), shut.webp (only the closed eyes, the rest is see-through)"""
import bpy, sys, os, numpy as np
D, O = sys.argv[sys.argv.index('--') + 1:]; S = bpy.context.scene; os.makedirs(O, exist_ok=True)
def save(px, name, q, see=None):
    h, w = px.shape[:2]; im = bpy.data.images.new(name, w, h, alpha=see is not None); im.colorspace_settings.name = 'Non-Color'; a = np.ones((h, w, 4), np.float32); a[..., :3] = px[::-1].astype(np.float32) / 255
    if see is not None: a[..., 3] = see[::-1]; im.alpha_mode = 'CHANNEL_PACKED'
    im.pixels.foreach_set(a.reshape(-1)); s = S.render.image_settings; s.file_format = 'WEBP'; s.color_mode = 'RGB' if see is None else 'RGBA'; s.quality = q; S.display_settings.display_device = 'sRGB'; S.view_settings.view_transform = 'Raw'; p = os.path.join(O, name); im.save_render(p, scene=S); print('@@', name, w, h, os.path.getsize(p) // 1024, 'KB')
half = lambda a: (a.reshape(a.shape[0] // 2, 2, a.shape[1] // 2, 2, 3).astype(float).mean((1, 3)) + .5).astype(np.uint8)
a, b = np.load(D + '/face2.npy'), np.load(D + '/face-shut.npy'); d = np.abs(a.astype(int) - b).max(2) > 3
for _ in range(4): d = d | np.roll(d, 1, 0) | np.roll(d, -1, 0) | np.roll(d, 1, 1) | np.roll(d, -1, 1)
print('@@ closed eyes:', round(100 * d.mean(), 1), '% of the picture; plain purple', a[512, int(.965 * 1024)]); save(a, 'face.webp', 92); save(half(a), 'face-low.webp', 90); save(np.where(d[..., None], b, 0).astype(np.uint8), 'shut.webp', 92, d)
