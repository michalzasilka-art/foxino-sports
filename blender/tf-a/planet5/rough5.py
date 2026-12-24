"""python rough5.py <out.glb>   planet 5, BUBBLE OCEAN: ROUGH pieces for the first picture sheet (two ideas for the place and for how the letters live)
idea A = THE SINGING REEF: a valley of coral under clear water, letters hang in jellyfish that lift their hats
idea B = THE SEA IN DROPS: the sea has fallen apart into drops that float in the rose sky, letters are pearls in shells
Axes as in the kit: y up, metres, players look to +z, +x is on their LEFT. Things one meets look to -z (to the players), things that drive (submarine, whale) look to +z.
Living things have a honey gold eye (as the Bips), machines have lamps with a lid (as the van and the Nest)."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tf-c"))
import kit_lib as L
from kit_lib import *

def lin(h): return tuple(((c / 12.92) if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4) for c in ((h >> 16 & 255) / 255, (h >> 8 & 255) / 255, (h & 255) / 255))
for n, f, h in (("coral", "F_Colour-51", 0xff7480), ("coral2", "F_Colour-52", 0xffaaa2), ("rose", "F_Matt-53", 0xffcdbf), ("rock", "F_Matt-54", 0xf7c3b8), ("rock2", "F_Matt-55", 0xe39aa4), ("sand", "F_Matt-56", 0xffe9da), ("blue", "F_Colour-57", 0x3c63dc), ("blue2", "F_Colour-58", 0x7398f2),
                ("cream", "F_Shell-59", 0xfff4e2), ("honey", "F_Colour-60", 0xf6a62c), ("honey2", "F_Colour-61", 0xc87a1c), ("deep", "F_Colour-62", 0xa8405c), ("lamp", "F_Glow-63", 0xffeab6), ("tip", "F_Glow-64", 0xffd2b0), ("night", "F_Dark-65", 0x1c2042), ("belly", "F_Shell-66", 0xffe3d8)):
    L.MATS.append(n); L.FILE[n] = f; L.LOOK[n] = (lin(h), 0.4, 0.0)
L.LIT = L.LIT + ("lamp", "tip")
O = (0, 0, 0); S = math.sin; C = math.cos; PI = math.pi; X = lambda a: rot("x", a); Y = lambda a: rot("y", a); Z = lambda a: rot("z", a)
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(min(1.0, max(0.0, (x - a) / (b - a))))
flatten = lambda q: [p for x in q for p in flatten(x)] if isinstance(q, (list, tuple)) else [q]
def tf(q, M=None, t=O, k=1.0): return [p.copy().tf(M, t, k) for p in flatten(q)]


# ---------- soft shapes
def ball(r, n=12, mat="shell", k=(1, 1, 1), rows=6, lo=-90, hi=90):
    A = [rad(lo + (hi - lo) * i / rows) for i in range(rows + 1)]
    return lathe([(r * C(a) if abs(C(a)) > 1e-6 else 0, r * S(a)) for a in A], n, mat, [0.74 + 0.26 * sm(-0.7, 0.4, S(a)) for a in A], 80).tf(k=k)
def ring(R, r, mat, n=24, m=6): return tube([(R * C(a), 0, R * S(a)) for a in np.linspace(0, 2 * PI, n, endpoint=False)], r, m, mat, closed=True)      # lies on the floor
def blob(rx, rz, n=16, seed=0, amp=0.10):
    a = np.linspace(0, 2 * PI, n, endpoint=False); q = seed * 1.7; r = 1 + amp * (0.6 * np.sin(2 * a + q) + 0.5 * np.sin(3 * a + 2.3 * q) + 0.35 * np.sin(5 * a + 3.1 * q))
    return np.stack([rx * r * np.cos(a), rz * r * np.sin(a)], 1)
def ins(P, d): R = np.linalg.norm(P, axis=1).mean(); return P * (1 - d / R)
def slab(P, rows, top, soft=50, ao0=0.62):
    s = Part(soft); s.loft([flat(ins(P, d), y) for y, d, _ in rows], [m for _, _, m in rows[:-1]], [ao0 + (1 - ao0) * sm(rows[0][0], rows[0][0] + 1.6, y) for y, _, _ in rows], (None, top)); return s.out()
def eye(r, n=14, look=(0, 0)):
    """honey gold eye, looks to +z"""
    A = [0, 21, 24, 38, 43, 62, 90, 125]; R = [1.03, 1.03, 1.03, 1.03, 1.02, 1.0, 1.0, 1.0]; m = ["night", "honey", "honey", "honey2", "shell", "shell", "shell"]
    e = lathe([(r * q * S(rad(a)) if a else 0, r * q * C(rad(a))) for a, q in zip(A, R)], n, m, 1.0, 70); h = lathe([(0, r * 1.05), (r * 0.10, r * 1.04)], 7, "lamp", 1, 80).tf(X(-14) @ Z(-13)); return tf([e, h], Y(look[0]) @ X(90 - look[1]))
def paddle(L_, W, t, mats=("blue", "shell"), bend=0.0):
    """a flat fin that grows along +x from 0"""
    P = np.array([(0, -W * 0.34), (L_ * 0.25, -W * 0.46), (L_ * 0.55, -W * 0.5), (L_ * 0.85, -W * 0.38), (L_ * 0.98, -W * 0.12), (L_, W * 0.10), (L_ * 0.92, W * 0.32), (L_ * 0.6, W * 0.42), (L_ * 0.25, W * 0.36), (0, W * 0.30)]); c = P.mean(0)
    q = lambda k, y: np.stack([c[0] + (P[:, 0] - c[0]) * k, np.full(len(P), y), c[1] + (P[:, 1] - c[1]) * k], 1)
    s = Part(60); s.loft([q(0.90, -t), q(1, -t * 0.35), q(1, t * 0.35), q(0.90, t)], [mats[1], mats[0], mats[0]], 1, (mats[1], mats[0])); s.out(); return s.warp(lambda p: (p[0], p[1] + bend * (p[0] / L_) ** 2, p[2]))


# ==================================================================== the letters of idea A: jellyfish that lift their hats
def face(R=0.715, z=-0.075, back=False):
    """round place for a letter, uv 0..1. It looks to -z (back: to +z)"""
    s = Part(20); a = np.linspace(0, 2 * PI, 28, endpoint=False); I = s.add([(0, 0, z)] + [(R * C(t), R * S(t), z) for t in a]); sg = 1 if back else -1
    for i in range(28):
        j = 1 + i, 1 + (i + 1) % 28; T = [I[0], I[j[0]], I[j[1]]]; uv = [(0.5, 0.5)] + [(0.5 + sg * 0.5 * C(a[q - 1]), 0.5 - 0.5 * S(a[q - 1])) for q in j]; s.face(T if back else T[::-1], "cream", uv if back else uv[::-1])
    return s
def jelly():
    hat1 = [lathe([(0.90, 0.02), (1.02, 0.0), (1.04, 0.07), (1.0, 0.14), (0.93, 0.36), (0.74, 0.60), (0.42, 0.76), (0, 0.81)], 22, ["shell", "shell", "shell", "coral", "coral", "coral", "coral"], [0.6, 0.8, 1, 1, 1, 1, 1, 1], 60), ball(0.11, 8, "tip", rows=4).tf(t=(0, 0.88, 0))]
    hat1 += [tf(eye(0.20, 12), Y(180 + 26 * s) @ X(-14), (0.38 * -s, 0.36, -0.80)) for s in (-1, 1)]
    band = lambda R, m: [lathe([(R - 0.05, 0.0), (R + 0.03, 0.0), (R + 0.045, 0.06), (R + 0.02, 0.13), (R - 0.02, 0.50), (R - 0.06, 0.50)], 22, ["shell", "shell", "shell", m, m], [0.7, 0.85, 1, 1, 0.9, 0.7], 50)]
    arms = []
    for i, a in enumerate((58, 90, 122, 238, 270, 302)):
        q = lambda t: (S(rad(a)) * (0.96 - 0.10 * t + 0.10 * S(4.2 * t + i)), -1.55 * t, -C(rad(a)) * (0.96 - 0.25 * t) + 0.10 * S(5 * t + i * 1.7))
        arms += [tube([q(t) for t in np.linspace(0, 1, 7)], [0.095, 0.09, 0.085, 0.08, 0.075, 0.07, 0.06], 6, "coral2"), ball(0.12, 8, "tip", rows=4).tf(t=q(1.03))]
    frame = [ring(0.79, 0.075, "shell", 28, 6).tf(X(90)), ring(0.745, 0.028, "lamp", 28, 4).tf(X(90), (0, 0, -0.07)), tube([(0, 0.8, 0), (0, 1.25, 0)], 0.06, 6, "metal"), lathe([(0.72, -0.07), (0.72, 0.07)], 28, "metal", 1, 30).tf(X(90))]
    return Node("jelly", flatten(frame), kids=[Node("jelly-face", [face()]), Node("jelly-face-back", [face(z=0.075, back=True)]), Node("jelly-hat1", flatten(hat1), (0, 0.92, 0)), Node("jelly-hat2", band(1.06, "coral2"), (0, 0.82, 0)), Node("jelly-hat3", band(1.13, "coral"), (0, 0.72, 0)), Node("jelly-arms", arms, (0, 0.84, 0))])


# ==================================================================== the letters of idea B: pearls in shells that must not shut
def shell_half(H=0.62, R=1.25, up=1):
    """half a shell: hinge at the back (+z), ribs run from it to the front edge"""
    n = 40; A = np.linspace(0, 2 * PI, n, endpoint=False); s = Part(70); rib = lambda a, r: C(10 * a) * r * (S(a) > -0.2)
    def P(r, a, y): w = 1 + 0.045 * rib(a, r); return (r * R * C(a) * w, y, -r * R * S(a) * 0.96 * w)
    R0 = [s.add([P(r, a, up * (y + 0.05 * rib(a, r))) for a in A], ao) for r, y, ao in ((0.90, 0.02, 0.8), (1.0, 0.0, 0.9), (1.03, 0.07, 1), (0.98, 0.18, 1), (0.80, H * 0.68, 1), (0.52, H * 0.92, 1), (0.22, H * 1.02, 1))]; top = s.add([(0, up * H * 1.03, 0)], 1)[0]
    for i, m in enumerate(("shell", "shell", "shell", None, None, None)):
        for j in range(n): k = (j + 1) % n; s.face([R0[i][j], R0[i][k], R0[i + 1][k], R0[i + 1][j]], m or ("coral" if (j // 2) % 2 else "coral2"))
    for j in range(n): s.face([R0[-1][j], R0[-1][(j + 1) % n], top], "coral")
    s.outward(); q = Part(70); I = [q.add([P(r, a, up * y) for a in A], ao) for r, y, ao in ((0.91, 0.015, 0.95), (0.74, H * 0.42, 0.8), (0.42, H * 0.66, 0.65))]; t = q.add([(0, up * H * 0.72, 0)], 0.6)[0]
    for i in (0, 1):
        for j in range(n): q.face([I[i][j], I[i][(j + 1) % n], I[i + 1][(j + 1) % n], I[i + 1][j]], "deep")
    for j in range(n): q.face([I[2][j], I[2][(j + 1) % n], t], "deep")
    q.outward().flip(); return [s, q]
def pearl_parts(): return [ball(0.60, 18, "belly", rows=9), lathe([(0.52, 0.30), (0.52, 0.56), (0.48, 0.60)], 24, "shell").tf(X(-90)), ring(0.50, 0.04, "lamp", 24, 4).tf(X(90), (0, 0, -0.58))]
def pearl_face(): return face(0.49, -0.60)
def clam():
    lid = shell_half(0.66) + [tf(eye(0.23, 12), Y(180 + 14 * s) @ X(-10), (0.42 * -s, 0.50, -0.86)) for s in (-1, 1)] + [ball(0.30, 12, "coral", rows=5).tf(t=(0.42 * s, 0.44, -0.74)) for s in (-1, 1)]
    low = shell_half(0.55, up=-1) + [lathe([(0.55, -0.72), (0.62, -0.66), (0.58, -0.50), (0.40, -0.40)], 14, "metal"), rbox(0.7, 0.22, 0.24, 0.07, "metal").tf(t=(0, 0, 1.18)), ring(1.10, 0.03, "tip", 26, 4).tf(t=(0, 0.03, 0))]
    return Node("clam", flatten(low), kids=[Node("clam-lid", tf(lid, None, (0, 0, -1.12)), (0, 0.02, 1.12)), Node("clam-pearl", pearl_parts(), (0, 0.24, -0.12), kids=[Node("clam-face", [pearl_face()])])])
def pearl(): return Node("pearl", pearl_parts(), kids=[Node("pearl-face", [pearl_face()])])


# ==================================================================== PUFF, the small submarine for two: a round boat that blows itself up to rise and gets slim to dive
def sub():
    k = (1.75, 1.25, 1.95); n = 26; T = lambda p, m, ao=1: lathe(p, n, m, ao, 60).tf(k=k)
    top = [T([(0.93, -0.02), (1.0, 0.0), (1.0, 0.10), (0.95, 0.32), (0.84, 0.55), (0.72, 0.70), (0.66, 0.76)], ["shell", "shell", "coral", "coral", "coral", "coral"], [0.6, 0.9, 1, 1, 1, 1, 1]), T([(0.69, 0.72), (0.705, 0.79), (0.67, 0.84), (0.62, 0.82), (0.60, 0.70)], "shell"), T([(0.61, 0.76), (0.56, 0.25), (0, 0.22)], "night", [0.9, 0.7, 0.6])]
    top += [tf([lathe([(0.27, -0.10), (0.30, 0.0), (0.25, 0.24), (0.21, 0.26)], 12, "coral2"), rbox(0.50, 0.62, 0.14, 0.06, "coral2").tf(X(-10), (0, 0.42, -0.24))], None, (0.50 * s, 0.32, -0.10), 1.25) for s in (-1, 1)]
    lamp = lambda s: tf([lathe([(0.40, -0.30), (0.44, 0.0), (0.38, 0.06)], 16, "shell"), ball(0.37, 16, "lamp", (1, 0.85, 1), 5, 0).tf(t=(0, 0.03, 0))], Y(20 * s) @ X(78), (0.92 * s, 0.62, 1.46))
    stud = []
    for a, h in [(a, 0.36) for a in (62, 90, 118, 150, 210, 242, 270, 298)] + [(a, 0.60) for a in (76, 104, 135, 180, 225, 256, 284)]:
        r = math.sqrt(1 - (h / 0.98) ** 2) * 0.985; p = np.array([r * S(rad(a)) * k[0], h * k[1], r * C(rad(a)) * k[2]]); d = p / np.array(k) ** 2; d /= np.linalg.norm(d); u = np.cross(d, [0, 0.3, 1]); u /= np.linalg.norm(u)
        stud.append(lathe([(0.15, -0.06), (0.13, 0.10), (0.075, 0.30), (0, 0.37)], 8, "shell", 1, 70).tf(np.stack([u, d, np.cross(u, d)], 1), p))
    low = [T([(1.0, -0.02), (1.0, -0.10), (0.93, -0.36), (0.76, -0.64), (0.50, -0.84), (0, -0.95)], ["use", "shell", "shell", "shell", "shell"], [1, 1, 0.95, 0.85, 0.75, 0.7]), tf([ring(0.20, 0.09, "coral", 14, 6).tf(X(90)), lathe([(0, 0.0), (0.17, 0.0)], 12, "night").tf(X(90), (0, 0, 0.02))], X(8), (0, -0.52, 1.80))]
    low += [rbox(0.34, 0.16, 1.7, 0.07, "metal").tf(t=(0.75 * s, -1.22, -0.1)) for s in (-1, 1)]
    fold = [T([(0.94, 0.0), (0.985, 0.125), (0.90, 0.25), (0.985, 0.375), (0.90, 0.5), (0.985, 0.625), (0.90, 0.75), (0.985, 0.875), (0.94, 1.0)], "dark").tf(k=(1, 1 / 1.25, 1))]                      # 1 m high, scale y = how far it is blown up
    fin = lambda s: tf([paddle(0.95, 1.0, 0.07, ("coral2", "coral2"))] + [tube([(0.05, 0.075, z * 0.3), (0.80, 0.075, z * 0.42)], 0.035, 5, "shell", ("shell", "shell")) for z in (-1, 0, 1)], Z(0 if s > 0 else 180))
    prop = [lathe([(0, 0.20), (0.14, 0.10), (0.16, -0.12)], 10, "metal").tf(X(-90)), [paddle(0.62, 0.42, 0.04, ("shell", "shell")).tf(Z(120 * i) @ X(28)) for i in range(3)]]
    tail = [ring(0.80, 0.085, "coral", 22, 6).tf(X(90), (0, 0.1, -2.32)), [tube([(0.55 * C(rad(a)), 0.1 + 0.4 * S(rad(a)), -1.75), (0.80 * C(rad(a)), 0.1 + 0.80 * S(rad(a)), -2.3)], 0.055, 5, "metal") for a in (45, 135, 225, 315)]]
    glass = [T([(0.655, 0.0), (0.64, 0.22), (0.57, 0.52), (0.42, 0.78), (0.22, 0.92), (0, 0.97)], "glass").tf(k=(1, 1.15, 1))]; lid = lambda i, s: Node("sub-lid%d" % i, [ball(0.42, 16, "coral", rows=5, lo=0)], (0.92 * s, 0.62, 1.46))
    return Node("sub", [], kids=[Node("sub-low", flatten([low, tail]), kids=[Node("sub-prop", flatten(prop), (0, 0.1, -2.32))]), Node("sub-fold", fold, (0, -0.02, 0)),
        Node("sub-top", flatten(top), kids=[Node("sub-studs", stud), Node("sub-lamps", flatten([lamp(-1), lamp(1)])), lid(1, 1), lid(2, -1), Node("sub-dome", glass, (0, 0.98, 0))]), Node("sub-fin1", fin(1), (1.70, -0.10, 0.1)), Node("sub-fin2", fin(-1), (-1.70, -0.10, 0.1))])


# ==================================================================== the robot whale, a cousin of the van and the Nest: blue above, pearl below, a belt of light, a visor that smiles
HX = 4.9
def curve(xs, ys):
    xs, ys = np.array(xs, float), np.array(ys, float); q = np.linspace(xs[0], xs[-1], 400); v = np.interp(q, xs, ys); w = np.hanning(41); w /= w.sum(); v2 = np.convolve(np.pad(v, 20, "edge"), w, "valid"); return lambda z: float(np.interp(z, q, v2))
ZS = [-10, -8, -6, -3.5, -1, 1.5, 4.2]; _W = curve(ZS, [0.95, 1.5, 2.45, 3.6, 4.5, 4.85, HX]); _U = curve(ZS, [0.9, 1.25, 1.85, 2.45, 2.85, 3.0, 3.0]); _D = curve(ZS, [0.8, 1.2, 1.95, 2.75, 3.2, 3.4, 3.4]); _Y = curve([-10, -7, -4, 0, 4.2], [1.55, 0.85, 0.25, 0, 0])
def girth(z):
    if z <= 4.2: return _W(z), _U(z), _D(z), _Y(z)
    t = min(1.0, (z - 4.2) / 6.2); k = max(0.0, 1 - t ** 2.5) ** 0.5; return HX * k, 3.0 * k, 3.4 * k, 0.0
def cut(z, th):
    w, u, d, c = girth(z); s, q = S(rad(th)), C(rad(th)); e = 2 / 2.35; return np.array([w * math.copysign(abs(s) ** e, s), c + (u if q > 0 else d) * math.copysign(abs(q) ** e, q), z])
def inside(p): w, u, d, c = girth(p[2]); y = p[1] - c; return p[2] < 10.39 and w > 0 and (abs(p[0]) / w) ** 2.35 + (abs(y) / (u if y > 0 else d)) ** 2.35 < 1
def hit(yaw, pitch, c=(0, 0, 4.2), lift=0.0):
    """the point of the skin one sees from the middle of the head in this direction"""
    d = np.array([S(rad(yaw)) * C(rad(pitch)), S(rad(pitch)), C(rad(yaw)) * C(rad(pitch))]); a, b = 0.0, 9.0; c = np.array(c, float)
    for _ in range(40): m = (a + b) / 2; a, b = (m, b) if inside(c + d * m) else (a, m)
    return c + d * (a + lift)
def patch(a0, a1, lo, hi, mat, na=14, nb=3, lift=0.07):
    """a piece of skin of another material, lifted a little, its edges go into the body"""
    s = Part(60); G = []; B = [-0.08] + list(np.linspace(0, 1, nb + 1)) + [1.08]
    for i in range(-1, na + 2):
        a = a0 + (a1 - a0) * min(max(i, 0), na) / na + (-1.2 if i < 0 else 1.2 if i > na else 0); G.append(s.add([hit(a, lo(a) + (hi(a) - lo(a)) * b, lift=(-0.12 if i < 0 or i > na or b < 0 or b > 1 else lift)) for b in B]))
    for i in range(len(G) - 1):
        for j in range(len(B) - 1): s.face([G[i][j], G[i + 1][j], G[i + 1][j + 1], G[i][j + 1]], mat)
    return s.outward()
def whale():
    zs = [-10, -8.6, -7, -5.2, -3.2, -1.2, 0.8, 2.6, 4.2] + [4.2 + 6.2 * t for t in (0.22, 0.42, 0.60, 0.75, 0.87, 0.955)]; th = [0, 16, 32, 48, 63, 77, 82.5, 94, 108, 122, 136, 150, 165, 180]; th += [360 - a for a in th[-2:0:-1]]; half = ["blue"] * 5 + ["lamp", "shell", "shell", "belly", "shell", "belly", "shell", "belly"]; M = half + half[::-1]
    s = Part(60); R = [s.add([cut(z, a) for a in th], [0.7 + 0.3 * sm(-3.2, -0.5, cut(z, a)[1]) for a in th]) for z in zs]; n = len(th)
    for i in range(len(R) - 1):
        for j in range(n): k = (j + 1) % n; s.face([R[i][j], R[i][k], R[i + 1][k], R[i + 1][j]], M[j])
    n0 = s.add([(0, 0, 10.4)])[0]
    for j in range(n): s.face([R[-1][j], R[-1][(j + 1) % n], n0], M[j])
    s.heal(); b = [s]; u = lambda a: 9 * (a / 56) ** 2
    b += [patch(-56, 56, lambda a: -38 + 1.35 * u(a), lambda a: -13 + 0.45 * u(a), "night", 16, 3, 0.05), patch(-42, 42, lambda a: -29.5 + 12 * (a / 42) ** 2, lambda a: -26.5 + 11 * (a / 42) ** 2, "lamp", 14, 1, 0.13)]
    eyes = []
    for sg in (-1, 1):
        p = hit(56 * sg, 11); d = np.array([S(rad(50 * sg)), 0.06, C(rad(50 * sg))]); M_ = Y(50 * sg) @ X(-3); at = p - d * 0.42; eyes.append((sg, at, M_)); b += tf([ring(1.10, 0.20, "shell", 24, 7).tf(X(90), (0, 0, 0.22))] + eye(1.05, 20), M_, at)
        for i, z in enumerate((2.6, 0.4, -1.7, -3.7)): r = 0.36 - 0.035 * i; b += tf([ring(r, 0.09, "shell", 14, 5), lathe([(0, 0.02), (r, 0.0)], 14, "lamp")], Z(-sg * 72), cut(z, 64 * sg) + np.array([sg, 0.25, 0]) * 0.02)
    deck = [Part(50).loft([flat(rrect(*q, 4), y) for q, y in (((4.9, 6.4, 1.7), 2.2), ((5.5, 7.0, 2.0), 2.72), ((5.6, 7.1, 2.05), 2.98), ((5.4, 6.9, 1.95), 3.12), ((5.1, 6.6, 1.8), 3.12))], ["dark", "coral", "shell", "shell"], [0.6, 0.8, 1, 1, 1], (None, "ground")).out().tf(t=(0, 0, -0.4))]
    rail = [tube([(2.45 * sg, 3.75 if i not in (0, 5) else 3.1, z) for i, z in enumerate((2.0, 1.7, 0.4, -1.4, -2.7, -3.0))], 0.085, 6, "shell") for sg in (-1, 1)] + [tube([(2.45 * sg, 3.05, z), (2.45 * sg, 3.75, z)], 0.07, 5, "metal") for sg in (-1, 1) for z in (0.4, -1.4)]
    hold = [tube([(x - 0.42, 3.1, 2.25), (x - 0.42, 3.85, 2.35), (x - 0.25, 4.08, 2.38), (x + 0.25, 4.08, 2.38), (x + 0.42, 3.85, 2.35), (x + 0.42, 3.1, 2.25)], 0.085, 7, "use") for x in (-1.15, 1.15)]
    spout = tf([lathe([(0.82, -0.25), (0.86, 0.02), (0.74, 0.16), (0.52, 0.12), (0.46, -0.10)], 18, "shell"), lathe([(0.47, -0.05), (0, -0.05)], 16, "night")], X(3), (0, 2.96, 4.7))
    tail1 = tube([(0, 0, 0.9), (0, 0.08, -0.6), (0, 0.45, -2.2), (0, 1.0, -3.6)], [0.98, 0.93, 0.72, 0.52], 14, "blue", soft=80).tf(k=(1.0, 0.95, 1))
    P = np.array([(0, 0.9), (0.5, 0.75), (1.3, 0.35), (2.4, -0.25), (3.3, -1.15), (3.75, -2.1), (3.2, -2.0), (2.2, -1.75), (1.1, -1.55), (0.35, -1.15), (0, -0.85)]); P = np.concatenate([P, (P[1:-1] * [-1, 1])[::-1]]); c = np.array([0, -0.6]); fl = lambda k, y: flat(c + (P - c) * k, y)
    fluke = Part(60).loft([fl(0.90, -0.17), fl(1, -0.05), fl(1, 0.05), fl(0.90, 0.17)], ["shell", "blue", "blue"], 1, ("shell", "blue")).out().warp(lambda p: (p[0], p[1] + 0.07 * p[0] ** 2, p[2]))
    fin = lambda s: [paddle(5.4, 2.6, 0.20, ("blue", "shell"), bend=-0.5).tf(Y(-24)).tf(k=(s, 1, 1))]
    return Node("whale", flatten([b, deck, rail, hold, spout]), kids=[Node("whale-tail1", [tail1], (0, 1.5, -9.6), kids=[Node("whale-tail2", [fluke], (0, 1.05, -3.9))]), Node("whale-fin1", fin(1), (4.1, -1.7, 2.6)), Node("whale-fin2", fin(-1), (-4.1, -1.7, 2.6))]
                + [Node("whale-lid%d" % (1 if sg > 0 else 2), [ball(1.14, 20, "blue", rows=6, lo=-4)], tuple(p)) for sg, p, M_ in eyes])          # lid: rest = rotation (YXZ) y = 50 or -50 degrees, x = -22 open … 60 shut


# ==================================================================== the reef: corals that are machines (pipes with throats, plates with lines of light, domes with grooves)
def pipe(r, h, m="coral"):
    return [lathe([(r * 0.92, -0.4), (r * 0.84, h * 0.5), (r * 0.86, h - r * 1.0), (r * 1.10, h - r * 0.35), (r * 1.34, h - 0.05 * r), (r * 1.36, h + 0.10 * r), (r * 1.22, h + 0.12 * r), (r * 0.88, h - 0.35 * r), (r * 0.80, h - 0.9 * r)], 12, [m, m, m, "shell", "shell", "shell", "coral2", "tip"], [0.6, 0.9, 1, 1, 1, 1, 0.9, 0.9, 0.9], 60), lathe([(r * 0.80, h - 0.9 * r), (0, h - 0.9 * r)], 12, "deep")]
def pipes(seed=0):
    B = [(0, 0, 0.55, 5.2), (0.95, 0.35, 0.42, 3.9), (-0.9, 0.45, 0.46, 3.2), (0.35, -0.85, 0.36, 2.5), (-0.55, -0.75, 0.30, 1.7), (1.35, -0.45, 0.28, 1.5)]
    return [p for i, (x, z, r, h) in enumerate(B) for p in tf(pipe(r, h * (1 + 0.12 * S(i * 2.1 + seed)), "coral" if (i + seed) % 3 else "coral2"), Y(40 * seed) @ X(5 * z) @ Z(-5 * x), Y(40 * seed) @ np.array([x, 0, z]))]
def table(seed=0, n=3):
    out = [lathe([(0.75, -0.4), (0.45, 0.6), (0.36, 1.6 * n), (0.5, 1.45 * n)], 10, "rock", [0.6, 0.8, 1, 1], 60)]
    for i in range(n):
        R = (2.7, 2.1, 1.5)[i % 3] * (1 + 0.1 * S(seed + i)); y = 1.4 + 1.45 * i; q = (0.45 * S(seed * 2 + i * 2.4), 0, 0.45 * C(seed + i * 2.4))
        out.append(slab(blob(R, R * 0.92, 18, seed + i, 0.09), [(y - 0.42, R * 0.70, "rock"), (y - 0.10, 0.14, "coral2"), (y, 0.0, "shell"), (y + 0.16, 0.0, "coral"), (y + 0.24, 0.12, "coral")], "coral", 60, 0.75).tf(t=q))
    return out
def dome(): return [lathe([(1.9, -0.3), (1.95, 0.25), (1.82, 0.72), (1.78, 0.74), (1.60, 1.10), (1.55, 1.11), (1.22, 1.45), (1.16, 1.45), (0.70, 1.68), (0.62, 1.67), (0, 1.76)], 24, ["coral2", "coral2", "deep", "coral2", "deep", "coral2", "deep", "coral2", "deep", "shell"], [0.6, 0.8, 1, 0.8, 1, 0.8, 1, 0.8, 1, 0.8, 1], 45)]
def bush(shut=False):
    out = [lathe([(0.95, -0.3), (1.0, 0.15), (0.86, 0.42), (0.6, 0.5), (0, 0.46)], 16, ["rock", "shell", "coral", "deep"], [0.6, 0.9, 1, 0.8, 0.7])]
    for R, m, h, t in ((0.72, 9, 1.05, 34), (0.38, 6, 1.35, 16)):
        for i in range(m):
            a = 2 * PI * i / m + R; o = -14 if shut else t; hh = h * (0.62 if shut else 1); P = [(R + S(rad(o * u)) * hh * u, 0.38 + hh * u * C(rad(o * u * 0.8))) for u in np.linspace(0, 1, 5)]
            out += [tube([(r * C(a), y, r * S(a)) for r, y in P], [0.13, 0.12, 0.11, 0.105, 0.10], 6, "coral2"), ball(0.155, 8, "tip", rows=4).tf(t=(P[-1][0] * C(a), P[-1][1] + 0.05, P[-1][0] * S(a)))]
    return out
def fan():
    out = [lathe([(0.7, -0.3), (0.5, 0.3), (0.28, 0.7)], 10, "rock")]
    for a, h in [(-62, 2.6), (-42, 3.3), (-21, 3.8), (0, 4.1), (21, 3.8), (42, 3.3), (62, 2.6)]:
        p = lambda u: (S(rad(a * (0.55 + 0.45 * u))) * h * u, 0.4 + C(rad(a * (0.55 + 0.45 * u))) * h * u, 0.18 * S(u * 3)); out += [tube([p(u) for u in np.linspace(0, 1, 6)], [0.17, 0.15, 0.13, 0.12, 0.11, 0.10], 6, "coral"), ball(0.17, 8, "shell", rows=4).tf(t=p(1.02))]
    for u in (0.45, 0.72): out.append(tube([(S(rad(a)) * 3.55 * u * (1 - 0.05 * abs(a) / 60), 0.4 + C(rad(a)) * 3.75 * u, 0.12) for a in np.linspace(-56, 56, 12)], 0.09, 5, "coral2"))
    return out
def cliff(rx, rz, h, seed=0, n=18):
    """a wall of the reef in round steps, every step has a light edge: one can stand on it"""
    P = blob(rx, rz, n, seed, 0.12); rows = [(-1.0, -0.5, "rock2")]; k = max(1, round(h / 2.6)); g = h / k
    for i in range(k): y = i * g; d = 0.55 * i; rows += [(y + g * 0.10, d + 0.30, "rock2"), (y + g * 0.45, d + 0.42, "rock"), (y + g * 0.74, d + 0.10, "rock"), (y + g * 0.80, d - 0.02, "coral2"), (y + g * 0.93, d - 0.02, "rose"), (y + g, d + 0.16, "rose")]
    return slab(P, rows, "rose", 55, 0.7)
def arch():
    A = np.linspace(0, PI, 15); at = lambda a: (10.5 * C(a), 11.5 * S(a) - 1, 0.8 * S(3 * a))
    return [tube([at(a) for a in A], [2.3, 2.2, 2.0, 1.9, 1.75, 1.7, 1.6, 1.6, 1.65, 1.75, 1.85, 1.95, 2.1, 2.3, 2.5], 12, "rock", soft=70), [ring(2.05 - 0.2 * abs(C(a)), 0.16, "shell", 16, 5).tf(Z(math.degrees(a)), at(a)) for a in (0.55, 1.2, 1.94, 2.6)]]
def hsea(x, z): q = abs(x); s = 1 if x > 0 else 2; return -5.2 + 5.6 * sm(13, 30, q) * (1 + 0.25 * S(z * 0.13 + s * 2)) + 0.22 * S(x * 0.7 + z * 0.35) * S(z * 0.5 - x * 0.2) + 0.5 * S(x * 0.16 + 1) * S(z * 0.11)
def seabed():
    s = Part(80); xs = list(np.linspace(-46, 46, 27)); zs = list(np.linspace(-22, 100, 34)); G = [[s.add([(x, hsea(x, z), z)], 0.92 + 0.08 * sm(-5.5, -4.8, hsea(x, z)))[0] for x in xs] for z in zs]
    for i in range(len(zs) - 1):
        for j in range(len(xs) - 1): s.face([G[i][j], G[i + 1][j], G[i + 1][j + 1], G[i][j + 1]], "sand")
    return [s] if newell(np.array([s.V[i] for i in s.F[0][0]]))[1] > 0 else [s.flip()]
def organ():
    """the word grows here: five pipes, on each a round plate for one letter. Every letter that comes home gives its pipe a voice"""
    out = [Part(50).loft([flat(rrect(w, d, 0.8, 4), y) for w, d, y in ((8.4, 2.3, -0.6), (8.8, 2.7, -0.35), (8.8, 2.7, 0.1), (8.5, 2.4, 0.25))], ["dark", "coral", "shell"], [0.6, 0.8, 1, 1], (None, "shell")).out()]; kids = []
    for i in range(5):
        x = (2 - i) * 1.62; h = (2.5, 3.1, 3.5, 3.1, 2.5)[i]; out += tf(pipe(0.50, h, "coral" if i % 2 else "coral2"), None, (x, 0.2, 0.35))
        out += tf([lathe([(0.60, -0.06), (0.66, 0.0), (0.62, 0.08), (0.56, 0.08)], 24, "shell"), lathe([(0.57, -0.05), (0, -0.05)], 24, "night")], X(-90), (x, 1.12, -0.42)); kids.append(Node("organ-face-%d" % (i + 1), [face(0.55, 0.0)], (x, 1.12, -0.52)))
    return Node("organ", flatten(out), kids=kids)


# ==================================================================== small people of the reef
def fishlet():
    b = lathe([(0, -0.30), (0.10, -0.20), (0.17, 0.0), (0.13, 0.20), (0, 0.32)], 7, ["deep", "deep", "coral", "coral"], 1, 70).tf(X(90)).tf(k=(0.7, 1, 1))
    t = Part(30).loft([[(0, 0.03, -0.24), (0.02, 0, -0.24), (0, -0.03, -0.24), (-0.02, 0, -0.24)], [(0, 0.17, -0.46), (0.015, 0, -0.38), (0, -0.17, -0.46), (-0.015, 0, -0.38)]], "deep", 1, (None, "deep")); return [b, t] + [ball(0.035, 6, "night", rows=3).tf(t=(0.095 * s, 0.05, 0.16)) for s in (-1, 1)]
def hermit():
    """a crab that lives in a cup: he lets it down when somebody comes"""
    cup = [lathe([(0.50, 0.0), (0.56, 0.03), (0.56, 0.10), (0.50, 0.30), (0.42, 0.62), (0.30, 0.80), (0.24, 0.82), (0.22, 0.90), (0, 0.90)], 18, ["shell", "shell", "coral", "shell", "shell", "shell", "shell", "shell"], 1, 55), tube([(0, 0.62, 0.40), (0, 0.66, 0.72), (0, 0.42, 0.82), (0, 0.20, 0.70), (0, 0.22, 0.52)], 0.065, 7, "shell")]
    claw = lambda s: tf([ball(0.17, 9, "coral", (0.8, 0.7, 1.15), 5), lathe([(0.09, 0), (0.07, 0.12), (0, 0.24)], 7, "coral").tf(X(-90) @ Z(14), (0.05, 0.02, -0.10)), lathe([(0.06, 0), (0.05, 0.10), (0, 0.18)], 7, "coral2").tf(X(-90) @ Z(-24), (-0.08, 0.0, -0.10))], Y(-22 * s), (0.42 * s, 0.17, -0.52))
    legs = [tube([(0.30 * s, 0.14, z), (0.62 * s, 0.24, z * 1.3), (0.78 * s, 0.0, z * 1.5)], [0.06, 0.055, 0.04], 6, "coral", ("coral", "coral")) for s in (-1, 1) for z in (-0.16, 0.10, 0.34)]
    eyes = [[tube([(0.13 * s, 0.10, -0.38), (0.15 * s, 0.46, -0.56)], 0.045, 6, "coral2"), tf(eye(0.13, 11), Y(180) @ X(-4), (0.15 * s, 0.52, -0.58))] for s in (-1, 1)]
    return Node("hermit", [ball(0.40, 12, "coral2", (1, 0.55, 1), 5).tf(t=(0, 0.20, -0.08))], kids=[Node("hermit-legs", legs), Node("hermit-front", flatten([claw(1), claw(-1), eyes])), Node("hermit-cup", cup, (0, 0.18, 0.06))])
def cradle():
    """idea B: the bowl that holds one drop of the sea (radius 7), it hangs on its own light"""
    b = lathe([(0, -4.3), (1.5, -4.25), (3.6, -3.6), (5.6, -2.2), (6.8, -0.5), (7.15, 0.35), (7.05, 0.62), (6.75, 0.55), (6.45, 0.1), (5.3, -1.2), (0, -2.2)], 36, ["coral", "coral", "coral", "coral", "coral2", "shell", "shell", "shell", "sand", "sand"], [0.5, 0.55, 0.7, 0.9, 1, 1, 1, 0.9, 0.9, 0.95, 1], 60)
    b.warp(lambda p: p + np.array([0, 0.28 * C(12 * math.atan2(p[2], p[0])) * sm(5.8, 7.0, math.hypot(p[0], p[2])), 0]))
    return [b, ring(4.6, 0.12, "lamp", 32, 5).tf(t=(0, -3.05, 0)), lathe([(1.9, -4.15), (2.0, -4.6), (1.6, -4.9), (1.2, -4.9)], 20, ["metal", "metal", "dark"]), lathe([(1.25, -4.88), (0, -4.88)], 20, "tip")]


# ==================================================================== file
N = [jelly(), clam(), pearl(), sub(), organ(), hermit(), whale()]
def add(name, parts): N.append(Node(name, flatten(parts)))
for i in (0, 1, 2): add("pipes-%d" % (i + 1), pipes(i))
add("table-1", table(1, 3)); add("table-2", table(4, 2)); add("dome", dome()); add("bush", bush()); add("bush-shut", bush(True)); add("fan", fan()); add("arch", arch()); add("seabed", seabed()); add("fishlet", fishlet()); add("cradle", cradle())
for i, (rx, rz, h) in enumerate(((7, 6, 5.2), (9, 7, 10.4), (6, 5, 7.8), (12, 9, 15.6))): add("cliff-%d" % (i + 1), [cliff(rx, rz, h, i + 1)])
if __name__ == "__main__":
    names = [q.name for n in N for q in n.all()]; assert len(set(names)) == len(names), [n for n in names if names.count(n) > 1]; size = write_glb(sys.argv[1], N); print(size, "bytes"); print(" ".join(f"{n.name}:{n.count()}" for n in N))
