"""Jungle Climb v177 world wall previews (B3): the tiles' own vertex colours under the wall sheets' warm raking sun.

  blender -b --factory-startup -P climb2_world_preview.py -- <world_models_dir> <desert_models_dir> <out_dir> [key ...]

climb2-world-<key>.jpg  a 3 x 3 cliff of the world's tiles (random variants) from the game camera (9 m out), the same from
                        3/4, the variants side by side
climb2-world-climb.jpg  the four worlds stacked as on the climb with the transition rows between them (one tile row each:
                        W1, T12, S3 (desert), T23, W3, T34, W4), front and 3/4
"""
import os
import random
import sys

import bpy

argv = sys.argv[sys.argv.index("--") + 1:]
MD, DD, OUT = argv[0], argv[1], argv[2]
ONLY = argv[3:]
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "climb2_sc_preview.py"), encoding="utf-8").read()
src = src[:src.index("def cliff_copies")]
sys.argv = [sys.argv[0], "--", MD, OUT]
exec(compile(src, "stage", "exec"))
tmp = os.path.join(OUT, "_tmp")
os.makedirs(tmp, exist_ok=True)


def impd(d, f):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(d, f))
    return {o.name.split("_")[-1]: o for o in bpy.data.objects if o not in before and o.type == 'MESH'}


K = {}
for key in ("W1", "W3", "W4", "T12", "T23", "T34"):
    K[key] = impd(MD, f"climb2-wall-{key.lower()}.glb")
K["S3"] = impd(DD, "climb2-wall-s3.glb")
for d in K.values():
    for o in d.values():
        o.location = (300, 0, 0)


def copies(rows, seed, cols=3, x0=-4.0):
    r = random.Random(seed)
    out = []
    for ri, key in enumerate(rows):
        for c in range(cols):
            o = K[key][r.choice(sorted(K[key]))].copy()
            sc.collection.objects.link(o)
            o.location = (x0 + c * 4.0, 0, ri * 4.0)
            out.append(o)
    return out


for key in ("W1", "W3", "W4"):
    if ONLY and key not in ONLY:
        continue
    cl = copies([key] * 3, 7)
    hide_all(cl)
    raking()
    aim((0.0, -9.0, 4.5), (0.0, 0.0, 6.0), lens=24)
    shot(os.path.join(tmp, f"f{key}.jpg"), 720, 960)
    aim((-7.5, -6.0, 4.5), (0.0, 0.0, 6.0), lens=28)
    shot(os.path.join(tmp, f"q{key}.jpg"), 720, 960)
    for o in cl:
        bpy.data.objects.remove(o)
    vs = sorted(K[key])
    for i, v in enumerate(vs):
        K[key][v].location = (40 + i * 4.3, 0, 0)
    hide_all(list(K[key].values()))
    aim((40 + 2.15 * (len(vs) - 1), -30, 2.0), (40 + 2.15 * (len(vs) - 1), 0, 2.0), ortho=4.3 * len(vs) + 0.4)
    shot(os.path.join(tmp, f"v{key}.jpg"), 1600, 400)
    for o in K[key].values():
        o.location = (300, 0, 0)
    sheet(os.path.join(OUT, f"climb2-world-{key.lower()}.jpg"), [os.path.join(tmp, f"f{key}.jpg"), os.path.join(tmp, f"q{key}.jpg")])
    sheet(os.path.join(OUT, f"climb2-world-{key.lower()}-vars.jpg"), [os.path.join(tmp, f"v{key}.jpg")], H=400)

if not ONLY or "climb" in ONLY:
    rows = ["W1", "T12", "S3", "T23", "W3", "T34", "W4"]
    cl = copies(rows, 11)
    hide_all(cl)
    raking()
    aim((0.0, -30.0, 14.0), (0.0, 0.0, 14.0), lens=35)
    shot(os.path.join(tmp, "climbf.jpg"), 720, 1280)
    aim((-20.0, -20.0, 14.0), (0.0, 0.0, 14.0), lens=35)
    shot(os.path.join(tmp, "climbq.jpg"), 720, 1280)
    sheet(os.path.join(OUT, "climb2-world-climb.jpg"), [os.path.join(tmp, "climbf.jpg"), os.path.join(tmp, "climbq.jpg")], H=1100)
print("WORLD_PREVIEW done")
