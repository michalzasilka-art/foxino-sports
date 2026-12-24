"""gw_lib.py: colours and round bodies for the giant and his workshop (Blender C, 24 Dec 2026)
Units of the giant: 1 = 1.5 m (U). Axes: y up, he looks to -z (to the players), +x is on the LEFT of the players (side 1 = VOLT), -x = side 2 (PIX)"""
import sys, os, math, json
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H, ".."), os.path.join(H, "..", "planet2"), os.path.join(H, "..", "planet3")]
import kit_lib as L
from cg_lib import *
U = 1.5; HU = U * 1.12                                                            # the head is a little bigger: he is a friend
L.LIT = tuple(L.LIT) + ("iris", "lit")
for n, f, h in (("moss", "F_Matt-71", 0x5f8a68), ("moss2", "F_Matt-72", 0x48705a), ("moss3", "F_Matt-73", 0x8bb27a), ("sun", "F_Shell-74", 0xf6b02a), ("sun2", "F_Shell-75", 0xdd8c22), ("plum", "F_Shell-76", 0x6a4560), ("plum2", "F_Matt-77", 0x4a3048), ("enamel", "F_Shell-78", 0x3f7a58), ("cream", "F_Matt-79", 0xffe9b8),
                ("face", "F_Shell-80", 0xffc257), ("blush", "F_Shell-81", 0xff9a72), ("iris", "F_Glow-83", 0xffae2e), ("jelly", "F_Glass-84", 0x8b45f0), ("board", "F_Matt-85", 0xe2b777), ("board2", "F_Matt-86", 0xcf9f60), ("board3", "F_Matt-95", 0xdcae6c), ("cloud", "F_Matt-96", 0xfffaf0), ("room", "F_Matt-87", 0xc08a78), ("room2", "F_Matt-88", 0xd8ab8c), ("soot", "F_Matt-89", 0x3a2432), ("mouth", "F_Matt-91", 0x7c3f50), ("tongue", "F_Shell-92", 0xff8a80), ("lit", "F_Glow-93", 0xffe7a3), ("jelly2", "F_Shell-94", 0xb98aff)):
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

