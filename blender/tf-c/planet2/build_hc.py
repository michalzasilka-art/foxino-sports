"""python build_hc.py <out.glb> <out.json>   all pieces of planet 2, HOT & COLD"""
from hc_lib import *
import json
import hc_zip as Z, hc_slider as SL, hc_land as D, hc_planet as W

N = []
def add(name, parts, kids=()): N.append(Node(name, flatten(parts), kids=list(kids)))
def pair(name, f, far=True):
    for P in (HOT, COLD):
        add(f"{P.name}-{name}", f(P, 1))
        if far: add(f"{P.name}-{name}-far", f(P, 0.5)); add(f"{P.name}-{name}-low", f(P, 0))      # near, middle, light: in Low everything moves one step down (lowForms in zip.js)
for q, e in ((1, ""), (0, "-far")):
    for n, (mid, h, c) in Z.pieces(q).items(): add(n + e, mid, [Node(f"{n}{e}-hot", h), Node(f"{n}{e}-cold", c)])
    N.append(SL.slider(q))
for i, (rx, rz, h, k) in enumerate(((3.4, 2.8, 2.6, 2), (5.6, 4.6, 5.2, 3), (7.6, 6.2, 10.4, 5))): pair(f"mesa-{i + 1}", lambda P, q: D.mesa(P, q, rx, rz, h, i + 1, k))
pair("volcano", lambda P, q: D.cone(P, q, 8.0, 11.0)); pair("volcano-small", lambda P, q: D.cone(P, q, 2.1, 2.6, 2, ((262, 0.16, 0.14), (335, 0.13, 0.36))))
pair("pool", lambda P, q: D.pool(P, q, 5.0, 4.0, 2)); pair("pool-small", lambda P, q: D.pool(P, q, 2.4, 2.1, 4, 4))
pair("stones-1", lambda P, q: D.cluster(P, q, D.BIG)); pair("stones-2", lambda P, q: D.cluster(P, q, D.SMALL))
pair("dune-1", lambda P, q: D.dune(P, q, 3.0, 2.4, 1.0, 1)); pair("dune-2", lambda P, q: D.dune(P, q, 5.4, 2.8, 1.5, 3))
pair("fall", lambda P, q: D.fall(P, q, 4.0, 5.2)); pair("drips", lambda P, q: D.drips(P, q))
for P in (HOT, COLD):
    for q, e in ((1, ""), (0.5, "-far"), (0, "-low")): add(f"{P.name}-geyser{e}", D.vent(P, q), [Node(f"{P.name}-geyser{e}-jet", D.jet(P, q), (0, 0.15, 0))])
    add(f"{P.name}-ground", D.ground(P)); add(f"{P.name}-shore", D.shore(P, 1)); add(f"{P.name}-shore-far", D.shore(P, 0)); add(f"{P.name}-hills", D.hills(P))
    for q, e in ((1, ""), (0, "-far")): add(f"planet-{P.name}{e}", W.half(P, q))
for q, e in ((1, ""), (0, "-far")):
    N.append(Node(f"heart{e}", [], O, [Node(f"heart{e}-hot", W.heart(HOT, q)), Node(f"heart{e}-cold", W.heart(COLD, q)), Node(f"heart{e}-ring", W.heart_ring(q)), Node(f"heart{e}-asleep", W.face(W.RH, 0, q)), Node(f"heart{e}-awake", W.face(W.RH, 1, q))]))
    N.append(Node(f"planet-face{e}", [], O, [Node(f"planet-face{e}-asleep", W.face(W.R0 * 1.012, 0, q, 0.08)), Node(f"planet-face{e}-awake", W.face(W.R0 * 1.012, 1, q, 0.08))]))
    add(f"rainbow-ring{e}", W.bow_ring(q)); add(f"rainbow-arch{e}", W.bow_arch(q))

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
    walk(n, O); V = np.concatenate(V); J[n.name] = {"tris": n.count(), "min": [round(float(x), 3) for x in V.min(0)], "max": [round(float(x), 3) for x in V.max(0)], **({"kids": [k.name for k in n.all()[1:]]} if n.kids else {})}
size = write_glb(sys.argv[1], N)
open(sys.argv[2], "w", encoding="utf8", newline="\n").write("{\n" + ",\n".join(f' {json.dumps(k)}: {json.dumps(v)}' for k, v in J.items()) + "\n}\n")
print(size, "bytes,", len(N), "pieces,", len(names), "nodes"); print(" ".join(f"{k}:{v['tris']}/{J[k + '-far']['tris'] if k + '-far' in J else '-'}" + (f"/{J[k + '-low']['tris']}" if k + '-low' in J else '') for k, v in J.items() if not k.endswith(("-far", "-low"))))
