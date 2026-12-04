# Paddling prow polish (lane C): before/after close-ups of the prow heads + the turntable sheet (headless).
# blender -b --factory-startup -P prow_preview.py -- <old glb dir> <new glb dir> <out dir> <boat_preview.py> [boats...]
# prows sheet: one row per (boat, view) with "before" left and "after" right; views: race camera, side.
import bpy, sys, os, math
import numpy as np
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
OLD, NEW, OUT, BP = argv[0], argv[1], argv[2], argv[3]
BOATS = argv[4:] or ["Boat_Bear", "Boat_Fox", "Boat_Robot"]
# reuse the delivered preview helpers (world, water, loader, camera) without running its main part
src = open(BP, encoding="utf-8").read()
src = src[:src.index('\nif len(argv) > 2 and argv[2] == "detail":')]
g = {"__name__": "boat_preview"}
sys.argv = [sys.argv[0], "--", NEW, OUT]
exec(compile(src, BP, "exec"), g)

# race camera direction (boat_preview.race: from (0, 11, 3.6) toward (0, -2, 0.3)), zoomed on the head
RD = (Vector((0.0, -2.0, 0.3)) - Vector((0.0, 11.0, 3.6))).normalized()
HEAD = {"Boat_Bear": Vector((0.0, -5.15, 1.0)), "Boat_Fox": Vector((0.0, -5.15, 1.05)),
        "Boat_Robot": Vector((0.0, -5.15, 1.0))}


def tile(glb_dir, name, view, tw, th):
    g["clear"]()
    sc = bpy.context.scene
    g["setup_world"](sc)
    g["water"](sc, 40)
    GLB0 = g["GLB"]; g["GLB"] = glb_dir
    g["load"](name)
    g["GLB"] = GLB0
    h = HEAD[name]
    if view == "race":
        g["cam"](sc, h - RD * 4.2, h + Vector((0, 0, -0.05)), 62)
    else:
        g["cam"](sc, h + Vector((3.4, 0.35, 0.05)), h + Vector((0, 0.35, -0.15)), 45)
    sc.render.resolution_x, sc.render.resolution_y = tw, th
    p = os.path.join(OUT, "_tile.png")
    sc.render.filepath = p
    sc.render.image_settings.file_format = 'PNG'
    bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(p)
    a = np.array(im.pixels[:], dtype=np.float32).reshape(th, tw, 4)
    bpy.data.images.remove(im); os.remove(p)
    return a


def prows():
    W, H = 720, 1280
    rows = [(b, v) for b in BOATS for v in ("race", "side")]
    th = H // 6; tw = W // 2
    sheet = np.ones((H, W, 4), dtype=np.float32)
    for r, (b, v) in enumerate(rows):
        for c, d in enumerate((OLD, NEW)):
            t = tile(d, b, v, tw - 4, th - 4)
            y0 = H - (r + 1) * th + 2
            sheet[y0:y0 + th - 4, c * tw + 2:c * tw + tw - 2] = t
    img = bpy.data.images.new("sheet", W, H, alpha=False)
    img.pixels = sheet.ravel()
    img.filepath_raw = os.path.join(OUT, "boats_C_prows.png"); img.file_format = 'PNG'
    img.save()


prows()
g["turntable"]()
