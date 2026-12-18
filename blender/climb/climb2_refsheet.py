"""Side-by-side sheet: each Blender preview next to its reference picture (blender -b -P climb2_refsheet.py -- out.jpg prevdir refdir H [game|toon])
Pairs are (preview, ref); every picture is scaled to height H, pairs laid out in rows of two pairs, 8 px gaps."""
import sys

import bpy
import numpy as np

argv = sys.argv[sys.argv.index("--") + 1:]
OUT, PREV, REF = argv[0], argv[1], argv[2]
H = int(argv[3]) if len(argv) > 3 else 640
PAIRS = [("climb2-zone1.jpg", "ref8-zone1-start.png"), ("climb2-zone2.jpg", "ref5-zone2-boulders.png"),
         ("climb2-zone3.jpg", "ref6-zone3-stone.png"), ("climb2-zone4.jpg", "ref7-zone4-canopy.png"),
         ("climb2-podium.jpg", "ref9-summit.png"), ("climb2-ledges-close.jpg", "ref11-ledges.png")]
if len(argv) > 4 and argv[4] == "game":       # the walls at the game's climbing camera (climb2_preview.py climb2-game<k>.jpg)
    PAIRS = [("climb2-game1.jpg", "ref8-zone1-start.png"), ("climb2-game2.jpg", "ref5-zone2-boulders.png"),
             ("climb2-game3.jpg", "ref6-zone3-stone.png"), ("climb2-game4.jpg", "ref7-zone4-canopy.png")]


def load(path):
    im = bpy.data.images.load(path)
    w, h = im.size
    nw = max(1, round(w * H / h))
    im.scale(nw, H)
    a = np.array(im.pixels[:], dtype=np.float32).reshape(H, nw, 4)
    bpy.data.images.remove(im)
    return a


rows = []
if len(argv) > 4 and argv[4] == "toon":       # the five zones at the game camera in a row, the toon target picture under them
    top = [load(PREV + f"/climb2-game{k}.jpg") for k in range(1, 6)]
    wtop = sum(t.shape[1] for t in top) + 8 * 4
    ref = bpy.data.images.load(REF + "/toon2-zones-summit.png")
    w0, h0 = ref.size
    ref.scale(wtop, round(h0 * wtop / w0))
    R2 = np.array(ref.pixels[:], dtype=np.float32).reshape(ref.size[1], ref.size[0], 4)
    G = 8
    mid = [load(PREV + f"/climb2-{n}.jpg") for n in ("podium", "summit", "ledges-close")]   # the props: the ref's bottom panel
    strip = np.full((H, sum(t.shape[1] for t in mid) + 8 * (len(mid) - 1), 4), 0.13, np.float32)
    x = 0
    for t in mid:
        strip[:, x:x + t.shape[1]] = t
        x += t.shape[1] + 8
    si = bpy.data.images.new("strip", strip.shape[1], H)
    si.pixels[:] = strip.ravel()
    si.scale(wtop, round(H * wtop / strip.shape[1]))
    M2 = np.array(si.pixels[:], dtype=np.float32).reshape(si.size[1], si.size[0], 4)
    W = wtop + 2 * G
    HT = H + M2.shape[0] + R2.shape[0] + 4 * G
    sheet = np.full((HT, W, 4), 0.13, np.float32)
    sheet[:, :, 3] = 1.0
    x = G
    for t in top:
        sheet[HT - G - H:HT - G, x:x + t.shape[1]] = t
        x += t.shape[1] + 8
    y0 = HT - 2 * G - H - M2.shape[0]
    sheet[y0:y0 + M2.shape[0], G:G + M2.shape[1]] = M2
    sheet[G:G + R2.shape[0], G:G + R2.shape[1]] = R2
    out = bpy.data.images.new("sheet", W, HT)
    out.pixels[:] = sheet.ravel()
    out.filepath_raw = OUT
    out.file_format = 'JPEG'
    out.save()
    print("SHEET", OUT, W, HT)
    sys.exit(0)
for i in range(0, len(PAIRS), 2):
    tiles = []
    for p, r in PAIRS[i:i + 2]:
        tiles += [load(PREV + "/" + p), load(REF + "/" + r)]
    rows.append(tiles)
G = 8
W = max(sum(t.shape[1] for t in row) + G * (len(row) + 1) for row in rows)
HT = len(rows) * H + G * (len(rows) + 1)
sheet = np.full((HT, W, 4), 0.13, np.float32)
sheet[:, :, 3] = 1.0
for ri, row in enumerate(rows):
    y = HT - G - (ri + 1) * H - ri * G            # (Blender pixels start at the bottom)
    x = G
    for t in row:
        sheet[y:y + H, x:x + t.shape[1]] = t
        x += t.shape[1] + G
out = bpy.data.images.new("sheet", W, HT)
out.pixels[:] = sheet.ravel()
out.filepath_raw = OUT
out.file_format = 'JPEG'
bpy.context.scene.render.image_settings.quality = 88
out.save()
print("SHEET", OUT, W, HT)
