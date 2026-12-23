"""paint a Kit (creases), bake how much sky every point sees, write the numbers for hv_look.py"""
import json
import time

import numpy as np
from mathutils import Vector as V3
from mathutils.bvhtree import BVHTree

import toy_lib as T


def save(kit, OUT, far=110, plain=("ground", "hill", "forest", "broken"), reach=26):
    t0 = time.time()
    objs = []
    for it in kit.items:
        g, M = it["g"], it["M"]
        if it["kind"] == "toy":
            C = T.paint(g, ground=False, reach=.01 if it["name"] in plain else it["reach"])
        else:
            C = [tuple(x * it["gain"] for x in c) for c in g.C]
        V = [M @ v for v in g.V] if M is not None else g.V
        R3 = M.to_3x3().normalized() if M is not None else None
        N = [R3 @ n for n in g.N] if M is not None else g.N
        objs.append((it, V, N, g.F, C))
    AV, AF, k = [], [], 0
    for it, V, N, F, C in objs:
        if it["kind"] == "toy" and it["name"] != "forest":
            AV += [tuple(v) for v in V]
            AF += [(a + k, b + k, c + k) for a, b, c in F]
            k += len(V)
    tree = BVHTree.FromPolygons(AV, AF)
    DIR = [V3(p) for p in T.geodesic(2)[0] if p.z > .05]
    d_, tot, stat = {}, 0, {}
    for i, (it, V, N, F, C) in enumerate(objs):
        O = np.ones(len(V), 'f4')
        if it["kind"] == "toy" and it["name"] not in ("forest", "hill"):
            for j, (v, n) in enumerate(zip(V, N)):
                if v.y > far:
                    continue
                s = w = 0.0
                o = v + n * .06
                for q in DIR:
                    c = q.dot(n) * .75 + .25
                    if c > 0:
                        w += c
                        if tree.ray_cast(o, q, reach)[0] is None:
                            s += c
                O[j] = s / w if w else 0
        d_["V%d" % i], d_["N%d" % i] = np.array(V, 'f4'), np.array(N, 'f4')
        d_["F%d" % i], d_["C%d" % i], d_["O%d" % i] = np.array(F, 'i4'), np.array(C, 'f4'), O
        tot += len(F)
        a = it["name"].split("_")[0]
        stat[a] = stat.get(a, 0) + len(F)
    meta = dict(items=[dict(kind=it["kind"], name=it["name"], spec=it["spec"], two=it["two"], cast=it["cast"]) for it, *_ in objs], lights=kit.lights, sprites=kit.sprites, tris=stat, total=tot)
    np.savez(OUT, meta=json.dumps(meta), **d_)
    print("TRIS", tot, json.dumps({k: v for k, v in stat.items() if not k.startswith("far")}), "LIGHTS", len(kit.lights), "%.1fs" % (time.time() - t0))
