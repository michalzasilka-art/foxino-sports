"""python rough.py <out.glb> <out.json>   planet 6, GIANT'S WORKSHOP: ROUGH pieces for the first picture sheet (Blender C, 24 Dec 2026)
The giant: an old tinkerer of brass in boots, woolly stockings and an apron; his hat is the shade of a workshop lamp. idea A = he sits, both climb outside, the line between the pictures is the cord of his lamp. idea B = he stands, one climbs outside, one inside, the line is his skin
Axes: y up, he looks to -z (to the players), root = the middle of his hips, +x is on the LEFT of the players (VOLT), so -1 = VOLT's side, -2 = PIX's side. His own units: standing 57 high, the pictures show him 2 times as big"""
import sys, os, math, json
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H, ".."), os.path.join(H, "..", "planet2"), os.path.join(H, "..", "planet3")]
import kit_lib as L
from cg_lib import *
import hc_slider as SL

for n, f, h in (("moss", "F_Matt-71", 0x5f8a68), ("moss2", "F_Matt-72", 0x4a7058), ("moss3", "F_Matt-73", 0x86ab74), ("sun", "F_Shell-74", 0xf0a51c), ("sun2", "F_Shell-75", 0xd07f1a), ("plum", "F_Shell-76", 0x6a4560), ("plum2", "F_Matt-77", 0x4a3048), ("enamel", "F_Shell-78", 0x3f7a58), ("straw", "F_Matt-90", 0xffd45e), ("cream", "F_Matt-79", 0xffe9b8),
                ("face", "F_Shell-80", 0xffc257), ("blush", "F_Shell-81", 0xff9a6a), ("bristle", "F_Matt-82", 0x7a4a4e), ("iris", "F_Shell-83", 0xf6a62c), ("jelly", "F_Shell-84", 0x8b45f0), ("board", "F_Matt-85", 0xe2b777), ("board2", "F_Matt-86", 0xcf9f60), ("room", "F_Matt-87", 0xb98474), ("room2", "F_Matt-88", 0xd0a184), ("coal", "F_Matt-89", 0x3a2c3c), ("mouth", "F_Matt-91", 0x7c4456)):
    assert n not in L.MATS, n
    L.MATS.append(n); L.FILE[n] = f; L.LOOK[n] = (lin(h), 0.5, 0.0)

# ---------- round bodies from a list of cuts (y, width, depth, z of the middle)
def smooth(rows, k):
    """k cuts between two given ones, on a soft curve (Catmull-Rom)"""
    R = np.array([list(r) + [0] * (4 - len(r)) for r in rows], float); out = []
    for i in range(len(R) - 1):
        a, b, c, d = R[max(i - 1, 0)], R[i], R[i + 1], R[min(i + 2, len(R) - 1)]
        for j in range(k):
            t = j / k; q = 0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3); q[0] = b[0] + (c[0] - b[0]) * t; out.append(q)
    return np.array(out + [R[-1]])
def pw(v, e): return math.copysign(abs(v) ** (2 / e), v)
def spot(row, deg, e=2.6, off=0.0): a = rad(deg); return np.array([(row[1] / 2 + off) * pw(C(a), e), row[0], row[3] + (row[2] / 2 + off) * pw(S(a), e)])
def at(rows, y): i = min(max(np.searchsorted(rows[:, 0], y) - 1, 0), len(rows) - 2) if rows[-1, 0] > rows[0, 0] else min(max(np.searchsorted(-rows[:, 0], -y) - 1, 0), len(rows) - 2); t = (y - rows[i, 0]) / (rows[i + 1, 0] - rows[i, 0]); return rows[i] + (rows[i + 1] - rows[i]) * t
def turned(s, sg=1):
    """open skins: every face looks away from (or, -1, to) the axis"""
    for k, (I, m, t) in enumerate(s.F):
        P = np.array([s.V[i] for i in I]); c = P.mean(0); d = np.array([c[0], 0, c[2] + 0.4])
        if np.dot(newell(P), d) * sg < 0: s.F[k] = (I[::-1], m, None if t is None else t[::-1])
    return s
def skin(rows, n, mat, e=2.6, arc=None, off=0.0, ends=(None, None), sg=1, ao=None, soft=70):
    """mat = one name or f(y). arc = (from, to) in degrees: 0 = +x, 90 = back, 180 = -x, 270 = front"""
    s = Part(soft); full = arc is None; a0, a1 = arc or (0, 360); A = [a0 + (a1 - a0) * i / n for i in range(n if full else n + 1)]; R = [s.add([spot(r, a, e, off) for a in A], 1.0 if ao is None else ao(r[0])) for r in rows]
    for a, b, p, q in zip(R, R[1:], rows, rows[1:]): s.strip(a, b, mat if isinstance(mat, str) else mat((p[0] + q[0]) / 2), full)
    if ends[0]: s.cap(R[0], ends[0])
    if ends[1]: s.cap(R[-1], ends[1])
    return s.out() if full else turned(s, sg)
def rim(rows, deg, th, mat, look_to, e=2.6):
    """the thickness of a skin that is cut open"""
    s = Part(20); a = s.add([spot(r, deg, e) for r in rows]); b = s.add([spot(r, deg, e, -th) for r in rows]); s.strip(a, b, mat, False); return look(s, look_to)
def patch(rows, a0, a1, y0, y1, na, ny, off, mat, e=2.6, rimm=None):
    """a piece of cloth on a body: a sheet a little above it, with an edge"""
    s = Part(60); Y = np.linspace(y0, y1, ny + 1); A = np.linspace(a0, a1, na + 1); G = [s.add([spot(at(rows, y), a, e, off) for a in A]) for y in Y]
    for p, q in zip(G, G[1:]): s.strip(p, q, mat, False)
    turned(s); z = Part(20); ring = [(A[i], Y[0]) for i in range(na)] + [(A[-1], Y[i]) for i in range(ny)] + [(A[i], Y[-1]) for i in range(na, 0, -1)] + [(A[0], Y[i]) for i in range(ny, 0, -1)]
    p = z.add([spot(at(rows, y), a, e, off) for a, y in ring]); q = z.add([spot(at(rows, y), a, e, -0.2) for a, y in ring], 0.7); z.strip(p, q, rimm or mat); c = np.array(z.V).mean(0)
    for k, (I, m, t) in enumerate(z.F):
        P = np.array([z.V[i] for i in I])
        if np.dot(newell(P), P.mean(0) - c) < 0: z.F[k] = (I[::-1], m, t)
    return [s, z]
def dashes(P, N, w=0.16, l=0.62, gap=0.45, m="way"):
    """a seam of thread along a line of points: it shows the way"""
    P, N = np.array(P, float), np.array(N, float); D = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; f = lambda t, Q: np.array([np.interp(t, D, Q[:, k]) for k in range(3)]); s = Part(); t = gap / 2
    while t + l < D[-1]:
        a, b, n = f(t, P), f(t + l, P), f(t + l / 2, N); d = (b - a) / np.linalg.norm(b - a); x = np.cross(d, n / np.linalg.norm(n)) * w; s.face(s.add([a - x, b - x, b + x, a + x]), m, [(0, 0.5)] * 4); look1(s, n); t += l + gap
    return s
def look1(s, n): I, m, t = s.F[-1]; P = np.array([s.V[i] for i in I]); s.F[-1] = (I, m, t) if np.dot(newell(P), n) > 0 else (I[::-1], m, t[::-1] if t else None)
def ball(r, n, m, k=(1, 1, 1), t=(0, 0, 0), rows=5): return lathe([(0, -1)] + [(C(a), S(a)) for a in np.linspace(-PI / 2, PI / 2, rows + 1)[1:-1]] + [(0, 1)], n, m, 1, 80).tf(None, t, tuple(r * q for q in k))
def concertina(r, l, k, n, m="plum2"): return lathe([(r * (1.0 if i % 2 else 0.84), -l * i / (2 * k)) for i in range(2 * k + 1)], n, m, [1.0 if i % 2 else 0.7 for i in range(2 * k + 1)], 20)
def knob(r, h, n, mats): return lathe([(r, 0), (r, h * 0.6), (r * 0.86, h), (r * 0.60, h), (r * 0.52, h * 0.72), (0, h * 0.72)], n, mats, 1, 40)

# ---------- the giant
BODY = smooth([(-3.6, 7.4, 6.6, 0.2), (-2.4, 13.0, 11.0, 0), (0.4, 16.4, 14.2, -0.5), (4.0, 17.8, 16.0, -1.1), (8.0, 17.2, 15.2, -1.1), (12.0, 15.4, 12.8, -0.5), (15.4, 13.4, 10.6, 0), (17.7, 9.6, 8.0, 0), (18.9, 6.0, 5.6, 0)], 2)
HEAD = smooth([(0.2, 6.4, 6.0, -0.4), (1.0, 9.6, 8.6, -0.6), (3.0, 11.8, 10.2, -0.8), (5.6, 11.6, 10.2, -0.6), (7.8, 9.8, 8.8, -0.3), (9.0, 5.6, 5.2, 0)], 2)
THIGH = smooth([(1.4, 6.4, 6.6), (-1.5, 7.2, 7.2), (-5.0, 6.8, 6.8), (-8.8, 6.0, 6.2)], 2); SHIN = smooth([(0.9, 5.9, 6.1), (-2.5, 6.3, 6.5), (-5.6, 6.0, 6.2), (-6.9, 6.2, 6.4)], 2)
def striped(rows, y0, w=1.25):
    """cuts at every stripe of the wool, from y0 downwards; above it he is brass"""
    Y = [rows[0][0]] + [y for y in np.arange(y0, rows[-1][0], -w) if rows[-1][0] + 0.2 < y < rows[0][0] - 0.2] + [rows[-1][0]]; return np.array([at(rows, y) for y in Y]), lambda y: "sun" if y > y0 else ("moss" if int((y0 - y) / w) % 2 else "moss3")
def belt(y0, y1, arc, n, m="sun2", off=0.16): s = skin(np.array([at(BODY, y) for y in (y0, y0 + 0.1, y1 - 0.1, y1)]), n, m, 2.6, arc, off, soft=30); return s
def sole(z, off=0.0):
    """half the width of the shoe at z (heel +3.4, toe -9.6)"""
    P = [(3.4, 0.0), (3.1, 1.5), (2.2, 2.3), (0.4, 2.55), (-2.0, 2.45), (-4.5, 2.9), (-6.6, 3.15), (-8.2, 2.7), (-9.2, 1.5), (-9.6, 0.0)]; Z = [-p[0] for p in P]; return np.interp(-z, Z, [p[1] for p in P]) + off
def boot(q, i):
    n = 14 if q else 8; Z = 3.4 - 13.0 * (1 - np.cos(np.linspace(0, PI, n + 1))) / 2; out = [(sole(z, 0.35 if 0 < k < n else 0.0), z) for k, z in enumerate(Z)]; ring = [(x, z) for x, z in out] + [(-x, z) for x, z in out[-2:0:-1]]; k = 1.05; ring = [(x, z * k + 0.15) for x, z in ring]
    s = Part(30); a = s.add([(x, -5.4, z) for x, z in ring]); b = s.add([(x, -6.5, z) for x, z in ring], 0.8); s.strip(a, b, "cream"); s.cap(b, "plum2"); s.cap(a[::-1], "cream"); parts = [s.heal()]
    top = lambda z: np.interp(-z, [-3.3, -2.6, -1.0, 1.6, 4.0, 6.0, 8.0, 9.2, 9.6], [-1.6, -0.6, 0.3, 0.2, -1.6, -2.5, -3.1, -4.4, -5.4]); m = 12 if q else 8; u = Part(70); R = []                      # the upper: arches one behind the other from heel to toe
    ZZ = Z[1:-1]
    for z in ZZ: w, t = sole(z, -0.05), top(z) + 5.4; R.append(u.add([(w * pw(C(a), 2.9), -5.4 + t * pw(S(a), 2.9), z) for a in np.linspace(0, PI, m + 1)]))
    for r0, r1, z in zip(R, R[1:], (ZZ[:-1] + ZZ[1:]) / 2): u.strip(r0, r1, "sun" if z < -6.3 else "plum", False)
    u.cap(R[0], "plum"); u.cap(R[-1], "sun"); parts.append(u.outward())
    parts.append(skin(smooth([(-1.6, 5.4, 5.6), (0.2, 5.5, 5.7), (0.9, 6.3, 6.5), (1.7, 6.2, 6.4)], 1), 20 if q else 10, lambda y: "plum" if y < 0.5 else "cream", 2.6, None, 0, (None, "plum2")))
    for k, z in enumerate([3.05, 1.35, -0.4, -2.2, -4.0, -5.8, -7.6]):                                     # the tread: the first steps of the way
        w = sole(z) * 1.72; parts.append(rbox(w, 0.75, 1.0, 0.14, "plum" if k != 1 else "sun").tf(None, (0, -6.82, z)))
    if q:                                                                                                    # laces, as thick as a slide, and the bow
        for k, z in enumerate((-2.6, -3.8, -5.0)):
            y = top(z); w = 1.7
            for sg in (1, -1): parts.append(tube([(-sg * w, y - 0.55, z + 0.5), (-sg * 0.8, y + 0.10, z + 0.2), (sg * 0.8, y + 0.12 + 0.1 * (sg > 0), z - 0.2), (sg * w, y - 0.6, z - 0.5)], 0.23, 7, "cream", ("cream", "cream")))
        y = top(-1.7)
        for sg in (1, -1): parts.append(tube([(0, y + 0.3, -1.7), (sg * 1.5, y + 1.1, -2.3), (sg * 2.7, y + 0.6, -2.7), (sg * 1.9, y + 0.05, -2.9), (0, y + 0.2, -2.0)], 0.24, 7, "cream")); parts.append(tube([(0, y + 0.3, -1.8), (sg * 0.9, y + 0.1, -3.2), (sg * 1.7, y - 1.0, -4.6)], 0.2, 6, "cream", ("cream", "cream")))
        parts.append(ball(0.5, 8, "cream", (1, 0.8, 1), (0, y + 0.35, -1.8), 4))
    return parts
def finger(name, p, l1, l2, r, q, yaw=0.0):
    seg = lambda l, m: lathe([(0, 0.55 * r), (r * 0.9, 0.2 * r), (r, -0.3 * r), (r * 0.94, -l + 0.3 * r), (r * 0.62, -l - 0.12 * r), (0, -l - 0.2 * r)] if q else [(0, 0.5 * r), (r, 0), (r * 0.9, -l), (0, -l - 0.2 * r)], 10 if q else 5, m, 1, 70)
    return Node(name, [seg(l1, "sun")], p, [Node(name + "-tip", [seg(l2, "sun2")], (0, -l1 - 0.15, 0))])
def arm(i, q):
    sg = 1 if i == 1 else -1; n = 18 if q else 8; g = "giant"
    palm = skin(smooth([(0.5, 3.0, 2.0), (-0.6, 4.4, 2.3), (-3.0, 5.2, 2.4), (-4.7, 4.9, 2.1), (-5.2, 4.0, 1.3)], 1), n, "sun", 3.0, None, 0, ("sun", "sun")); pad = [lathe([(1.55, 0), (1.45, 0.22), (0, 0.30)], 14 if q else 7, "blush", 1, 40).tf(rot("x", -90)).tf(None, (0, -2.7, -1.12))]
    F = [finger(f"{g}-finger-{i}{k + 1}", (x, -5.0 + 0.1 * abs(k - 1), 0), l, l * 0.92, 0.80, q) for k, (x, l) in enumerate(((1.65, 2.1), (0, 2.4), (-1.65, 2.1)))] + [finger(f"{g}-thumb-{i}", (-sg * 2.3, -1.6, -0.2), 1.9, 1.7, 0.85, q)]
    hand = Node(f"{g}-hand-{i}", [palm] + pad, (0, -8.6, 0), F)
    fore = Node(f"{g}-fore-{i}", [skin(smooth([(0.8, 2.6, 2.6), (-1.0, 3.5, 3.5), (-5.0, 4.7, 4.6), (-7.2, 5.2, 5.0), (-7.9, 4.6, 4.4)], 1 + q), n, lambda y: "sun" if y > -6.4 else "sun2", 2.3, None, 0, ("sun", "plum2")), ball(1.75, 12 if q else 7, "plum2", (1, 1, 1), (0, 0.2, 0), 5)], (0, -8.0, 0), [hand])
    return Node(f"{g}-arm-{i}", [ball(2.9, n, "sun", (1, 1, 1), (0, 0, 0), 7 if q else 4), concertina(1.55, 8.0, 6 if q else 3, 12 if q else 7)], (sg * 8.2, 15.0, 0.2), [fore])
def leg(i, q):
    sg = 1 if i == 1 else -1; n = 20 if q else 10; cut = i == 2; g = "giant"
    def body(rows, seam):
        rs, mt = striped(rows, 9 if seam else -3.2); out = [skin(rs, n * 3 // 4, mt, 3.0, (-90, 180)) if cut else skin(rs, n, mt, 3.0, None, 0, ("sun", "moss"))]; Y = np.linspace(rows[0][0] - 0.8, rows[-1][0] + 0.2, 7)
        if q: out += [dashes([spot(at(rows, y), a, 3.0, 0.05) for y in Y], [(C(rad(a)), 0, S(rad(a)))] * 7) for a in ((250, 290) if not cut else (290,)) if seam]
        return out
    def door(rows, seam): rs, mt = striped(rows, 9 if seam else -3.2); return [skin(rs, n // 4, mt, 3.0, (180, 270))] + ([dashes([spot(at(rows, y), 250, 3.0, 0.05) for y in np.linspace(rows[0][0] - 0.8, rows[-1][0] + 0.2, 7)], [(-0.34, 0, -0.94)] * 7)] if q and seam else [])
    def inner(rows): return [skin(rows, n * 3 // 4, "room", 3.0, (-90, 180), -0.7, sg=-1), rim(rows, 180, 0.7, "sun2", (0, 0, -1), 3.0), rim(rows, 270, 0.7, "sun2", (-1, 0, 0), 3.0)]
    knee = patch(SHIN, 235, 305, -1.9, 0.7, 4, 2, 0.28, "blush", 3.0) if q and not cut else []
    b = Node(f"{g}-boot-{i}", boot(q, i), (0, -8.0, 0))
    ks = [b] + ([Node(f"{g}-shin-door", door(SHIN, 1)), Node(f"{g}-shin-in", inner(SHIN))] if cut and q else [Node(f"{g}-shin-door", door(SHIN, 1))] if cut else [])
    shin = Node(f"{g}-shin-{i}", body(SHIN, 1) + knee, (0, -8.0, 0), ks)
    return Node(f"{g}-leg-{i}", body(THIGH, 0), (sg * 4.5, 0, 0), [shin] + ([Node(f"{g}-thigh-door", door(THIGH, 0)), Node(f"{g}-thigh-in", inner(THIGH))] if cut and q else [Node(f"{g}-thigh-door", door(THIGH, 0))] if cut else []))
def eye(i, q):
    """two big eyes with lids, honey like the eyes of the Bips"""
    e = SL.eye(1, 1, q, "p").kids[0]; U, W = e.kids[0], e.kids[1]; k = 2.55; x = 2.45 if i == 1 else -2.45
    for p in e.parts + W.parts + U.parts: recolour(p, lambda c, _: "face" if c in ("copper", "cool") else "iris" if c == "use" else "cream" if c == "shell" else c); p.tf(k=k)
    return Node(f"giant-eye-{i}", e.parts, (x, 5.3, -4.75), [Node(f"giant-lid-{i}", U.parts), Node(f"giant-under-{i}", W.parts)])
def head(q):
    n = 28 if q else 12; g = "giant"; H1 = HEAD if q else HEAD[::2]; ears = [knob(1.5, 0.9, 14 if q else 7, ["sun2", "sun2", "sun2", "plum2", "plum2"]).tf(rot("z", -90 * sg)).tf(None, (sg * 5.6, 4.2, -0.5)) for sg in (1, -1)]
    cheeks = [lathe([(1.05, 0), (0.9, 0.28), (0, 0.42)], 14 if q else 7, "blush", 1, 50).tf(rot("x", -90)).tf(rot("y", -sg * 38)).tf(None, (sg * 4.55, 4.35, -4.35)) for sg in (1, -1)]
    JAW = np.array([(0.0, 6.6, 6.2, -0.5), (0.5, 9.4, 8.5, -0.7), (1.5, 11.4, 10.1, -0.9), (2.7, 12.4, 10.9, -0.9)]); s = Part(70); A = np.linspace(172, 368, (22 if q else 10) + 1); lift = lambda a: 1.35 * abs(C(rad(a))) ** 2.2; R = [s.add([spot(r, a, 2.8) + np.array([0, lift(a) if k == 3 else lift(a) * 0.4 * (k == 2), 0]) for a in A]) for k, r in enumerate(JAW)]      # his mouth is the edge of the jaw: it goes up at both ends, so he smiles in his sleep
    for a, b in zip(R, R[1:]): s.strip(a, b, "sun2", False)
    z = s.add([p * np.array([0.93, 1, 0.93]) + np.array([0, -0.05, 0]) for p in [s.V[i] for i in R[3]]]); w = s.add([p * np.array([0.90, 1, 0.90]) + np.array([0, -1.3, 0]) for p in [s.V[i] for i in R[3]]], 0.6); s.strip(R[3], z, "cream", False); turned(s); z2 = Part(40); a = z2.add([s.V[i] for i in z]); b = z2.add([s.V[i] for i in w], 0.6); z2.strip(a, b, "coal", False); turned(z2, -1); z2.cap(b, "coal"); look1(z2, np.array([0, 1.0, 0]))
    jaw = Node(f"{g}-jaw", [q_.tf(None, (0, -1.6, -2.0)) for q_ in (s, z2)], (0, 1.6, 2.0))
    mouth = Part(70); A = np.linspace(200, 340, (24 if q else 8) + 1); G = [mouth.add([spot(at(HEAD, y0 + (y1 + lift(a) * k - y0) * u), a, 2.8, 0.16) for a in A]) for y0, y1, k in ((0.3, 2.55, 0.85),) for u in np.linspace(0, 1, 9 if q else 3)]
    for a, b in zip(G, G[1:]): mouth.strip(a, b, "mouth", False)
    turned(mouth); tongue = lathe([(1.5, 0), (1.2, 0.2), (0, 0.3)], 14 if q else 7, "blush", 1, 50).tf(rot("x", -90)).tf(None, (0, 1.0, float(at(HEAD, 1.0)[3] - at(HEAD, 1.0)[2] / 2) - 0.16), (1.1, 1, 1))
    P = [i for i in range(32 if q else 14)]; k = len(P); cone = Part(25); cone = lathe([(9.2, -1.5), (8.3, 0.1), (6.9, 1.7), (4.9, 3.1), (3.1, 4.1), (2.3, 5.2)], k, "enamel", 1, 60); neck = [lathe([(2.35, 5.0), (2.55, 5.2), (2.55, 6.5), (2.2, 6.8), (1.3, 6.8), (1.1, 7.6), (0, 7.8)], 16 if q else 8, "sun2", 1, 30)]
    inn = Part(25); r0 = inn.add([(9.1 * C(2 * PI * j / k), -1.5, 9.1 * S(2 * PI * j / k)) for j in P]); r1 = inn.add([(4.4 * C(2 * PI * j / k), 3.0, 4.4 * S(2 * PI * j / k)) for j in P], 0.8); inn.strip(r0, r1, "cream"); inn.cap(r1, "cream"); turned(inn, -1)
    edge = lathe([(9.0, -1.85), (9.45, -1.6), (9.25, -1.15), (9.0, -1.4), (9.0, -1.85)], k, "cream", 1, 50)
    shine = Node(f"{g}-shine", [lathe([(0, 2.9), (4.3, 2.8), (8.2, -0.6)], k, "way", 1, 60)]); turned(shine.parts[0], -1)
    hat = Node(f"{g}-hat", [cone, inn, edge] + neck, (0, 7.4, 0.3), [shine])
    face = [skin(H1, n, "face", 2.8, None, 0, ("face", "face"))] + ears + cheeks + [mouth, tongue] + [concertina(2.8, 3.4, 3, 14 if q else 8).tf(None, (0, 1.2, -0.2))]
    return Node(f"{g}-head", face, (0, 19.4, 0), [eye(1, q), eye(2, q), jaw, hat])
def body(q):
    n = 32 if q else 14; g = "giant"; B = BODY if q else BODY[::2]; left = [skin(B, n * 3 // 4, "sun", 2.6, (-90, 180))]; door = [skin(B, n // 4, "sun", 2.6, (180, 270))]; W = 42
    for y0, y1 in ((3.0, 3.8), (16.6, 17.3)) if q else (): left.append(belt(y0, y1, (-90, 180), 24)); door.append(belt(y0, y1, (180, 270), 8))
    left.append(lathe([(3.9, -0.5), (4.0, 0.3), (3.5, 0.6), (0, 0.5)], 18 if q else 9, "sun2", 1, 40).tf(None, (0, 18.5, 0)))
    a, b = patch(BODY, 270, 270 + W, -0.6, 11.6, 5 if q else 2, 8 if q else 3, 0.34, "moss"), patch(BODY, 270 - W, 270, -0.6, 11.6, 5 if q else 2, 8 if q else 3, 0.34, "moss"); left += a; door += b                     # the apron
    if q:
        pa, pb = patch(BODY, 270, 296, 4.4, 8.4, 3, 3, 1.05, "moss3"), patch(BODY, 244, 270, 4.4, 8.4, 3, 3, 1.05, "moss3"); left += pa; door += pb                     # its pocket: a balcony
        for sg, box in ((1, left), (-1, door)):
            A = 270 + sg * (W - 6); P = [spot(at(BODY, 11.0), A, 2.6, 0.5), spot(at(BODY, 14.6), A, 2.6, 0.4), np.array([sg * 4.4, 17.9, -1.8]), np.array([sg * 3.4, 18.6, 1.6])]
            box.append(tube(P, 0.75, 8, "moss3", ("moss3", "moss3"), up=(0, 0.2, -1))); c = spot(at(BODY, 10.9), A, 2.6, 0.75); box.append(knob(1.25, 0.6, 18, ["sun2", "sun2", "use", "sun2", "sun2"]).tf(rot("x", -90)).tf(rot("y", -sg * (W - 8))).tf(None, tuple(c)))
            Y = np.linspace(-0.4, 9.4, 10); a_ = 270 + sg * (W - 3); box.append(dashes([spot(at(BODY, y), a_, 2.6, 0.40) for y in Y], [(C(rad(a_)), 0, S(rad(a_)))] * 10))
    r = at(BODY, 14.2); z = r[3] - r[2] / 2; heart = Node(f"{g}-heart", [lathe([(2.0, -0.4), (2.0, 0.28), (1.72, 0.42), (1.55, 0.22)], 20 if q else 10, "sun2", 1, 30).tf(rot("x", -90)), lathe([(1.6, 0.2), (1.1, 0.42), (0, 0.55)], 20 if q else 10, "cream", 1, 70).tf(rot("x", -90))], (0, 14.2, float(z) + 0.05))
    def skirt(i):
        sg = 1 if i == 1 else -1; R0 = at(BODY, -0.4); s = Part(60); A = np.linspace(270, 270 + sg * W, 6 if q else 3); K_ = []
        for l in np.linspace(0, 8.4, 6 if q else 3): K_.append([spot(R0, a, 2.6, 0.36 + 0.10 * l) + np.array([sg * 0.12 * l * abs(C(rad(a))), -l, 0]) - np.array([0, 0, R0[3] - R0[2] / 2]) for a in A])
        G = [s.add(k) for k in K_]
        for p, u in zip(G, G[1:]): s.strip(p, u, "moss", False)
        turned(s); back = s.copy(); back.F = [(I[::-1], "moss2", t) for I, m, t in back.F]; back.warp(lambda p: p + np.array([0, 0, 0.18])); hem = [K_[k][-1] for k in range(len(K_))] + K_[-1][::-1]; hem = [np.array(p) * np.array([0.955, 0.95, 1]) + np.array([0, 0, -0.06]) for p in hem]
        return Node(f"{g}-skirt-{i}", [s, back] + ([dashes(hem, [(0, 0, -1)] * len(hem))] if q else []), (0, -0.4, float(R0[3] - R0[2] / 2)))
    inside = [skin(BODY, 24, "room", 2.6, (-90, 180), -0.9, sg=-1), rim(BODY, 180, 0.9, "sun2", (0, 0, -1)), rim(BODY, 270, 0.9, "sun2", (-1, 0, 0))]
    for y in (-2.0, 5.0, 12.0): r = at(BODY, y); s = Part(20); I = s.add([spot(r, a, 2.6, -0.8) for a in np.linspace(-90, 180, 20)] + [(0, y, r[3] + 0.0)]); s.face(I, "room2"); up(s); u = s.copy(); u.tf(None, (0, -0.6, 0)); u.F = [(J[::-1], "coal", t) for J, m, t in u.F]; e = Part(20); J = e.add([(-r[1] / 2 + 0.8, y, r[3]), (0, y, r[3]), (0, y, r[3] - r[2] / 2 + 0.8), (0, y - 0.6, r[3] - r[2] / 2 + 0.8), (0, y - 0.6, r[3]), (-r[1] / 2 + 0.8, y - 0.6, r[3])]); e.face([J[0], J[1], J[4], J[5]], "sun2"); e.face([J[1], J[2], J[3], J[4]], "sun2"); inside += [s, u, e]
    return Node(f"{g}-body", [], (0, 0, 0), [Node(f"{g}-torso", left, (0, 0, 0), [Node(f"{g}-torso-door", door), heart, skirt(1), skirt(2)] + ([Node(f"{g}-torso-in", inside)] if q else [])), arm(1, q), arm(2, q), head(q)])
def giant(q): return Node("giant", [], (0, 0, 0), [body(q), leg(1, q), leg(2, q)])

# ---------- what lies around: his tools show how big he is
def pencil(q): r = 1.5; n = 6; L_ = 40; return Node("pencil", [lathe([(0, 0.0), (0.42, 1.6)], 8, "coal", 1, 40), lathe([(0.42, 1.6), (r * 0.93, 6.0)], 12, "board", 1, 40), lathe([(r, 5.8), (r, L_)], 6, "sun", 1, 10), lathe([(r * 1.05, L_), (r * 1.05, L_ + 2)], 12, "metal", 1, 30), lathe([(r, L_ + 2), (r, L_ + 4), (r * 0.8, L_ + 4.6), (0, L_ + 4.7)], 12, "blush", 1, 40)])
def nut(q, r=3.0, h=2.2):
    s = Part(20); k = 6; O = [(r * C(2 * PI * i / 12 * 1.0) * (1.0 if i % 2 == 0 else 0.866), r * S(2 * PI * i / 12) * (1.0 if i % 2 == 0 else 0.866)) for i in range(12)]; I = [(r * 0.52 * C(2 * PI * i / 12), r * 0.52 * S(2 * PI * i / 12)) for i in range(12)]
    a, b, c, d = s.add(flat(O, 0)), s.add(flat(O, h)), s.add(flat(I, h)), s.add(flat(I, 0)); s.strip(a, b, "metal"); s.strip(b, c, "metal"); s.strip(c, d, "dark"); s.strip(d, a, "metal"); return Node("nut", [s.heal()])
def screw(q): return Node("screw", [lathe([(0, 0), (0.9, 2.4)] + [(1.05 if i % 2 else 0.8, 2.4 + i * 0.7) for i in range(14)] + [(1.0, 12.4), (2.4, 13.4), (2.4, 14.2), (1.8, 15.0), (0, 15.2)], 12, "metal", 1, 30)])
def spanner(q):
    prof = [(-1.1, 0), (-1.1, 34), (-2.2, 36), (-4.0, 38), (-4.2, 41.5), (-2.4, 44), (-1.6, 44.4), (-1.6, 40.6), (1.6, 40.6), (1.6, 44.4), (2.4, 44), (4.2, 41.5), (4.0, 38), (2.2, 36), (1.1, 34), (1.1, 0)]; s = Part(20); a = s.add(front(prof, -0.8)); b = s.add(front(prof, 0.8)); s.strip(a, b, "metal"); s.cap(a, "metal", True); s.cap(b, "metal"); return Node("spanner", [s.heal()])
def curl(q): P = [(1.6 * C(a) * (0.5 + a / 9), 1.6 * S(a) * (0.5 + a / 9), 0) for a in np.linspace(0, 8.4, 22)]; s = Part(70); a = s.add([(x, y + 2.4, -1.3) for x, y, z in P]); b = s.add([(x, y + 2.4, 1.3) for x, y, z in P]); s.strip(a, b, "straw", False); t = s.copy(); t.F = [(I[::-1], "board2", u) for I, m, u in t.F]; t.warp(lambda p: p + np.array([0, 0.0, 0])); return Node("curl", [s, t])
def toolbox(q): return Node("toolbox", [rbox(76, 34, 24, 1.4, "plum").tf(None, (0, 17, 0)), rbox(78, 2.6, 26, 0.8, "sun2").tf(None, (0, 25, 0)), rbox(12, 9, 2.0, 0.6, "sun").tf(None, (0, 24, -13))])
def floor(q):
    out = [lay(-150, 150, -60, 170, 0, "board")]
    for i, x in enumerate(np.arange(-144, 150, 12)): out.append(lay(x - 0.16, x + 0.16, -60, 170, 0.02, "board2"))
    return Node("bench", out)
def gear(name, r, k, w, m, q):
    s = Part(20); P = []
    for i in range(k):
        for d, rr in ((-0.32, r * 0.86), (-0.18, r), (0.18, r), (0.32, r * 0.86)): a = 2 * PI * (i + d) / k; P.append((rr * C(a), rr * S(a)))
    I = [(r * 0.56 * C(2 * PI * i / len(P)), r * 0.56 * S(2 * PI * i / len(P))) for i in range(len(P))]; a, b, c, d = s.add(front(P, -w / 2)), s.add(front(P, w / 2)), s.add(front(I, w / 2)), s.add(front(I, -w / 2)); s.strip(a, b, m); s.strip(b, c, m); s.strip(c, d, m); s.strip(d, a, m); s.heal()
    return Node(name, [s, lathe([(0, -w * 0.7), (r * 0.2, -w * 0.7), (r * 0.2, w * 0.7), (0, w * 0.7)], 12, "plum", 1, 30).tf(rot("x", 90))] + [rbox(r * 1.2, r * 0.14, w * 0.7, 0.04, m).tf(rot("z", 60 * i)) for i in range(3)])
def wheel(q):
    R = 1.5; ring = tube([(R * C(a), R * S(a), 0) for a in np.linspace(0, 2 * PI, 25)[:-1]], 0.17, 8, "colour", closed=True, up=(0, 0, 1)); return Node("wheel", [lathe([(0.35, 0), (0.3, 0.9), (0, 0.9)], 10, "metal", 1, 30).tf(rot("x", 90)).tf(None, (0, 0, 0))], (0, 0, 0), [Node("wheel-turn", [ring] + [tube([(0, 0, 0), (R * C(a), R * S(a), 0)], 0.11, 6, "colour") for a in (0.5, 0.5 + 2 * PI / 3, 0.5 + 4 * PI / 3)] + [ball(0.32, 10, "use", (1, 1, 0.8), (0, 0, -0.1), 4)])])
def bellows(q): return Node("bellows", [rbox(7, 0.6, 6, 0.2, "sun2").tf(None, (0, 0.3, 0))], (0, 0, 0), [Node("bellows-fold", [skin(np.array([(0.6 + 0.62 * i, 6.4 if i % 2 else 5.2, 5.4 if i % 2 else 4.4, 0) for i in range(9)]), 20, "plum", 4.0, None, 0, None or (None, None), soft=20)]), Node("bellows-top", [rbox(7, 0.6, 6, 0.2, "sun2").tf(None, (0, 5.9, 0)), lathe([(1.1, 0), (1.1, 0.1)], 16, "use", 1, 20).tf(None, (0, 6.2, 0))])])
def lamp(q): return Node("lamp", [lathe([(1.0, 0), (1.05, 1.0), (0.85, 1.4)], 14, "metal", 1, 30), lathe([(0.85, 1.4), (1.9, 2.8), (2.2, 4.2), (1.5, 5.6), (0, 6.1)], 16, "cream", 1, 70)])
def bubble(q): return Node("bubble", [ball(1, 20, "cream", (1.25, 0.9, 0.32), (0, 0, 0), 10)])                                     # the place of a dream
def feather(q):
    s = Part(60); N_ = 14; a, b, c = [], [], []
    for i in range(N_ + 1): t = i / N_; y = 7 * t; z = -0.9 * S(t * 2.4); w = 1.25 * S(PI * min(1, t * 1.02) ** 0.7) + 0.04; a.append((-w, y, z + 0.25 * w)); b.append((0, y, z)); c.append((w, y, z + 0.25 * w))
    A, B_, C_ = s.add(a), s.add(b), s.add(c); s.strip(A, B_, "blush", False); s.strip(B_, C_, "blush", False); t = s.copy(); t.F = [(I[::-1], m, u) for I, m, u in t.F]; return Node("feather", [s, t, tube([(0, -2.2, 0.3), (0, 0, 0), (0, 3.4, -0.75)], 0.12, 5, "cream")])
# ---------- jelly (the page gives it its own clear material)
def jelly(name, w, d, h, q, drip=True, seed=1):
    g = np.random.default_rng(seed); P = blob(w / 2, d / 2, 18, seed, 0.05); P = np.array(P); s = Part(80); rows = [(1.0, -h), (1.06, -h * 0.75), (1.06, -h * 0.3), (0.98, -0.08), (0.80, 0.05), (0.4, 0.09)]; R = [s.add(flat(P * k, y)) for k, y in rows]
    for a, b in zip(R, R[1:]): s.strip(a, b, "jelly")
    s.cap(R[-1], "jelly"); s.cap(R[0][::-1], "jelly"); out = [s.outward()]
    if drip:
        for k in range(5): p = P[int(g.integers(18))] * 0.86; l = 0.5 + 1.0 * g.random(); r = 0.16 + 0.12 * g.random(); out.append(lathe([(0, -h - l), (r, -h - l + r), (r * 0.7, -h - l * 0.5), (r * 1.5, -h + 0.05)], 7, "jelly", 1, 80).tf(None, (p[0], 0, p[1])))
    return Node(name, out)
def bridge(l, w, q):
    """jelly between two edges: it hangs a little and stretches when he breathes"""
    s = Part(80); n = 14; R = []
    for i in range(n + 1): t = i / n; z = l * t; y = -1.5 * 4 * t * (1 - t) * 0.5; k = 1 - 0.34 * math.sin(PI * t); W = w / 2 * k; h = 0.34 + 0.5 * abs(2 * t - 1) ** 2.2; R.append(s.add([(W, y - 0.06, z), (W * 0.7, y + 0.06, z), (-W * 0.7, y + 0.06, z), (-W, y - 0.06, z), (-W * 0.96, y - h * 0.7, z), (-W * 0.5, y - h, z), (W * 0.5, y - h, z), (W * 0.96, y - h * 0.7, z)]))
    for a, b in zip(R, R[1:]): s.strip(a, b, "jelly")
    s.cap(R[0], "jelly", True); s.cap(R[-1], "jelly"); return Node("jelly-bridge", [s.out()])

N = [giant(1), floor(1), pencil(1), nut(1), screw(1), spanner(1), curl(1), toolbox(1), gear("gear-1", 3.0, 12, 0.9, "sun2", 1), gear("gear-2", 1.9, 8, 0.9, "plum", 1), wheel(1), bellows(1), lamp(1), feather(1), jelly("jelly-1", 2.6, 2.0, 0.5, 1, True, 1), jelly("jelly-2", 3.4, 2.4, 0.55, 1, True, 5), jelly("jelly-3", 1.8, 1.7, 0.45, 1, True, 9), bridge(9, 3.0, 1)]
if __name__ == "__main__":
    names = [q.name for n in N for q in n.all()]; assert len(names) == len(set(names)), [x for x in names if names.count(x) > 1]
    for n in N:
        for q in n.all():
            for p in q.parts: lit_uv(p)
    write = L.write_glb(sys.argv[1], N); far = giant(0); T = {n.name: n.count() for n in N}; T["giant, far form"] = far.count(); T["nodes of the giant"] = len(N[0].all()); json.dump(T, open(sys.argv[2], "w"), indent=1); print(T)
