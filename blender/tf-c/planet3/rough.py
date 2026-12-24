"""python rough.py <out.glb>   planet 3, CARGO MOON: ROUGH pieces for the first picture sheet (two ideas for the gravity that turns by 90 degrees)
idea A = THE FOLDING BOX: the level is a flat sheet of cardboard, the line of the split screen is its fold. It folds up: the wall of the one is the floor of the other
idea B = THE PARCEL MOON: the moon is one giant parcel, the tape of a snail is the road round its edges, behind every edge down is somewhere else
Axes as in the kit: y up, metres, players look to +z, +x is on their LEFT (Foxino)"""
import sys, os, math
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H, ".."), os.path.join(H, "..", "planet2")]
import kit_lib as L
from hc_lib import *
import hc_slider as SL

for n, f, h in (("card", "F_Matt-51", 0xf6ead2), ("kraft", "F_Matt-52", 0xe3ad72), ("kraft2", "F_Matt-53", 0xb77a45), ("honey", "F_Matt-54", 0xf8d09a), ("moon", "F_Matt-55", 0xeee3d6), ("moon2", "F_Matt-56", 0xd8c8c0), ("lemon", "F_Shell-57", 0xffe01c), ("lemon2", "F_Shell-58", 0xffcf10),
                ("red", "F_Shell-59", 0xf4553f), ("green", "F_Shell-60", 0x53c06c), ("blue", "F_Shell-61", 0x4a8af2), ("peach", "F_Shell-62", 0xffb596), ("peach2", "F_Shell-63", 0xff9478), ("milk", "F_Shell-64", 0xfffaf0)):
    if n not in L.MATS: L.MATS.append(n); L.FILE[n] = f; L.LOOK[n] = (lin(h), 0.5, 0.0)
PW, PL, TH = 14.0, 16.0, 0.50                       # one side of the box: how wide, how long, how thick
R_ = np.random.default_rng(3)

def quad(P, m, ao=1.0): s = Part(); s.face(s.add(P, ao), m); return s
def lay(x0, x1, z0, z1, y, m): return up(quad([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], m))

SIGN = {"arrow": [(-0.10, -0.34), (0.10, -0.34), (0.10, 0.04), (0.27, 0.04), (0.0, 0.36), (-0.27, 0.04), (-0.10, 0.04)], "heart": [(0, -0.30), (0.31, 0.04), (0.29, 0.22), (0.16, 0.29), (0, 0.17), (-0.16, 0.29), (-0.29, 0.22), (-0.31, 0.04)], "star": [((0.34 if i % 2 == 0 else 0.15) * S(i * PI / 5), (0.34 if i % 2 == 0 else 0.15) * C(i * PI / 5)) for i in range(10)]}

_h = lambda n: [(0.36 * S(a) ** 3, 0.02 + 0.0225 * (13 * C(a) - 5 * C(2 * a) - 2 * C(3 * a) - C(4 * a))) for a in (PI + 2 * PI * i / n for i in range(n))]     # a round heart, from the tip round and back
SIGN["heart"] = _h(12); SIGN["heart big"] = _h(32)

# ---------- A: the cardboard
def wave(x0, x1, z, sg, n):
    """the cut edge of cardboard: two smooth sheets and a wave between them. sg = the side it looks to"""
    s = Part(20); y = lambda t: -TH / 2 + (TH / 2 - 0.10) * math.sin(t * PI); k = n * 4; X = np.linspace(x0, x1, k + 1); T = np.linspace(0, n, k + 1)
    a = s.add([(x, y(t) + 0.045, z + sg * 0.03) for x, t in zip(X, T)]); b = s.add([(x, y(t) - 0.045, z + sg * 0.03) for x, t in zip(X, T)]); s.strip(a, b, "honey", False)
    s.F = [(I, m, t) if newell(np.array([s.V[i] for i in I]))[2] * sg > 0 else (I[::-1], m, t) for I, m, t in s.F]; return s
def edge(x0, x1, z, sg):
    """what is between the sheets: dark, and the two sheets as light lines"""
    out = []
    for y0, y1, m, o in ((-0.09, 0.0, "honey", 0.03), (-TH + 0.09, -0.09, "kraft2", 0.0), (-TH, -TH + 0.09, "honey", 0.03)):
        q = quad([(x0, y0, z + sg * o), (x1, y0, z + sg * o), (x1, y1, z + sg * o), (x0, y1, z + sg * o)], m); q.F = [(I, m_, t) if newell(np.array([q.V[i] for i in I]))[2] * sg > 0 else (I[::-1], m_, t) for I, m_, t in q.F]; out.append(q)
    return out
def panel(sg, cut=0.0, inside="card", outside="lemon"):
    """one side of the box, 14 x 16 m, its fold at x = 0. cut = how much the far edge is shorter at each end (a flap)"""
    s = Part(20); z = PL / 2; c = [(0.0, -z), (PW, -z + cut), (PW, z - cut), (0.0, z)]; a = s.add(flat(c, 0.0)); b = s.add(flat(c, -TH)); s.face(a, inside); s.face(b[::-1], outside); s = s.heal(); out = [up(quad(flat(c, 0.0), inside))]; u = quad(flat(c, -TH), outside); u.F = [(I, m, t) if newell(np.array([u.V[i] for i in I]))[1] < 0 else (I[::-1], m, t) for I, m, t in u.F]; out.append(u)
    out.append(quad([(PW, 0, -z + cut), (PW, 0, z - cut), (PW, -TH, z - cut), (PW, -TH, -z + cut)], "honey"))
    n = 13
    for e in (-1, 1):
        k = edge(0, PW, 0, e) + [wave(0.0, PW, 0, e, n)]
        for q in k: q.warp(lambda p: (p[0], p[1], p[2] + e * (z - cut * p[0] / PW))); out.append(q)
    if not cut:                                     # what is printed on it: a broad stripe, little lines along the fold
        out += [lay(PW - 1.5, PW - 0.7, -z, z, 0.012, "lemon")] + [lay(0.42, 0.62, -z + 0.5 + i * 2, -z + 1.6 + i * 2, 0.012, "kraft") for i in range(8)] + [up(quad([(4.4 + x * 5.2 * k, 0.012, k * 4.2 + z_ * 5.2) for z_, x in SIGN["arrow"]], "honey")) for k in (1,)] + [up(quad([(8.6 + x * 4.6, 0.012, -4.4 + z_ * 4.6) for z_, x in SIGN["star"]], "honey"))]
    else: out += [lay(1.0, 1.5, -z + 1.6, z - 1.6, 0.012, "lemon")]
    return [q.tf(np.diag([sg, 1.0, 1.0])) for q in out]
def bend(sg, a0=45.0):
    """16 m on which the sheet comes down from folded to flat"""
    z = PL / 2; k = 16; Z = np.linspace(-z, z, k + 1); X = [0, 4, 8, 12.5, 13.3, PW]; out = []
    for y, m, d in ((0.0, "card", 1), (-TH, "lemon", -1)):
        s = Part(80); I = [s.add([(x, y, zz) for x in X]) for zz in Z]
        for p, q in zip(I, I[1:]):
            for j in range(len(X) - 1): s.face([p[j], p[j + 1], q[j + 1], q[j]][::-d], ("lemon" if j == 3 else m) if d > 0 else m)
        out.append(s)
    s = Part(80); I = [s.add([(PW, 0, zz), (PW, -TH, zz)]) for zz in Z]
    for p, q in zip(I, I[1:]): s.face([p[0], q[0], q[1], p[1]], "honey")
    out.append(s); f = lambda p: (p[0] * C(t := rad(a0 * (1 - sm(-z, z, p[2])))) - p[1] * S(t), p[0] * S(t) + p[1] * C(t), p[2]); return [q.warp(f).tf(np.diag([sg, 1.0, 1.0])) for q in out]
def tape(l, w=1.7, wall=None):
    """the way: a band of tape with a line of light on both edges. wall = the angle of the fold it lies in"""
    out = []
    for sg in (-1, 1):
        for x0, x1, m, y in ((0, w / 2 - 0.12, "lemon", 0.03), (w / 2 - 0.12, w / 2, "way", 0.035)):
            q = lay(x0, x1, -l / 2, l / 2, y, m)
            if sg < 0: q = q.tf(np.diag([-1.0, 1, 1]))
            out.append(q.tf(rot("z", sg * (wall or 0))))
    return out

# ---------- parcels
def parcel(w, h, d, m="honey", t="lemon", sign="arrow", ink="kraft2", b=0.06, q=1):
    """stands on y 0. A band of tape over the top, on the two sides without tape a sign: the arrow says where UP is"""
    out = [rbox(w, h, d, b, m).tf(t=(0, h / 2, 0))] if q else [box(w, h, d, m, 0.72, q == 0)]; tw = min(0.34, w * 0.28); e = 0.012
    top = lay(-tw / 2, tw / 2, -d / 2 + b, d / 2 - b, h + e, t); out.append(top)
    for sg in (-1, 1):
        f = quad([(-tw / 2, h * 0.52, sg * (d / 2 + e)), (tw / 2, h * 0.52, sg * (d / 2 + e)), (tw / 2, h - b * 0.6, sg * (d / 2 + e)), (-tw / 2, h - b * 0.6, sg * (d / 2 + e))], t); f.F = [(I, m_, u) if newell(np.array([f.V[i] for i in I]))[2] * sg > 0 else (I[::-1], m_, u) for I, m_, u in f.F]; out.append(f)
        if sign and q:
            k = min(h, d) * 0.86; g = quad([(sg * (w / 2 + e), h / 2 + y * k, x * k) for x, y in SIGN[sign]], ink); g.F = [(I, m_, u) if newell(np.array([g.V[i] for i in I]))[0] * sg > 0 else (I[::-1], m_, u) for I, m_, u in g.F]; out.append(g)
    return out
def box(w, h, d, m, low=0.72, under=0):
    s = Part(10); a = s.add([(x * w / 2, 0, z * d / 2) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))], low); b = s.add([(x * w / 2, h, z * d / 2) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))]); s.strip(a, b, m); s.cap(b, m)
    if under: s.cap(a[::-1], m)      # parcels that tumble need one
    return s.outward()
MIX = [("honey", "lemon")] * 9 + [("lemon", "milk")] * 6 + [("milk", "lemon")] * 6 + [("honey", "red")] * 2 + [("milk", "red")] * 2 + [("red", "milk"), ("blue", "milk"), ("green", "milk")]
def heap(nx, nz, layers, seed, u=1.25):
    """a hill of parcels, only what one can see of them"""
    r = np.random.default_rng(seed); out = []; y = 0.0
    for k in range(layers):
        a, b = nx - k * 1.15, nz - k * 1.15; hh = 0.80 + 0.35 * r.random()
        if a < 0.8 or b < 0.8: break
        ia, ib = max(1, round(a)), max(1, round(b))
        for i in range(ia):
            for j in range(ib):
                rand = 0 < i < ia - 1 and 0 < j < ib - 1
                if rand and k + 1 < layers and (nx - (k + 1) * 1.15) > 0.8: continue     # hidden under the next layer
                if r.random() < 0.10 and k: continue
                h = hh * (0.78 + 0.4 * r.random()); w, d = u * (0.80 + 0.22 * r.random()), u * (0.80 + 0.22 * r.random()); m, t = MIX[r.integers(len(MIX))]
                x, z = (i - (ia - 1) / 2) * u * 1.04 + 0.12 * (r.random() - 0.5), (j - (ib - 1) / 2) * u * 1.04 + 0.12 * (r.random() - 0.5)
                out += [p.tf(rot("y", (r.random() - 0.5) * 26), (x, y - (0.12 if k else 0), z)) for p in parcel(w, h + (0.12 if k else 0), d, m, t, None, q=None)]
        y += hh * 0.92
    return out

# ---------- the crane with the magnet (Rob's friend) and the snail with the tape (both follow it)
def eye(pre, i, x, y, z, m, k=1.0):
    n = SL.eye(i, 1 if x >= 0 else -1, 1, pre)
    for q in n.all():
        for p in q.parts: recolour(p, lambda c, _: m if c in ("copper", "cool") else c); p.tf(k=k)
        q.at = tuple(np.array(q.at) * k)
    n.at = (x, y, z); return n
def crane():
    out = [lathe([(2.3, 0), (2.3, 0.25), (2.0, 0.6), (1.2, 0.85), (0.95, 1.0)], 20, ["dark", "milk", "milk", "milk"], [0.7, 1, 1, 1, 1], 60)]
    s = Part(60); R = []
    for y, w in ((0.9, 0.95), (3.0, 0.78), (6.4, 0.66), (7.2, 0.95), (8.4, 1.1), (9.3, 0.95), (9.75, 0.5)): R.append(flat(rrect(2 * w, 2 * w, w * 0.55, 3), y))
    s.loft(R, ["lemon", "lemon", "milk", "lemon", "lemon", "lemon"], 1, (None, "lemon")); out.append(s.out())
    out.append(tube([(0, 8.9, 0), (3.5, 9.7, 0), (7.6, 9.9, 0), (8.6, 9.5, 0)], [0.62, 0.50, 0.42, 0.36], 10, "lemon", ("lemon", "lemon"), soft=60)); out.append(tube([(-0.4, 8.6, 0), (-2.6, 8.9, 0)], [0.6, 0.95], 10, "milk", ("milk", "milk"), soft=50))
    out.append(tube([(8.2, 9.5, 0), (8.2, 6.2, 0)], 0.09, 6, "dark"))
    U = [(1.05 * C(a), 1.05 * S(a)) for a in np.linspace(0, PI, 11)]; P = [(1.05, -1.0)] + U + [(-1.05, -1.0)]; out.append(tube([(8.2 + x, 5.1 + y, 0) for x, y in P], 0.46, 10, "red", soft=60))
    for sg in (-1, 1): out.append(tube([(8.2 + sg * 1.05, 4.12, 0), (8.2 + sg * 1.05, 3.62, 0)], 0.48, 10, "use", (None, "use")))
    return Node("crane", out, kids=[eye("crane", 1, 0.62, 9.3, -0.72, "lemon", 0.95), eye("crane", 2, -0.62, 9.3, -0.72, "lemon", 0.95)])
def snail():
    """he walks away from the players (+z), his tape comes down behind him: that is the road. His eyes stand high on their stalks and look back at them. Shell = a roll of tape"""
    r0, r1, w, cy, cz = 0.72, 1.62, 0.85, 2.20, -0.30
    roll = lathe([(r0, -w - 0.10), (r0 + 0.16, -w - 0.10), (r0 + 0.16, -w), (r1 - 0.42, -w), (r1 - 0.30, -w + 0.05), (r1 - 0.18, -w), (r1 - 0.06, -w), (r1, -w + 0.07), (r1, w - 0.07), (r1 - 0.06, w), (r1 - 0.18, w), (r1 - 0.30, w - 0.05), (r1 - 0.42, w), (r0 + 0.16, w), (r0 + 0.16, w + 0.10), (r0, w + 0.10)], 30, ["kraft", "kraft", "lemon2", "lemon2", "lemon2", "lemon2", "lemon", "lemon", "lemon", "lemon2", "lemon2", "lemon2", "lemon2", "kraft", "kraft"], 1, 50).tf(rot("z", 90), (0, cy, cz))
    hub = [lathe([(0, 0.10), (r0 * 0.55, 0.08), (r0, -0.05)], 20, ["milk", "milk"], 1, 60).tf(rot("z", -90 * sg), (sg * (w - 0.02), cy, cz)) for sg in (-1, 1)]
    P = [(0, 0.34, -1.9), (0, 0.48, -1.5), (0, 0.58, -0.9), (0, 0.60, 0.2), (0, 0.66, 1.5), (0, 0.98, 2.5), (0, 1.70, 3.05), (0, 2.15, 3.12), (0, 2.45, 3.12)]; body = tube(P, [0.20, 0.50, 0.72, 0.86, 0.80, 0.80, 0.86, 0.66, 0.10], 18, "peach", ("peach", "peach"), soft=80); body.warp(lambda p: (p[0] * 1.22, max(p[1], 0.05), p[2]))
    sole = tube([(0, 0.10, -2.2), (0, 0.10, -1.6), (0, 0.10, 0.5), (0, 0.10, 2.3), (0, 0.12, 2.9)], [0.35, 0.85, 1.12, 1.05, 0.5], 14, "peach2", ("peach2", "peach2"), soft=80); sole.warp(lambda p: (p[0], p[1] * 0.45 + 0.08, p[2]))
    def on(x, y):                                   # where the face is at this height
        best = 0.0
        for I, _, _ in body.F:
            Q = np.array([body.V[k] for k in I]); 
            for a, b, c in ((0, k, k + 1) for k in range(1, len(I) - 1)):
                A = np.array([Q[b][:2] - Q[a][:2], Q[c][:2] - Q[a][:2]]).T; det = np.linalg.det(A)
                if abs(det) < 1e-9: continue
                u, v = np.linalg.solve(A, np.array([x, y]) - Q[a][:2])
                if u >= -1e-6 and v >= -1e-6 and u + v <= 1 + 1e-6: best = max(best, Q[a][2] + u * (Q[b][2] - Q[a][2]) + v * (Q[c][2] - Q[a][2]))
        return best
    sm_ = [(x, 1.30 + 0.62 * x * x) for x in np.linspace(-0.56, 0.56, 11)]; smile = tube([(x, y, on(x, y) + 0.02) for x, y in sm_], 0.05, 6, "ink", ("ink", "ink"))
    cheeks = [lathe([(0.19, -0.04), (0.17, 0.05), (0, 0.07)], 12, "cheek", 1, 60).tf(rot("x", 90)).tf(rot("y", 38 * sg)).tf(t=(sg * 0.74, 1.66, on(sg * 0.74, 1.66))) for sg in (-1, 1)]
    st = [tube([(sg * 0.42, 2.1, 3.0), (sg * 0.95, 2.75, 2.55), (sg * 1.28, 3.35, 1.95)], [0.30, 0.22, 0.20], 8, "peach", soft=70) for sg in (-1, 1)]
    def curtain(v):
        """the tape on its way from the roll to the ground; v = 1: it ends in the fold of the box"""
        Z = [(cy - r1 * C(1.25), cz - r1 * S(1.25), 0), (1.02, -2.10, 0.1), (0.50, -2.45, 0.35), (0.16, -2.95, 0.75), (0.035, -3.6, 1.0)]; s = Part(80); I = [s.add([(x * w, y + (abs(x) * w - 0.84) * k * v, z) for x in (-1, 0, 1)]) for y, z, k in Z]
        for p, q in zip(I, I[1:]):
            for k in (0, 1): s.face([p[k], p[k + 1], q[k + 1], q[k]], "lemon")
        s = up(s); return [s, s.copy().flip().tf(t=(0, -0.02, 0.02))]
    return Node("snail", [roll] + hub + [body, sole, smile] + cheeks + st, kids=[eye("snail", 1, 1.28, 3.30, 1.95, "peach", 0.92), eye("snail", 2, -1.28, 3.30, 1.95, "peach", 0.92), Node("snail-tape-flat", curtain(0)), Node("snail-tape-fold", curtain(1))])

# ---------- B: the moon that is a parcel
def rounded_cube(h, r, m, band=None, bw=2.4, mb="lemon"):
    g = [h - r + r * math.tan(rad(a)) for a in (0, 15, 30, 45)]; X = sorted({-x for x in g} | set(g) | {-bw, bw}); s = Part(35); n = len(X)
    for ax in range(3):
        for sg in (-1, 1):
            I = {}
            for i, u in enumerate(X):
                for j, v in enumerate(X):
                    q = np.zeros(3); q[ax], q[(ax + 1) % 3], q[(ax + 2) % 3] = sg * h, u, v; c = np.clip(q, -(h - r), h - r); d = q - c; I[i, j] = int(s.add([c + r * d / np.linalg.norm(d)])[0])
            for i in range(n - 1):
                for j in range(n - 1):
                    f = [I[i, j], I[i + 1, j], I[i + 1, j + 1], I[i, j + 1]]; mid = np.mean([s.V[k] for k in f], 0); s.face(f, mb if ax != 0 and abs(mid[0]) < bw else m)
    return s.outward()
def crater(r, m="moon", d="moon2"): return lathe([(r * 1.25, -0.05), (r * 1.08, 0.20), (r * 0.95, 0.24), (r * 0.80, 0.12), (r * 0.66, 0.03), (0, 0.02)], 22, [m, m, m, d, d], [0.9, 1, 1, 0.9, 0.85, 0.85], 60)
def dust(rx, rz, seed): return stack(blob(rx, rz, 26, seed, 0.16), [(-0.02, -0.1, "moon"), (0.10, 0.25, "moon"), (0.16, 0.8, "moon")], 70, True, 0.05)
def cube(H_=15.0): return [rounded_cube(H_, 3.2, "honey")]
def outer(l=48.0):
    """idea A from outside, closed: a long box with a square cut, standing on its fold"""
    s = Part(30); w = PW; out = []
    for a, m in ((45, "lemon"), (135, "lemon"), (225, "lemon"), (315, "lemon")): pass
    b = rbox(PW, PW, l, 0.35, "lemon"); out.append(b)
    for sg, m in ((1, "milk"), (-1, "milk")):
        out.append(lay(-1.1, 1.1, -l / 2 + 0.4, l / 2 - 0.4, PW / 2 + 0.03, m) if sg > 0 else lay(-1.1, 1.1, -l / 2 + 0.4, l / 2 - 0.4, PW / 2 + 0.03, m).tf(rot("z", 180)))
        for e in (-1, 1): q = quad([(-1.1, PW / 2 - 0.1, 0), (1.1, PW / 2 - 0.1, 0), (1.1, PW / 2 - 4.0, 0), (-1.1, PW / 2 - 4.0, 0)], m); q = q.tf(t=(0, 0, e * (l / 2 + 0.03))); q.F = [(I, m_, u) if newell(np.array([q.V[i] for i in I]))[2] * e > 0 else (I[::-1], m_, u) for I, m_, u in q.F]; out.append(q if sg > 0 else q.tf(rot("z", 180)))
    for sg in (-1, 1): g = quad([(sg * (PW / 2 + 0.03), y * 9, x * 9) for x, y in SIGN["heart big"]], "red"); g.F = [(I, m_, u) if newell(np.array([g.V[i] for i in I]))[0] * sg > 0 else (I[::-1], m_, u) for I, m_, u in g.F]; out.append(g)
    return out

N = []; add = lambda n, p: N.append(Node(n, flatten(p)))
for sg, e in ((1, "l"), (-1, "r")): add("card-" + e, panel(sg)); add("flap-" + e, panel(sg, 1.6)); add("bend-" + e, bend(sg))
add("tape-fold", tape(16, wall=45)); add("tape-flat", tape(16)); add("tape-road", tape(4))
add("parcel-1", parcel(1.2, 1.2, 1.2)); add("parcel-2", parcel(1.8, 0.8, 1.2, "milk", "red", "heart", "red")); add("parcel-3", parcel(1.0, 1.9, 1.0, "lemon", "milk", "arrow", "milk")); add("parcel-4", parcel(2.6, 2.4, 2.4, "honey", "lemon", "star", "lemon2", 0.1)); add("parcel-5", parcel(1.1, 1.0, 1.3, "blue", "milk", "star", "milk"))
for i, (m, t) in enumerate((("honey", "lemon"), ("milk", "lemon"), ("lemon", "milk"), ("honey", "red"))): add(f"bit-{i + 1}", parcel(1, 0.9, 1, m, t, None, q=0))
for i, a in enumerate(((7, 6, 5, 5), (5, 4, 4, 8), (9, 4, 3, 12))): add(f"heap-{i + 1}", heap(*a))
N += [crane(), snail()]
add("cube", cube()); add("crater-1", crater(2.2)); add("crater-2", crater(1.2)); add("dust-1", dust(6, 4.5, 2)); add("dust-2", dust(4, 3.2, 7)); add("closed", outer())
for n in N:
    for q in n.all():
        for p in q.parts: lit_uv(p)
size = write_glb(sys.argv[1], N); print(size, "bytes", " ".join(f"{n.name}:{n.count()}" for n in N))
