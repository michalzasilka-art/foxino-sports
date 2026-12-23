"""python build_kit.py <out.glb> <out.json>   the whole platform kit of TINY TEAM 2"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit_lib import *
import kit_tiles as T, kit_things as H, kit_gate as G

N = []
def add(name, near, far=None, kids=(), farkids=(), at=None):
    N.append(Node(name, near, kids=[Node(f"{name}-{k}", p, a) for k, p, a in kids]))
    if far is not None: N.append(Node(name + "-far", far, kids=[Node(f"{name}-far-{k}", p, a) for k, p, a in farkids]))
O = (0, 0, 0)
for w in (1, 2, 4): add(f"tile-{w}", T.tile(w, w), T.tile(w, w, 0))
for w in (1, 2, 4): add(f"round-{w}", T.disc(w), T.disc(w, 0))
for w, d in ((1, 2), (1, 4), (2, 4)): add(f"long-{w}x{d}", T.tile(w, d), T.tile(w, d, 0))
for w in (2, 4):
    for k in ("mid", "edge", "corner", "inner"): add(f"floor-{k}-{w}", T.plat(k, w), None if k == "mid" else T.plat(k, w, 0))
s, b = T.fan(); add("floor-fan-2", s, None, [("blades", b, (0, -0.16, 0))])
s, l, at = T.hatch(); add("floor-hatch-2", s, None, [("lid", l, at)])
s, g = T.window(); add("floor-window-2", s, None, [("glass", g, O)])
s, a = T.arrow_plate(); add("floor-arrow-2", s, None, [("way", a, O)])
for w in (1, 2, 4): add(f"path-{w}", T.path(w), T.path(w, q=0))
for w in (2, 4): add(f"ramp-{w}", T.path(w, 4, 1.3), T.path(w, 4, 1.3, 0), [("way", [T.arrows([-0.9, 0.1, 1.1], rise=1.3)], O)])
add("stud", T.stud()); add("engine", T.engine(1.25, -0.56, 18), T.engine(1.25, -0.56, q=0))
for nm, fall, sd in (("slide", "flat", 0), ("slide-down", "down", 0), ("slide-top", "top", 0), ("slide-slope", "slope", 0), ("slide-bottom", "bottom", 0), ("slide-left", "flat", 1), ("slide-right", "flat", -1), ("slide-down-left", "down", 1), ("slide-down-right", "down", -1)): add(nm, [H.slide(fall, sd, 1)], [H.slide(fall, sd, 0)], [("line", [H.slide_line(fall, sd)], O)])
for l in (1, 2, 4): add(f"rail-{l}", H.rail(l), H.rail(l, 0))
add("rail-bend", H.rail_bend(), H.rail_bend(0)); add("rail-end", H.rail_end(), H.rail_end(0))
for l in (1, 2, 4): add(f"pipe-{l}", H.pipe(l), H.pipe(l, 0))
add("pipe-bend", H.pipe_bend(), H.pipe_bend(0)); add("pipe-end", H.pipe_end(), H.pipe_end(0)); add("pipe-mouth", H.pipe_mouth(), H.pipe_mouth(0))
s, w = H.pipe_valve(); s0, w0 = H.pipe_valve(0); add("pipe-valve", s, s0, [("wheel", w, (0, 0.52, 0))], [("wheel", w0, (0, 0.52, 0))])
s, c = H.button(); s0, c0 = H.button(0); add("button", s, s0, [("cap", c, (0, 0.18, 0))], [("cap", c0, (0, 0.18, 0))])
s, a = H.lever(); s0, a0 = H.lever(0); add("lever", s, s0, [("arm", a, (0, 0.12, 0))], [("arm", a0, (0, 0.12, 0))])
s, w = H.wheel(); s0, w0 = H.wheel(0); add("wheel", s, s0, [("turn", w, (0, 0.86, -0.22))], [("turn", w0, (0, 0.86, -0.22))])
add("handle", H.handle(), H.handle(0))
s, c, t = H.spring(); s0, c0, t0 = H.spring(0); add("spring", s, s0, [("coil", c, (0, 0.10, 0)), ("top", t, (0, 0.62, 0))], [("coil", c0, (0, 0.10, 0)), ("top", t0, (0, 0.62, 0))])
add("lamp", H.lamp(), H.lamp(0)); s, f = H.sign_post(); s0, f0 = H.sign_post(0); add("sign", s, s0, [("face", [f[0]], O), ("face-back", [f[1]], O)], [("face", [f0[0]], O), ("face-back", [f0[1]], O)])
add("nut", H.nut(), H.nut(0)); s, b = H.cage(); s0, b0 = H.cage(0); add("cage", s, s0, [("bubble", b, O)], [("bubble", b0, O)])
N += [G.gate(1), G.gate(0)]

# which light is it: turquoise = you can use it, yellow = the way, F_Glow = no meaning (the game colours it: the line round the tiles, lamps, engines); glass = see-through
def light(n):
    if n.name in ("floor-window-2-glass", "cage-bubble", "cage-far-bubble"): return {"glow": "glass", "dark": "glass"}
    if n.name.endswith(("-way", "-line")) or n.name.startswith("nut"): return {"glow": "way"}
    return {"glow": "use"} if n.name.split("-")[0] in ("button", "lever", "wheel", "handle", "spring", "gate", "cage", "sign") or n.name.startswith("pipe-mouth") else {}
for n in N:
    for q in n.all():
        r = light(q)
        for p in q.parts: p.F = [(I, r.get(m, m), t) for I, m, t in p.F]

names = [q.name for n in N for q in n.all()]; assert len(names) == len(set(names)), [x for x in names if names.count(x) > 1]
J = {}
for n in N:
    V = []
    def walk(q, o):
        o = np.array(o) + q.at
        for p in q.parts: V.append(np.array(p.V) + o)
        for k in q.kids: walk(k, o)
    walk(n, (0, 0, 0)); V = np.concatenate(V); J[n.name] = {"tris": n.count(), "min": [round(float(x), 3) for x in V.min(0)], "max": [round(float(x), 3) for x in V.max(0)], **({"kids": [k.name for k in n.all()[1:]]} if n.kids else {})}
size = write_glb(sys.argv[1], N)
if len(sys.argv) > 2: open(sys.argv[2], "w", encoding="utf8", newline="\n").write("{\n" + ",\n".join(f' {json.dumps(k)}: {json.dumps(v)}' for k, v in J.items()) + "\n}\n")
print(size, "bytes,", len(N), "pieces,", len(names), "nodes")
for k, v in J.items(): print(f'{k:20s} {v["tris"]:5d}  {v["min"]} .. {v["max"]}')
