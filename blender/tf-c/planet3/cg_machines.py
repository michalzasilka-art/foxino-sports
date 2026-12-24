"""MACHINES between the parcels: sorting belts, a gate of light, a stamp, rails, the crane with the magnet, and the snail with the tape"""
from cg_lib import *
import hc_slider as SL

def bar(P, r, n, m, ends=True, **k): return tube(P, r, n, m, (m, m) if ends else (None, None), **k)

# ---------- sorting belts: 4 m pieces, z -2 .. 2, the belt runs along z, its top is 0.9 m high
def belt(q=1):
    z = 2.0; out = [lay(-0.72, 0.72, -z, z, 0.90, "rubber", 0.95)]
    for sg in (-1, 1):
        P = [(0.72, 0.90), (0.72, 1.02), (0.80, 1.10), (0.94, 1.10), (1.04, 1.00), (1.04, 0.66), (0.90, 0.52), (0.60, 0.46)] if q else [(0.72, 0.90), (0.76, 1.10), (1.04, 1.06), (1.02, 0.56), (0.60, 0.46)]; s = Part(60); I = [s.add([(sg * x, y, zz) for x, y in P], [0.7, 0.9] + [1] * (len(P) - 3) + [0.7]) for zz in (-z, z)]
        s.strip(I[0], I[1], "pearl", False); s = s if np.dot(newell(np.array([s.V[i] for i in s.F[3 if q else 2][0]])), (sg, 0, 0)) > 0 else s.flip(); out.append(s)
        out.append(look(quad([(sg * 1.052, 0.80, -z), (sg * 1.052, 0.80, z), (sg * 1.052, 0.87, z), (sg * 1.052, 0.87, -z)], "glow"), (sg, 0, 0)))
        out += [bar([(sg * 0.74, 0.0, zz), (sg * 0.74, 0.55, zz)], 0.11, 8 if q else 3, "pearl", False) for zz in ((-1.2, 1.2) if q else (0,))]
    return out
def belt_end(q=1):
    """the round end of a belt, looks to -z; its flat back is z = 0"""
    n = 7 if q else 3; A = np.linspace(0, PI, n + 1); s = Part(60); R = [s.add([(x * 0.72, 0.68 + 0.22 * C(a), -0.22 * S(a)) for x in (-1, 1)]) for a in A]
    for a, b in zip(R, R[1:]): s.face([a[0], a[1], b[1], b[0]], "rubber")
    out = [s if np.dot(newell(np.array([s.V[i] for i in s.F[0][0]])), (0, 1, -0.2)) > 0 else s.flip()]
    for sg in (-1, 1):
        c = Part(50); O_ = [(0.0, 1.10)] + [(-0.36 * S(a), 0.78 + 0.32 * C(a)) for a in A[1:]] + [(0.0, 0.46)]; I = [c.add([(sg * x, y, z) for z, y in O_]) for x in (0.72, 0.80, 0.98, 1.04)] if q else [c.add([(sg * x, y, z) for z, y in O_]) for x in (0.72, 1.04)]
        for a, b in zip(I, I[1:]): c.strip(a, b, "pearl", False)
        c.face(I[-1], "pearl"); c.face(I[0][::-1], "pearl"); m = np.mean(np.array(c.V), 0); c.F = [(J, mm, t) if np.dot(newell(np.array([c.V[i] for i in J])), np.mean([c.V[i] for i in J], 0) - m) > 0 else (J[::-1], mm, t) for J, mm, t in c.F]; out.append(c)
    return out
def belt_mark(q=1): return [up(quad([(0, 0.915, 0.26), (0.46, 0.915, -0.10), (0.46, 0.915, -0.30), (0, 0.915, 0.06), (-0.46, 0.915, -0.30), (-0.46, 0.915, -0.10)], "lemon"))]         # an arrow on the belt, points to +z. fold.js lets it run

# ---------- the gate of light: 4.6 m wide inside, 3.6 m high. Its bar of light goes up and down
def scan(q=1):
    n = 5 if q else 2; k = 1.1; X, Y = 2.62, 3.95
    def ring(r0, z): c = [(X - r0, 0.0)] + [(X - k + (k - r0) * C(a), Y - k + (k - r0) * S(a)) for a in np.linspace(0, PI / 2, n + 1)]; return [(x, y, z) for x, y in c] + [(-x, y, z) for x, y in c[::-1]]
    s = Part(56); w = 0.42; R = [ring(0.0, -w + 0.10), ring(0.0, w - 0.10), ring(0.10, w), ring(0.36, w), ring(0.44, w - 0.08), ring(0.44, 0.12), ring(0.44, -0.12), ring(0.44, -w + 0.08), ring(0.36, -w), ring(0.10, -w)] if q else [ring(0.0, -w), ring(0.0, w), ring(0.44, w), ring(0.44, 0.12), ring(0.44, -0.12), ring(0.44, -w)]
    ao = [0.7] + [1] * (len(R[0]) - 2) + [0.7]; I = [s.add(r, ao) for r in R]; m = (["pearl"] * 5 + ["glow"] + ["pearl"] * 4) if q else (["pearl"] * 3 + ["glow"] + ["pearl"] * 2)
    for i in range(len(I)): s.strip(I[i], I[(i + 1) % len(I)], m[i], False)
    mid = lambda p: np.array([min(X - 0.22, max(-X + 0.22, p[0])), min(p[1], Y - 0.22), 0.0]) if p[1] < Y - k else np.array([p[0] * 0.9, p[1] * 0.9, 0.0])
    # the direction of the whole tube from one face at the outer side
    J = I[0][1], I[0][2], I[1][2], I[1][1]; f = next(F for F in s.F if set(F[0]) == set(int(i) for i in J)); out = [s if np.dot(newell(np.array([s.V[i] for i in f[0]])), (1, 0.2, 0)) > 0 else s.flip()]
    for sg in (-1, 1):
        out.append(rbox(0.86, 0.22, 1.24, 0.07, "pearl", 0.8).tf(t=(sg * (X - 0.22), 0.11, 0)) if q else slab(0.86, 0.22, 1.24, "pearl", 0.8).tf(t=(sg * (X - 0.22), 0, 0)))
        if q: out.append(look(quad([(sg * 2.4 + x, y, -w - 0.012) for x, y in ((-0.07, 0.6), (0.07, 0.6), (0.07, 2.2), (-0.07, 2.2))], "lemon"), (0, 0, -1)))
    return out
def scan_gate(q=1):
    """scan-gate > scan-gate-bar: a bar of light that goes up and down"""
    pre = "scan-gate" if q else "scan-gate-far"; return Node(pre, scan(q), O, [Node(f"{pre}-bar", [tube([(-2.17, 0, 0), (2.17, 0, 0)], 0.045, 6 if q else 3, "glow")], (0, 1.7, 0))])

# ---------- the stamp: stands over a belt (2.5 m wide inside). stamp > stamp-head (goes down) > stamp-face (the rubber: a picture, uv 0..1, seen from below)
def stamp(q=1):
    pre = "stamp" if q else "stamp-far"; k = 3 if q else 1; out = []
    for sg in (-1, 1):
        out.append(pillow(0.62, 3.0, 1.0, 0.24, k, [(0.0, 0.0), (3.0, 0.0)] if not q else [(0.0, 0.0), (0.24, 0.0), (0.32, 0.08), (3.0, 0.08)], "pearl").tf(t=(sg * 1.60, 0, 0)))
        if q: out.append(look(quad([(sg * 1.60 + x, y, -0.432) for x, y in ((-0.07, 0.7), (0.07, 0.7), (0.07, 2.2), (-0.07, 2.2))], "glow"), (0, 0, -1)))
    out.append(pillow(4.0, 1.15, 1.5, 0.5, k, [(0.0, 0.14), (0.14, 0.0), (0.80, 0.0), (1.02, 0.08), (1.15, 0.28)] if q else [(0.0, 0.0), (0.85, 0.0), (1.15, 0.24)], ["colour"] * 4 if q else ["colour"] * 2, 0.9, "pearl").tf(t=(0, 2.85, 0)))
    if q: out += [lathe([(0.34, 0.0), (0.34, 0.10), (0.28, 0.16)], 14, "pearl", 1, 50).tf(t=(0, 3.98, 0)), look(quad([(x, y, -0.764) for x, y in ((-1.1, 3.30), (1.1, 3.30), (1.1, 3.40), (-1.1, 3.40))], "glow"), (0, 0, -1))]
    h = [lathe([(0.17, 0.0), (0.17, 1.9), (0.13, 1.98), (0, 1.98)] if q else [(0.17, 0), (0.17, 1.95), (0, 1.95)], 12 if q else 5, "metal", 1, 50), pillow(1.30, 0.30, 1.10, 0.26, k, [(0.0, 0.05), (0.05, 0.0), (0.22, 0.0), (0.30, 0.09)] if q else [(0.0, 0.0), (0.30, 0.06)], "dark", 0.9).tf(t=(0, -0.26, 0)), pillow(1.16, 0.10, 0.96, 0.22, k, [(0.0, 0.0), (0.10, 0.0)], "rubber", 1.0, "rubber").tf(t=(0, -0.36, 0))]
    if q: h.append(lathe([(0.27, 0.04), (0.27, 0.13), (0.17, 0.13)], 14, "use", 1, 50))
    f = look(quad([(x * 0.46, -0.374, z * 0.46) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))], "rubber", 1.0, [(0.5 + x * 0.5, 0.5 + z * 0.5) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))]), (0, -1, 0))
    return Node(pre, out, O, [Node(f"{pre}-head", h, (0, 2.78, 0), [Node(f"{pre}-face", [f])])])

# ---------- the rail for the cranes: lies on the darker part, z -4 .. 4
def rail(q=1):
    out = []; z = MOD / 2
    P = [(-0.95, 0.0), (-0.88, 0.14), (0.88, 0.14), (0.95, 0.0)]; s = Part(30); I = [s.add([(x, y, zz) for x, y in P], [0.75, 1, 1, 0.75]) for zz in (-z, z)]; s.strip(I[0], I[1], "pearl", False); out.append(up(s))
    for sg in (-1, 1): out.append(up(quad([(sg * 0.62, 0.17, -z), (sg * 0.74, 0.17, -z), (sg * 0.74, 0.17, z), (sg * 0.62, 0.17, z)], "metal")))
    out.append(lay(-0.05, 0.05, -z, z, 0.155, "glow")); return out

# ---------- eyes of both friends: they follow the two. eye > upper lid
def eye(pre, i, x, y, z, m, k, q=1):
    e = SL.eye(i, 1 if x >= 0 else -1, q, "p").kids[0]; U, W = e.kids[0], e.kids[1]                          # ball and lens; the lower lid is part of the ball
    parts = e.parts + W.parts
    for p in parts + U.parts: recolour(p, lambda c, _: m if c in ("copper", "cool") else ("pearl" if c == "shell" else c)); p.tf(k=k)
    return Node(f"{pre}-eye-{i}", parts, (x, y, z), [Node(f"{pre}-eye-{i}-upper", U.parts)])

def crane(q=1):
    """stands on the rail (y = 0 = the cardboard). crane (its sledge) > crane-top (turns round y) > crane-eye-1/-2, crane-hook (goes up and down) . The magnet hangs 6.4 m in front of the tower, to -z at rest"""
    n = 12 if q else 6; pre = "crane" if q else "crane-far"
    base = [pillow(2.5, 0.85, 3.2, 0.55, 3 if q else 1, [(0.20, 0.08), (0.28, 0), (0.75, 0), (0.98, 0.16)] if q else [(0.18, 0), (0.98, 0.14)], "pearl"), lathe([(0.98, 0.95), (0.98, 1.12), (0.80, 1.22), (0.74, 1.24)] if q else [(0.95, 0.95), (0.76, 1.24)], 16 if q else 7, "dark" if not q else ["dark", "pearl", "pearl"], 1, 60)]
    if q: base += [look(quad([(sg * 1.262, 0.42, -1.0), (sg * 1.262, 0.42, 1.0), (sg * 1.262, 0.52, 1.0), (sg * 1.262, 0.52, -1.0)], "glow"), (sg, 0, 0)) for sg in (-1, 1)]
    top = []; s = Part(60); Y = ((1.20, 0.72), (1.36, 0.80), (3.2, 0.60), (5.0, 0.56), (5.35, 0.60), (5.9, 0.86), (6.9, 1.00), (7.7, 0.86), (8.05, 0.48)) if q else ((1.20, 0.76), (5.1, 0.56), (6.6, 1.0), (8.0, 0.55))
    s.loft([flat(rrect(2 * w, 2 * w, w * 0.62, 3 if q else 1), y) for y, w in Y], ["colour", "colour", "colour", "pearl", "colour", "colour", "colour", "colour"] if q else ["colour"] * 3, 1, (None, "colour")); top.append(s.out())
    top.append(tube([(0, 7.0, -0.5), (0, 7.7, -2.6), (0, 7.95, -5.2), (0, 7.8, -6.25), (0, 7.45, -6.42)] if q else [(0, 7.0, -0.5), (0, 7.95, -5.0), (0, 7.5, -6.42)], [0.50, 0.42, 0.34, 0.30, 0.26] if q else [0.5, 0.36, 0.28], n if q else 4, "colour", (None, "colour"), soft=60))
    top.append(tube([(0, 6.7, 0.6), (0, 6.85, 1.7), (0, 6.85, 2.3)] if q else [(0, 6.7, 0.6), (0, 6.85, 2.3)], [0.55, 0.80, 0.72] if q else [0.55, 0.76], n if q else 5, "pearl", ("pearl", "pearl"), soft=56))
    rope = [tube([(0, 0.0, 0), (0, 3.2, 0)], 0.05, 5 if q else 3, "dark"), lathe([(0.0, 0.08), (0.26, 0.0), (0.22, -0.16), (0.14, -0.22)] if q else [(0, 0.08), (0.24, -0.2)], 10 if q else 4, "metal", 1, 60)]
    k = 11 if q else 4; U = [(0.86 * C(a), 0.86 * S(a) - 1.45, 0) for a in np.linspace(0, PI, k)]; rope.append(tube([(0.86, -2.1, 0)] + U + [(-0.86, -2.1, 0)], 0.36, 10 if q else 4, "dark", soft=60))
    for sg in (-1, 1): rope.append(tube([(sg * 0.86, -2.1, 0), (sg * 0.86, -2.55, 0)], 0.375, 10 if q else 4, "use", (None, "use")))
    return Node(pre, base, O, [Node(f"{pre}-top", top, O, [eye(pre, 1, 0.64, 8.05, -0.62, "colour", 0.88, q), eye(pre, 2, -0.64, 8.05, -0.62, "colour", 0.88, q), Node(f"{pre}-hook", rope, (0, 5.0, -6.42))])])

def snail(q=1):
    """crawls away from the players (+z) in the fold and lays the tape: snail > snail-roll (his shell, turns round x), snail-eye-1/-2, snail-tape-flat / -fold (the tape between the roll and the ground: for the flat and for the folded sheet)"""
    pre = "snail" if q else "snail-far"; r0, r1, w, cy, cz = 0.72, 1.62, 0.85, 2.20, -0.30
    P = [(r0, -w - 0.09), (r0 + 0.16, -w - 0.09), (r0 + 0.16, -w), (r1 - 0.40, -w), (r1 - 0.30, -w + 0.05), (r1 - 0.20, -w), (r1 - 0.06, -w), (r1, -w + 0.07), (r1, w - 0.07), (r1 - 0.06, w), (r1 - 0.20, w), (r1 - 0.30, w - 0.05), (r1 - 0.40, w), (r0 + 0.16, w), (r0 + 0.16, w + 0.09), (r0, w + 0.09)]; m = ["card", "card", "lemon2", "lemon2", "lemon2", "lemon2", "lemon", "lemon", "lemon", "lemon2", "lemon2", "lemon2", "lemon2", "card", "card"]
    if not q: P, m = [(r0, -w), (r1, -w), (r1, w), (r0, w)], ["lemon2", "lemon", "lemon2"]
    roll = [lathe(P, 20 if q else 9, m, 1, 50).tf(rot("z", 90))]
    for sg in (-1, 1): roll.append(lathe([(0, 0.10), (r0 * 0.55, 0.08), (r0, -0.05)] if q else [(0, 0.05), (r0, 0)], 12 if q else 9, "pearl", 1, 60).tf(rot("z", -90 * sg), (sg * (w - 0.02), 0, 0)))
    if q: roll += [look(quad([(sg * (w + 0.105), 0.36 * S(a + b) * k_, 0.36 * C(a + b) * k_) for k_, b in ((1, -0.35), (1, 0.35), (0.25, 0))], "lemon2"), (sg, 0, 0)) for sg in (-1, 1) for a in (0, 2 * PI / 3, 4 * PI / 3)]          # three marks: one sees him roll
    B = [(0, 0.34, -1.9), (0, 0.48, -1.5), (0, 0.58, -0.9), (0, 0.60, 0.2), (0, 0.66, 1.5), (0, 0.98, 2.5), (0, 1.70, 3.05), (0, 2.15, 3.12), (0, 2.45, 3.12)]; R = [0.20, 0.50, 0.72, 0.86, 0.80, 0.80, 0.86, 0.66, 0.10]
    if not q: B, R = [B[i] for i in (0, 2, 4, 6, 8)], [0.3, 0.72, 0.80, 0.90, 0.2]
    body = tube(B, R, 13 if q else 7, "peach", ("peach", "peach"), soft=80); body.warp(lambda p: (p[0] * 1.22, max(p[1], 0.05), p[2])); sole = tube([(0, 0.10, -2.2), (0, 0.10, -1.6), (0, 0.10, 0.5), (0, 0.10, 2.3), (0, 0.12, 2.9)] if q else [(0, 0.1, -2.2), (0, 0.1, 0.5), (0, 0.1, 2.9)], [0.35, 0.85, 1.12, 1.05, 0.5] if q else [0.5, 1.12, 0.6], 12 if q else 6, "peach2", ("peach2", "peach2"), soft=80); sole.warp(lambda p: (p[0], p[1] * 0.45 + 0.08, p[2])); out = [body, sole]
    if q:
        def on(x, y):                                   # where his face is at this place
            best = 0.0
            for I, _, _ in body.F:
                Q = np.array([body.V[k] for k in I])
                for a, b, c in ((0, k, k + 1) for k in range(1, len(I) - 1)):
                    A = np.array([Q[b][:2] - Q[a][:2], Q[c][:2] - Q[a][:2]]).T
                    if abs(np.linalg.det(A)) < 1e-9: continue
                    u, v = np.linalg.solve(A, np.array([x, y]) - Q[a][:2])
                    if u >= -1e-6 and v >= -1e-6 and u + v <= 1 + 1e-6: best = max(best, Q[a][2] + u * (Q[b][2] - Q[a][2]) + v * (Q[c][2] - Q[a][2]))
            return best
        out.append(tube([(x, 1.30 + 0.62 * x * x, on(x, 1.30 + 0.62 * x * x) + 0.02) for x in np.linspace(-0.56, 0.56, 9)], 0.05, 5, "ink", ("ink", "ink")))
        out += [lathe([(0.19, -0.04), (0.17, 0.05), (0, 0.07)], 10, "cheek", 1, 60).tf(rot("x", 90)).tf(rot("y", 38 * sg)).tf(t=(sg * 0.74, 1.66, on(sg * 0.74, 1.66))) for sg in (-1, 1)]
    out += [tube([(sg * 0.42, 2.1, 3.0), (sg * 0.95, 2.75, 2.55), (sg * 1.28, 3.42, 1.95)] if q else [(sg * 0.42, 2.1, 3.0), (sg * 1.28, 3.42, 1.95)], [0.30, 0.22, 0.20] if q else [0.28, 0.2], 8 if q else 4, "peach", soft=70) for sg in (-1, 1)]
    def curtain(v):
        """v = 1: it ends in the fold like a V"""
        Z = [(cy - r1 * C(1.25), cz - r1 * S(1.25), 0), (1.02, -2.10, 0.1), (0.50, -2.45, 0.35), (0.16, -2.95, 0.75), (0.035, -3.6, 1.0)]; Z = Z if q else [Z[0], Z[2], Z[4]]; s = Part(80); I = [s.add([(x * w, y + (abs(x) * w) * k * v, z) for x in (-1, 0, 1)]) for y, z, k in Z]
        for a, b in zip(I, I[1:]):
            for k in (0, 1): s.face([a[k], a[k + 1], b[k + 1], b[k]], "lemon")
        s = up(s); return [s, s.copy().flip().tf(t=(0, -0.02, 0.02))]
    return Node(pre, out, O, [Node(f"{pre}-roll", roll, (0, cy, cz)), eye(pre, 1, 1.28, 3.86, 1.95, "peach", 0.92, q), eye(pre, 2, -1.28, 3.86, 1.95, "peach", 0.92, q), Node(f"{pre}-tape-flat", curtain(0)), Node(f"{pre}-tape-fold", curtain(1))])
