# sheet.py <pv_dir> : darts venue sheets: dv-sheet-portrait.png (lanes 1 and 2), dv-sheet.png (landscape lanes 1, 2, the wide view, the top view)
import bpy, sys, os, numpy as np
PV = sys.argv[sys.argv.index('--') + 1]
def load(n):
    p = os.path.join(PV, n + '.png')
    if not os.path.exists(p): return None
    im = bpy.data.images.load(p); w, h = im.size; a = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4)[::-1]; bpy.data.images.remove(im); return a
def save(a, name):
    h, w = a.shape[:2]; im = bpy.data.images.new(name, w, h, alpha=False); im.pixels[:] = a[::-1].ravel(); im.filepath_raw = os.path.join(PV, name + '.png'); im.file_format = 'PNG'; im.save(); print('SHEET', name, w, h)
def sheet(names, cols, name, gap=8):
    tiles = [t for t in (load(n) for n in names) if t is not None]
    rows = [tiles[i:i + cols] for i in range(0, len(tiles), cols)]
    W = max(sum(t.shape[1] for t in r) + gap * (len(r) + 1) for r in rows); H = sum(max(t.shape[0] for t in r) for r in rows) + gap * (len(rows) + 1)
    out = np.ones((H, W, 4), np.float32); out[..., :3] = 0.12; y = gap
    for r in rows:
        x = gap
        for t in r: out[y:y + t.shape[0], x:x + t.shape[1]] = t; x += t.shape[1] + gap
        y += max(t.shape[0] for t in r) + gap
    save(out, name)
sheet(['lane1-land', 'lane2-land', 'wide'], 1, 'dv-sheet')
sheet(['lane1-port', 'lane2-port', 'top'], 3, 'dv-sheet-portrait')
