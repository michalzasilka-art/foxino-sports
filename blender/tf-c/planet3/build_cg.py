"""python build_cg.py <out.glb> <out.json>   the parcel kit: all pieces, and the table for the levels (sizes, moving nodes with their axes, grips, places)"""
from cg_lib import *
import json
import cg_box as B, cg_parcels as P, cg_machines as M, cg_giant as G

N = []
def add(name, f, far=True):
    N.append(Node(name, flatten(f(1))))
    if far: N.append(Node(name + "-far", flatten(f(0))))
add("panel", lambda q: B.panel(), False); add("panel-end-1", lambda q: B.end(q, 1)); add("panel-end-2", lambda q: B.end(q, -1)); add("panel-flap", B.flap); add("hinge", B.hinge); add("hinge-end", B.hinge_end)
add("tape", lambda q: B.tape(), False); add("tape-line", lambda q: B.tape_line(), False); add("post", B.post); add("crater-1", lambda q: B.crater(2.2, q)); add("crater-2", lambda q: B.crater(1.3, q))
for k in ("arrow", "star", "heart"): add("print-" + k, lambda q, k=k: B.prints(k), False)
add("parcel", lambda q: P.parcel(1.2, 1.1, 1.2, q)); add("parcel-flat", lambda q: P.parcel(1.8, 0.7, 1.3, q)); add("parcel-tall", lambda q: P.parcel(1.0, 1.9, 1.0, q)); add("bit", P.bit); add("block", lambda q: P.block(4.0, 2.4, 4.0, q)); add("block-low", lambda q: P.block(4.0, 1.2, 3.6, q))
for i, a in enumerate(((5, 5, 3, 5), (4, 3, 2, 8), (3, 7, 2, 12))): add(f"heap-{i + 1}", lambda q, a=a: P.heap(*a, q))
add("open-box", P.open_box); add("shelf", P.shelf); add("table", P.table); add("buggy", P.buggy)
add("belt", M.belt); add("belt-end", M.belt_end); add("belt-mark", M.belt_mark, False); add("rail", M.rail, False)
for q in (1, 0): N += [P.held("s", q), P.held("m", q), P.held("l", q), P.puzzle(q), B.carton(q), M.scan_gate(q), M.stamp(q), M.crane(q), M.snail(q), G.giant(q)]

HP = round(PI / 2, 4)                                                           # what moves: node, how, axis, from (as it is in the file), to
MOVES = {"carton": [[f"carton-{k}-{i + 1}", "rotation", a, 0, round(rad(w), 4)] for k in ("wall", "lid") for i, (a, w) in enumerate(B.FOLD)], "giant": [["giant-lid-1", "rotation", "z", 0, -1.9], ["giant-lid-2", "rotation", "z", 0, 1.9], ["giant-lid-3", "rotation", "x", 0, 1.9], ["giant-lid-4", "rotation", "x", 0, -1.9]], "scan-gate": [["scan-gate-bar", "position", "y", 0.4, 3.2]], "stamp": [["stamp-head", "position", "y", 2.78, 2.14]],
         "crane": [["crane-top", "rotation", "y", -3.14, 3.14], ["crane-hook", "position", "y", 5.0, 3.0]], "snail": [["snail-roll", "rotation", "x", 0, -6.28]]}
names = [q.name for n in N for q in n.all()]; assert len(names) == len(set(names)), [x for x in names if names.count(x) > 1]
for n in N:                                                                     # no light without uv
    for q in n.all():
        for p in q.parts: lit_uv(p)
J = {}
for n in N:
    V = []; at = {}
    def walk(q, o):
        o = np.array(o) + q.at; at[q.name] = [round(float(x), 3) for x in o]
        for p in q.parts: V.append(np.array(p.V) + o)
        for k in q.kids: walk(k, o)
    walk(n, O); V = np.concatenate(V); mats = {m for q in n.all() for p in q.parts for _, m, _ in p.F}; J[n.name] = {"tris": n.count(), "min": [round(float(x), 3) for x in V.min(0)], "max": [round(float(x), 3) for x in V.max(0)], "tint": [w for w, m in (("color", "colour"), ("ground", "ground")) if m in mats]}
    if n.kids: J[n.name]["kids"] = {k.name: at[k.name] for k in n.all()[1:]}
    if n.name in MOVES:
        assert all(m[0] in at for m in MOVES[n.name]), n.name; J[n.name]["moves"] = MOVES[n.name]
    if n.name in P.SPOTS: J[n.name]["spots"] = P.SPOTS[n.name]
    if n.name[7:] in P.SIZES and n.name.startswith("parcel-"): J[n.name].update(P.hands(n.name[7:]))
size = write_glb(sys.argv[1], N)
open(sys.argv[2], "w", encoding="utf8", newline="\n").write("{\n" + ",\n".join(f' {json.dumps(k)}: {json.dumps(v)}' for k, v in J.items()) + "\n}\n")
print(size, "bytes,", len(N), "pieces,", len(names), "nodes"); print(" ".join(f"{k}:{v['tris']}/{J[k + '-far']['tris'] if k + '-far' in J else '-'}" for k, v in J.items() if not k.endswith("-far")))
