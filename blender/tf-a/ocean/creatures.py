"""what sings, lives and drives: every moving part is a node of its own (pivot = where it turns)"""
from ocean_lib import *
def along(d):
    """a turn that lays the y axis along d"""
    d = A3(*d); d = d / np.linalg.norm(d); u = np.cross([1.0, 0.03, 0], d); u /= np.linalg.norm(u); return np.stack([np.cross(d, u), d, u], 1)

# ==================================================================== the singers
def note_pipe(q, nm):
    """a letter comes home, the pipe opens its lid and sings. As tall as you like: tube.scale.y = metres, head.position.y = 0.30 + metres"""
    n = 12 if q == 2 else 7
    foot = [lathe([(0.66, 0.0), (0.70, 0.07), (0.66, 0.20), (0.46, 0.34)], n, ["cream", "cream", "tint"], [0.6, 0.9, 1, 0.8]) if q == 2 else lathe([(0.68, 0), (0.66, 0.18), (0.45, 0.32)], n, ["cream", "tint"], [0.7, 1, 0.8])]
    foot += [tf(dish(0.52, q), None, (0, 1.02, -0.60)), tube([(0, 0.16, -0.42), (0, 0.30, -0.60), (0, 0.44, -0.60)], 0.07, 5 if q == 2 else 3, "metal"), lathe([(0.56, 0), (0, 0.03)], 14 if q == 2 else 8, "cream").tf(X(90), (0, 1.02, -0.575))]
    body = [lathe([(0.43, 0), (0.36, 0.5), (0.35, 1.0)], n, "tint", [0.62, 0.92, 1], 70)]
    bell = [lathe([(0.35, -0.03), (0.37, 0.12), (0.60, 0.46), (0.63, 0.58), (0.52, 0.60), (0.36, 0.30)], n, ["tint", "tint", "tint", "cream", "deep"], [0.9, 1, 1, 1, 0.9, 0.6], 60)] if q == 2 else [lathe([(0.35, -0.03), (0.62, 0.52), (0.36, 0.32)], n, ["tint", "deep"], [0.95, 1, 0.7], 60)]
    cap = [lathe([(0.60, 0.0), (0.645, 0.05), (0.60, 0.20), (0.40, 0.34), (0, 0.40)], n, ["cream", "tint", "tint", "tint"], [0.8, 1, 1, 1, 1], 60), lathe([(0.60, 0), (0.30, 0.09), (0, 0.10)], n, ["tint2", "deep"], [0.8, 0.9, 0.8]).flip()] if q == 2 else [lathe([(0.63, 0.0), (0.58, 0.20), (0, 0.38)], n, "tint", 1, 60), lathe([(0.63, 0), (0, 0.10)], n, "tint2", 0.85).flip()]
    bell += [p for s in (-1, 1) for p in tf(eye(0.19, 2 if q == 2 else 1), Y(180 - 20 * s) @ X(-6), (0.27 * s, 0.45, -0.50))] + ([rbox(0.34, 0.24, 0.16, 0.05, "metal").tf(t=(0, 0.52, 0.62))] if q == 2 else [])          # (his eyes sit on the bell: they look at the players while the lid is open and he sings)
    cap = tf(cap, None, (0, 0, -0.60))
    return Node(nm(), flatten(foot), kids=[Node(nm("face"), [face(0.545, -0.60, n=20 if q == 2 else 12)], (0, 1.02, 0)), Node(nm("tube"), body, (0, 0.30, 0)), Node(nm("head"), bell, (0, 1.30, 0), kids=[Node(nm("light"), [lathe([(0.40, 0), (0.24, 0.05), (0, 0.06)] if q == 2 else [(0.40, 0), (0, 0.05)], n, "tone")], (0, 0.33, 0)), Node(nm("lid"), cap, (0, 0.60, 0.60))])])

def jelly(q, nm):
    """a letter that is shy: three rings of a hat that sink over it. y 0 = the middle of the letter"""
    n = 16 if q == 2 else 9
    hat = [lathe([(0.90, 0.02), (1.03, 0.0), (1.04, 0.10), (0.94, 0.37), (0.70, 0.64), (0.36, 0.78), (0, 0.82)], n, ["cream", "cream", "tint", "tint", "tint", "tint"], [0.6, 0.85, 1, 1, 1, 1, 1], 60), bead(0.13, "lamp", 7, (0, 0.92, 0))] if q == 2 else [lathe([(1.03, 0.0), (0.94, 0.37), (0.55, 0.72), (0, 0.82)], n, "tint", [0.8, 1, 1, 1], 60)]
    E_ = lambda s: (0.41 * s, 0.60, -0.62); hat += [p for s in (-1, 1) for p in tf(eye(0.21, q), Y(180 - 24 * s) @ X(-10), E_(s))]
    ringy = lambda R, m: [lathe([(R - 0.06, 0.0), (R + 0.03, 0.02), (R + 0.03, 0.12), (R - 0.03, 0.50)], n, ["cream", "cream", m], [0.75, 1, 1, 0.78], 50), lathe([(R - 0.04, 0.50), (R - 0.07, 0.0)], n, "deep", [0.5, 0.7]).flip()] if q == 2 else [lathe([(R + 0.02, 0.0), (R + 0.03, 0.10), (R - 0.03, 0.50)], n, ["cream", m], [0.9, 1, 0.8], 50)]
    arms = []
    for i, a in enumerate((60, 90, 120, 240, 270, 300) if q == 2 else (70, 110, 250, 290)):
        p = lambda t: (S(rad(a)) * (0.97 - 0.10 * t + 0.10 * S(4.2 * t + i)), -1.55 * t, -C(rad(a)) * (0.97 - 0.25 * t) + 0.10 * S(5 * t + i * 1.7)); m = 4 if q == 2 else 2
        arms += [tube([p(t) for t in np.linspace(0, 1, m + 1)], list(np.linspace(0.10, 0.065, m + 1)), 5 if q == 2 else 3, "tint2", (None, None if q == 2 else "tint2"))] + ([bead(0.125, "lamp", 5, p(1.03))] if q == 2 else [])
    return Node(nm(), [tf(dish(0.72, q, 0.085)), tube([(0, 0.86, 0), (0, 1.30, 0)], 0.055, 5 if q == 2 else 3, "metal")], kids=[Node(nm("face"), [face(0.725, -0.03, n=20 if q == 2 else 12)]), Node(nm("face-back"), [face(0.725, 0.03, True, 20 if q == 2 else 12)]),
        Node(nm("hat-1"), hat, (0, 0.95, 0), kids=[Node(nm("lid-%d" % i), lid(0.235, q), E_(s)) for i, s in ((1, 1), (2, -1)) if q == 2]), Node(nm("hat-2"), ringy(1.07, "tint2"), (0, 0.84, 0)), Node(nm("hat-3"), ringy(1.15, "tint"), (0, 0.73, 0)), Node(nm("arms"), arms, (0, 0.86, 0))])

def shell_half(q, H, R=1.25, up=1):
    """half a shell: hinge at the back (+z), ribs run to the front edge"""
    n = 20 if q == 2 else 10; A = np.linspace(0, 2 * PI, n, endpoint=False); s = Part(75); rib = lambda a, j, r: (1 if j % 2 else -1) * r * (S(a) > -0.3)
    P = lambda r, a, j, y: (r * R * C(a) * (1 + 0.045 * rib(a, j, r)), y, -r * R * S(a) * 0.96 * (1 + 0.045 * rib(a, j, r)))
    T = ((0.92, 0.0, 0.8), (1.02, 0.03, 1), (0.99, 0.17, 1), (0.78, H * 0.70, 1), (0.42, H * 0.97, 1)) if q == 2 else ((0.96, 0.0, 0.8), (1.0, 0.13, 1), (0.66, H * 0.82, 1)); M = ("cream", "cream", None, None) if q == 2 else ("cream", None)
    R0 = [s.add([P(r, a, j, up * (y + 0.05 * rib(a, j, r) * (i < 3))) for j, a in enumerate(A)], [ao * (1 if j % 2 or i < 2 else 0.80) for j in range(n)]) for i, (r, y, ao) in enumerate(T)]; top = s.add([(0, up * H * 1.03, 0)], 1)[0]
    for i, m in enumerate(M):
        for j in range(n): k = (j + 1) % n; s.face([R0[i][j], R0[i][k], R0[i + 1][k], R0[i + 1][j]], m or "tint")
    for j in range(n): s.face([R0[-1][j], R0[-1][(j + 1) % n], top], "tint")
    s.outward(); q2 = Part(75); I = [q2.add([P(r, a, j, up * y) for j, a in enumerate(A)], ao) for r, y, ao in (((0.93, 0.005, 1), (0.66, H * 0.50, 0.85)) if q == 2 else ((0.96, 0.005, 1),))]; t = q2.add([(0, up * H * 0.66, 0)], 0.6)[0]
    for i in range(len(I) - 1):
        for j in range(n): q2.face([I[i][j], I[i][(j + 1) % n], I[i + 1][(j + 1) % n], I[i + 1][j]], "deep")
    for j in range(n): q2.face([I[-1][j], I[-1][(j + 1) % n], t], "deep")
    return [s, q2.outward().flip()]
def pearl_parts(q): return [ball(0.60, 14 if q == 2 else 8, "cream", rows=7 if q == 2 else 4)] + tf(dish(0.46, q, 0.06), None, (0, 0, -0.57))
def pearl_face(q): return [face(0.465, -0.585, n=20 if q == 2 else 12)]
def clam(q, nm):
    """a letter that is a pearl in a shell; the shell wants to shut. Stands on the floor"""
    E_ = lambda s: (0.44 * s, 0.52, -0.84); Hz = (0, 0, -1.12)
    top = shell_half(q, 0.66) + [ball(0.29, 9 if q == 2 else 6, "tint", rows=3 if q == 2 else 2, lo=-20).tf(t=(0.44 * s, 0.46, -0.72)) for s in (-1, 1)] + [p for s in (-1, 1) for p in tf(eye(0.235, q), Y(180 - 13 * s) @ X(-10), E_(s))]
    low = shell_half(q, 0.55, up=-1) + ([lathe([(0.60, -0.76), (0.64, -0.68), (0.56, -0.46)], 12, ["metal", "metal"]), rbox(0.7, 0.20, 0.22, 0.06, "metal").tf(t=(0, 0, 1.19))] if q == 2 else [lathe([(0.62, -0.76), (0.56, -0.46)], 6, "metal")])
    return Node(nm(), tf(low, None, (0, 0.76, 0)), kids=[Node(nm("lid"), tf(top, None, Hz), (0, 0.78, 1.12), kids=[Node(nm("eyelid-%d" % i), lid(0.262, q), tuple(A3(*E_(s)) + Hz)) for i, s in ((1, 1), (2, -1)) if q == 2]), Node(nm("pearl"), pearl_parts(q), (0, 1.00, -0.12), kids=[Node(nm("face"), pearl_face(q))])])
def pearl(q, nm): return Node(nm(), pearl_parts(q), kids=[Node(nm("face"), pearl_face(q))])

def drum(q, nm):
    """a round coral with a tight skin: who jumps on it bounces and plays a low tone"""
    n = 16 if q == 2 else 8
    b = lathe([(0.84, 0), (1.06, 0.10), (1.10, 0.30), (0.98, 0.52), (1.02, 0.60), (0.94, 0.66), (0.86, 0.58)], n, ["tint", "tint", "tint", "cream", "cream", "deep"], [0.45, 0.8, 1, 0.9, 1, 1, 0.7], 55) if q == 2 else lathe([(0.90, 0), (1.10, 0.28), (1.0, 0.62), (0.86, 0.58)], n, ["tint", "tint", "cream"], [0.5, 1, 1, 0.8], 55)
    knobs = [bead(0.10, "lamp", 5, (1.07 * S(rad(a)), 0.38, 1.07 * C(rad(a)))) for a in range(0, 360, 45)] if q == 2 else []
    return Node(nm(), [b] + knobs, kids=[Node(nm("skin"), [lathe([(0.89, 0), (0.60, 0.07), (0.56, 0.075), (0.50, 0.08), (0.46, 0.085), (0, 0.11)], n, ["tint2", "tint2", "tone", "tint2", "tint2"], [0.8, 1, 1, 1, 1, 1], 80)] if q == 2 else [lathe([(0.89, 0), (0, 0.11)], n, "tint2", [0.85, 1])], (0, 0.60, 0))])

BW, BH = 2.45, 3.15
def chime(q, nm):
    """a bough with five bells: they swing and ring when somebody runs through under it or throws light at it. Bell 1 (left, +x) = the lowest tone"""
    at = lambda x: BH - 0.52 * (x / BW) ** 4 - 0.12 * (x / BW) ** 2; P = [(BW + 0.25, -0.1, 0), (BW + 0.12, 1.1, 0), (BW, BH - 0.75, 0)] + [(x, at(x), 0.10 * S(x * 2)) for x in np.linspace(BW * 0.78, -BW * 0.78, 7 if q == 2 else 3)] + [(-BW, BH - 0.75, 0), (-BW - 0.12, 1.1, 0), (-BW - 0.25, -0.1, 0)]
    r = [0.19, 0.14, 0.13] + [0.12] * (len(P) - 6) + [0.13, 0.14, 0.19]; out = [tube(P, r, 7 if q == 2 else 4, "tint", soft=75, ao=0.92)] + [lathe([(0.52, -0.05), (0.40, 0.16), (0.16, 0.26)], 9 if q == 2 else 5, "tint", [0.5, 0.8, 0.9]).tf(t=((BW + 0.24) * s, 0, 0)) for s in (-1, 1)]; kids = []
    for i in range(5):
        x = (1.66, 0.83, 0, -0.83, -1.66)[i]; k = (1.32, 1.18, 1.04, 0.92, 0.80)[i]; d = -0.30 - 0.12 * k; m = 10 if q == 2 else 6
        b = lathe([(0.10, 0.02), (0.20, -0.08), (0.24, -0.34), (0.36, -0.52), (0.33, -0.54), (0, -0.44)] if q == 2 else [(0.10, 0.02), (0.22, -0.20), (0.36, -0.52), (0, -0.34)], m, ["tint2", "tint2", "tint2", "cream", "deep"] if q == 2 else ["tint2", "tint2", "deep"], [1, 1, 1, 1, 1, 0.6] if q == 2 else [1, 1, 1, 0.6], 60).tf(t=(0, d, 0), k=k)
        kids.append(Node(nm(str(i + 1)), [b, tube([(0, 0, 0), (0, d, 0)], 0.028, 3, "metal")] + ([bead(0.085 * k, "tone", 6, (0, d - 0.50 * k, 0))] if q == 2 else []), (x, at(x) - 0.02, 0.10 * S(x * 2) if q == 2 else 0)))
    return Node(nm(), out, kids=kids)

def horn(q, nm):
    """a curled shell to blow into: one holds both turquoise hoops, the bell at the far end (+z) opens. It calls the whale"""
    G = [(0, 1.12, -0.86), (0, 1.12, -0.45), (0, 1.12, -0.05)]; m = 13 if q == 2 else 6
    for i in range(m + 1): t = i / m; a = rad(-90 + 360 * t); R = 0.40 + 0.18 * t; G.append((0.30 * t, 1.52 + R * S(a), 0.18 + R * C(a)))
    G += [(0.30, 0.98, 0.75), (0.24, 1.08, 1.20)]; k = len(G); r = [0.055 + 0.235 * (i / (k - 1)) ** 1.25 for i in range(k)]; n = 9 if q == 2 else 5; s = Part(75); base = tube(G, r, n, "tint", soft=75)
    out = [base, lathe([(0.075, -0.05), (0.13, 0.0), (0.09, 0.04)], 8 if q == 2 else 5, "cream").tf(X(-90), (0, 1.12, -0.88))]
    if q == 2: out += [tf([ring(r[i] + 0.018, 0.030, "cream", 10, 4)], along(A3(*G[i + 1]) - A3(*G[i - 1])), G[i]) for i in (4, 7, 10, 13, 16)]
    out += [lathe([(0.62, 0), (0.60, 0.12), (0.26, 0.34), (0.15, 0.95)], 10 if q == 2 else 6, ["cream", "tint", "tint"], [0.6, 0.9, 0.9, 1]).tf(t=(0.06, 0, 0.10)), tube([(-0.27, 1.12, -0.52), (0.27, 1.12, -0.52)], 0.035, 5 if q == 2 else 3, "metal")]
    out += [tf(ring(0.135, 0.036, "use", 12 if q == 2 else 7, 5 if q == 2 else 3), Z(90), (0.40 * sg, 1.12, -0.52)) for sg in (-1, 1)]
    bell = [lathe([(0.27, -0.04), (0.33, 0.16), (0.52, 0.40), (0.66, 0.50), (0.62, 0.55), (0.40, 0.36), (0, 0.18)], 14, ["tint", "tint", "cream", "cream", "deep", "tone"], [0.9, 1, 1, 1, 1, 0.8, 0.7], 60) if q == 2 else lathe([(0.27, -0.04), (0.66, 0.50), (0, 0.2)], 8, ["tint", "tone"], [0.9, 1, 0.8], 60)]
    return Node(nm(), flatten(out), kids=[Node(nm("bell"), tf(bell, X(77)), (0.23, 1.10, 1.26))])

def flower(q):
    """a sea flower. Shapes: squeeze = it hides, open = it blooms wide"""
    out = [lathe([(0.95, -0.3), (1.0, 0.12), (0.84, 0.42), (0, 0.46)], (5, 7, 12)[q], ["tint", "tint", "deep"], [0.45, 0.8, 1, 0.7])]
    for R, m, h, t in ((0.70, (4, 5, 7)[q], 1.05, 34), (0.30, (1, 2, 4)[q], 1.30, 14)):
        for i in range(m):
            a = 2 * PI * i / m + R; way = lambda o, k: [(R + S(rad(o * u)) * h * k * u, 0.38 + h * k * u * C(rad(o * u * 0.8))) for u in np.linspace(0, 1, (1, 2, 3)[q] + 1)]; w = (0.17, 0.16, 0.13)[q]
            put = lambda P: [(r * C(a), y, r * S(a)) for r, y in P]; A, B_, Q = put(way(t, 1)), put(way(t * 1.75, 1.08)), put([(r * 0.86, y) for r, y in way(-14, 0.42)]); mk = lambda P: tube(P, list(np.linspace(w, w * 0.78, len(P))), (3, 3, 5)[q], "tint", up=(0.2, 1, 0.3)); T = mk(A); U1, U2 = mk(B_), mk(Q); tip = bead(w * 1.25, "lamp", 6) if q == 2 else lathe([(0, -w), (w * 1.1, 0), (0, w)], 3 if not q else 4, "lamp"); V = lambda P: A3(*P[-1]) + (0, 0.05, 0)
            t2 = tip.copy().tf(t=V(A)); o2, q2 = tip.copy().tf(t=V(B_)), tip.copy().tf(t=V(Q), k=0.9)
            if q == 2: T.O, T.Q, t2.O, t2.Q = U1.V, U2.V, o2.V, q2.V
            out += [T, t2]
    return out

# ==================================================================== small people
def fish(q):
    if not q: return [lathe([(0, -0.40), (0.15, 0.0), (0, 0.32)], 4, "tint", [0.8, 1, 1], 80).tf(X(90)).tf(k=(0.7, 1.1, 1))]
    b = lathe([(0, -0.30), (0.10, -0.20), (0.17, 0.02), (0.13, 0.20), (0, 0.32)] if q == 2 else [(0, -0.30), (0.17, 0.02), (0, 0.32)], 7 if q == 2 else 5, ["tint2", "tint", "tint", "tint"] if q == 2 else "tint", 1, 75).tf(X(90)).tf(k=(0.66, 1.05, 1)); t = Part(30); t.add([(0, 0, -0.22), (0.02, 0, -0.34), (-0.02, 0, -0.34), (0, 0.17, -0.48), (0, -0.17, -0.48)], [0.8, 1, 1, 1, 1])
    for f in ((0, 3, 1), (0, 1, 4), (0, 2, 3), (0, 4, 2), (1, 3, 2), (2, 4, 1)): t.face(f, "tint2")
    if q < 2: return [b, t.heal()]
    d = Part(30); d.add([(0, 0.15, 0.12), (0.016, 0.16, -0.06), (-0.016, 0.16, -0.06), (0, 0.30, -0.10)]); [d.face(f, "tint2") for f in ((0, 1, 3), (2, 0, 3), (1, 2, 3))]
    return [b, t.heal(), d.heal()] + [lathe([(0.042, 0), (0, 0.022)], 6, "dark").tf(Z(-90 * s), (0.098 * s, 0.05, 0.15)) for s in (-1, 1)]
def crab(q, nm):
    """a crab that lives in a cup: he lets it down when somebody comes"""
    f = q == 2; cup = [lathe([(0.52, 0.0), (0.57, 0.04), (0.50, 0.30), (0.42, 0.62), (0.28, 0.82), (0.20, 0.82), (0.18, 0.90), (0, 0.90)], 14, ["cream", "cream", "tint2", "tint2", "tint2", "tint2", "tint2"], 1, 55), tube([(0, 0.64, 0.38), (0, 0.66, 0.70), (0, 0.40, 0.80), (0, 0.20, 0.52)], 0.065, 6, "tint2")] if f else [lathe([(0.55, 0.0), (0.51, 0.24), (0.28, 0.84), (0, 0.88)], 8, ["cream", "tint2", "tint2"], 1, 55)]
    claw = lambda s: tf([ball(0.17, 8 if f else 5, "tint", (0.8, 0.7, 1.15), 4 if f else 2)] + ([lathe([(0.09, 0), (0.07, 0.12), (0, 0.24)], 6, "tint").tf(X(-90) @ Z(14), (0.05, 0.02, -0.10)), lathe([(0.06, 0), (0.05, 0.10), (0, 0.18)], 5, "tint2").tf(X(-90) @ Z(-24), (-0.08, 0.0, -0.10))] if f else []), Y(-22 * s), (0.44 * s, 0.17, -0.52))
    legs = [tube([(0.30 * s, 0.14, z), (0.62 * s, 0.24, z * 1.3), (0.78 * s, 0.0, z * 1.5)], [0.06, 0.055, 0.03], 4 if f else 3, "tint", (None, "tint")) for s in (-1, 1) for z in ((-0.16, 0.10, 0.34) if f else (-0.1, 0.3))]
    eyes = [p for s in (-1, 1) for p in [tube([(0.13 * s, 0.10, -0.38), (0.15 * s, 0.46, -0.56)], 0.045, 5 if f else 3, "tint2")] + tf(eye(0.13, q), Y(180), (0.15 * s, 0.53, -0.58))]
    return Node(nm(), [ball(0.40, 10 if f else 6, "tint", (1, 0.55, 1), 4 if f else 2).tf(t=(0, 0.22, -0.08))], kids=[Node(nm("legs"), legs)] * f + [Node(nm("front"), flatten([claw(1), claw(-1), eyes, [] if f else legs])), Node(nm("cup"), cup, (0, 0.18, 0.06))])

# ==================================================================== the round boat for two: slim = it sinks, blown up = it rises
KB = (1.75, 1.25, 1.95)
def boat(q, nm):
    f = q == 2; n = 20 if f else 10; T = lambda p, m, ao=1: lathe(p, n, m, ao, 60).tf(k=KB)
    top = [T([(0.93, -0.02), (1.0, 0.0), (1.0, 0.09), (0.94, 0.34), (0.82, 0.58), (0.70, 0.73), (0.71, 0.80), (0.66, 0.85), (0.60, 0.80), (0.56, 0.26), (0, 0.22)], ["cream", "cream", "tint", "tint", "tint", "cream", "cream", "cream", "dark", "dark"], [0.6, 0.9, 1, 1, 1, 1, 1, 1, 1, 0.8, 0.8])] if f else [T([(1.0, 0.0), (0.98, 0.15), (0.72, 0.76), (0.60, 0.80), (0, 0.24)], ["cream", "tint", "cream", "dark"], 1)]
    if f: top += [p for s in (-1, 1) for p in tf([lathe([(0.29, -0.10), (0.32, 0.02), (0.24, 0.25), (0, 0.27)], 10, "tint2"), rbox(0.52, 0.62, 0.14, 0.05, "tint2").tf(X(-10), (0, 0.42, -0.25))], None, (0.44 * s, 0.32, -0.12), 1.25)] + [rbox(1.5, 0.16, 0.22, 0.06, "cream").tf(X(20), (0, 0.98, 0.86)), tube([(0.44, 0.86, 0.95), (0.44, 1.13, 0.74)], 0.045, 5, "metal"), tube([(-0.44, 0.80, 0.78), (-0.44, 1.0, 0.74)], 0.085, 8, "metal", (None, "metal"))]
    lamp = lambda s: tf([lathe([(0.38, -0.30), (0.44, 0.0), (0.36, 0.05)], 12, "cream"), lathe([(0.37, 0.03), (0.30, 0.20), (0.15, 0.31), (0, 0.34)], 12, "lamp", 1, 80)] if f else [lathe([(0.42, -0.2), (0.38, 0.03), (0, 0.32)], 7, ["cream", "lamp"], 1, 60)], Y(20 * s) @ X(78), (0.92 * s, 0.62, 1.46)); stud = []
    for a, h in ([(a, 0.36) for a in (62, 96, 130, 230, 264, 298)] + [(a, 0.62) for a in (80, 113, 148, 180, 212, 247, 280)]) if f else [(a, 0.45) for a in (75, 120, 240, 285)]:
        r = math.sqrt(1 - (h / 0.98) ** 2) * 0.975; p = np.array([r * S(rad(a)) * KB[0], h * KB[1], r * C(rad(a)) * KB[2]]); d = p / np.array(KB) ** 2; d /= np.linalg.norm(d); u = np.cross(d, [0, 0.3, 1]); u /= np.linalg.norm(u); stud.append(lathe([(0.17, -0.08), (0.10, 0.22), (0, 0.38)] if f else [(0.18, -0.08), (0, 0.38)], 6 if f else 4, "cream", 1, 75).tf(np.stack([u, d, np.cross(u, d)], 1), p))
    low = [T([(1.0, -0.02), (1.0, -0.10), (0.93, -0.38), (0.74, -0.66), (0.46, -0.86), (0, -0.95)], ["use", "cream", "cream", "tint", "tint"], [1, 1, 0.95, 0.85, 0.75, 0.7]) if f else T([(1.0, -0.02), (0.98, -0.16), (0.70, -0.70), (0, -0.95)], ["use", "cream", "tint"], [1, 1, 0.85, 0.7])]
    if f: low += [tf([ring(0.21, 0.09, "tint", 12, 5).tf(X(90)), lathe([(0.17, 0.0), (0, 0.0)], 10, "dark").tf(X(90), (0, 0, 0.02))], X(8), (0, -0.52, 1.80))]
    fold = [lathe([(0.94, 0.0), (0.985, 0.125), (0.90, 0.25), (0.985, 0.375), (0.90, 0.5), (0.985, 0.625), (0.90, 0.75), (0.985, 0.875), (0.94, 1.0)] if f else [(0.94, 0), (0.98, 0.25), (0.90, 0.5), (0.98, 0.75), (0.94, 1)], n, "dark", 1, 40).tf(k=(KB[0], 1, KB[2]))]
    fin = lambda s: tf([paddle(0.95, 1.0, 0.08, ("tint2", "tint2"), q=q)], Z(0 if s > 0 else 180)); tail = [ring(0.80, 0.085, "tint", 16 if f else 9, 5 if f else 3).tf(X(90), (0, 0.1, -2.32))] + [tube([(0.55 * C(rad(a)), 0.1 + 0.4 * S(rad(a)), -1.72), (0.80 * C(rad(a)), 0.1 + 0.80 * S(rad(a)), -2.3)], 0.055, 4 if f else 3, "metal") for a in ((45, 135, 225, 315) if f else (0, 180))]
    prop = [lathe([(0, 0.20), (0.14, 0.10), (0.16, -0.12)], 7, "metal").tf(X(-90))] + [paddle(0.64, 0.44, 0.05, ("cream", "cream"), q=1).tf(Z(120 * i) @ X(28)) for i in range(3)]
    wheel = tf([ring(0.21, 0.034, "use", 14 if f else 8, 5 if f else 3), tube([(-0.2, 0, 0), (0.2, 0, 0)], 0.024, 4, "metal"), lathe([(0.07, -0.03), (0.06, 0.04), (0, 0.05)], 8 if f else 5, "metal")], X(-52)); pump = [tube([(0, 0, 0), (0, 0.36, 0)], 0.036, 5 if f else 3, "metal"), tube([(-0.21, 0.38, 0), (0.21, 0.38, 0)], 0.036, 6 if f else 3, "use", ("use", "use"))]
    glass = [lathe([(0.655, -0.06), (0.64, 0.24), (0.55, 0.62), (0.33, 0.94), (0, 1.06)], n, "glass", 1, 80).tf(k=KB).tf(k=(1, 1.12, 1))]
    if not f:   # from far: five drawings (low, fold, top, dome, fins)
        top += [stud, lamp(-1), lamp(1), tf(wheel, None, (0.44, 1.14, 0.73)), tf(pump, None, (-0.44, 0.96, 0.74))] + [tf([ball(0.47, 7, "tint", rows=2, lo=6)], Y(20 * s) @ Z(-15 * s) @ X(-38), (0.92 * s, 0.62, 1.46)) for s in (1, -1)]
        return Node(nm(), [], kids=[Node(nm("low"), flatten([low, tail, tf(prop, None, (0, 0.1, -2.32))])), Node(nm("fold"), fold, (0, -0.02, 0)), Node(nm("top"), flatten(top), (0, 0.98, 0), kids=[Node(nm("dome"), glass, (0, 1.0, 0))]), Node(nm("fin-1"), fin(1), (1.70, -0.10, 0.1)), Node(nm("fin-2"), fin(-1), (-1.70, -0.10, 0.1))])
    return Node(nm(), [], kids=[Node(nm("low"), flatten([low, tail]), kids=[Node(nm("prop"), flatten(prop), (0, 0.1, -2.32))]), Node(nm("fold"), fold, (0, -0.02, 0)), Node(nm("top"), flatten(top), (0, 0.98, 0), kids=[Node(nm("studs"), stud), Node(nm("lamps"), flatten([lamp(-1), lamp(1)])), Node(nm("wheel"), wheel, (0.44, 1.14, 0.73)), Node(nm("pump"), pump, (-0.44, 0.96, 0.74)), Node(nm("dome"), glass, (0, 1.0, 0))]
        + [Node(nm("lampsocket-%d" % i), [], (0.92 * s, 0.62, 1.46), kids=[Node(nm("lamplid-%d" % i), tf([ball(0.47, 10 if f else 7, "tint", rows=3 if f else 2, lo=6)], Z(-15 * s) @ X(-38)))]) for i, s in ((1, 1), (2, -1))]), Node(nm("fin-1"), fin(1), (1.70, -0.10, 0.1)), Node(nm("fin-2"), fin(-1), (-1.70, -0.10, 0.1))])
TURN["boat-lampsocket-1"], TURN["boat-lampsocket-2"] = 20, -20

# ==================================================================== the robot whale, a cousin of the van and the Nest. Looks and swims to +z, 26 m long, the deck is 3.1 m above his middle
HX = 4.9
def curve(xs, ys):
    xs, ys = np.array(xs, float), np.array(ys, float); q = np.linspace(xs[0], xs[-1], 400); v = np.interp(q, xs, ys); w = np.hanning(41); w /= w.sum(); v2 = np.convolve(np.pad(v, 20, "edge"), w, "valid"); return lambda z: float(np.interp(z, q, v2))
ZS = [-10, -8, -6, -3.5, -1, 1.5, 4.2]; _W = curve(ZS, [0.95, 1.5, 2.45, 3.6, 4.5, 4.85, HX]); _U = curve(ZS, [0.9, 1.25, 1.85, 2.45, 2.85, 3.0, 3.0]); _D = curve(ZS, [0.8, 1.2, 1.95, 2.75, 3.2, 3.4, 3.4]); _Y = curve([-10, -7, -4, 0, 4.2], [1.55, 0.85, 0.25, 0, 0])
def girth(z):
    if z <= 4.2: return _W(z), _U(z), _D(z), _Y(z)
    t = min(1.0, (z - 4.2) / 6.2); k = max(0.0, 1 - t ** 2.5) ** 0.5; return HX * k, 3.0 * k, 3.4 * k, 0.0
def cut(z, th): w, u, d, c = girth(z); s, q = S(rad(th)), C(rad(th)); e = 2 / 2.35; return np.array([w * math.copysign(abs(s) ** e, s), c + (u if q > 0 else d) * math.copysign(abs(q) ** e, q), z])
def inside(p): w, u, d, c = girth(p[2]); y = p[1] - c; return p[2] < 10.39 and w > 0 and (abs(p[0]) / w) ** 2.35 + (abs(y) / (u if y > 0 else d)) ** 2.35 < 1
def hit(yaw, pitch, lift=0.0):
    d = np.array([S(rad(yaw)) * C(rad(pitch)), S(rad(pitch)), C(rad(yaw)) * C(rad(pitch))]); a, b = 0.0, 9.0; c = np.array([0, 0, 4.2])
    for _ in range(40): m = (a + b) / 2; a, b = (m, b) if inside(c + d * m) else (a, m)
    return c + d * (a + lift)
def groove(a0, a1, mid, half, mat, na, lift):
    """a line on his skin, half = half its height in degrees: round in its cut, the ends run into the body"""
    s = Part(70); G = []
    for i in range(na + 1): a = a0 + (a1 - a0) * i / na; h = half * (1 - 0.75 * abs(2 * i / na - 1) ** 6); G.append(s.add([hit(a, mid(a) + h * b, l) for b, l in ((-1.5, -0.12), (-0.8, lift * 0.8), (0, lift), (0.8, lift * 0.8), (1.5, -0.12))]))
    for x, y in zip(G, G[1:]):
        for j in range(4): s.face([x[j], y[j], y[j + 1], x[j + 1]], mat)
    return s.outward()
def whale(q, nm):
    f = q == 2; zs = [-10, -8.2, -6, -3.5, -1.0, 1.6, 4.2] + [4.2 + 6.2 * t for t in (0.24, 0.45, 0.64, 0.80, 0.92, 0.975)] if f else [-10, -6, -1.5, 3.4, 7.2, 9.4]; th = [0, 18, 36, 54, 70, 78, 82.5, 96, 114, 134, 156, 180] if f else [0, 32, 62, 78, 84, 118, 180]; th += [360 - a for a in th[-2:0:-1]]; half = ["tint"] * 5 + ["lamp"] + ["belly"] * 5 if f else ["tint"] * 3 + ["lamp"] + ["belly"] * 2; M = half + half[::-1]
    s = Part(62); R = [s.add([cut(z, a) for a in th], [0.70 + 0.30 * sm(-3.2, -0.5, cut(z, a)[1]) for a in th]) for z in zs]; n = len(th)
    for i in range(len(R) - 1):
        for j in range(n): k = (j + 1) % n; s.face([R[i][j], R[i][k], R[i + 1][k], R[i + 1][j]], M[j])
    n0 = s.add([(0, 0, 10.4)])[0]
    for j in range(n): s.face([R[-1][j], R[-1][(j + 1) % n], n0], M[j])
    s.heal(); b = [s]; smile = lambda a: -21 + 15.5 * (abs(a) / 47) ** 2.2
    b += [groove(-47, 47, smile, 1.7 if f else 2.0, "lamp", 14 if f else 6, 0.10)] + ([lathe([(0.62, -0.05), (0.50, 0.07), (0, 0.13)], 12, "tint2", 1, 80).tf(Y(57 * sg) @ X(90 + 4), hit(57 * sg, -9, -0.03)) for sg in (-1, 1)] if f else []); eyes = []
    for sg in (-1, 1):
        p = hit(56 * sg, 11); d = np.array([S(rad(50 * sg)), 0.06, C(rad(50 * sg))]); at = p - d * 0.42; eyes.append((sg, at)); b += tf([ring(1.12, 0.21, "cream", 18 if f else 9, 6 if f else 4).tf(X(90), (0, 0, 0.22))], Y(50 * sg) @ X(-3), at)
        for i, z in enumerate((2.6, 0.4, -1.7, -3.7) if f else ()): r = 0.44 - 0.035 * i; b += tf([lathe([(r, -0.10), (r * 0.96, 0.07), (r * 0.74, 0.06), (r * 0.70, 0.0), (0, 0.02)], 11, ["cream", "cream", "cream", "lamp"], 1, 50)], Z(-sg * 72), cut(z, 64 * sg))
    if f: deck = [Part(50).loft([flat(rrect(*k, 3), y) for k, y in (((4.9, 6.4, 1.7), 2.2), ((5.5, 7.0, 2.0), 2.72), ((5.6, 7.1, 2.05), 2.98), ((5.4, 6.9, 1.95), 3.12))], ["dark", "tint2", "cream"], [0.6, 0.8, 1, 1], (None, "ground")).out().tf(t=(0, 0, -0.4))]
    else: deck = [Part(50).loft([flat(rrect(*k, 2), y) for k, y in (((5.2, 6.7, 1.8), 2.2), ((5.6, 7.1, 2.05), 3.0), ((5.4, 6.9, 1.95), 3.12))], ["tint2", "cream"], [0.7, 1, 1], (None, "ground")).out().tf(t=(0, 0, -0.4))]
    rail = [tube([(2.45 * sg, 3.75 if i not in (0, 5) else 3.1, z) for i, z in enumerate((2.0, 1.7, 0.4, -1.4, -2.7, -3.0))], 0.085, 5 if f else 3, "cream") for sg in (-1, 1)] + ([tube([(2.45 * sg, 3.05, z), (2.45 * sg, 3.75, z)], 0.07, 4, "metal") for sg in (-1, 1) for z in (0.4, -1.4)] if f else [])
    hold = [tube([(x - 0.42, 3.1, 2.25), (x - 0.42, 3.85, 2.35), (x - 0.25, 4.08, 2.38), (x + 0.25, 4.08, 2.38), (x + 0.42, 3.85, 2.35), (x + 0.42, 3.1, 2.25)], 0.085, 6 if f else 3, "use") for x in (-1.15, 1.15)]
    spout = tf([lathe([(0.82, -0.25), (0.86, 0.02), (0.74, 0.16), (0.52, 0.12), (0.46, -0.05), (0, -0.05)], 14, ["cream", "cream", "cream", "cream", "dark"])] if f else [lathe([(0.86, -0.2), (0.72, 0.14), (0, 0.0)], 7, ["cream", "dark"])], X(3), (0, 2.96, 4.7))
    tail1 = tube([(0, 0, 0.9), (0, 0.08, -0.6), (0, 0.45, -2.2), (0, 1.0, -3.6)], [0.98, 0.93, 0.72, 0.52], 12 if f else 7, "tint", soft=80, ao=0.95).tf(k=(1.0, 0.95, 1))
    P = np.array([(0, 0.9), (0.6, 0.72), (1.6, 0.25), (2.8, -0.55), (3.75, -2.1), (2.6, -1.85), (1.2, -1.55), (0, -0.85)] if f else [(0, 0.9), (1.6, 0.25), (3.75, -2.1), (1.2, -1.55), (0, -0.85)]); P = np.concatenate([P, (P[1:-1] * [-1, 1])[::-1]]); c = np.array([0, -0.6]); fl = lambda k, y: flat(c + (P - c) * k, y)
    fluke = Part(70).loft([fl(0.86, -0.19), fl(1, 0), fl(0.86, 0.19)], ["belly", "tint"], [0.8, 1, 1], ("belly", "tint")).out().warp(lambda p: A3(p[0], p[1] + 0.07 * p[0] ** 2, p[2])); fin = lambda s: [paddle(5.4, 2.6, 0.24, ("tint", "belly"), bend=-0.5, q=q).tf(Y(-24)).tf(k=(s, 1, 1))]
    return Node(nm(), flatten([b, deck, rail, hold, spout]), kids=[Node(nm("tail-1"), [tail1], (0, 1.5, -9.6), kids=[Node(nm("tail-2"), [fluke], (0, 1.05, -3.9))]), Node(nm("fin-1"), fin(1), (4.1, -1.7, 2.6)), Node(nm("fin-2"), fin(-1), (-4.1, -1.7, 2.6))]
        + [Node(nm("socket-%d" % i), [], tuple(p), kids=[Node(nm("eye-%d" % i), tf(eye(1.05, q)) if f else tf(eye(1.05, 1))), Node(nm("lid-%d" % i), tf([ball(1.15, 14 if f else 8, "tint", rows=4 if f else 2, lo=4)], X(-38)))]) for i, (sg, p) in ((1, eyes[1]), (2, eyes[0]))])
for s_ in ("", "far-"): TURN["whale-%ssocket-1" % s_] = 50; TURN["whale-%ssocket-2" % s_] = -50

def drop(q, nm):
    """a bowl of coral with a drop of the sea in it (radius 6.5). It hangs in the sky on its own light"""
    n = 28 if q == 2 else 14; b = lathe([(1.2, -4.9), (1.9, -4.5), (1.7, -4.2), (3.6, -3.6), (5.6, -2.2), (6.8, -0.5), (7.15, 0.35), (6.95, 0.62), (6.45, 0.1), (5.0, -1.4), (0, -2.2)] if q == 2 else [(1.6, -4.7), (3.8, -3.5), (6.7, -0.6), (7.15, 0.5), (6.4, 0.0), (0, -2.0)], n, ["metal", "metal", "tint", "tint", "tint", "cream", "cream", "cream", "ground", "ground"] if q == 2 else ["tint", "tint", "cream", "ground", "ground"], [0.5, 0.55, 0.6, 0.7, 0.9, 1, 1, 1, 0.9, 0.95, 1] if q == 2 else [0.5, 0.7, 1, 1, 0.9, 1], 60)
    b.warp(lambda p: p + A3(0, 0.30 * C(7 * math.atan2(p[2], p[0])) * sm(5.8, 7.0, math.hypot(p[0], p[2])), 0)); return Node(nm(), [b, ring(4.72, 0.13, "lamp", n, 4 if q == 2 else 3).tf(t=(0, -3.0, 0)), lathe([(1.25, -4.88), (0, -4.95)], 12 if q == 2 else 6, "lamp")], kids=[Node(nm("water"), [ball(6.5, 24 if q == 2 else 14, "glass", (1, 0.92, 1), 12 if q == 2 else 7, ao=[1] * (13 if q == 2 else 8))], (0, 3.0, 0))])

for nme, fn in (("note-pipe", note_pipe), ("jelly", jelly), ("clam", clam), ("pearl", pearl), ("drum", drum), ("chime", chime), ("horn", horn), ("crab", crab), ("boat", boat), ("whale", whale), ("drop", drop)): thing(nme, fn)
def calm(P):
    for p in P: p.O, p.Q = [tuple(v) for v in p.V], [tuple(v) for v in p.V]
    return P
add("flower", lambda q: calm(flatten(flower(q))), True); add("fish", fish, True)          # (scenery: many copies, they stand still)
thing("shy-flower", lambda q, nm: Node(nm(), flower(q)))                                    # (the one that hides from a hand: shapes squeeze and open)
