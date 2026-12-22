"""Small things beside the village street of HALFPIPE EXTREME (Blender D): dry stone walls, old timber fences, wood piles, cut snow banks, the village gate.
"Straight space" of ../hp3-ravine/rv_lib.py: x = metres to his LEFT of the middle line, h = metres over the line, z = metres along the way from the origin of the chunk.
Every builder takes the places as (s, side, e): e = metres from the edge of the run. The snow they stand on is the snow of the game (snow() = onSnow() of hp3world.js), ridges included."""
import math
import os
import sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "hp3-ravine"))
import numpy as np  # noqa: E402
from rv_lib import C, M, Straight, turn_to, unit, plate, sheet, icicles, tube, box, tris, hexl, lerp, stone, asked, ICE_T, ICE_M, ICE_B, UP  # noqa: E402
import rv_lib  # noqa: E402
SNOW, THING, GLOW = "M_Snow", "M_Toy", "M_ToyGlow"
MATS = {THING: {}, SNOW: {}, GLOW: {}}
# the colours of Blender G's village (hk_lib.py)
W1, W2, W3, W4 = hexl("#6D4630"), hexl("#4C3024"), hexl("#7C5439"), hexl("#402921")
RAW, RAW2, BARK = hexl("#C08A54"), hexl("#8E5C38"), hexl("#3D2B29")
G1, G2, G3, GD = hexl("#8B8896"), hexl("#6C6D84"), hexl("#A6A3AE"), hexl("#2E3148")
S1, S2, S3 = hexl("#F8FBFF"), hexl("#DDE8F8"), hexl("#AFCAEE")
LIT, IRON, CORAL, PET = hexl("#FFC566"), hexl("#34384F"), hexl("#C2432F"), hexl("#2F5F6F")


# ---- the snow of the game beside the run (the twin of `lift`, `meander`, `calm`, `onSnow` in hp3world.js)
def h2(x, y):
    v = math.sin(x * 127.1 + y * 311.7) * 43758.5453
    return v - math.floor(v)


def noise(x, y):
    i, j = math.floor(x), math.floor(y)
    u, v = x - i, y - j
    a, b = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    return (h2(i, j) * (1 - a) + h2(i + 1, j) * a) * (1 - b) + (h2(i, j + 1) * (1 - a) + h2(i + 1, j + 1) * a) * b


NE = [0.45, 0.95, 1.9, 2.8, 4, 5.3, 7, 9, 12]
AMP = [[-60, 0.25], [30, 0.5], [44, 1], [112, 0.9], [200, 0.62], [330, 0.55], [590, 0.42], [618, 0.4], [905, 0.4], [930, 0.24], [1130, 0.12], [1400, 0.12]]
NOR = [(c["s0"] - c["bank"], c["s1"] + c["bank"]) for c in C.C["ground"]["cuts"]] + [(v["s0"], v["s1"]) for v in C.C["voids"]] + [(v["s0"], v["s1"]) for v in C.C["decks"]] + [(C.C["pipe"]["s0"], C.C["pipe"]["s1"]), (C.C["finish"]["s"] - 30, C.C["finish"]["s"] + 80)]


def _ss(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def calm(s):
    k = 1.0
    for p, q in NOR:
        k *= _ss(0, 7, max(p - s, s - q))
    return k


def meander(s, sd, j):
    return (noise(s * 0.07 + j * 5.1, sd * 4 + j) - 0.5) * [0.1, 0.35, 0.7, 0.8, 1, 1.2, 1.5, 1.8, 0][j]


def lift(s, sd, j):
    A, n, m = float(np.interp(s, [a for a, _ in AMP], [b for _, b in AMP])) * calm(s), noise(s * 0.085 + j * 3.7, sd * 7 + j * 2.3), noise(s * 0.3 + j, sd * 3)
    if j == 0:
        return 0.1 * A
    if j == 1:
        return (0.16 + 0.4 * n + 0.16 * m) * max(A, 0.45 * calm(s))
    return 0 if j == 8 else A * (0.25 + 0.85 * n + 0.2 * m if j % 2 else 0.12 * n) * [0, 0, 0.6, 0.8, 1, 1, 1.1, 1.1][j]


def snow(s, d):
    """the visible snow over the line of the course"""
    s, d = float(s), float(d)
    sd, e, g = (1 if d >= 0 else -1), abs(d) - C.half_all(s), C.ground(s, d) - C.y(s)
    if e < 0.2 or e > 12 or calm(s) < 0.05:
        return g
    a, la = NE[0] + meander(s, sd, 0), lift(s, sd, 0)
    for j in range(1, 9):
        b, lb = NE[j] + meander(s, sd, j), lift(s, sd, j)
        if e <= b:
            return g + la + (lb - la) * max(0.0, min(1.0, (e - a) / max(0.05, b - a)))
        a, la = b, lb
    return g


class Side:
    """one side of the run, seen from the chunk's origin `mid`: at(s, e, up) with up over the smoothed snow at e0 (None: over the snow right there)"""

    def __init__(self, mid, sd):
        self.mid, self.sd = mid, sd

    def d(self, s, e):
        return self.sd * (C.half_all(float(s)) + e)

    def foot(self, s, e, w=1.4):
        return sum(k * snow(s + q, self.d(s + q, e)) for q, k in ((-w, 0.25), (0, 0.5), (w, 0.25)))

    def at(self, s, e, up=0.0, e0=None):
        return np.array((-self.d(s, e), up + (snow(s, self.d(s, e)) if e0 is None else self.foot(s, e0)), s - self.mid), float)

    @property
    def inn(self):
        """towards the run"""
        return np.array((float(self.sd), 0, 0))


def tent(a, b, w, h, col=S1, sag=0.0):
    """snow on a rail: a ridge from a to b"""
    a, b = np.asarray(a, float), np.asarray(b, float)
    t = unit(b - a)
    q = unit(np.cross(UP, t)) * w
    P = np.array([a - q, a + UP * h, a + q, b - q, b + UP * h, b + q])
    N = unit(np.array([-q / w + UP * 0.5, UP, q / w + UP * 0.5] * 2))
    K = np.array([S2, col, S2] * 2)
    return turn_to([P, N, K, np.array([(0, 3, 4), (0, 4, 1), (1, 4, 5), (1, 5, 2), (0, 1, 2), (3, 5, 4)])], None)


def pole(a, b, r, col, sides=4, top=True, r2=None, end=None):
    """a stake or a rail, light on its upper side"""
    m = tube([a, b], [r, r2 or r * 0.85], col, sides=sides, caps=False)
    m[2] = np.clip(m[2] * (0.86 + 0.3 * np.clip(m[1][:, 1:2], -0.4, 1)), 0, 1)
    if not top:
        return m
    a, b = np.asarray(a, float), np.asarray(b, float)
    n, L = sides, [m]
    for c, t in ((b, unit(b - a)),) if top == 1 else ((a, unit(a - b)), (b, unit(b - a))):
        Q = m[0][(n if c is b else 0):(2 * n if c is b else n)]
        L.append(turn_to([Q, np.repeat(t[None], n, 0), np.repeat(np.asarray(RAW2 if end is None else end)[None], n, 0), np.array([(0, i, i + 1) for i in range(1, n - 1)])], None))
    return M.join(L)


def blob(c, r, h, col=S1, sides=6, sink=0.03):
    """a cap of snow on a post: round, thick"""
    c, a = np.asarray(c, float), np.arange(sides) / sides * 2 * math.pi
    D = np.stack([np.cos(a), np.zeros(sides), np.sin(a)], 1)
    P = np.concatenate([c + D * r * 0.92 - UP * sink, c + D * r * 1.05 + UP * h * 0.42, c + D * r * 0.55 + UP * h * 0.9, [c + UP * h]])
    N = unit(np.concatenate([D - UP * 0.5, D + UP * 0.25, D + UP * 1.6, [UP]]))
    K = np.concatenate([np.repeat(S3[None], sides, 0), np.repeat(S2[None], sides, 0), np.repeat(col[None], sides + 1, 0)])
    I = [f for k in range(2) for i in range(sides) for f in ((k * sides + i, k * sides + (i + 1) % sides, (k + 1) * sides + (i + 1) % sides), (k * sides + i, (k + 1) * sides + (i + 1) % sides, (k + 1) * sides + i))] + [(2 * sides + i, 2 * sides + (i + 1) % sides, 3 * sides) for i in range(sides)]
    return turn_to([P, N, K, np.array(I)], None)


def slab(P, ny, col, under=None):
    """a loaf of snow over a rectangle: P(u, v) -> corner line points, u 0..1 along, v 0..1 across; ny = height of the loaf"""
    U, Vv = np.linspace(0, 1, 5), [(0.0, 0.0), (-0.02, 0.55), (0.16, 0.95), (0.5, 1.05), (0.84, 0.95), (1.02, 0.55), (1.0, 0.0)]
    G = np.array([[P(u + (-0.012 if u == 0 else 0.012 if u == 1 else 0), v) + UP * ny * (h if 0 < u < 1 else h * 0.55) * (1 + 0.16 * math.sin(u * 9 + v * 4)) for v, h in Vv] for u in U])
    K = np.array([[S3 if h == 0 else S2 if h < 0.9 else S1 for v, h in Vv] for u in U])
    c = G.mean((0, 1))
    body = sheet(G, K, lambda Q: Q - c + UP * 0.2)
    L = [body]
    for i, n in ((0, -1), (len(U) - 1, 1)):
        Q, t = G[i], unit(P(1, 0.5) - P(0, 0.5)) * n
        L.append(turn_to([Q, np.repeat(unit(t + UP * 0.3)[None], len(Q), 0), K[i], np.array([(0, j, j + 1) for j in range(1, len(Q) - 1)])], None))
    if under is not None:
        L.append(turn_to([np.array([P(0, 0), P(1, 0), P(1, 1), P(0, 1)]), np.repeat(-UP[None], 4, 0), np.repeat(np.asarray(under)[None], 4, 0), np.array([(0, 1, 2), (0, 2, 3)])], None))
    return M.join(L)


def write(out, nodes):
    os.makedirs(out, exist_ok=True)
    used = [m for m in MATS if any(m == a for n in nodes for a, _ in n["mesh"])]
    return rv_lib.write_glb(os.path.join(out, "hp3-small.glb"), nodes, {m: MATS[m] for m in used})


def check(S, P, s0, s1):
    """finished corners against the rules of the course (keepOut). In a banked bend "how high" counts from the edge of the run, "does it hide the way" from the line; what hangs over the way starts above 5 m"""
    ss, bad, c = np.arange(s0, s1, 0.25), {}, 9.0
    A = np.array([S.p.loc(float(a), 0, C.y(float(a))) for a in ss])
    H = [C.heading(float(a)) - S.p.h for a in ss]
    for x, y, z in np.unique(np.round(np.asarray(P, float), 2), axis=0):
        i = int(np.argmin((A[:, 0] - x) ** 2 + (A[:, 2] - z) ** 2))
        a, dx, dz = float(ss[i]), x - A[i, 0], z - A[i, 2]
        d, up = float(-(dx * math.cos(H[i]) - dz * math.sin(H[i]))), float(y - A[i, 1])
        sd = 1 if d >= 0 else -1
        e, edge = abs(d) - C.half_all(a), C.ground(a, sd * (C.half_all(a) + 0.1)) - C.y(a)
        if up > 5.0:
            why = C.blocked(a, d, 0.02, up, up - 0.05)
        else:
            if up < max(C.ground(a, d) - C.y(a), edge - 0.5) + 0.04:
                continue
            c, over = min(c, e), up - max(edge, 0)
            why = C.blocked(a, d, 0.02, over, 0) if over > 0.03 else None
            why = None if why and "bend" in why else why
            for B in C.C["keepOut"]["bends"]:
                if B["s0"] < a < B["s1"] and sd == B["side"] and e < 2.2 and up > 1.4 + 0.25:
                    why = "hides the way in a bend"
        if why and e < 2.18:
            bad.setdefault(why, []).append((round(a, 1), round(d, 1), round(up, 1)))
    return "edge %.2f %s" % (c, {k: (len(v), v[:3]) for k, v in bad.items()} or "ok")
