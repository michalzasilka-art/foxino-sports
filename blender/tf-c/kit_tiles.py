"""Floors of the kit. y 0 = where the feet stand, 0.7 m thick with the engine, sides exactly on the grid."""
from kit_lib import *

# the cut of every floor piece from below to the walking ground: (distance from the grid line, height, material up to the next point, grey)
RIM = [(0.55, -0.58, "dark", 0.7), (0.07, -0.50, "dark", 0.9), (0.07, -0.32, "dark", 0.5), (0.0, -0.32, "shell", 0.75), (0.0, -0.185, "shell", 1), (0.022, -0.163, "shell", 1), (0.075, -0.163, "shell", 0.8), (0.075, -0.045, "shell", 1), (0.12, 0.0, "dark", 1), (0.17, -0.045, "glow", 0.8), (0.29, 0.0, None, 1)]
FAR = [(0.07, -0.58, "dark", 0.8), (0.0, -0.32, "shell", 0.95), (0.14, 0.0, "glow", 1), (0.29, 0.0, None, 1)]
CAP = RIM[3:]
UP, DOWN = -0.345, -0.475                              # the band with panels, vents and lamps


def box5(x0, x1, y0, y1, z0, z1, mat, ao=1.0, uv=None):
    """box without its back (z1), front at z0"""
    s = Part(); I = s.add([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], ao)
    for f in ((0, 1, 2, 3), (0, 1, 5, 4), (3, 2, 6, 7), (0, 3, 7, 4), (1, 2, 6, 5)): s.face([I[i] for i in f], mat, [(0, 0.5)] * 4 if mat == "glow" else None)
    return s.outward()


def quad(P, mat, look):
    """one flat face that looks along `look`"""
    s = Part(); I = list(s.add(P)); s.face(I if np.dot(newell(np.array(P, float)), look) > 0 else I[::-1], mat, [(0, 0.5)] * len(P) if mat == "glow" else None); return s


def side_kit(w, z):
    """what is on one side (it looks to -z): a panel in the planet's colour with vents, a small lamp"""
    a = {4: 0.62, 3: 0.5, 2: 0.42, 1: 0.17}[w]; zz = z + 0.015; L = [box5(-a, a, DOWN, UP, zz, z + 0.09, "colour")]; n = {4: 3, 3: 2, 2: 2, 1: 0}[w]
    for i in range(n): x = (i - (n - 1) / 2) * 0.3; L.append(quad([(x - 0.10, DOWN + 0.045, zz - 0.008), (x + 0.10, DOWN + 0.045, zz - 0.008), (x + 0.10, UP - 0.045, zz - 0.008), (x - 0.10, UP - 0.045, zz - 0.008)], "dark", (0, 0, -1)))
    if w > 1: b = {4: 1.05, 3: 0.8, 2: 0.62}[w]; L.append(box5(-b - 0.09, -b + 0.09, DOWN + 0.03, UP - 0.03, zz + 0.012, z + 0.09, "glow"))
    return L


def arc_panel(R, a, n, y0, y1, dep, mat, out=0.0):
    """panel bent round a round tile, middle at -z, a = half its width in degrees"""
    A = [rad(-90 - a + 2 * a * i / n) for i in range(n + 1)]; s = Part(60); P = [(R - dep, y0), (R + out, y0), (R + out, y1), (R - dep, y1)]; L = [s.add([(r * math.cos(t), y, r * math.sin(t)) for t in A]) for r, y in P]
    for i in range(3): s.strip(L[i], L[i + 1], mat, False)
    for e in (0, -1): s.face([x[e] for x in L], mat, [(0, 0.5)] * 4 if mat == "glow" else None)
    c = rad(-90); F = []
    for I, m, t in s.F: P = np.array([s.V[i] for i in I]); p = P.mean(0); o = np.array([math.cos(math.atan2(p[2], p[0])) * (R - dep), (y0 + y1) / 2, math.sin(math.atan2(p[2], p[0])) * (R - dep)]) if abs(math.degrees(math.atan2(p[2], p[0])) + 90) < a - 0.1 else np.array([0, (y0 + y1) / 2, -(R - dep / 2)]); F.append((I, m, t) if np.dot(newell(P), p - o) > 0 else (I[::-1], m, None if t is None else t[::-1]))
    s.F = F; return s


def engine(r=0.62, y=-0.57, n=12, q=1):
    """round engine below: metal ring, ring of light, dark middle with a hub"""
    k = r / 0.62; b = y - 0.13 * min(k, 1.6)
    if not q: return [lathe([(r * 1.05, y), (r, b), (r * 0.55, b + 0.02), (0, b + 0.05)], 6, ["metal", "glow", "dark"])]
    return [lathe([(r * 1.12, y), (r * 1.08, b + 0.03), (r * 0.98, b), (r * 0.70, b + 0.025), (r * 0.42, b + 0.07), (r * 0.30, b + 0.02), (0, b + 0.01)], n, ["metal", "metal", "glow", "dark", "metal", "metal"], [0.6, 1, 1, 0.8, 0.6, 1, 1], 60)]


def tile(w, d, q=1, r=0.36):
    """square or long tile that floats alone: w along x, d along z"""
    m = min(w, d); k = 0.62 if m == 1 else 1.0
    if not q:
        c = 1 if m > 1 else None; O = (lambda i: rrect(w, d, 0.28, 1, i * k)) if c else (lambda i: np.array([(w / 2 - i * k, d / 2 - i * k), (-w / 2 + i * k, d / 2 - i * k), (-w / 2 + i * k, -d / 2 + i * k), (w / 2 - i * k, -d / 2 + i * k)]))
        return [Part().loft([flat(O(i), y) for i, y, _, _ in FAR], [m for _, _, m, _ in FAR[:-1]], [a for *_, a in FAR], ("dark", "ground")).out()]
    r = 0.24 if m == 1 else r; O = lambda i: rrect(w, d, r, 3, i * k); P = [Part(75, True).loft([flat(O(i), y) for i, y, _, _ in CAP], [m for _, _, m, _ in CAP[:-1]], [a for *_, a in CAP], ("dark", "ground")).out()]
    B = lambda i: rrect(w, d, r * 0.75, 1, i); P.append(Part().loft([flat(B(0.40 if m == 1 else 0.55), -0.58), flat(B(0.07), -0.50), flat(B(0.07), -0.30)], "dark", [0.7, 0.9, 0.5], ("dark", None)).out())
    for i in range(4): P += [x.tf(rot("y", 90 * i)) for x in side_kit(w if i % 2 == 0 else d, -(d if i % 2 == 0 else w) / 2)]
    e = {1: 0.2, 2: 0.42, 4: 0.72}[m]; 
    for t in ([0] if w == d else [-max(w, d) / 4, max(w, d) / 4]): P += [x.tf(t=(t if w > d else 0, 0, t if d > w else 0)) for x in engine(e, n=11 if w == d and m > 1 else 8)]
    return P


def disc(D, q=1):
    """round tile, D = 1, 2, 4 m across"""
    R = D / 2; k = 0.62 if D == 1 else 1.0
    if not q: return [lathe([(0, 0), (R - 0.29 * k, 0), (R - 0.14 * k, 0), (R, -0.32), (R - 0.07, -0.58), (0, -0.58)], 10 if D == 4 else 8, ["ground", "glow", "shell", "dark", "dark"], [1, 1, 1, 0.95, 0.8, 0.7])]
    n = {1: 14, 2: 20, 4: 24}[D]; o = lambda i: [((R - i * k) * math.cos(a), (R - i * k) * math.sin(a)) for a in [2 * math.pi * j / n for j in range(n)]]
    P = [Part(75, True).loft([flat(o(i), y) for i, y, _, _ in CAP], [m for _, _, m, _ in CAP[:-1]], [a for *_, a in CAP], ("dark", "ground")).out()]
    P.append(lathe([(R - 0.08, -0.30), (R - 0.08, -0.50), (R - (0.3 if D == 1 else 0.5), -0.58), (0, -0.58)], {1: 8, 2: 10, 4: 13}[D], "dark", [0.5, 0.9, 0.7, 0.7]))
    for i in range(4 if D > 1 else 3):
        L = [arc_panel(R - 0.015, {4: 14, 2: 15, 1: 17}[D], {4: 3, 2: 2, 1: 2}[D], DOWN, UP, 0.08, "colour")]
        if D == 4: L += [quad([(x, y, -R + 0.008) for x, y in ((-0.09, DOWN + 0.045), (0.09, DOWN + 0.045), (0.09, UP - 0.045), (-0.09, UP - 0.045))], "dark", (0, 0, -1)).tf(rot("y", e)) for e in (-5, 5)]
        if D > 1: L += [arc_panel(R - 0.03, {4: 2.4, 2: 4.5}[D], 1, DOWN + 0.03, UP - 0.03, 0.06, "glow").tf(rot("y", {4: 24, 2: 30}[D]))]
        P += [x.tf(rot("y", (90 if D > 1 else 120) * i)) for x in L]
    return P + engine({1: 0.2, 2: 0.42, 4: 0.72}[D], n=12 if D > 1 else 8)


def plat(kind, w=4.0, q=1):
    """pieces of a big platform, one line of light round all of it. mid = floor on all sides, edge = outer side at -z, corner = outer sides at -z and -x (round), inner = only the point (-x, -z) is outside"""
    h = w / 2; s = Part(75, True); rim = RIM if q else FAR; r = 1.3 if w > 2 else 0.9; k = (5 if w > 2 else 4) if q else 2; low = rim[0][1]
    if kind == "mid":
        a = s.add([(-h, 0, -h), (h, 0, -h), (h, 0, h), (-h, 0, h)]); b = s.add([(-h, low, -h), (h, low, -h), (h, low, h), (-h, low, h)], 0.75); s.cap(a, "ground"); s.cap(b, "dark"); s.strip(a, b, "ground"); return [s.outward()]      # (cut sides in the colour of the ground: where a long edge meets two short ones, a crack of one pixel must not be dark)
    def path(i):
        if kind == "edge": return [(h, -h + i), (-h, -h + i)]
        if kind == "corner": q_ = r - i; return [(h, -h + i)] + [(-h + r - q_ * math.sin(rad(90 * j / k)), -h + r - q_ * math.cos(rad(90 * j / k))) for j in range(k + 1)] + [(-h + i, h)]
        c = 3 if q else 1; return [(-h + max(i, 1e-3) * math.cos(rad(90 * j / c)), -h + max(i, 1e-3) * math.sin(rad(90 * j / c))) for j in range(c + 1)]
    rest = {"edge": [(-h, h), (h, h)], "corner": [(h, h)], "inner": [(-h, h), (h, h), (h, -h)]}[kind]; L = [s.add([(x, y, z) for x, z in path(i)], a) for i, y, m, a in rim]
    for n, (i, y, m, a) in enumerate(rim[:-1]): s.strip(L[n], L[n + 1], m, False)
    top = s.add([(x, 0, z) for x, z in rest]); bot = s.add([(x, low, z) for x, z in rest], 0.75); s.cap([*L[-1], *top], "ground"); s.cap([*L[0], *bot], "dark")
    s.strip(top, bot, "ground", False)                                                           # the sides that touch a neighbour (nobody sees them, but no hole when one is missing)
    for e, (u, v) in ((0, (top[-1], bot[-1])), (-1, (top[0], bot[0]))): s.face([x[e] for x in L] + [u, v], "dark")
    P = [s.heal()]
    if q and kind == "edge": P += side_kit(4 if w > 2 else 2, -h)
    if q and kind == "corner" and w > 2: P += [x.tf(t=(0.75, 0, 0)) for x in side_kit(2, -h)] + [x.tf(rot("y", 90)).tf(t=(0, 0, 0.75)) for x in side_kit(2, -h)]
    return P


def arrows(zs, w=0.34, a=0.16, h=0.13, rise=0.0, l=4.0, up=0.012):
    """flat signs of light on the floor: >> that point to +z"""
    s = Part(); y = lambda z: up + rise * (z + l / 2) / l
    for k, z in enumerate(zs):
        I = s.add([(x, y(zz), zz) for x, zz in ((-w, z - a), (0, z), (w, z - a), (w, z - a - h), (0, z - h), (-w, z - a - h))])
        for f in ((0, 1, 4, 5), (1, 2, 3, 4)): s.face([I[i] for i in f], "glow", [(z + l / 2, 0)] * 4)
    for k, (I, m, t) in enumerate(s.F):
        if newell(np.array([s.V[i] for i in I]))[1] < 0: s.F[k] = (I[::-1], m, t)
    return s


# ---------- special floors, 2 x 2 m, go between the middle pieces
def holed(w, r, n, y=0.0):
    """floor piece with a round hole through it"""
    h = w / 2; s = Part(); A = [2 * math.pi * (i + 0.5) / n for i in range(n)]; sq = lambda a: (h * math.cos(a) / max(abs(math.cos(a)), abs(math.sin(a))), h * math.sin(a) / max(abs(math.cos(a)), abs(math.sin(a))))
    A = [2 * math.pi * i / n for i in range(n)]; o = [sq(a) for a in A]; i_ = [(r * math.cos(a), r * math.sin(a)) for a in A]      # (n = 16 or 24: the four corners are among the points)
    T, B, C, D = s.add(flat(o, y)), s.add(flat(o, -0.58), 0.75), s.add(flat(i_, y)), s.add(flat(i_, -0.58), 0.5)
    s.strip(T, C, "ground"); s.strip(C, D, "dark"); s.strip(D, B, "dark"); s.strip(B, T, "ground"); return s.heal()


def rim_ring(r, n, glow=True):
    """flat metal ring that lies round a hole, with a line of light"""
    from kit_gate import turn_out
    s = lathe([(r + 0.11, -0.004), (r + 0.10, 0.012), (r + 0.05, 0.012), (r - 0.005, 0.0), (r - 0.02, -0.06)], n, ["metal", "metal", "glow" if glow else "metal", "dark"], [0.9, 1, 1, 0.9, 0.6], 60)
    def c(p): a = math.atan2(p[2], p[0]); return ((r + 0.05) * math.cos(a), -0.08, (r + 0.05) * math.sin(a))
    return turn_out(s, c)


def fan():
    s = [holed(2, 0.76, 24), rim_ring(0.76, 24)]; s.append(lathe([(0.0, -0.02), (0.10, -0.02), (0.13, -0.05), (0.13, -0.12), (0, -0.12)], 10, "metal", [1, 1, 1, 0.6, 0.5], 60))
    for a in range(0, 180, 30): s.append(box5(-0.017, 0.017, -0.75, 0.75, 0, 0.03, "metal").tf(rot("x", 90)).tf(rot("y", a)).tf(t=(0, -0.022 - a * 7e-5, 0)))
    s.append(lathe([(0.45, -0.018), (0.48, -0.018), (0.48, -0.05), (0.45, -0.05), (0.45, -0.018)], 20, "metal", 0.95)); b = []
    for i in range(5):
        p = Part(70); a = 2 * math.pi * i / 5; row = []
        for r, w_, tw in ((0.12, 0.10, 34), (0.42, 0.20, 26), (0.70, 0.22, 18)): row.append([(r, w_ * math.sin(rad(tw)), -w_ * math.cos(rad(tw))), (r, -w_ * math.sin(rad(tw)), w_ * math.cos(rad(tw)))])
        for sg in (1, -1):
            R = [p.add([np.array(x) + (0, 0.006 * sg, 0) for x in q], 0.8) for q in row]
            for u, v in zip(R, R[1:]): f = [u[0], u[1], v[1], v[0]]; P = np.array([p.V[j] for j in f]); p.face(f if newell(P)[1] * sg > 0 else f[::-1], "colour")
        b.append(p.tf(rot("y", math.degrees(a))))
    b.append(lathe([(0, 0.05), (0.12, 0.04), (0.14, -0.05), (0, -0.05)], 10, "metal", [0.9, 0.9, 0.8, 0.6], 60)); return s, b


def hatch():
    """round hatch; the lid is a piece of its own, hinge at the back (a Bip can look out)"""
    s = [holed(2, 0.70, 24), rim_ring(0.70, 24)]; s += [rbox(0.34, 0.06, 0.14, 0.018, "metal").tf(t=(0, 0.02, 0.80))]; O = 0.77
    l = [lathe([(0.0, 0.022), (0.30, 0.022), (0.34, 0.006), (0.56, 0.006), (0.60, 0.026), (0.675, 0.020), (0.69, -0.02), (0.66, -0.07), (0, -0.07)], 24, ["colour", "colour", "colour", "colour", "colour", "metal", "metal", "dark"], [1, 1, 0.85, 0.85, 1, 1, 0.9, 0.7, 0.7], 50)]
    l += [rbox(0.10, 0.05, 0.16, 0.015, "metal").tf(t=(x, 0.035, -0.17)) for x in (-0.17, 0.17)] + [tube([(-0.17, 0.07, -0.17), (0.17, 0.07, -0.17)], 0.025, 6, "metal", ("metal", "metal"))]
    l += [quad([(x - 0.035, 0.0135, z - 0.09), (x + 0.035, 0.0135, z - 0.09), (x + 0.035, 0.0135, z + 0.09), (x - 0.035, 0.0135, z + 0.09)], "dark", (0, 1, 0)).tf(rot("y", a)) for a in range(0, 360, 60) for x, z in ((0.45, 0),)]
    return s, [x.tf(t=(0, 0, -O)) for x in l], (0, 0.0, O)


def window():
    s = [holed(2, 0.80, 24), rim_ring(0.80, 24)]; s += [box5(-0.03, 0.03, -0.79, 0.79, 0, 0.05, "metal").tf(rot("x", 90)).tf(rot("y", a)).tf(t=(0, -0.055 - a * 4e-5, 0)) for a in (45, 135)]
    g = lathe([(0, -0.024), (0.80, -0.024)], 24, "dark"); g.F = [(I, m, t) if newell(np.array([g.V[i] for i in I]))[1] > 0 else (I[::-1], m, t) for I, m, t in g.F]; return s, [g]


def arrow_plate():
    h = 1.0; O = lambda i: rrect(1.5, 1.7, 0.22, 3, i); s = Part(60); a = s.add([(-h, 0, -h), (h, 0, -h), (h, 0, h), (-h, 0, h)]); b = s.add([(-h, -0.58, -h), (h, -0.58, -h), (h, -0.58, h), (-h, -0.58, h)], 0.75); s.cap(a, "ground"); s.cap(b, "dark"); s.strip(a, b, "ground"); s.outward()
    p = Part(60).loft([flat(O(-0.02), -0.004), flat(O(0), 0.012), flat(O(0.045), 0.012), flat(O(0.07), 0.004)], ["metal", "metal", "metal"], [0.9, 1, 1, 0.8], (None, "dark")); p.heal()
    return [s, p if p.volume() > 0 else p.flip()], [arrows([-0.22, 0.12, 0.46], 0.42, 0.24, 0.17, up=0.010)]


# ---------- paths and ramps: a line of light on both sides, open at both ends
def path_cut(w, q=1):
    rim = [(i * (0.62 if w == 1 else 1), y, m, a) for i, y, m, a in (RIM if q else FAR)]; h = w / 2
    if w == 1: rim[0] = (0.35, *rim[0][1:])
    P = [(-h + i, y) for i, y, m, a in rim] + [(h - i, y) for i, y, m, a in rim[::-1]]; M = [m for i, y, m, a in rim[:-1]] + ["ground"] + [m for i, y, m, a in rim[:-1]][::-1] + ["dark"]; return P, M, [a for *_, a in rim] + [a for *_, a in rim[::-1]]


def path(w, l=4.0, rise=0.0, q=1):
    P, M, A = path_cut(w, q); f = lambda z: (lambda x, y: (x, y + rise * (z + l / 2) / l, z)); s = sweep(P, M, [f(-l / 2), f(l / 2)], ao=A, soft=75); s.crisp = True
    if not q: return [s]
    K = [x.tf(rot("y", a)) for a in (90, -90) for x in side_kit(4 if l == 4 else 2, -w / 2)]; return [s] + [x.warp(lambda p: (p[0], p[1] + rise * (p[2] + l / 2) / l, p[2])) for x in K]


def stud(): return [lathe([(0.0, 0.0), (0.13, -0.002), (0.24, -0.04), (0.24, -0.3), (0, -0.3)], 10, "metal", [1, 1, 1, 0.7, 0.7], 60)]
