"""planet 5 BUBBLE OCEAN, the fine kit: colours and soft shapes (numpy only, on Blender C's kit_lib)
Axes as in the kit: y up, metres, players walk to +z, +x is on their LEFT. Things one meets look to -z (to the players), what drives (boat, whale, fish) looks to +z.
q = how fine: 2 = near, 1 = far, 0 = low (scenery only)"""
import sys, os, math, json, struct
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tf-c"))
import kit_lib as L
from kit_lib import *

def lin(h): return tuple(((c / 12.92) if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4) for c in ((h >> 16 & 255) / 255, (h >> 8 & 255) / 255, (h & 255) / 255))
# name here -> name in the file, colour as built. F_Colour = THE TINT of a piece (every copy its own), F_Matt = the ground of the planet (one for the whole kit), numbers = second tints of things (colours: { 2: … })
TABLE = [("tint", "F_Colour", 0xff7a68), ("tint2", "F_Colour-2", 0xffb48c), ("deep", "F_Colour-3", 0x6e2f63), ("belly", "F_Colour-4", 0xe6ddf0), ("eye", "F_Colour-8", 0xf6a62c), ("eye2", "F_Colour-9", 0xc4741a), ("ground", "F_Matt", 0xf0b478), ("road", "F_Matt-5", 0xffd49a),
         ("cream", "F_Shell", 0xffefdc), ("dark", "F_Dark", 0x232046), ("metal", "F_Metal", 0xd9dbe6), ("lamp", "F_Glow", 0xffdc9a), ("tone", "F_Glow-7", 0xfff0c0), ("use", "F_Use", 0x19f0dc), ("glass", "F_Glass", 0xcfe8ff)]
L.MATS[:] = [t[0] for t in TABLE]; L.FILE.clear(); L.LOOK.clear(); L.LIT = ("lamp", "tone", "use")
for n, f, h in TABLE: L.FILE[n] = f; L.LOOK[n] = (lin(h), 0.4, 0.0)
O = (0, 0, 0); S = math.sin; C = math.cos; PI = math.pi; X = lambda a: rot("x", a); Y = lambda a: rot("y", a); Z = lambda a: rot("z", a); A3 = lambda *a: np.array(a, float)
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(min(1.0, max(0.0, (x - a) / (b - a))))
flatten = lambda q: [p for x in q for p in flatten(x)] if isinstance(q, (list, tuple)) else ([] if q is None else [q])
def tf(q, M=None, t=O, k=1.0): return [p.copy().tf(M, t, k) for p in flatten(q)]
class Node(L.Node):
    def __init__(s, name, parts=(), at=O, kids=(), info=None): super().__init__(name, flatten(parts), at, kids, info)
def rows(P): return [p for p, _ in P], [a for _, a in P]

# ---------- shapes
def ball(r, n=12, mat="tint", k=(1, 1, 1), rows=6, lo=-90, hi=90, ao=None):
    A = [rad(lo + (hi - lo) * i / rows) for i in range(rows + 1)]
    return lathe([(r * C(a) if abs(C(a)) > 1e-6 else 0, r * S(a)) for a in A], n, mat, ao or [0.72 + 0.28 * sm(-0.8, 0.3, S(a)) for a in A], 80).tf(k=k)
def bead(r, mat, n=6, at=O): return lathe([(0, -r), (r * 0.92, -r * 0.30), (r * 0.80, r * 0.52), (0, r)], n, mat, 1, 85).tf(t=at)                      # a small drop of light, 24 triangles
def ring(R, r, mat, n=24, m=6, ao=1): return tube([(R * C(a), 0, R * S(a)) for a in np.linspace(0, 2 * PI, n, endpoint=False)], r, m, mat, closed=True, ao=ao)          # lies on the floor
def band(R, y0, y1, d, mat, n, ao=(0.75, 1, 1, 0.8)): return lathe([(R - d, y0), (R, y0 + d * 0.8), (R, y1 - d * 0.8), (R - d, y1)], n, mat, list(ao), 60)
def blob(rx, rz, n=16, seed=0, amp=0.10, turn=0.0):
    a = np.linspace(0, 2 * PI, n, endpoint=False) + turn; q = seed * 1.7; r = 1 + amp * (0.6 * np.sin(2 * a + q) + 0.5 * np.sin(3 * a + 2.3 * q) + 0.35 * np.sin(5 * a + 3.1 * q)); return np.stack([rx * r * np.cos(a), rz * r * np.sin(a)], 1)
def ins(P, d): c = P.mean(0); R = np.linalg.norm(P - c, axis=1).mean(); return c + (P - c) * (1 - d / R)
def slab(R, top, soft=50, bottom=None):
    """R = [(outline, height, material above it, grey), …]"""
    s = Part(soft); s.loft([flat(P, y) for P, y, _, _ in R], [m for _, _, m, _ in R[:-1]], [a for _, _, _, a in R], (bottom, top)); return s.out()
def eye(r, q=2, look=(0, 0)):
    """honey gold eye, looks to +z. look = degrees to its left, up"""
    if q == 2: e = lathe([(0, r * 1.02), (r * 0.40, r * 0.94), (r * 0.70, r * 0.74), (r * 0.98, r * 0.24), (r * 0.80, -r * 0.60)], 11, ["dark", "eye", "belly", "belly"], [1, 1, 1, 0.8, 0.7], 75); e = [e, lathe([(0, r * 1.06), (r * 0.13, r * 0.95)], 5, "tone", 1, 80).tf(X(-15) @ Z(-14))]
    else: e = [lathe([(0, r * 1.02), (r * 0.40, r * 0.94), (r * 0.72, r * 0.70), (r * 0.96, 0)], 7, ["dark", "eye", "belly"], 1, 75)]
    return tf(e, Y(look[0]) @ X(90 - look[1]))
def lid(r, q=2, mat="tint"):
    """the lid of an eye that looks to -z: rest = open, it lies behind and above. rotation.x: -80 = shut (it comes down over the front), -34 = half, +12 = wide; an eye that looks to +z: the other way round"""
    n, k = (10, 3) if q == 2 else (7, 2); return [ball(r, n, mat, rows=k, lo=8, hi=90, ao=[0.8] + [1] * k).tf(X(38))]
def paddle(L_, W, t, mats=("tint", "tint2"), bend=0.0, q=2):
    """a flat fin that grows along +x from 0"""
    P = np.array([(0, -W * 0.34), (L_ * 0.30, -W * 0.48), (L_ * 0.62, -W * 0.50), (L_ * 0.90, -W * 0.32), (L_, W * 0.06), (L_ * 0.90, W * 0.34), (L_ * 0.5, W * 0.42), (0, W * 0.30)]) if q == 2 else np.array([(0, -W * 0.34), (L_ * 0.55, -W * 0.5), (L_, W * 0.05), (L_ * 0.6, W * 0.42), (0, W * 0.30)]); c = P.mean(0)
    f = lambda k, y: np.stack([c[0] + (P[:, 0] - c[0]) * k, np.full(len(P), y), c[1] + (P[:, 1] - c[1]) * k], 1)
    s = Part(70); (s.loft([f(0.86, -t), f(1, 0), f(0.86, t)], [mats[1], mats[0]], [0.8, 1, 1], (mats[1], mats[0]))); s.out(); return s.warp(lambda p: (p[0], p[1] + bend * (p[0] / L_) ** 2, p[2]))
def face(R, z, back=False, n=20):
    """round place for a letter, uv 0..1. It looks to -z (back: to +z)"""
    s = Part(20); a = np.linspace(0, 2 * PI, n, endpoint=False); I = s.add([(0, 0, z)] + [(R * C(t), R * S(t), z) for t in a]); sg = 1 if back else -1
    for i in range(n):
        j = 1 + i, 1 + (i + 1) % n; T = [I[0], I[j[0]], I[j[1]]]; uv = [(0.5, 0.5)] + [(0.5 + sg * 0.5 * C(a[q - 1]), 0.5 - 0.5 * S(a[q - 1])) for q in j]; s.face(T if back else T[::-1], "cream", uv if back else uv[::-1])
    return s
def dish(R, q=2, t=0.09):
    """the plate a letter sits in, stands up, both sides open: rim of cream, line of light inside it"""
    n = 20 if q == 2 else 12; r = lathe([(R, -t * 0.55), (R + 0.03, -t), (R + 0.13, -t * 0.8), (R + 0.17, 0), (R + 0.13, t * 0.8), (R + 0.03, t), (R, t * 0.55)] if q == 2 else [(R, -t * 0.6), (R + 0.10, -t), (R + 0.17, 0), (R + 0.10, t), (R, t * 0.6)], n, ["tone", "cream", "cream", "cream", "cream", "tone"] if q == 2 else ["cream"] * 4, 1, 60)
    return tf([r], X(90))

# ---------- a turn in rest for single nodes (kit_lib knows only places): name -> degrees about y
TURN = {}
def turns(path):
    b = open(path, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; J = json.loads(b[20:20 + n]); rest = b[20 + n:]
    for q in J["nodes"]:
        if q["name"] in TURN: a = rad(TURN[q["name"]]) / 2; q["rotation"] = [0, math.sin(a), 0, math.cos(a)]
    j = json.dumps(J, separators=(",", ":")).encode(); j += b" " * (-len(j) % 4); open(path, "wb").write(struct.pack("<4sII", b"glTF", 2, 20 + len(j) + len(rest)) + struct.pack("<I4s", len(j), b"JSON") + j + rest)

N = []
def form(name, q): return name + ("", "-far", "-low")[2 - q]
def add(name, f, low=False, *a):
    """f(q) -> parts. Scenery: one body, no moving parts"""
    for q in (2, 1, 0) if low else (2, 1): N.append(Node(form(name, q), flatten(f(q, *a))))
def thing(name, f):
    """f(q, nm) -> Node; nm('lid') gives the name of a child: thing-lid, in the far form thing-far-lid"""
    for q in (2, 1): b = form(name, q); N.append(f(q, lambda s="": b + ("-" + s if s else "")))
