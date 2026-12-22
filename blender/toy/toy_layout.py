"""The special places of Toy Trail, parts 1 and 2: which piece stands where (the rows of trees between them come from the code).
   blender -b --factory-startup -P toy_layout.py -- <folder with mtb_course.py and COURSE.json> <out folder> [preview]
Writes layout-1-forest-edge.json and layout-2-pine-forest.json (list of { piece, s, d, up, base, turn, scale, face }, turn in radians: 0 = the front
looks at the trail, -pi/2 = ahead), each piece checked with the course's
own rules. With "preview" also the real ground round each big piece, as preview/view.html?mode=set wants it."""
import json
import math
import os
import random
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
A = sys.argv[sys.argv.index("--") + 1:]
sys.path.insert(0, A[0])
import toy_forest as K
import toy_sets as S
from toy_lib import Geo, V3, export, to_object

C = S.read_course(A[0])
AT = {q["id"]: q["s"] for q in C.C["sets"]}
N = lambda n: "forest_" + n + "_01"
SIZE = {N(n): K.fit(N(n)) for n in ("fern", "flowers", "mushrooms", "tuft", "moss", "bush", "rock", "stump", "tree_round", "pine", "pine_small", "tall", "birch")}    # the room each piece needs
SIZE[N("valley_fence")] = {"trunk": 0.12, "crown": 0.12, "from": 0, "top": 1.0}                           # (it stands along the trail)
SIZE[N("old_tree")] = {"trunk": 1.9, "crown": 3.0, "from": 5.0, "top": 9.2}
F, W, M, U, O, B, R, T, E, TR, P, H = (N(n) for n in ("fern", "flowers", "mushrooms", "tuft", "moss", "bush", "rock", "stump", "valley_fence", "tree_round", "pine", "tall"))


def row(at, items):
    """places in metres after the middle of a set piece: they slide along when the course changes"""
    return [dict(piece=p, s=round(AT[at] + s, 2), d=d, turn=t, scale=k) for p, s, d, t, k in items]


def part1():
    L, s, d = [], AT["fence"] - 14, 5.4                                                                # the wooden fence, 30 m: post to post, also in the bend
    for i in range(15):
        L.append(dict(piece=E, s=round(s, 2), d=d, turn=0, scale=1.0))
        a, q = V3(C.place(s, d)), s
        while (V3(C.place(q, d)) - a).length < 1.98:
            q += 0.01
        s = q
    return L + row("fence", ((W, -12.6, 4.3, 0, 1.1), (W, -8.8, 6.4, 15, 1.2), (F, -10.7, 3.5, 40, 1.0), (W, -5.6, 4.5, -10, 1.0), (O, -4.4, 3.3, 0, 1.0), (B, -2.0, 6.9, 30, 1.2), (W, -0.4, 4.4, 5, 1.2), (U, 0.7, 4.1, 0, 1.2),
                             (R, 3.8, 3.9, 20, 0.8), (F, 5.0, 4.5, 100, 1.0), (W, 7.5, 6.5, 0, 1.3), (W, 9.9, 4.2, 20, 1.0), (M, 11.6, 3.2, 0, 1.2), (B, 13.6, 4.1, 0, 0.9), (T, 16.5, 5.2, 60, 1.0), (M, 16.0, 4.3, 10, 1.3)))


def part2():
    L = [dict(piece=n, s=p["s"], d=p["d"], turn=-42 if "old_tree" in n else 0, scale=1.0) for n, p in S.PLACE.items() if n != E]    # (the old tree looks towards the riders who come)
    # the way into the hollow tree and out of it: ferns, mushrooms and moss at both sides
    L += row("log", ((F, -10.3, 3.9, 20, 1.2), (F, -11.3, 5.0, 120, 1.35), (M, -12.1, 3.6, 0, 1.4), (O, -13.2, 3.9, 0, 1.3), (B, -14.0, 5.3, 0, 1.1), (F, -10.3, -4.0, 200, 1.2), (M, -11.4, -3.6, 0, 1.5), (O, -12.0, -4.6, 40, 1.4),
                     (R, -13.6, -5.2, 60, 1.0), (F, -14.4, -4.0, 90, 1.1), (H, -11.6, 7.6, 30, 1.05), (P, -9.6, -8.6, 0, 1.35), (F, 9.4, 3.5, 60, 1.2), (M, 9.9, -3.1, 0, 1.3), (F, 9.6, -4.4, 10, 1.2)))
    # a small clearing with old stumps before the jump over the big ones
    L += row("stumps", ((T, -21.9, 3.9, 20, 1.0), (M, -20.9, 3.1, 0, 1.3), (T, -18.3, -4.3, 80, 1.15), (F, -17.1, -4.0, 0, 1.1), (T, -12.9, 5.6, 140, 0.9), (O, -14.1, 4.0, 0, 1.2), (F, -3.3, 3.9, 40, 1.2), (F, -0.9, -4.0, 170, 1.25),
                        (M, -2.3, -3.6, 0, 1.4), (T, 2.3, 4.7, 200, 1.1), (O, 1.7, -3.9, 0, 1.2)))
    # at the feet of the old fat tree
    L += row("old-tree", ((F, -2.2, -4.1, 0, 1.2), (M, -0.9, -4.4, 0, 1.6), (O, 0.7, -3.9, 30, 1.4), (F, 2.4, -4.4, 80, 1.3), (F, 3.3, -6.4, 160, 1.4), (R, -3.5, -5.6, 0, 0.9), (M, 1.6, -3.2, 10, 1.2)))
    # both sides of the root drop
    L += row("root-drop", ((F, -5.3, 4.1, 0, 1.2), (M, -6.5, 3.45, 0, 1.4), (F, -5.5, -4.1, 90, 1.25), (O, -6.7, -4.2, 0, 1.3), (F, 2.7, 5.0, 40, 1.3), (R, 5.3, 5.2, 100, 1.1), (F, 4.1, -4.9, 220, 1.3), (R, 6.7, -4.4, 30, 0.95),
                           (F, 8.1, 3.95, 10, 1.1), (M, 7.9, -3.5, 0, 1.4)))
    # round the fallen trunk
    L += row("trunk", ((F, -2.7, 4.4, 10, 1.25), (M, -2.4, 3.5, 0, 1.5), (F, -2.3, -4.0, 130, 1.2), (O, -2.9, -5.2, 0, 1.4), (M, -2.1, -3.45, 0, 1.3), (F, 2.6, 3.9, 60, 1.2), (F, 2.9, -4.7, 0, 1.3)))
    return L


# one small funny thing every 100 m or so, where no question is open and nothing else special stands: piece, about where, half its depth, half its width, top, how far it may turn
FUN = (("log_pile", 48, 1.15, 1.3, 1.8, 25), ("birdhouse", 272, 0.5, 0.5, 2.6, 60), ("hammock", 378, 1.1, 1.9, 2.0, 25), ("socks", 586, 0.8, 1.8, 2.1, 25), ("picnic", 652, 1.3, 1.35, 1.1, 40), ("boot", 758, 0.55, 0.6, 1.7, 60),
       ("log_pile", 850, 1.15, 1.3, 1.8, 25), ("swing", 974, 1.4, 2.2, 6.5, 35), ("boot", 1086, 0.55, 0.6, 1.7, 60), ("kite", 1302, 1.0, 1.0, 3.0, 60), ("hammock", 1378, 1.1, 1.9, 2.0, 25))


BIGGER = {"picnic": 1.25}                                      # (flat things read small)


def part_fun(others):
    """looks for the best place near each s: free by the course's rules, flat, and as long in the picture as possible"""
    L = []
    wrap = lambda a: (a + math.pi) % math.tau - math.pi
    for piece, s0, deep, wide, top, most in FUN:
        best = None
        for i in range(-32, 33):
            s = s0 + i * 0.5
            if C.spread(s) > 0:
                continue
            for side in (-1, 1):
                for more in (0.35, 0.8, 1.4):
                    d = side * (C.half_all(s) + deep + more)
                    if any(C.blocked(s + q, d, deep, top, 0) for q in (-wide, 0, wide)) or any((o["s"] - s) ** 2 + (o["d"] - d) ** 2 < (wide + 1.5) ** 2 for o in others if o["d"]) or any(abs(o["s"] - s) < 12 for o in others if not o["d"]):
                        continue
                    b = [C.brook_at(s + q, d) for q in (-wide, 0, wide)]
                    if any(q and abs(q[0]) < q[2] + deep + 1.0 for q in b):
                        continue
                    p = V3(C.place(s, d))
                    slope = max(abs(C.place(s + q, d)[2] - p.z) for q in (-wide, wide))
                    seen = 0
                    for back in range(12, 40, 2):             # the lens is about 8 m behind him and sees 12 degrees to each side (upright phone)
                        c, a = V3(C.on_trail(s - back, 0)), V3(C.on_trail(s - back + 8, 0))
                        v, w = p - c, a - c
                        ang = abs(wrap(math.atan2(v.y, v.x) - math.atan2(w.y, w.x)))
                        seen += ang < math.radians(11)
                    score = seen - 14 * max(0, slope - 0.10) - 0.06 * abs(s - s0) - 0.8 * more
                    if best is None or score > best[0]:
                        eye = V3(C.on_trail(s - 11, 0)) - p
                        t = math.degrees(wrap(math.atan2(eye.x, -eye.y) - C.turn(s, d)))
                        best = (score, seen, round(slope, 2), dict(piece=N(piece), s=round(s, 2), d=round(d, 2), turn=round(max(-most, min(most, t)), 1), scale=BIGGER.get(piece, 1.0)))
        print("TOY fun", piece, "in the picture at", best[1], "of 14 distances, ground uneven by", best[2], "m", best[3]["s"], best[3]["d"], best[3]["turn"])
        L.append(best[3])
        others = others + [best[3]]
    return L


def as_the_game_reads(L):
    """in the lists above turn is in degrees and a piece on the trail looks ahead; the game wants radians, counted from the front looking at the trail"""
    return [dict(piece=i["piece"], s=i["s"], d=i["d"], up=0.0, base="ground", turn=round(-math.pi / 2 if i["d"] == 0 else math.radians(i["turn"]), 4), scale=i["scale"], face="ahead" if i["d"] == 0 else "trail") for i in L]


def check(L):
    bad = C.check_layout([i for i in L if i["piece"] in SIZE], SIZE)
    return bad


def preview(out, everything):
    """the real course round each big piece, turned so that the ride goes towards the game's +Z and the piece stands at 0"""
    col = bpy.context.scene.collection
    for name, at in S.PLACE.items():
        s0, h = at["s"], C.heading(at["s"])
        o = V3(C.place(s0, 0))
        c, sn = math.cos(-h), math.sin(-h)
        loc = lambda p: V3((c * (p[0] - o.x) - sn * (p[1] - o.y), sn * (p[0] - o.x) + c * (p[1] - o.y), p[2] - o.z))
        ds = [i * 0.5 for i in range(-60, 101)]
        objs = []
        for part, dd in (("grass", [-34, -24, -16, -11, -8, -6, -4.6, -3.4, -2.6, -1.2, 0, 1.2, 2.6, 3.4, 4.6, 6, 8, 11, 16, 24, 34]), ("trail", [-1, -0.62, -0.22, 0.22, 0.62, 1])):
            g = Geo()
            ids = []
            for a in ds:
                w = C.half_all(s0 + a)
                r = []
                for d in dd:
                    q = d * w if part == "trail" else d
                    f = (lambda s, x: C.on_trail(s, x)) if part == "trail" else (lambda s, x: C.place(s, x))
                    p = loc(f(s0 + a, q))
                    if part == "grass" and abs(q) < w - 0.1:
                        p.z -= 0.25
                    n = (loc(f(s0 + a, q + 0.05)) - loc(f(s0 + a, q - 0.05))).cross(loc(f(s0 + a + 0.05, q)) - loc(f(s0 + a - 0.05, q)))
                    n = n if n.z > 0 else -n
                    r.append(g.v(p + V3((0, 0, 0.02 if part == "trail" else 0)), n))
                ids.append(r)
            for a, b in zip(ids, ids[1:]):
                g.strip(a, b, closed=False)
            g.look("path" if part == "trail" else "lime", h=0.62 if part == "trail" else 0.5, ao=0.0)
            ob = to_object(g, part, col)
            objs.append(ob)
        export(objs, os.path.join(out, "ground-%s.glb" % name))
        for ob in objs:
            bpy.data.objects.remove(ob)
        items = []
        for i in everything:
            a = i["s"] - s0
            if -30 < a < 50:
                on = i["d"] == 0
                p = loc(C.place(i["s"], i["d"]))
                turn = math.degrees(C.heading(i["s"]) - h) if on else math.degrees(C.turn(i["s"], i["d"]) - h) + i["turn"]
                items.append(dict(piece=i["piece"], lod=0, x=round(p.x, 3), y=round(p.z, 3), z=round(-p.y, 3), turn=round(turn, 1), size=i["scale"]))
        # tall trees and pines behind, as the code will put them
        rnd = random.Random(int(s0))
        for side in (-1, 1):
            for lo, hi, step in ((4.2, 5.2, 5.5), (6.4, 8.4, 3.6), (9.5, 12.0, 3.6)):
                a = -28.0
                while a < 49:
                    s, d, n = s0 + a, side * rnd.uniform(lo, hi), rnd.choice((H, P, P, H))
                    k = rnd.uniform(1.0, 1.4)
                    if not check([dict(piece=n, s=s, d=d, scale=k)]) and all((i["s"] - s) ** 2 + (i["d"] - d) ** 2 > (3.4 if "old" in i["piece"] else 1.8) ** 2 for i in everything if i["d"]):
                        p = loc(C.place(s, d))
                        items.append(dict(piece=n, lod=1 if a < 14 else 2, x=round(p.x, 3), y=round(p.z, 3), z=round(-p.y, 3), turn=round(rnd.random() * 360, 1), size=round(k, 2)))
                    a += step * rnd.uniform(0.8, 1.2)
        line = [[a, *(lambda p: (round(p.x, 3), round(p.z, 3), round(-p.y, 3)))(loc(C.on_trail(s0 + a, 0)))] for a in ds]
        with open(os.path.join(out, "scene-%s.json" % name), "w") as f:
            json.dump(dict(items=items, line=line), f)


if __name__ == "__main__":
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob)
    os.makedirs(A[1], exist_ok=True)
    L1, L2 = part1(), part2()
    L3 = part_fun(L1 + L2)
    for f, L in (("layout-1-forest-edge.json", L1), ("layout-2-pine-forest.json", L2), ("layout-3-fun.json", L3)):
        print("TOY", f, len(L), "pieces, not allowed:", check(L))
        with open(os.path.join(A[1], f), "w") as h:
            h.write("[\n" + ",\n".join(json.dumps(i) for i in as_the_game_reads(L)) + "\n]\n")
    if "preview" in A[2:]:
        preview(A[1], L1 + L2 + L3)
