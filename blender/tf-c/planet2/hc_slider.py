"""THE SLIDER: a small character that runs along the zip and closes it. He looks at the players (they come from -z), the closed zip comes out of his mouth like a long tongue.
Nodes: slider > slider-jaw (lower lip, lies on the zip) , slider-body (upper half, opens at its hinge at the back) > slider-ring, slider-stalk-1/-2 > slider-eye-i > -upper / -lower , slider-grip-1/-2 (a handle for each player, on his own side)"""
from hc_lib import *

# half outline from the mouth (-z) round the side to the back (+z), like the slider of a real zip: slim at the mouth, broad where the two sides come in
HALF = [(0.0, -2.62), (0.85, -2.55), (1.62, -2.25), (2.12, -1.65), (2.30, -0.80), (2.42, 0.20), (2.62, 1.20), (2.60, 2.02), (2.15, 2.58), (1.30, 2.72), (0.55, 2.42), (0.0, 2.22)]
def curve(P, n):
    """a soft line through the points, n places on it"""
    P = np.array(P, float); Q = np.vstack([P[1] * [-1, 1], P, P[-2] * [-1, 1]]); k = len(P) - 1; out = []
    for u in np.linspace(0, k, n): i = min(int(u), k - 1); t = u - i; a, b, c, d = Q[i:i + 4]; out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return [tuple(p) for p in out]
def outline(q=1): H_ = curve(HALF, 16) if q else [HALF[i] for i in (0, 2, 4, 6, 8, 11)]; return np.array(H_ + [(-x, z) for x, z in H_[-2:0:-1]])
def ring_at(d, y, q, bend=0.0):
    """outline, d further in; y may be bent up at the sides of the mouth: that is his smile"""
    P = outline(q); c = np.array([0, 0.1]); v = P - c; l = np.linalg.norm(v, axis=1)[:, None]; Q = c + v * (1 - d / l); f = lambda x, z: y + bend * (abs(x) / 2.3) ** 2 * sm(-0.4, -2.2, z) * 1.0
    return np.array([(x, f(px, pz), z) for (x, z), (px, pz) in zip(Q, P)])
BEND = 0.34
def two(s): return recolour(s, lambda m, p: ("copper" if p[0] > 0 else "cool") if m == "colour" else m)

def jaw(q=1):
    s = Part(60); R = [(0.10, 0.10, 0), (-0.04, 0.20, 0), (-0.08, 0.34, BEND * 0.6), (-0.02, 0.46, BEND), (0.10, 0.52, BEND), (0.42, 0.50, BEND)] if q else [(0.06, 0.10, 0), (-0.06, 0.30, BEND * 0.5), (0.06, 0.52, BEND)]
    s.loft([ring_at(d, y, q, b) for d, y, b in R], ["dark", "colour", "colour", "shell", "shell"] if q else ["colour", "colour"], [0.5, 0.75, 0.95, 1, 1, 0.8] if q else [0.6, 0.95, 1], (None, "ink")); return [two(s.out())]

def body(q=1):
    """its middle is the hinge (0, 0.56, 2.0): all places are measured from there"""
    s = Part(66); R = [(0.44, 0.60, BEND), (0.10, 0.60, BEND), (-0.02, 0.66, BEND), (-0.10, 0.80, BEND * 0.9), (-0.10, 1.00, BEND * 0.6), (0.0, 1.22, BEND * 0.2), (0.22, 1.46, 0), (0.62, 1.66, 0), (1.20, 1.78, 0)] if q else [(0.10, 0.60, BEND), (-0.10, 0.90, BEND * 0.8), (0.16, 1.40, 0), (0.95, 1.76, 0)]
    s.loft([ring_at(d, y, q, b) for d, y, b in R], ["shell", "shell", "shell", "colour", "shell", "shell", "shell", "shell"] if q else ["shell", "colour", "shell"], [0.7, 0.85, 1, 1, 1, 1, 1, 1, 1] if q else [0.85, 1, 1, 1], ("ink", "shell")); out = [two(s.out())]
    for sg, m in ((1, "copper"), (-1, "cool")):                                  # the round sockets of the eyes, warm and cold
        out.append(lathe([(0.74, -0.20), (0.78, -0.02), (0.68, 0.16), (0.44, 0.27), (0.30, 0.29)] if q else [(0.76, -0.2), (0.62, 0.2), (0.3, 0.28)], 16 if q else 7, m, 1, 70).tf(rot("z", -sg * 10), (sg * 1.42, 1.66, -0.35)))
    if q:
        out.append(lathe([(0.62, -0.1), (0.66, 0.04), (0.54, 0.16), (0.40, 0.18)], 14, "metal", [0.6, 1, 1, 1], 60).tf(t=(0, 1.76, 0.95)))         # where the neck of the ring stands
    return [p.tf(t=(0, -0.56, -2.0)) for p in out]

def ring(q=1):
    """the ring to pull, its foot = the hinge, on top of the body"""
    n = 26 if q else 10; A = np.linspace(0, 2 * PI, n, endpoint=False); cy = 1.42; e = lambda r, z: [(1.05 * r * C(a), cy + 1.28 * r * S(a), z) for a in A]
    out = [tube([(0, -0.28, 0), (0, 0.05, 0), (0, 0.30, 0)], [0.30, 0.25, 0.24], 8 if q else 4, "metal", soft=70)]
    s = Part(70); P = [(1.22, -0.12), (1.24, 0.10), (1.05, 0.24), (0.86, 0.12), (0.84, -0.10), (0.92, -0.20), (1.12, -0.21)] if q else [(1.24, 0.0), (1.05, 0.22), (0.84, 0.0), (0.92, -0.18), (1.14, -0.18)]; I = [s.add(e(r, z)) for r, z in P]; m = ["shell", "shell", "shell", "shell", "use", "shell"] if q else ["shell", "shell", "shell", "use"]; m += ["shell"]
    for i in range(len(P)): s.strip(I[i], I[(i + 1) % len(P)], m[i])
    out.append(s.heal()); return out

def grip(sg, q=1):
    """a broad handle at his side, turquoise: here one holds on. It slides out when somebody pulls (x)"""
    p = [(0.0, 0, -0.62), (0.34, 0, -0.62), (0.52, 0, -0.42), (0.52, 0, 0.42), (0.34, 0, 0.62), (0.0, 0, 0.62)]; out = [tube([(sg * x, y, z) for x, y, z in (p if q else [p[0], p[2], p[3], p[5]])], 0.085, 6 if q else 4, "metal", soft=70)]
    out.append(tube([(sg * 0.52, 0, -0.34), (sg * 0.52, 0, 0.34)], 0.135, 8 if q else 5, "use", ("use", "use"))); return out

def eye(i, sg, q=1, pre="slider"):
    """stalk > eye > lids, moves like the eyes of the word gate"""
    r, m, h = 0.62, ("copper" if sg > 0 else "cool"), 0.92; k = 20 if q else 7
    neck = lathe([(0.32, 0.0), (0.27, 0.10), (0.17, 0.16), (0.15, h - 0.35)] if q else [(0.28, 0), (0.15, h - 0.35)], 8 if q else 4, ["metal", "metal", "dark"] if q else "dark", [0.7, 1, 0.9, 0.7] if q else 0.9, 60)
    ball = lathe([(0, r), (0.38, r * 0.80), (0.56, r * 0.42), (r, 0.0), (0.59, -0.20), (0.50, -0.38)] if q else [(0, r), (r, 0), (0.50, -0.38)], k, "shell", 1, 80).tf(rot("x", 90))
    lens = [lathe([(0.50, 0.36), (0.48, 0.45), (0.38, 0.50)] if q else [(0.50, 0.36), (0.38, 0.50)], k, ["metal", "use"] if q else "use", 1, 60).tf(rot("x", -90)), lathe([(0.38, 0.50), (0.24, 0.59), (0, 0.63)] if q else [(0.38, 0.50), (0, 0.62)], k, "dark", 1, 80).tf(rot("x", -90))]
    if q: lens.append(lathe([(0.085, 0.0), (0.0, 0.010)], 7, "glow").tf(rot("x", -90)).tf(rot("x", 14)).tf(rot("y", 14)).tf(t=(0.135, 0.17, -0.612)))
    def lid(a0, a1, c, w):
        s = Part(80); R = r * 1.14; n = 4 if q else 2; B = [-82, -61, -40, -20, 0, 20, 40, 61, 82] if q else [-78, -26, 26, 78]; I = [s.add([(R * S(rad(b)), R * C(rad(b)) * S(rad(a0 + (a1 - a0) * j / n)), -R * C(rad(b)) * C(rad(a0 + (a1 - a0) * j / n))) for b in B]) for j in range(n + 1)]
        for a, b in zip(I, I[1:]): s.strip(a, b, c, False)
        from kit_gate import turn_out; turn_out(s, lambda p: (0, 0, 0))
        if q:                                                                    # the edge of the lid has a thickness
            f = I[0] if w > 0 else I[-1]; E = s.add([s.V[j] * 0.90 for j in f], 0.6); k0 = len(s.F); s.strip(f, E, "dark", False)
            for j in range(k0, len(s.F)): J, mm, t = s.F[j]; N_ = newell(np.array([s.V[v] for v in J])); s.F[j] = (J, mm, t) if N_[1] * w < 0 or abs(N_[1]) < 1e-9 and N_[2] < 0 else (J[::-1], mm, t)
        return [s]
    return Node(f"{pre}-stalk-{i}", [neck], (sg * 1.42, 1.90 - 0.56, -0.35 - 2.0), [Node(f"{pre}-eye-{i}", [ball] + lens, (0, h, 0), [Node(f"{pre}-eye-{i}-upper", lid(30, 130, m, 1)), Node(f"{pre}-eye-{i}-lower", lid(-130, -44, "shell", -1))])])

def slider(q=1):
    pre = "slider" if q else "slider-far"; b = Node(f"{pre}-body", body(q), (0, 0.56, 2.0), [Node(f"{pre}-ring", ring(q), (0, 1.98 - 0.56, 0.95 - 2.0)), eye(1, 1, q, pre), eye(2, -1, q, pre), Node(f"{pre}-grip-1", grip(1, q), (2.24, 0.98 - 0.56, -0.35 - 2.0)), Node(f"{pre}-grip-2", grip(-1, q), (-2.24, 0.98 - 0.56, -0.35 - 2.0))])
    return Node(pre, [], O, [Node(f"{pre}-jaw", jaw(q)), b])
