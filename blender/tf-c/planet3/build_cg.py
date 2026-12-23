"""python build_cg.py <out.glb> <out.json>   all pieces of planet 3, CARGO MOON"""
from cg_lib import *
import json
import cg_box as B, cg_parcels as P, cg_machines as M, cg_moon as W

N = []
def add(name, f, far=True):
    N.append(Node(name, flatten(f(1))))
    if far: N.append(Node(name + "-far", flatten(f(0))))
add("side", lambda q: B.side(), False); add("edge", B.edge); add("edge-r", B.edge_r); add("flap", B.flap); add("tape", lambda q: B.tape(), False); add("wall", B.wall); add("post", B.post)
for k in ("arrow", "star", "heart"): add("print-" + k, lambda q, k=k: B.prints(k), False)
add("parcel", lambda q: P.parcel(1.2, 1.1, 1.2, q)); add("parcel-flat", lambda q: P.parcel(1.8, 0.7, 1.3, q)); add("parcel-tall", lambda q: P.parcel(1.0, 1.9, 1.0, q)); add("bit", P.bit); add("block", lambda q: P.block(4.0, 2.4, 4.0, q)); add("block-low", lambda q: P.block(4.0, 1.2, 3.6, q))
for i, a in enumerate(((5, 5, 3, 5), (4, 3, 2, 8), (3, 7, 2, 12))): add(f"heap-{i + 1}", lambda q, a=a: P.heap(*a, q))
add("open-box", P.open_box); add("shelf", P.shelf); add("table", P.table); add("buggy", P.buggy); add("puzzle", P.puzzle)
add("belt", M.belt); add("belt-end", M.belt_end); add("belt-mark", M.belt_mark, False); add("scan", M.scan); add("scan-bar", M.scan_bar); add("rail", M.rail, False)
for q in (1, 0): N += [M.crane(q), M.snail(q), W.moon(q)]
add("crater-1", lambda q: W.crater(2.2, q)); add("crater-2", lambda q: W.crater(1.3, q)); add("moon-road", lambda q: W.road(), False)

names = [q.name for n in N for q in n.all()]; assert len(names) == len(set(names)), [x for x in names if names.count(x) > 1]
for n in N:                                                                     # no light without uv
    for q in n.all():
        for p in q.parts: lit_uv(p)
J = {}
for n in N:
    V = []
    def walk(q, o):
        o = np.array(o) + q.at
        for p in q.parts: V.append(np.array(p.V) + o)
        for k in q.kids: walk(k, o)
    walk(n, O); V = np.concatenate(V); J[n.name] = {"tris": n.count(), "min": [round(float(x), 3) for x in V.min(0)], "max": [round(float(x), 3) for x in V.max(0)], **({"kids": [k.name for k in n.all()[1:]]} if n.kids else {}), **({"spots": P.SPOTS[n.name]} if n.name in P.SPOTS else {})}
size = write_glb(sys.argv[1], N)
open(sys.argv[2], "w", encoding="utf8", newline="\n").write("{\n" + ",\n".join(f' {json.dumps(k)}: {json.dumps(v)}' for k, v in J.items()) + "\n}\n")
print(size, "bytes,", len(N), "pieces,", len(names), "nodes"); print(" ".join(f"{k}:{v['tris']}/{J[k + '-far']['tris'] if k + '-far' in J else '-'}" for k, v in J.items() if not k.endswith("-far")))
