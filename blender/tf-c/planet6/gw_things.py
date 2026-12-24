"""gw_things.py: what belongs to the giant and what lies on his bench: cord with ball, jelly, feather, cogs, buttons, laces, tools, lamps, the lung room, the dream. In metres, y up, pieces to walk on stand on y = 0 (Blender C)
walk = [{node, corners | at + round}] flat places on a piece, in the metres of the node; spots = places where a hand or another thing belongs"""
from gw_lib import *
import inspect
INFO = {}; Q = lambda q, a, b, c=None: (b if c is None else c, b, a)[q]
def info(n, **k): INFO.setdefault(n, {}).update(k)
def rect(node, w, d, y, x=0.0, z=0.0, say=""): r = lambda v: round(float(v), 3); return {"node": node, "corners": [[r(x - w / 2), r(y), r(z - d / 2)], [r(x + w / 2), r(y), r(z - d / 2)], [r(x + w / 2), r(y), r(z + d / 2)], [r(x - w / 2), r(y), r(z + d / 2)]], "what": say}
def slope(z0, z1, y0, y1): return {"node": "jelly-bridge", "corners": [[-1.0, y0, z0], [1.0, y0, z0], [1.0, y1, z1], [-1.0, y1, z1]], "what": "the middle hangs 0.35 m lower"}
def disc(node, rad_, y, x=0.0, z=0.0, say=""): return {"node": node, "at": [x, round(float(y), 3), z], "round": rad_, "what": say}
def ring(r, w, y, n, m="use", h=0.035): return lathe([(r - w, y), (r - w, y + h), (r, y + h), (r, y)], n, m, 1, 20)
def box(w, h, d, b, m, at_, q, turn=None):
    s = rbox(w, h, d, b, m) if q == 2 else rbox(w, h, d, b * 0.7, m) if q == 1 and b > 0.12 else slab(w, h, d, m).tf(None, (0, -h / 2, 0)); s = s.tf(rot(*turn)) if turn else s; return s.tf(None, at_)
def flatd(r, y, n, m): return up(lathe([(r, y), (0, y)], n, m, 1, 30))                                           # a flat round place, looks up
def solid(s):                                                                                                    # a closed body whose faces all go round the same way: outside is outside
    V_ = np.array(s.V); vol = sum(np.dot(V_[I[0]], np.cross(V_[I[j]], V_[I[j + 1]])) for I, _, _ in s.F for j in range(1, len(I) - 1))
    if vol < 0: s.F = [(I[::-1], m, None if u is None else u[::-1]) for I, m, u in s.F]
    return s
def outl(s, c=(0, 0, 0)):                                                                                       # all faces look away from c (things that are open)
    for k, (I, m, t) in enumerate(s.F):
        P = np.array([s.V[v] for v in I]); s.F[k] = (I, m, t) if np.dot(newell(P), P.mean(0) - np.array(c)) > 0 else (I[::-1], m, t)
    return s

# ---------- the cord of his lamp: 12 links of 2 m, each hangs on the one before; the ball is a thing of its own
def cord(q, g):
    n = Q(q, 8, 4); r = 0.16; kids = []
    for i in range(12, 0, -1):
        s = Part(70); k = Q(q, 4, 1); R = []
        for j in range(k + 1): R.append(s.add([(r * C(a + 0.6 * j / k * PI), -2.0 * j / k, r * S(a + 0.6 * j / k * PI)) for a in np.linspace(0, 2 * PI, n, endpoint=False) + 0.6 * PI * (i - 1)]))
        for a, b in zip(R, R[1:]):
            for j in range(n): s.face([a[j], a[(j + 1) % n], b[(j + 1) % n], b[j]], "cream" if (j * 2 // n) % 2 else "moss")
        s.outward(); kids = [Node(f"{g}-{i}", [s], (0, 0 if i == 1 else -2.0, 0), kids)]
    return Node(g, [], (0, 0, 0), kids)
info("cord", links=12, link=2.0, what="the cord, hangs down from y = 0: 12 links of 2 m, link k + 1 hangs on link k (turn them a little, one after the other). In giant.js: makeCord()")
def cord_ball(q, g):
    n = Q(q, 28, 14); top = lathe([(2.35, -0.16), (2.4, -0.06), (2.32, 0.0), (0.45, 0.0)] if q == 2 else [(2.4, -0.12), (2.36, 0), (0.45, 0)], n, ["sun2", "sun2", "moss3"] if q == 2 else ["sun2", "moss3"], 1, 40); P = [top, lathe([(0, -3.5), (0.5, -3.42), (1.5, -2.95), (2.05, -2.1), (2.1, -1.5), (1.75, -0.8), (2.35, -0.16)] if q == 2 else [(0, -3.5), (1.5, -2.95), (2.1, -1.8), (1.8, -0.8), (2.4, -0.12)], n, "sun", [0.7, 0.72, 0.8, 0.9, 0.95, 0.8, 0.9] if q == 2 else 0.85, 60), lathe([(0.45, 0), (0.42, 0.5), (0.26, 0.85), (0.2, 1.0), (0, 1.02)] if q == 2 else [(0.45, 0), (0.2, 1.0)], Q(q, 12, 6), "sun2", 1, 40)]
    P.append(lathe([(2.02, -2.0), (2.2, -1.95), (2.2, -1.68), (2.02, -1.62)], n, "use", 1, 20)); P += [dashes([(1.85 * C(a), 0.004, 1.85 * S(a)) for a in np.linspace(0, 2 * PI, 13)], [(0, 1, 0)] * 13, 0.09, 0.5, 0.45)] if q == 2 else []; return Node(g, P)
info("cord-ball", walk=[disc("cord-ball", 2.25, 0, say="both stand here: two are heavy enough")], what="the ball of the cord: y = 0 is the top they stand on, the cord ends 1 m over it")

# ---------- jelly: clear, violet, a bright heart and bubbles inside, a turquoise ring = jump here
def jel(k, w, d, h):
    def f(q, g):
        n = Q(q, 20, 10); P = np.array(blob(w / 2, d / 2, n, k, 0.05)); s = Part(80); rows = [(1.03, 0.0), (1.08, 0.12 * h), (1.07, 0.45 * h), (1.0, 0.8 * h), (0.86, 0.96 * h), (0.5, h)] if q == 2 else [(1.05, 0), (1.05, 0.55 * h), (0.86, h)]
        R = [s.add(flat(P * r, y)) for r, y in rows]
        for a, b in zip(R, R[1:]): s.strip(a, b, "jelly")
        s.cap(R[-1], "jelly"); s.outward(); core = lathe([(0.485 * w, 0.03), (0.49 * w, 0.4 * h), (0.44 * w, 0.68 * h), (0.3 * w, 0.82 * h), (0, 0.86 * h)] if q == 2 else [(0.485 * w, 0.03), (0.44 * w, 0.66 * h), (0, 0.84 * h)], Q(q, 14, 7), "jelly2", [0.72, 0.9, 1, 1, 1] if q == 2 else 1, 70).tf(np.diag([1, 1, d / w]))
        bub = [ball(0.05 * w, 6, "cream", (1, 1, 1), (0.33 * w * C(a), 0.80 * h, 0.33 * d * S(a)), 4) for a in (0.4, 1.9, 3.6, 5.1)] if q == 2 else []; foot = s.V and lathe([(0.5 * w * 1.09, 0.0), (0.5 * w * 1.13, 0.05), (0.5 * w * 1.22, 0.05), (0.5 * w * 1.26, 0.0)] if q == 2 else [(0.5 * w * 1.1, 0.045), (0.5 * w * 1.25, 0.045)], n, "use", 1, 30).tf(np.diag([1, 1, d / w]))
        if q == 1: turned(foot)
        return Node(g, [s], kids=[Node(g + "-bubble", [core, foot] + bub)])                                                 # ("bubble" in a name: the kit lets it throw no shadow)
    return f
JEL = [(1, 1.3, 1.25, 0.42), (2, 2.3, 2.0, 0.6), (3, 3.4, 3.0, 0.8)]
for k_, w_, d_, h_ in JEL: info(f"jelly-{k_}", walk=[disc(f"jelly-{k_}", round(0.43 * min(w_, d_), 2), h_, say="jump here: it throws you up (G.launch)")], what=f"jelly step, {w_} x {d_} m, {h_} m high. When it throws: scale y 0.45, then 1.25, then 1, x and z the other way round; size 1 fits on a ledge of his sole")
def jelly_bridge(q, g):
    l, w, h = 6.0, 2.4, 0.42; n = Q(q, 12, 5); s = Part(80); R = []; core = Part(80); K_ = []
    for i in range(n + 1): t = i / n; e = abs(2 * t - 1); z = l * (t - 0.5); y = -0.35 * (1 - e * e); W = w / 2 * (0.86 + 0.14 * e ** 2); H = h * (0.75 + 0.6 * e ** 3); R.append(s.add([(W * 0.94, y, z), (-W * 0.94, y, z), (-W * 1.03, y - 0.4 * H, z), (-W * 0.6, y - H, z), (W * 0.6, y - H, z), (W * 1.03, y - 0.4 * H, z)])); K_.append(core.add([(x * W, y - v * H, z * 0.985) for x, v in ((0.84, 0.14), (-0.84, 0.14), (-0.92, 0.42), (-0.56, 0.86), (0.56, 0.86), (0.92, 0.42))]))
    for a, b in zip(R, R[1:]): s.strip(a, b, "jelly")
    for a, b in zip(K_, K_[1:]): core.strip(a, b, "jelly2")
    s.cap(R[0], "jelly", True); s.cap(R[-1], "jelly"); core.cap(K_[0], "jelly2", True); core.cap(K_[-1], "jelly2"); P = [solid(s), solid(core)]
    if q == 2: P += [ball(0.09 + 0.03 * (i % 3), 6, "cream", (1, 1, 1), (0.75 * S(i * 2.4), -0.36 * (1 - ((-2.3 + 0.58 * i) / 3) ** 2) - 0.06, -2.3 + 0.58 * i), 4) for i in range(9)]
    return Node(g, P)
info("jelly-bridge", walk=[slope(-3.0, -1.4, 0.0, -0.274), slope(-1.4, 1.4, -0.29, -0.29), slope(1.4, 3.0, -0.274, 0.0)], what="jelly between two edges: 6 m along z, 2.4 m wide, the ends at y = 0. Scale z when he breathes in (0.8 to 1.4)")

# ---------- feather, laces, cogs, buttons
def feather(q, g):
    def vane(y0, y1, n, sg):
        s = Part(60); A, B_ = [], []
        for i in range(n + 1): y = y0 + (y1 - y0) * i / n; u = (y - 0.55) / 2.15; w = 0.46 * max(0.0, S(PI * min(1, max(0, u)) ** 0.62)) + 0.015; z = -0.36 * u * u; A.append((sg * w, y - 0.12 * w + (0.05 if i % 2 and q == 2 else 0), z + 0.10 * w)); B_.append((0, y, z))
        a, b = s.add(A), s.add(B_, 0.85); s.strip(a, b, "colour", False); t = s.copy(); t.F = [(I[::-1], m, u) for I, m, u in t.F]; t.V = [np.array(v) + np.array([0, 0, 0.02]) for v in t.V]; look(s, (0, 0, -1)); look(t, (0, 0, 1)); return [s, t]
    k = Q(q, 6, 3); zc = lambda y: -0.36 * ((y - 0.55) / 2.15) ** 2 if y > 0.55 else 0; mv = lambda L_: [p.tf(None, (0, -1.6, -zc(1.6))) for p in L_]
    lo = vane(0.55, 1.6, k, 1) + vane(0.55, 1.6, k, -1) + [tube([(0, -0.35, 0.03), (0, 0.55, 0), (0, 1.1, zc(1.1)), (0, 1.6, zc(1.6))], 0.05, Q(q, 7, 4), "cream", ("cream", None))]; hi = vane(1.6, 2.7, k, 1) + vane(1.6, 2.7, k, -1) + [tube([(0, 1.6, zc(1.6)), (0, 2.1, zc(2.1)), (0, 2.6, zc(2.6))], 0.035, Q(q, 6, 3), "cream", (None, "cream"))]
    return Node(g, lo, (0, 0, 0), [Node(g + "-tip", mv(hi), (0, 1.6, zc(1.6)))])
info("feather", hold=[[0, 0.05, 0]], moves={"feather-tip": "rotation x -25 .. 40 degrees: it bends when it is moved"}, what="a feather to tickle with, 3 m, stands on y = -0.35; both hands hold the quill between y -0.3 and 0.4. Colour = its colour")
def lace_pull(q, g):
    n = Q(q, 16, 8); eye_ = [lathe([(0.62, 0), (0.62, 0.14), (0.5, 0.22), (0.34, 0.14), (0.3, -0.1)] if q == 2 else [(0.62, 0), (0.56, 0.2), (0.3, 0.1)], n, "sun2", 1, 40).tf(rot("x", -90)), lathe([(0.66, 0.02), (0.66, 0.06), (0.8, 0.06), (0.8, 0.02)], n, "use", 1, 20).tf(rot("x", -90)), flatd(0.32, 0.03, n, "soot").tf(rot("x", -90))]
    rope = tube([(0, 0, 0), (0, 0, -1.0)], 0.15, Q(q, 8, 5), "cream"); bar = [tube([(-0.62, 0, 0), (0.62, 0, 0)], 0.105, Q(q, 10, 6), "use", ("use", "use"))] + [ball(0.17, Q(q, 10, 6), "sun2", (1, 1, 1), (sg * 0.66, 0, 0), Q(q, 6, 4)) for sg in (1, -1)] + [ball(0.24, Q(q, 10, 6), "cream", (1, 1, 0.9), (0, 0, 0.08), Q(q, 6, 4))]
    return Node(g, eye_, (0, 0, 0), [Node(g + "-rope", [rope], (0, 0, 0)), Node(g + "-bar", bar, (0, 0, -1.0))])
info("lace-pull", hold=[[0.36, 0, 0], [-0.36, 0, 0]], moves={"lace-pull-bar": "position z -1 .. -6: how far it is pulled", "lace-pull-rope": "scale z = -bar.position.z"}, what="a lace that comes out of a brass eye on a wall (the wall is at z = 0, one pulls towards -z); the bar is for two hands")
def cog(r, k, flat_):
    def f(q, g):
        h = 0.22 * r + 0.2; t = Q(q, 4, 2); P_ = []; T_ = 2 * PI / k
        for i in range(k):
            for d, rr in (((-0.32, r * 0.84), (-0.17, r), (0.17, r), (0.32, r * 0.84)) if q else ((0, r * 0.93),)): a = T_ * (i + d); P_.append((rr * C(a), rr * S(a)))
        P_ = np.array(P_); s = Part(25); b_ = 0.06 * r ** 0.5; rows = [(1, 0), (1, h - b_), (1 - b_ / r, h)] if q == 2 else [(1, 0), (1, h)]; R = [s.add(flat(P_ * c, y), 0.7 if y == 0 else 1) for c, y in rows]
        for a, b in zip(R, R[1:]): s.strip(a, b, "colour")
        n = len(P_); inn = [(0.66 * r * C(2 * PI * i / n), 0.66 * r * S(2 * PI * i / n)) for i in range(n)]; I_ = s.add(flat(np.array(inn), h)); s.strip(R[-1], I_, "colour"); c = s.add(flat(np.array(inn) * 0.96, h if flat_ else h - 0.35 * h)); s.strip(I_, c, "sun2" if not flat_ else "colour"); s.cap(c, "moss3" if flat_ else "sun2"); s.cap(R[0][::-1], "sun2")
        solid(s.heal())
        out_ = [s]; hub = lathe([(0.26 * r, 0.3 * h), (0.24 * r, h + 0.10), (0.18 * r, h + 0.18), (0, h + 0.18)], Q(q, 14, 7), "plum", 1, 30)
        if flat_: out_ += [dashes([(0.58 * r * C(a), h + 0.005, 0.58 * r * S(a)) for a in np.linspace(0, 2 * PI, 17)], [(0, 1, 0)] * 17, 0.09, 0.55, 0.45)] if q == 2 else []
        else: out_ += [hub] + ([box(1.3 * r, 0.5 * h, 0.16 * r, 0.05, "colour", (0, 0.72 * h + 0.005 * i, 0), q, ("y", 60 * i)) for i in range(3)] if q == 2 else [])
        return Node(g, [p if flat_ else p.tf(rot("x", -90)) for p in out_])
    return f
COG = [("cog-1", 1.2, 10, 0), ("cog-2", 2.2, 14, 0), ("cog-3", 3.6, 20, 0), ("turntable", 3.0, 18, 1)]
for n_, r_, k_, f_ in COG: info(n_, **({"walk": [disc(n_, round(0.82 * r_, 2), 0.22 * r_ + 0.2, say="turns round y")]} if f_ else {}), radius=r_, teeth=k_, what="a cog that lies: one stands on it, it turns round y" if f_ else f"a cog on a wall, it turns round z; the back at z = 0, it looks to -z. Teeth {k_}: two cogs fit when their places are {r_ * 0.92:.2f} m + the other radius x 0.92 apart, speeds as 1 / teeth")
def coat_button(r):
    def f(q, g):
        n = Q(q, 28, 12); h = 0.2 + 0.1 * r; s = lathe([(r * 0.9, 0), (r, 0.3 * h), (r, 0.7 * h), (r * 0.93, h), (r * 0.8, h), (r * 0.76, h - 0.05), (0, h - 0.05)] if q == 2 else [(r, 0), (r, 0.8 * h), (r * 0.9, h), (0, h)], n, "colour", [0.7, 0.85, 1, 1, 1, 0.9, 1] if q == 2 else 1, 40); hol = [flatd(0.13 * r, h - 0.042, 10, "soot").tf(None, (x * r * 0.24, 0, z * r * 0.24)) for x in (1, -1) for z in (1, -1)] if q else []; thr = [box(0.62 * r, 0.05, 0.09 * r, 0.02, "cream", (0, h - 0.015 + 0.0002 * (45 - a), 0), 0, ("y", a)) for a in (45, -45)] if q == 2 else []; return Node(g, [s] + hol + thr)
    return f
for n_, r_ in (("coat-button-1", 1.0), ("coat-button-2", 1.7)): info(n_, walk=[disc(n_, round(r_ * 0.92, 2), 0.2 + 0.1 * r_ - 0.05)], what="a button of a coat as a step. Colour = its colour")

# ---------- his tools
def pencil(q, g):
    r = 1.4; L_ = 12.0; n = 6; hexa = lambda R_, y: [(R_ * C(rad(60 * i)), y, R_ * S(rad(60 * i))) for i in range(6)]; s = Part(12); rows = [0, L_]; a, b = s.add(hexa(r, 0)), s.add(hexa(r, L_)); s.strip(a, b, "colour"); s.outward(); k = Q(q, 12, 6); P = [s, lathe([(0, -3.2), (0.42, -2.1)], k, "soot", 1, 40), lathe([(0.42, -2.1), (r * 0.86, -0.02), (r * 0.99, 0.0)], k, "cream", 1, 40), lathe([(r * 0.8, L_ - 0.01), (r * 0.95, L_), (r * 0.95, L_ + 1.0), (r * 0.9, L_ + 1.0)], k, "metal", 1, 30), lathe([(r * 0.9, L_ + 1.0), (r * 0.9, L_ + 1.9), (r * 0.7, L_ + 2.2), (0, L_ + 2.25)], k, "blush", 1, 50)]
    for p in P: p.tf(rot("x", 90))
    lift = r * C(rad(30)); out_ = [p.tf(None, (0, lift, -6.0)) for p in P]
    st = look(quad([(-0.52, 2 * lift + 0.01, -5.7), (0.52, 2 * lift + 0.01, -5.7), (0.52, 2 * lift + 0.01, 5.7), (-0.52, 2 * lift + 0.01, 5.7)], "moss3"), (0, 1, 0)); return Node(g, out_ + [st] + ([dashes([(sg * 0.6, 2 * lift + 0.004, z) for z in np.linspace(-5.6, 5.6, 9)], [(0, 1, 0)] * 9, 0.07, 0.6, 0.5) for sg in (1, -1)] if q == 2 else []))
info("pencil", walk=[rect("pencil", 1.36, 11.6, 2.425)], what="a pencil that lies along z: a beam 12 m long, its top is 2.42 m high and 1.4 m wide, the point looks to -z. Colour = its colour")
def nut(r, h):
    def f(q, g):
        s = Part(20); O_ = [(r * C(PI / 3 * i), r * S(PI / 3 * i)) for i in range(6)]; O_ = np.array(O_); b_ = 0.07 * r; rows = [(1 - b_, 0), (1, b_ * 0.8), (1, h - b_), (1 - b_, h)] if q == 2 else [(1, 0), (1, h)]; R = [s.add(flat(O_ * c, y), 0.72 if y == 0 else 1) for c, y in rows]
        for a, b in zip(R, R[1:]): s.strip(a, b, "metal")
        s.cap(R[-1], "metal"); s.cap(R[0][::-1], "metal"); s.outward(); n = Q(q, 20, 10); return Node(g, [s, (up(lathe([(0.68 * r, h + 0.004), (0.64 * r, h + 0.05), (0, h + 0.05)], n, "moss3", 1, 30)) if q == 2 else flatd(0.66 * r, h + 0.03, n, "moss3"))] + ([dashes([(0.54 * r * C(a), h + 0.054, 0.54 * r * S(a)) for a in np.linspace(0, 2 * PI, 11)], [(0, 1, 0)] * 11, 0.07, 0.4, 0.35)] if q == 2 else []))
    return f
for n_, r_, h_ in (("nut-1", 1.3, 0.55), ("nut-2", 2.2, 1.05)): info(n_, walk=[disc(n_, round(0.78 * r_, 2), h_ + 0.05)], what=f"a nut as a step, {h_ + 0.05:.2f} m high")
def screw(q, g):
    n = Q(q, 18, 9); th = [(0.62 if i % 2 else 0.86, 0.7 + i * 0.3) for i in range(9)] if q == 2 else [(0.78, 0.6), (0.78, 3.1)]; s = lathe([(0, 0.0), (0.25, 0.0), (0.6, 0.55)] + th + [(0.66, 3.3), (1.45, 3.75), (1.6, 3.95), (1.6, 4.15), (1.45, 4.3), (1.2, 4.3)] if q == 2 else [(0.2, 0), (0.6, 0.55)] + th + [(1.6, 3.9), (1.5, 4.3), (1.2, 4.3)], n, "metal", 1, 30); top = lathe([(1.2, 4.3), (1.18, 4.34), (0, 4.34)], n, "moss3", 1, 30); return Node(g, [s, top] + ([dashes([(1.02 * C(a), 4.344, 1.02 * S(a)) for a in np.linspace(0, 2 * PI, 10)], [(0, 1, 0)] * 10, 0.07, 0.4, 0.32)] if q == 2 else []))
info("screw", walk=[disc("screw", 1.4, 4.34)], what="a screw that stands on its point (stuck in the wood): a pillar, 4.34 m high. Node = root: let it go up and down or turn round y")
def spanner(q, g):
    prof = [(-1.1, 0.9), (-1.1, 9.0), (-1.9, 9.9), (-2.4, 11.2), (-2.3, 12.6), (-1.7, 13.6), (-1.15, 13.9), (-1.15, 12.0), (-0.6, 11.4), (0.6, 11.4), (1.15, 12.0), (1.15, 13.9), (1.7, 13.6), (2.3, 12.6), (2.4, 11.2), (1.9, 9.9), (1.1, 9.0), (1.1, 0.9)] + [(1.5 * C(rad(a)), 1.5 * S(rad(a)) - 0.1) for a in np.linspace(38, -218, Q(q, 12, 6))]
    h = 0.6; b_ = 0.07; P_ = np.array(prof); P_ = P_ - np.array([0, 7.0]); s = Part(25); c = np.array([0.0, 0.0]); a = s.add([(x, 0, z) for x, z in P_], 0.72); b = s.add([(x, h, z) for x, z in P_]); s.strip(a, b, "metal"); top_ = tris(np.array([(x, h, z) for x, z in P_]), list(range(len(P_))))
    for t in top_: s.face([b[i] for i in t], "metal")
    for k, (I, m, u) in enumerate(s.F):
        V_ = np.array([s.V[v] for v in I]); N_ = newell(V_)
        if abs(N_[1]) > 0.9 * np.linalg.norm(N_): s.F[k] = (I, m, u) if N_[1] > 0 else (I[::-1], m, u)
    # which way round goes the outline? the walls look outwards
    A_ = 0.5 * np.sum(P_[:, 0] * np.roll(P_[:, 1], -1) - np.roll(P_[:, 0], -1) * P_[:, 1]); I0 = s.F[0][0]; V_ = np.array([s.V[v] for v in I0]); e = P_[1] - P_[0]; nout = np.array([e[1], 0, -e[0]]) * np.sign(A_)
    if np.dot(newell(V_), nout) < 0: s.F = [(I[::-1], m, u) if abs(newell(np.array([s.V[v] for v in I]))[1]) < 0.5 * np.linalg.norm(newell(np.array([s.V[v] for v in I]))) else (I, m, u) for I, m, u in s.F]
    st = look(quad([(-0.72, h + 0.012, -6.1), (0.72, h + 0.012, -6.1), (0.72, h + 0.012, 4.1), (-0.72, h + 0.012, 4.1)], "moss3"), (0, 1, 0)); return Node(g, [s, st] + ([dashes([(sg * 0.6, h + 0.016, z) for z in np.linspace(-5.9, 3.9, 8)], [(0, 1, 0)] * 8, 0.07, 0.6, 0.5) for sg in (1, -1)] if q == 2 else []))
info("spanner", walk=[rect("spanner", 2.1, 10.0, 0.6, z=-1.0)], what="a spanner that lies along z: 15.4 m long, 0.6 m thick, handle 2.2 m wide. A bridge between two things, or a ramp / seesaw when you turn it round x")
def shaving(q, g):
    k = Q(q, 18, 9); A = np.linspace(0.2, 7.6, k); P_ = [((0.35 + 0.16 * a) * C(a - 1.2), (0.35 + 0.16 * a) * S(a - 1.2)) for a in A]; y0 = -min(p[1] for p in P_); s = Part(70); a = s.add([(x, y + y0, -0.9 - 0.02 * i) for i, (x, y) in enumerate(P_)]); b = s.add([(x, y + y0, 0.9 - 0.02 * i) for i, (x, y) in enumerate(P_)]); s.strip(a, b, "cream", False); t = Part(70); in_ = [(x * 0.985, y * 0.985) for x, y in P_]; c = t.add([(x, y + y0, -0.9 - 0.02 * i) for i, (x, y) in enumerate(in_)]); d = t.add([(x, y + y0, 0.9 - 0.02 * i) for i, (x, y) in enumerate(in_)]); t.strip(c, d, "board2", False); m = (0, y0, 0); outl(s, m); outl(t, m); t.F = [(I[::-1], mm, u) for I, mm, u in t.F]; return Node(g, [s, t])
info("shaving", what="a curl of wood, 3 m, only to look at")
def spool(q, g):
    n = Q(q, 24, 12); r = 1.7; s = lathe([(r, 0), (r + 0.06, 0.15), (r, 0.34), (r * 0.74, 0.42)] if q == 2 else [(r, 0), (r, 0.36), (r * 0.74, 0.42)], n, "cream", 0.9, 40); w = lathe([(r * 0.70, 0.40), (r * 0.80, 0.6), (r * 0.80, 2.1), (r * 0.70, 2.3)] if q == 2 else [(r * 0.8, 0.42), (r * 0.8, 2.28)], n, "colour", [0.75, 1, 1, 0.85] if q == 2 else 0.95, 40); u = lathe([(r * 0.74, 2.28), (r, 2.36), (r + 0.06, 2.55), (r, 2.7), (r * 0.86, 2.7)] if q == 2 else [(r * 0.74, 2.28), (r, 2.4), (r, 2.7), (r * 0.86, 2.7)], n, "cream", 1, 40); t = lathe([(r * 0.86, 2.7), (r * 0.85, 2.73), (0, 2.73)], n, "moss3", 1, 30); return Node(g, [s, w, u, t] + [tube([(r * 0.815 * C(a), y, r * 0.815 * S(a)) for a in np.linspace(0, 2 * PI, 13)[:-1]], 0.05, 4, "colour", closed=True) for y in (0.85, 1.35, 1.85)] if q == 2 else [s, w, u, t])
info("spool", walk=[disc("spool", 1.55, 2.73)], what="a spool of thread, 2.73 m high; it can roll when you lay it down. Colour = the thread")
def toolbox(q, g): return Node(g, [box(40, 17, 13, 0.7, "plum", (0, 8.5, 0), q), box(41, 1.5, 14, 0.5, "sun2", (0, 12.4, 0), q), box(14, 1.6, 2.0, 0.5, "sun", (0, 19.0, 0), q)] + [box(1.5, 3.0, 1.7, 0.4, "sun", (sg * 6.15, 17.6, 0), q) for sg in (1, -1)] + [box(3.2, 4.0, 1.0, 0.3, "sun", (sg * 11, 12.0, -6.9), q) for sg in (1, -1)])
info("toolbox", what="his tool box: a big thing at the back, 40 x 20 x 14 m")
def lamp(q, g):
    n = Q(q, 16, 8); st = lathe([(0.75, 0), (0.75, 0.16), (0.5, 0.26), (0.22, 0.34), (0.17, 1.4), (0.36, 1.5), (0.42, 1.75), (0.40, 2.0)] if q == 2 else [(0.75, 0), (0.7, 0.2), (0.2, 0.34), (0.17, 1.4), (0.42, 1.6), (0.40, 2.0)], n, "sun2", 1, 35); return Node(g, [st], (0, 0, 0), [Node(g + "-off", [lathe([(0.40, 1.98), (0.66, 2.4), (0.74, 2.75), (0.58, 3.2), (0, 3.45)] if q == 2 else [(0.4, 1.98), (0.72, 2.7), (0, 3.42)], n, "cream", 1, 80)]), Node(g + "-on", [lathe([(0.41, 1.98), (0.67, 2.4), (0.75, 2.75), (0.59, 3.2), (0, 3.46)] if q == 2 else [(0.41, 1.98), (0.73, 2.7), (0, 3.44)], n, "lit", 1, 80)])])
info("bulb-lamp", moves={"bulb-lamp-on": "scale 0.001 = off, 1 = on", "bulb-lamp-off": "the other way round"}, what="a small lamp on a foot, 3.45 m; when a task is done it goes on")
def lights(q, g):
    P_ = [(x, -0.9 * (1 - (x / 4) ** 2), 0) for x in np.linspace(-4, 4, Q(q, 11, 5))]; out_ = [tube(P_, 0.04, Q(q, 5, 3), "soot")]
    for i, x in enumerate((-3.2, -1.6, 0, 1.6, 3.2)): y = -0.9 * (1 - (x / 4) ** 2); out_ += [lathe([(0.10, 0), (0.10, -0.16)] if q else [], Q(q, 8, 5), "sun2", 1, 30).tf(None, (x, y, 0)), lathe([(0.09, -0.15), (0.2, -0.36), (0.13, -0.55), (0, -0.6)] if q == 2 else [(0.1, -0.15), (0.2, -0.4), (0, -0.6)], Q(q, 9, 5), "lit", 1, 80).tf(None, (x, y, 0))]
    for s in out_[1:]: s.outward()
    return Node(g, out_)
info("bulb-string", what="five little lamps on a wire, 8 m along x, the ends at y = 0")
def bench(q, g):
    s = Part(20); n = 3; w = 12.0 / n
    for i in range(n):
        x0, x1 = -6 + w * i, -6 + w * (i + 1); b_ = 0.07; I = s.add([(x0 + b_, 0, -6), (x1 - b_, 0, -6), (x1 - b_, 0, 6), (x0 + b_, 0, 6)]); s.face(I, "board" if i % 2 == 0 else "board3"); gr = s.add([(x0, -0.07, -6), (x0, -0.07, 6), (x1, -0.07, 6), (x1, -0.07, -6)], 0.55); s.face([gr[0], I[0], I[3], gr[1]], "board2"); s.face([I[1], gr[3], gr[2], I[2]], "board2")
    for k, (I, m, u) in enumerate(s.F):
        if newell(np.array([s.V[v] for v in I]))[1] < 0: s.F[k] = (I[::-1], m, u)
    return Node(g, [s])
info("bench-12", walk=[rect("bench-12", 12, 12, 0)], what="the wood of his bench, 12 x 12 m, its boards run along z; put them side by side")
def bench_edge(q, g):
    P_ = [(0.0, 0.0), (0.0, -0.5), (-0.12, -0.5), (-0.5, -0.16), (-0.5, 0)]; s = Part(35); Y = [(0, 0.0), (-0.35, -0.06), (-0.55, -0.35), (-0.55, -3.0), (-0.25, -3.3)] if q else [(0, 0.0), (-0.5, -0.3), (-0.5, -3.3)]; a = s.add([(-6, y, z) for z, y in Y]); b = s.add([(6, y, z) for z, y in Y]); s.strip(a, b, "board2", False); outl(s, (0, -2.5, 3)); return Node(g, [s])
info("bench-edge-12", what="the front edge of the bench, 12 m along x, its top joins bench-12 at z = 0 and it looks to -z")

# ---------- inside him: the lung room. One sees its walls only from inside, so the lens may stand outside
RM = 9.0
def lung_room(q, g):
    n = Q(q, 24, 12); rows = [(RM, 0.0), (RM + 0.5, 1.6), (RM + 0.5, 4.2), (RM - 0.6, 6.4), (RM - 3.0, 8.4), (RM - 6.4, 9.4), (0, 9.7)] if q == 2 else [(RM, 0), (RM + 0.5, 2.6), (RM - 0.6, 6.4), (RM - 4.5, 9.0), (0, 9.7)]; w = turned(lathe(rows, n, "room", [0.72, 0.9, 1, 1, 0.95, 0.9, 0.9] if q == 2 else 0.95, 80), -1); w = turn_in(w); fl = lathe([(RM, 0), (6.2, 0), (0, 0)], n, ["room2", "moss3"], [0.72, 1, 1], 20); up(fl); P = [w, fl]
    for i in range(Q(q, 12, 6)):                                                                                 # the ribs: brass bows from the floor to the top
        a = 2 * PI * (i + 0.5) / Q(q, 12, 6)
        if S(a) < -0.8: continue                                                                                 # none at the front (-z): there stands the lens
        path = [((r - 0.05) * C(a), y, (r - 0.05) * S(a)) for r, y in rows[:-1]] + [(1.2 * C(a), rows[-1][1] - 0.08, 1.2 * S(a))]; P.append(tube(path, 0.26, Q(q, 6, 4), "sun2", up=(-S(a), 0, C(a)))); turn_in_only(P[-1])
    P.append(lathe([(1.5, 9.62), (1.4, 9.3), (0.5, 9.2), (0, 9.2)], Q(q, 16, 8), ["sun2", "sun2", "lit"], 1, 30)); turned(P[-1], -1); turn_in(P[-1], 9.9); P += [dashes([(6.0 * C(a), 0.006, 6.0 * S(a)) for a in np.linspace(0, 2 * PI, 25)], [(0, 1, 0)] * 25, 0.11, 0.8, 0.6)] if q == 2 else []; return Node(g, P)
def turn_in_only(s):                                                                                             # of a rib only the half that looks into the room
    s.F = [(I, m, t) for I, m, t in s.F if (lambda P: np.dot(newell(P), P.mean(0) - np.array([0, 4.0, 0])) < -0.6 * np.linalg.norm(newell(P)))(np.array([s.V[v] for v in I]))]; return s
def turn_in(s, y=4.0):
    for k, (I, m, t) in enumerate(s.F):
        P = np.array([s.V[v] for v in I]); s.F[k] = (I, m, t) if np.dot(newell(P), P.mean(0) - np.array([0, y, 0])) < 0 else (I[::-1], m, t)
    return s
info("lung-room", walk=[disc("lung-room", 8.5, 0)], radius=RM, high=9.7, what="a round room inside him: 18 m wide, 9.7 m high, brass ribs, a light at the top. The walls are drawn only from inside: the lens may stand behind them")
def bellows(q, g):
    w, d = 3.6, 2.8; n = Q(q, 20, 10); P_ = np.array(rrect(w, d, 0.5, Q(q, 4, 2))); base = stack(P_, [(0, 0.05, "sun2"), (0.08, 0, "sun2"), (0.26, 0, "sun2"), (0.34, 0.08, "sun2")], 40) if q == 2 else stack(P_, [(0, 0, "sun2"), (0.32, 0, "sun2")], 30); f_ = Part(25); k = Q(q, 8, 4); R = [f_.add(flat(inset(P_, 0.42 if i % 2 == 0 else 0.08), i / k), 0.62 if i % 2 == 0 else 1) for i in range(k + 1)]
    for a, b in zip(R, R[1:]): f_.strip(a, b, "plum")
    f_.outward(); top_ = stack(P_, [(0, 0.05, "sun2"), (0.07, 0, "sun2"), (0.24, 0, "sun2"), (0.3, 0.08, "sun2"), (0.3, 0.16, "moss3")] if q == 2 else [(0, 0, "sun2"), (0.3, 0, "sun2"), (0.3, 0.12, "moss3")], 40); u = Part(20); a = u.add(flat(inset(P_, 0.62), 0.306)); b = u.add(flat(inset(P_, 0.48), 0.306)); u.strip(a, b, "use"); up(u); return Node(g, [base], (0, 0, 0), [Node(g + "-fold", [f_], (0, 0.33, 0)), Node(g + "-top", [top_, u], (0, 1.33, 0))])
info("bellows", walk=[rect("bellows-top", 3.3, 2.5, 0.3, say="one stands here")], moves={"bellows-fold": "scale y = h, 0.35 .. 4 (metres)", "bellows-top": "position y = 0.33 + h"}, what="one of his lungs: a bellows 3.6 x 2.8 m. Jump on one and the other goes up")
def porthole(q, g):
    n = Q(q, 24, 12); f = lambda s: s.tf(rot("x", -90)); return Node(g, [f(lathe([(1.7, 0), (1.7, 0.2), (1.55, 0.32), (1.3, 0.3), (1.25, 0.08)] if q == 2 else [(1.7, 0), (1.62, 0.3), (1.25, 0.1)], n, "sun2", 1, 40)), f(flatd(1.27, 0.07, n, "lit"))] + ([f(ball(0.11, 6, "plum", (1, 1, 1), (1.5 * C(a), 0.3, 1.5 * S(a)), 3)) for a in np.linspace(0, 2 * PI, 9)[:-1]] if q == 2 else []))
info("porthole", what="a round window with light behind it, 3.4 m; on a wall, it looks to -z")

# ---------- his dream: two small puffs and a big one, light and flat; a picture (a word card) stands before it
def dream(q, g):
    def puff(rx, ry, k, seed):
        s = [ball(1, Q(q, 14, 8), "cloud", (rx, ry, 0.34 * ry), (0, 0, 0), Q(q, 7, 5))]
        for i in range(k): a = 2 * PI * i / k + 0.3 * seed; s.append(ball(1, Q(q, 10, 6), "cloud", ((0.40 + 0.06 * S(3 * i + 1)) * rx, (0.48 + 0.07 * S(2 * i)) * ry, 0.33 * ry), (0.74 * rx * C(a), 0.70 * ry * S(a), -0.02), Q(q, 6, 4)))
        return s
    return Node(g, [], (0, 0, 0), [Node(g + "-1", puff(0.7, 0.55, 0, 1), (0, 0, 0)), Node(g + "-2", puff(1.2, 0.95, 0, 2), (2.0, 1.9, 0)), Node(g + "-3", puff(6.4, 4.4, 9, 3), (9.2, 7.4, 0))])
info("dream", moves={"dream-1": "scale 0.001 .. 1", "dream-2": "scale 0.001 .. 1", "dream-3": "scale 0.001 .. 1: the big one, a picture stands at z = -1.7 before its middle"}, what="his dream: starts at (0, 0, 0) beside his head and goes up to the left of the players; it looks to -z")
L_ = [("cord", cord), ("cord-ball", cord_ball)] + [(f"jelly-{k}", jel(k, w, d, h)) for k, w, d, h in JEL] + [("jelly-bridge", jelly_bridge), ("feather", feather), ("lace-pull", lace_pull)] + [(n, cog(r, k, f)) for n, r, k, f in COG] + [("coat-button-1", coat_button(1.0)), ("coat-button-2", coat_button(1.7)), ("pencil", pencil), ("nut-1", nut(1.3, 0.55)), ("nut-2", nut(2.2, 1.05)), ("screw", screw), ("spanner", spanner), ("shaving", shaving), ("spool", spool), ("toolbox", toolbox), ("bulb-lamp", lamp), ("bulb-string", lights), ("bench-12", bench), ("bench-edge-12", bench_edge), ("lung-room", lung_room), ("bellows", bellows), ("porthole", porthole), ("dream", dream)]
def pieces():
    out_ = []
    for n, f in L_: out_.append(f(2, n)); out_ += [] if n in ("bench-12", "bench-edge-12") else [f(1, n + "-far")]
    return out_
