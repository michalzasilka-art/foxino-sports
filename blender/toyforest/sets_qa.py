"""Checks of the set pieces: blender-asset-qa on every piece and LOD alone on a ground plate, no inside-out faces seen from any side, and the measures of COURSE.json.

  blender -b --factory-startup --threads 4 -P sets_qa.py -- <sets-kit-full.glb> <COURSE.json> [<name part>]
"""
import json
import math
import os
import sys

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.expanduser("~/.claude/skills/blender-asset-qa/scripts"))
import qa_check                                                                        # noqa: E402

a = sys.argv[sys.argv.index("--") + 1:]
part = a[2] if len(a) > 2 else ""
C = json.load(open(a[1], encoding="utf-8"))
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
bpy.ops.import_scene.gltf(filepath=a[0])
bpy.context.view_layer.update()
M = {o.name: o for o in bpy.data.objects if o.type == 'MESH' and part in o.name}
me = bpy.data.meshes.new("Plate")
me.from_pydata([(-19, -19, 0), (19, -19, 0), (19, 19, 0), (-19, 19, 0)], [], [(0, 3, 2, 1)])    # (looks down: never fights with a sole)
me.materials.append(bpy.data.materials.new("Plate"))
pl = bpy.data.objects.new("QA_Plate", me)
bpy.context.scene.collection.objects.link(pl)
bpy.context.view_layer.update()
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import start_rock                                                                      # noqa: E402
sys.path.insert(0, os.path.dirname(os.path.abspath(a[1])))
from mtb_course import Course                                                          # noqa: E402
K = Course(a[1])
hill = lambda s, d: K.ground(s, d) - K.y(-4)
me = bpy.data.meshes.new("Slope")                              # the steep start under its terraces: the ground the code builds
XS = (-24, -17, -14, -12, -10, -8.5, -7, -5.5, -4, -2.8, 0, 2.8, 4, 5.5, 7, 8.5, 10, 12, 14, 17, 24)
me.from_pydata([(x, s - start_rock.MID, hill(s, x or 2.0) - start_rock.ride(start_rock.MID) - 0.03) for s in range(-10, 45) for x in XS], [], [(21 * i + j, 21 * i + j + 1, 21 * i + j + 22, 21 * i + j + 21) for i in range(54) for j in range(20)])
bpy.context.scene.collection.objects.link(bpy.data.objects.new("QA_Slope", me))
HANG = ("Ring", "Plate", "fans", "start_rock")                              # these hang or sit on something: no ground plate, floating is right
bad = 0


def tree(names):
    """(the first name's faces come first)"""
    V, F = [], []
    for n in names:
        o, k = bpy.data.objects[n], len(V)
        V += [o.matrix_world @ v.co for v in o.data.vertices]
        F += [tuple(k + i for i in p.vertices) for p in o.data.polygons]
    return BVHTree.FromPolygons(V, F), V


def sides(n, with_=()):
    """three.js draws front sides only: from all round (not from below the ground), the first face a ray meets must show its front"""
    t, V = tree([n, *with_])
    lo, hi = (Vector([f(v[k] for v in V) for k in range(3)]) for f in (min, max))
    c, R = (lo + hi) / 2, (hi - lo).length / 2
    back, hits, at = 0, 0, []
    low = -0.3 if "Ring" in n or "fans" in n else 0.001 if "start_rock" in n else 0.0
    for el in (low, 0.12, 0.45, 0.9, 1.35):
        for i in range(16):
            az = math.tau * i / 16 + el
            d = -Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)))
            u = d.orthogonal().normalized()
            w = d.cross(u)
            for p in range(41):
                for q in range(41):
                    h = t.ray_cast(c - d * R * 2 + u * R * (p / 20 - 1) + w * R * (q / 20 - 1), d)
                    if h[0] is None or (h[0].z < 0.02 and low == 0.0):
                        continue
                    if "start_rock" in n and h[0].z < hill(h[0].y + start_rock.MID, h[0].x) - start_rock.ride(start_rock.MID) - 0.05:
                        continue                              # (a ray that ran through the ground)
                    hits += 1
                    if h[1].dot(d) > 0.02 and h[2] < len(M[n].data.polygons):
                        back += 1
                        at.append([round(x, 2) for x in h[0]])
    return hits, back, at[:4]


GOES = {"StartPlate": "start_gate", "FinishPlate": "finish_gate"}
for n in sorted(M):
    alone = any(k in n for k in HANG)
    more = [GOES[n]] if n in GOES else ["log_stand" + n[16:]] if "fans" in n else []       # the piece it belongs to
    more = [k for k in more if k in M]
    r = qa_check.run(objects=[n, *more] if alone else [n, "QA_Plate"], profile="game", tol=0.006)
    e = [x for x in r["errors"] if "no UV map" not in str(x) and not (isinstance(x, str) and "QA_Plate" in x and n not in x)]     # accepted: no UV map (vertex colours only, no pictures)
    w = [str(x)[:170] for x in r["warnings"] if "QA_Plate" not in str(x)]
    e = [x for x in e if not (more and isinstance(x, str) and more[0] in x and n not in x)]
    h, b, at = sides(n, more + (["QA_Slope"] if "start_rock" in n else []))
    ok = not e and b <= h * (8e-3 if "LOD2" in n else 1.5e-3 if "LOD1" in n else 6e-4)      # (the light versions are 24 m and more away)
    bad += not ok
    print("QA", "PASS" if ok else "FAIL", n, "tris", len(M[n].data.polygons), "inside-out", f"{b}/{h}", at if b else "", "errors", str(e)[:900], "warnings", w)


def say(ok, *t):
    global bad
    bad += not ok
    print("QA", "PASS" if ok else "FAIL", "measure", *t)


for n, o in M.items():
    P = [o.matrix_world @ v.co for v in o.data.vertices]
    if n.startswith("Ring_big"):                              # the hole: edges, not only points
        t = min(((P[i].xz + (P[j].xz - P[i].xz) * k / 8).length for p in o.data.polygons for i, j in zip(p.vertices, (*p.vertices[1:], p.vertices[0])) for k in range(9)))
        say(t >= 4.19 and max(p.xz.length for p in P) < 5.5, n, "hole", round(t, 2), "outside", round(max(p.xz.length for p in P), 2))
    if n.startswith("start_gate") or n.startswith("StartPlate"):
        q = [p for p in P if p.z < 3.99]
        say(all(abs(p.x) > 3.2 for p in q) and max(p.z for p in P) < 5.21, n, "free half width under 4 m", round(min((abs(p.x) for p in q), default=99), 2), "top", round(max(p.z for p in P), 2), "lowest over the trail", round(min((p.z for p in P if abs(p.x) < 3.2), default=99), 2))
    if n.startswith("finish_gate") or n.startswith("FinishPlate"):
        say(all(abs(p.x) > 3.24 for p in P if p.z < 4.2) and max(p.z for p in P) <= 8 and max(abs(p.x) for p in P) <= 7, n, "outside", round(max(abs(p.x) for p in P), 2), "free half width under 4.2 m", round(min((abs(p.x) for p in P if p.z < 4.2), default=99), 2), "top", round(max(p.z for p in P), 2))
    if n.startswith("start_rock"):
        y = {r[2]: r[1] for r in C["line"]["rows"] if -4 <= r[2] <= 26}
        off = max([abs(start_rock.ride(z) - (h - y[-4])) for z, h in y.items()] + [abs(start_rock.ground(s, d) - hill(s, d)) for s in range(-3, 28) for d in XS if 2.8 <= abs(d) <= 14])
        for t in start_rock.STEPS:                             # the lawn stands over the hill along its whole front, the top one everywhere
            xs = [start_rock.X0 + 0.3 + (t["out"] - start_rock.X0 - 0.6) * i / 20 for i in range(21)]
            over = [start_rock.height(t, x) - hill(start_rock.front(t, x), t["side"] * x) for x in xs]
            seen = [sum(start_rock.height(t, x) > hill(t["back"] + 2.7 + (start_rock.front(t, x) - t["back"] - 2.7) * j / 10, t["side"] * x) + 0.05 for j in range(11)) / 11 for x in xs]
            say(min(over) > 0.8 and (t["k"] or min(seen) == 1), n, "step", "left" if t["side"] < 0 else "right", t["k"] + 1, "front over the hill %.2f to %.2f m, lawn free %d%%" % (min(over), max(over), 100 * sum(seen) / 21))
        near = min(abs(p.x) for p in P)
        say(off < 0.12 and near > 3.2, n, "slab and hill against the course", round(off, 3), "nearest to the middle", round(near, 2), "widest", round(max(abs(p.x) for p in P), 2))
    if n.startswith("big_ramp"):
        F = next(f for f in C["features"] if f["id"] == "q14-ramp")
        t, _ = tree([n])
        worst, high, wide = 0, 0, 0
        for s, z in F["profile"]:
            for x in (-2.95, -2.2, -1.2, 0, 1.2, 2.2, 2.95):
                h = t.ray_cast(Vector((x, max(0.03, min(s, 15.98)) - 8, 9)), Vector((0, 0, -1)))
                if h[0] is None and s < 1.7 and not s < 0.03:                          # (a gap between two planks where the ramp is still in the ground)
                    continue
                if h[0] is None:
                    worst = 9 if s > 0.1 else worst
                    continue
                d = h[0].z - (z if s < 15.98 else 5.2)
                if d < -0.05 and "LOD" not in n:              # (a gap between two planks: 2 cm wide)
                    continue
                worst = max(worst, abs(d), key=abs)
        for p in P:
            s = min(16, max(0, p.y + 8))
            if abs(p.x) < 4.4:
                high = max(high, p.z - 5.2 * (s / 16) ** 1.8)
            wide = max(wide, abs(p.x))
        high45 = min(abs(p.x) for p in P if p.z > 5.2 * (min(16, max(0, p.y + 8)) / 16) ** 1.8 + 1.0)
        say(high45 >= 4.4 and worst < (0.031 if "LOD" not in n else 0.09 if "LOD1" in n else 0.2) and high <= 1.0, n, "ridden top against the profile", round(worst, 3), "highest over it inside 4.4 m", round(high, 2), "half width", round(wide, 2))
    if n.startswith("podium"):
        t, _ = tree([n])
        q = [round(t.ray_cast(Vector((x, 0.1, 9)), Vector((0, 0, -1)))[0].z, 3) for x in (0, -1.95, 1.95)]
        say(q == [1.3, 0.92, 0.62] and max(p.x for p in P) < 2.95, n, "tops", q, "right edge", round(max(p.x for p in P), 2))
print("QA total", len(M), "failed", bad)
