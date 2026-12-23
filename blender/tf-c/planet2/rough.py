"""python rough.py <out.glb>   planet 2, HOT & COLD: ROUGH pieces for the first picture sheet (two ideas for the place where fire and ice meet)
idea A = THE ZIP: the planet has come open along a giant zip, hot land on one side, cold land on the other
idea B = THE OPEN PLANET: two half worlds like an opened apple, the sleeping heart floats between them
Axes as in the kit: y up, metres, players look to +z, +x is on their LEFT = the hot side"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import kit_lib as L
from kit_lib import *

# ---------- the planet's own colours: names that fit() of future.js reads (F_kind-number = keeps its own colour)
def lin(h): return tuple(((c / 12.92) if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4) for c in ((h >> 16 & 255) / 255, (h >> 8 & 255) / 255, (h & 255) / 255))
for n, f, h in (("sand", "F_Matt-11", 0xf6c49c), ("stone", "F_Matt-12", 0xea7f55), ("stone2", "F_Matt-13", 0xd05a42), ("crust", "F_Matt-14", 0x7c2f3a), ("lava", "F_Glow-15", 0xff5a1c), ("lava2", "F_Glow-16", 0xff8f3a),
                ("snow", "F_Matt-21", 0xf4f8ff), ("snow2", "F_Matt-22", 0xc9dcfb), ("ice", "F_Colour-23", 0x9ccbff), ("ice2", "F_Colour-24", 0x5f9cf2), ("ice3", "F_Colour-25", 0x3f6fd8), ("copper", "F_Colour-17", 0xe8622e), ("frost", "F_Colour-26", 0xbfe0ff)):
    L.MATS.append(n); L.FILE[n] = f; L.LOOK[n] = (lin(h), 0.5, 0.0)
L.LIT = L.LIT + ("lava", "lava2")
O = (0, 0, 0); S = math.sin; C = math.cos; PI = math.pi
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(min(1.0, max(0.0, (x - a) / (b - a))))


# ---------- soft shapes
def blob(rx, rz, n=16, seed=0, amp=0.10):
    a = np.linspace(0, 2 * PI, n, endpoint=False); q = seed * 1.7; r = 1 + amp * (0.6 * np.sin(2 * a + q) + 0.5 * np.sin(3 * a + 2.3 * q) + 0.35 * np.sin(5 * a + 3.1 * q)); return np.stack([rx * r * np.cos(a), rz * r * np.sin(a)], 1)

def ins(P, d): R = np.linalg.norm(P, axis=1).mean(); return P * (1 - d / R)

def slab(P, rows, top, soft=50):
    """outline P, rows = [(height, inset, material above it)] from below to the top"""
    s = Part(soft); s.loft([flat(ins(P, d), y) for y, d, _ in rows], [m for _, _, m in rows[:-1]], [0.62 + 0.38 * sm(rows[0][0], rows[0][0] + 1.6, y) for y, _, _ in rows], (None, top)); return s.out()

def mesa(rx, rz, h, seed=0, n=16, y0=-0.3, top="sand", mats=("stone2", "stone")):
    """hot hill in round layers"""
    rows = []; k = max(1, round(h / 1.5)); g = h / k
    for i in range(k): y = i * g; d = 0.35 * i; rows += [(y0 + y if not i else y, d + 0.16, mats[i % 2]), (y + g * 0.30, d - 0.06, mats[i % 2]), (y + g * 0.78, d - 0.04, mats[i % 2]), (y + g * (0.84 if i == 1 and h > 5 else 0.97), d + 0.16, "lava" if i == 1 and h > 5 else mats[i % 2])]
    rows += [(h, 0.35 * (k - 1) + 0.12, top), (h + 0.16, 0.35 * (k - 1) + 0.10, top), (h + 0.32, 0.35 * (k - 1) + 0.42, top)]; return slab(blob(rx, rz, n, seed), rows, top)

def iceberg(rx, rz, h, seed=0, n=11, y0=-0.3):
    """cold hill: blue ice with a thick soft cap of snow"""
    P = blob(rx, rz, n, seed, 0.13); a = slab(P, [(y0, -0.25, "ice3"), (h * 0.30, 0.0, "ice2"), (h * 0.36, 0.22, "ice2"), (h * 0.72, 0.42, "ice"), (h, 0.7, "ice")], "ice", 24)
    b = slab(P, [(h * 0.80, 0.55, "snow2"), (h * 0.84, 0.16, "snow"), (h * 0.98, 0.06, "snow"), (h * 1.10 + 0.1, 0.40, "snow"), (h * 1.16 + 0.2, 1.2, "snow")], "snow", 70); return [a, b]

def ball(r, n=12, mat="snow", k=(1, 1, 1), rows=6, lo=-90): A = [rad(lo + (90 - lo) * i / rows) for i in range(rows + 1)]; return lathe([(r * C(a) if abs(C(a)) > 1e-6 else 0, r * S(a)) for a in A], n, mat, [0.72 + 0.28 * sm(-0.6, 0.5, S(a)) for a in A], 80).tf(k=k)
def mound(r, h, mat="snow", n=14): return lathe([(r, -0.05), (r * 0.93, h * 0.30), (r * 0.70, h * 0.72), (r * 0.36, h * 0.96), (0, h)], n, mat, [0.8, 0.9, 1, 1, 1], 80)
def crystal(r, h, tilt=(0, 0), at=O, mats=("ice2", "ice", "frost")): return lathe([(r * 0.86, -0.3), (r, h * 0.34), (r * 0.9, h * 0.80), (r * 0.42, h), (0, h * 1.02)], 6, [mats[0], mats[1], mats[2], mats[2]], [0.7, 0.92, 1, 1, 1], 20).tf(rot("x", tilt[0]) @ rot("z", tilt[1]), at)
def crystals(k=1.0, seed=0): q = [(0.62, 2.7, 4, -5, 0, 0), (0.46, 1.8, -12, 20, -0.75, 0.2), (0.42, 1.5, 22, -16, 0.7, -0.35), (0.34, 1.05, -26, -10, 0.15, 0.75)]; return [crystal(r * k, h * k, (a, b), (x * k, 0, z * k)).tf(rot("y", 47 * seed)) for r, h, a, b, x, z in q]

def ribbon(path, half, mats, rows, soft=70):
    """a stream along a line: rows = [(across -1..1, lift)], mats between them; half = half its width at every point"""
    P = np.array(path, float); s = Part(soft); R = []; U = [0]
    for i in range(1, len(P)): U.append(U[-1] + np.linalg.norm(P[i] - P[i - 1]))
    for i in range(len(P)):
        t = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]; t /= np.linalg.norm(t); side = np.cross([0, 1, 0], t); side = side / np.linalg.norm(side) if np.linalg.norm(side) > 0.05 else side0; side0 = side; up = np.cross(t, side); up = up if up[1] > 0 or abs(up[1]) < 0.3 and up[2] < 0 else -up
        R.append(s.add([P[i] + side * half[i] * x + up * y for x, y in rows]))
    for i in range(len(P) - 1):
        for j, m in enumerate(mats): s.face([R[i][j], R[i + 1][j], R[i + 1][j + 1], R[i][j + 1]], m, [(U[i], j / len(mats)), (U[i + 1], j / len(mats)), (U[i + 1], (j + 1) / len(mats)), (U[i], (j + 1) / len(mats))] if m in L.LIT else None)
    return s

LAVA = ([(-1.12, -0.25), (-1.0, 0.16), (-0.80, 0.10), (-0.46, 0.13), (0.10, 0.17), (0.46, 0.13), (0.80, 0.10), (1.0, 0.16), (1.12, -0.25)], ["crust", "crust", "lava", "lava2", "lava", "lava2", "crust", "crust"])
def stream(path, half): return ribbon(path, half if isinstance(half, (list, tuple)) else [half] * len(path), LAVA[1], LAVA[0])
def fall(w, h, n=8, y0=0.0): s = Part(70); X = np.linspace(-1, 1, n + 1); ys = np.linspace(0, 1, 7); R = [s.add([(x * w / 2 * (1 + 0.16 * t * t), y0 + h * (1 - t) + 0.05, -(0.25 + 0.55 * math.sqrt(t) + 0.13 * S(7 * x + 5 * t)) * (1 - 0.55 * x * x)) for x in X]) for t in ys]; [s.face([R[i][j], R[i][j + 1], R[i + 1][j + 1], R[i + 1][j]], ("lava", "lava2")[(j + i // 3) % 3 == 1], [(ys[i] * h, 0), (ys[i] * h, 1), (ys[i + 1] * h, 1), (ys[i + 1] * h, 0)]) for i in range(6) for j in range(n)]; return s
def icefall(w, h, n=6, seed=0):
    out = [];
    for i in range(n): x = (i - (n - 1) / 2) * w / n; q = (math.sin(i * 2.3 + seed) + 1) / 2; b = h * 0.30 * q; r = w / n * (0.62 + 0.14 * q); out.append(tube([(x, h + 0.15, 0.35), (x, h - 0.1, -0.28), (x, h * 0.55 + b * 0.4, -0.42), (x, b + 0.35, -0.40), (x, b, -0.40)], [r * 0.9, r, r * 0.92, r * 0.62, r * 0.22], 7, "ice" if i % 2 else "frost", ("ice", "ice"), soft=60))
    return out
def pool(rx, rz, seed, mats=("crust", "lava", "lava2"), n=18): P = blob(rx, rz, n, seed); return [slab(P, [(-0.3, -0.45, mats[0]), (0.14, -0.30, mats[0]), (0.20, -0.02, mats[0]), (0.06, 0.12, mats[0])], None or mats[1]), slab(ins(P, min(rx, rz) * 0.35), [(0.05, 0, mats[2]), (0.09, 0.1, mats[2])], mats[2])]


# ==================================================================== idea A: the zip
ZS = 13.0                                                                      # where the slider stands: before it the planet is closed, behind it open
def gap(z): return 0.0 if z <= ZS + 0.2 else 6.6 * (1 - math.exp(-((z - ZS - 0.2) / 8.5) ** 1.25)) + 1.3 * S((z - ZS) * 0.17) * sm(ZS + 6, ZS + 26, z)     # half of the opening
def edge(z): return 1.5 + gap(z)
def slope(z): return (gap(z + 0.05) - gap(z - 0.05)) / 0.1

def land(sg):
    """the ground of one side with its cut wall; sg = +1 hot (left), -1 cold"""
    hot = sg > 0; Z = [-16, -10, -4, 2, 8, 12, 13.2] + list(np.arange(14.5, 40, 2.0)) + list(np.arange(42, 86, 5.0)); s = Part(40)
    cut = [(40, 0.0), (9, 0.0), (1.1, 0.0), (0.42, -0.04), (0.10, -0.22), (0.0, -0.55), (0.16, -0.9), (-0.10, -1.2), (-0.06, -2.3), (0.35, -2.6), (0.30, -3.0), (0.05, -3.3), (0.25, -4.7), (0.9, -5.1), (3.2, -7.6), (9, -9.5)]
    M = (["sand"] * 5 + ["stone", "stone", "stone", "stone2", "lava", "stone2", "stone2", "crust", "crust", "crust"]) if hot else (["snow"] * 5 + ["snow2", "ice", "ice", "ice2", "frost", "ice2", "ice2", "ice3", "ice3", "ice3"])
    R = [s.add([(sg * (edge(z) + x + (0.12 * S(z * 1.1 + y * 1.7) if y < -0.6 else 0)), y, z) for x, y in cut], [1, 1, 1, 1, 1, 0.95, 0.9, 0.9, 0.86, 0.8, 0.8, 0.78, 0.7, 0.62, 0.5, 0.4]) for z in Z]
    for a, b in zip(R, R[1:]):
        for j, m in enumerate(M): I = [a[j], a[j + 1], b[j + 1], b[j]]; s.face(I if sg > 0 else I[::-1], m, [(0, 0.5)] * 4 if m in L.LIT else None)
    # the end nearest to us and the far end stay open (nobody sees them)
    for I, m, _ in s.F[:1]:
        if newell(np.array([s.V[i] for i in I]))[1] < 0: s.flip()
    return s

def tooth(sg):
    """one tooth of the zip: a broad round bar with a head, its foot at x = 0, it reaches 1.75 m towards the other side"""
    P = np.array([(0, 0.30), (0.95, 0.27), (1.18, 0.40), (1.55, 0.40), (1.75, 0.22), (1.75, -0.22), (1.55, -0.40), (1.18, -0.40), (0.95, -0.27), (0, -0.30)]); m = "copper" if sg > 0 else "frost"; s = Part(50)
    P2 = P * [1, 0.80] + [0, 0]; P2[3:7, 0] -= 0.09; q = lambda A, y: np.stack([-sg * A[:, 0], np.full(len(A), y), A[:, 1]], 1); s.loft([q(P, -0.40), q(P, 0.0), q(P2, 0.13)], [m, "shell"], [0.6, 1, 1], (None, m)); return s.out()

def zipper(sg, z0=-15.4, z1=58.0):
    out = []; p = 1.30; k = 0
    tape = Part(40); Z = [z0 - 1, 4, 11, 13.2] + list(np.arange(14.5, z1 + 2, 2.4)); R = [tape.add([(sg * (edge(z) + x), y, z) for x, y in ((0.55, 0.012), (0.50, 0.10), (-0.42, 0.10), (-0.52, 0.0), (-0.52, -0.42))]) for z in Z]
    for a, b in zip(R, R[1:]):
        for j, m in enumerate(["dark", "dark", "dark", "dark"]): I = [a[j], a[j + 1], b[j + 1], b[j]]; tape.face(I if sg > 0 else I[::-1], m)
    if newell(np.array([tape.V[i] for i in tape.F[1][0]]))[1] < 0: tape.flip()
    out.append(tape); z = z0 + (p / 2 if sg < 0 else 0)
    while z < z1:
        a = math.degrees(math.atan(slope(z))) * sg; T = tooth(sg)
        out.append(T.tf(rot("y", a), (sg * (edge(z) - 0.42), 0.16, z))); z += p * (1 - 0.12 * min(1, abs(slope(z))))
    return out

def slider():
    """the big friendly slider that runs along the zip: a round shell, half warm, half cold, two mouths, one big ring to pull"""
    out = []; P = np.array([(2.15, -3.0), (2.55, -2.4), (2.95, 0.2), (3.35, 1.9), (3.1, 2.7), (2.2, 3.0), (0.8, 2.5), (0, 1.9)]); P = np.concatenate([P, (P[:-1] * [-1, 1])[::-1]]); q = lambda d, y: flat(P * (1 - d / 2.9), y)
    s = Part(60); s.loft([q(0.14, 0.42), q(0.0, 0.58), q(0.0, 0.72), q(0.03, 0.78), q(0.03, 0.92), q(0.0, 0.98), q(0.10, 1.35), q(0.42, 1.66), q(0.95, 1.84)], ["dark", "dark", "dark", "use", "dark", "shell", "shell", "shell"], [0.5, 0.7, 0.8, 1, 1, 1, 1, 1, 1], (None, "shell")); out.append(s.out())
    for sg, m in ((1, "copper"), (-1, "ice")):                                  # a big round shoulder on each side in its own colour
        out.append(lathe([(0.98, -0.32), (1.06, -0.1), (1.06, 0.12), (0.86, 0.40), (0.48, 0.55), (0, 0.58)], 20, m, 1, 70).tf(rot("z", -sg * 14), (sg * 1.62, 1.66, 0.55))); out.append(lathe([(1.20, -0.30), (1.24, -0.16), (1.10, -0.02), (1.02, -0.06)], 20, "shell", 1, 60).tf(rot("z", -sg * 14), (sg * 1.62, 1.66, 0.55)))
    # the neck and the ring to pull
    out.append(tube([(0, 1.5, 1.2), (0, 2.35, 0.95), (0, 2.75, 0.15), (0, 2.5, -0.75), (0, 1.55, -1.25)], [0.42, 0.36, 0.34, 0.36, 0.44], 10, "metal"))
    k = 0.62; ring = []; A = np.linspace(0, 2 * PI, 28, endpoint=False); c = [(1.18 * C(a), 2.15 + 1.45 * S(a), 0) for a in A]; ring.append(tube(c, 0.30, 10, "shell", closed=True, up=(0, 0, 1)))
    ring.append(tube([(1.18 * 0.99 * C(a), 2.15 + 1.45 * 0.99 * S(a), -0.27) for a in A], 0.085, 5, "use", closed=True, up=(0, 0, 1)))
    out += [r.tf(rot("x", -24), (0, 2.05, -0.55)) for r in ring]; return out


# ==================================================================== idea B: the open planet
RB = 15.0
def half(hot):
    """half a small planet: its round back and its cut face with rings that step in to the hollow of the heart. Axis = +y looks out of the cut"""
    g, r1, r2, r3 = ("sand", "stone", "stone2", "crust") if hot else ("snow", "ice", "ice2", "ice3"); R = RB; n = 48; A = [rad(a) for a in (-90, -72, -54, -36, -20, -8)]; back = [(R * C(a) if a > -1.57 else 0, R * S(a)) for a in A]
    prof = back + [(R, -0.35), (R - 0.12, 0.25), (R - 0.55, 0.5), (R - 1.5, 0.5), (R - 1.9, 0.25), (R - 2.0, -0.8), (R - 2.2, -1.0), (R - 4.4, -1.0), (R - 4.7, -1.2), (R - 4.8, -2.2), (R - 5.0, -2.35)]
    m = [g] * 5 + [g, g, g, g, g, r1, r1, r1, r1, r1, r1]; a = [0.5, 0.6, 0.7, 0.85, 0.95, 1, 1, 1, 1, 1, 0.95, 0.8, 0.88, 1, 0.95, 0.75, 0.8]
    liq = [(R - 5.2, -2.5), (R - 6.0, -2.45), (R - 6.9, -2.45), (R - 7.6, -2.5)]; prof += liq; m += [r2] + (["lava", "lava2", "lava"] if hot else ["ice", "frost", "ice"]); a += [0.8, 1, 1, 1]
    prof += [(R - 7.8, -2.3), (R - 8.0, -2.3), (R - 9.6, -2.3), (R - 9.9, -2.55)]; m += [r2, r2, r2, r2]; a += [0.9, 1, 1, 0.9]
    r = R - 9.9
    for b in (12, 30, 50, 70, 90): prof.append((r * C(rad(b)) if b < 90 else 0, -2.55 - r * 0.9 * S(rad(b)))); m.append(r3); a.append(1 - b / 150)
    return lathe(prof, n, m, a, 55)

def cone(r, h, k=1): return [lathe([(r, -0.4), (r * 0.86, h * 0.22), (r * 0.62, h * 0.55), (r * 0.44, h * 0.86), (r * 0.42, h * 0.97), (r * 0.36, h), (r * 0.28, h * 0.97), (r * 0.25, h * 0.9)], 14, ["stone2", "stone", "stone2", "stone", "sand", "sand", "crust"], [0.8, 0.9, 1, 1, 1, 1, 0.9, 0.8], 60), lathe([(r * 0.27, h * 0.92), (0, h * 0.94)], 14, "lava")]
def on(parts, R, phi, th, k=1.0):
    """puts a piece on the round back of a half: phi = round the axis, th = degrees behind the rim"""
    M = rot("y", -phi) @ rot("z", -(90 + th)); d = M @ np.array([0, 1.0, 0]); return [p.tf(M, d * (R - 0.15), k) for p in parts]

RH = 3.3
def heart(hot):
    """half of the sleeping heart: a ball with thick round plates, axis = x"""
    r = RH; e, l = ("copper", "lava2") if hot else ("ice", "snow"); sg = 1 if hot else -1; A = [rad(a) for a in (3, 12, 21, 31, 33, 39, 41, 50, 59, 61, 67, 69, 79, 90)]; rr = [r if i not in (4, 5, 9, 10) else r * 0.965 for i in range(14)]
    p = lathe([(q * C(a) if a < 1.565 else 0, q * S(a)) for q, a in zip(rr, A)], 26, [e, e, e, l, l, l, e, e, l, l, l, e, e], 1, 40); return [p.tf(rot("z", -90 * sg))]
def heart_ring(): r = RH; return [lathe([(r * 0.93, -0.22), (r * 1.10, -0.26), (r * 1.17, -0.17), (r * 1.17, -0.07), (r * 1.15, -0.05), (r * 1.15, 0.05), (r * 1.17, 0.07), (r * 1.17, 0.17), (r * 1.10, 0.26), (r * 0.93, 0.22)], 36, ["shell", "shell", "shell", "dark", "use", "dark", "shell", "shell", "shell"], 1, 50).tf(rot("z", 90))]
def heart_face(): r = RH * 1.02; f = lambda x, y: (x, y, -math.sqrt(max(0, r * r - x * x - y * y))); out = [tube([f(sg * (1.36 + 0.62 * C(t)), 0.35 - 0.42 * S(t)) for t in np.linspace(0.12 * PI, 0.88 * PI, 7)], [0.07, 0.11, 0.12, 0.12, 0.12, 0.11, 0.07], 6, "dark", ("dark", "dark")) for sg in (1, -1)]; return out


# ==================================================================== file
N = []
def flatten(q): return [p for x in q for p in flatten(x)] if isinstance(q, (list, tuple)) else [q]
def add(name, parts): N.append(Node(name, flatten(parts)))
add("a-hot", [land(1)]); add("a-cold", [land(-1)]); add("a-zip-hot", zipper(1)); add("a-zip-cold", zipper(-1)); add("a-slider", slider())
for i, (rx, rz, h) in enumerate([(5, 4, 3.0), (6, 5, 6.0), (7.5, 6, 9.0), (4, 3.4, 4.5), (9, 7, 13.0)]): add(f"mesa-{i+1}", [mesa(rx, rz, h, i + 1)]); add(f"berg-{i+1}", iceberg(rx, rz, h, i + 3))
add("volcano", cone(6.0, 8.5)); add("volcano-small", cone(1.7, 2.2)); add("lavafall", [fall(3.0, 6.0)]); add("icefall", icefall(4.2, 6.0)); add("icefall-small", icefall(2.6, 3.0, 5, 2))
add("pool-lava", pool(4.2, 5.6, 2)); add("pool-ice", pool(4.6, 5.8, 5, ("snow", "ice", "frost"))); add("crystals", crystals()); add("mound", [mound(2.0, 0.9)]); add("mound-sand", [mound(2.0, 0.8, "sand")]); add("rock", [mesa(1.0, 0.8, 0.9, 6, 10)]); add("snowball", [ball(0.5, 14)]); add("icecube", [rbox(0.9, 0.9, 0.9, 0.12, "frost", 1, 30)]); add("lavadrop", [ball(0.42, 12, "lava", (1, 1, 1))])
add("river-hot", [stream([(25.6, 0.02, 21.6), (22, 0.02, 21.4), (17, 0.02, 23.6), (12.5, 0.02, 23.4), (9.2, 0.02, 24.6), (7.4, 0.02, 24.4), (6.2, -0.08, 24.4), (5.62, -0.9, 24.4), (5.45, -3.0, 24.4), (5.35, -6.5, 24.4)], [1.7, 1.6, 1.8, 1.5, 1.5, 1.4, 1.35, 1.3, 1.25, 1.0])])
add("half-hot", [half(True), [on(cone(2.3 * k, 3.1 * k), RB, p, t) for p, t, k in ((95, 12, 1.0), (62, 22, 0.8), (128, 26, 0.75), (20, 16, 0.8), (160, 12, 0.7), (250, 20, 0.9))], [on([mesa(2.2, 1.7, 1.5, i, 12)], RB, p, 9) for i, p in enumerate((78, 140, 40, 200, 320))], [mesa(0.9 * k, 0.75 * k, 1.3 * k, i, 9).tf(t=((RB - r) * C(rad(a)), -1.05, (RB - r) * S(rad(a)))) for i, (a, k, r) in enumerate(((20, 1, 3.4), (75, 1.1, 3.0), (110, 0.8, 3.6), (170, 1, 3.2), (215, 0.9, 3.5), (262, 1.1, 3.2), (300, 0.8, 3.5), (335, 1, 3.1)))]])
add("half-cold", [half(False), [on(crystals(1.25 * k, i), RB, p, t) for i, (p, t, k) in enumerate(((92, 10, 1.2), (60, 16, 0.9), (125, 18, 1.0), (24, 14, 1.0), (158, 12, 0.8), (255, 20, 1.0)))], [on([mound(2.6, 1.4)], RB, p, 8) for p in (76, 108, 142, 44, 200, 320)], [[c.tf(rot("y", 40 * i), ((RB - r) * C(rad(a)), -1.05, (RB - r) * S(rad(a)))) for c in crystals(0.62 * k, i)] for i, (a, k, r) in enumerate(((15, 1, 3.4), (62, 1.2, 3.2), (112, 0.9, 3.4), (165, 1.1, 3.3), (205, 1, 3.4), (250, 1.2, 3.2), (298, 0.9, 3.4), (340, 1.1, 3.3)))]])
ZS = 200.0; add("a-hot-shut", [land(1)]); add("a-cold-shut", [land(-1)]); add("a-zip-hot-shut", zipper(1)); add("a-zip-cold-shut", zipper(-1)); ZS = 13.0
add("heart-hot", heart(True)); add("heart-cold", heart(False)); add("heart-ring", heart_ring()); add("heart-face", heart_face())
A = np.linspace(0, PI, 41)
names = [n.name for n in N]; assert len(set(names)) == len(names); size = write_glb(sys.argv[1], N); print(size, "bytes"); print(" ".join(f"{n.name}:{n.count()}" for n in N))
