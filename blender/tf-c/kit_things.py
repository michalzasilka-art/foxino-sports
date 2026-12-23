"""Everything of the kit that is not a tile or the gate. q = 1 near, q = 0 far."""
from kit_lib import *
from kit_gate import look_front, turn_out, sign_box


def seg(a, q): return a if q else max(5, a // 2)


# ---------- the slide (half a pipe)
def slide_cut(q=1):
    n = 6 if q else 3; A = [(-0.6 - 1.1 * math.cos(rad(90 * i / n)), 1.1 - 1.1 * math.sin(rad(90 * i / n))) for i in range(n + 1)]
    L = ([(-1.25, -0.36), (-2.0, 0.62), (-2.0, 1.04), (-1.9, 1.16), (-1.83, 1.16)] if q else [(-1.25, -0.36), (-2.0, 0.62), (-1.87, 1.16)]) + A
    ML = (["dark", "colour", "shell", "shell", "glow"] if q else ["dark", "colour", "glow"]) + ["shell"] * n
    P = [(-0.55, -0.5)] + L + [(-x, y) for x, y in L[::-1]] + [(0.55, -0.5)]; M = ["dark"] + ML + ["shell"] + ML[::-1] + ["dark", "dark"]; assert len(P) == len(M), (len(P), len(M))
    ao = [0.7, 0.8] + [1] * (len(L) - 1 - len(A)) + [1 - 0.22 * math.sin(math.pi * 0.5 * i / n) for i in range(n + 1)]; return P, M, ao + ao[::-1]


# how deep the channel lies after the part t (0..1) of a piece. flat; down = soft at both ends (1.3 m, steepest in the middle, 26 degrees); top, slope, bottom = one long slide: soft in, straight with 18 degrees, soft out
FALL = {"flat": lambda t: 0.0, "down": lambda t: 1.3 * t * t * (3 - 2 * t), "top": lambda t: 0.65 * t * t, "slope": lambda t: 1.3 * t, "bottom": lambda t: 0.65 * t * (2 - t)}
CUTS = {"flat": (1, 1), "slope": (1, 1), "down": (8, 4), "top": (5, 2), "bottom": (5, 2)}


def slide(fall="flat", side=0, q=1):
    """bottom of the channel = top of the tile (y 0); comes in at z -2, goes to +z. side = +1 / -1: a quarter circle of 4 m radius, out at (side * 4, 0, 2)"""
    P, M, A = slide_cut(q); f = FALL[fall]
    if not side: n = CUTS[fall][1 - q]; g = lambda k: (lambda x, y: (x, y - f(k), -2 + 4 * k))
    else: n = 9 if q else 4; g = lambda k: (lambda x, y, a=math.pi / 2 * k: (side * 4 - (side * 4 - x) * math.cos(a), y - f(k), -2 + (4 - side * x) * math.sin(a)))
    return sweep(P, M, [g(i / n) for i in range(n + 1)], ao=A, soft=45)


def slide_line(fall="flat", side=0):
    """a line of light on the bottom of the slide, runs with those who slide"""
    f = FALL[fall]
    if not side: n = CUTS[fall][0]; C = [((0, -f(k / n), -2 + 4 * k / n), (1, 0, 0)) for k in range(n + 1)]
    else: C = [((side * 4 - side * 4 * math.cos(a), -f(a / math.pi * 2), -2 + 4 * math.sin(a)), (math.cos(a), 0, -side * math.sin(a))) for a in [math.pi / 2 * i / 9 for i in range(10)]]
    s = Part(); u = 0.0; R = [s.add([np.array(c) + np.array(d) * k + (0, 0.016, 0) for k in (-0.09, 0.09)]) for c, d in C]
    for i in range(len(C) - 1):
        v = u + math.dist(C[i][0], C[i + 1][0]); f_ = [R[i][0], R[i][1], R[i + 1][1], R[i + 1][0]]; t = [(u, 0), (u, 1), (v, 1), (v, 0)]; P = np.array([s.V[j] for j in f_]); s.face(f_ if newell(P)[1] > 0 else f_[::-1], "glow", t if newell(P)[1] > 0 else t[::-1]); u = v
    return s


# ---------- railing (along x, y 0 = floor)
RH = 0.95


def post(x, z=0.0, q=1):
    return lathe([(0, 0), (0.13, 0), (0.12, 0.05), (0.055, 0.09), (0.05, RH - 0.05)] if q else [(0.06, 0), (0.05, RH - 0.05)], 8 if q else 4, ["dark", "metal", "metal", "metal"] if q else ["metal"], [0.7, 0.7, 0.9, 0.8, 1] if q else 1.0).tf(t=(x, 0, z))


def rail(l, q=1):
    n = 8 if q else 4; P = [post(-l / 2 + 0.5 + i, q=q) for i in range(int(l))] if l >= 1 else []; P.append(tube([(-l / 2, RH, 0), (l / 2, RH, 0)], 0.075, n, "shell", ("shell", "shell"), turn=22.5 if q else 45))
    P.append(tube([(-l / 2, 0.52, 0), (l / 2, 0.52, 0)], 0.032, 6, "colour", ("colour", "colour")) if q else tube([(-l / 2, 0.52, 0), (l / 2, 0.52, 0)], 0.045, 3, "colour"))
    return P


def rail_bend(q=1):
    k = 6 if q else 2; arc = lambda y: [(0.5 - 0.5 * math.sin(rad(90 * i / k)), y, 0.5 - 0.5 * math.cos(rad(90 * i / k))) for i in range(k + 1)]; a = arc(0)[k // 2]
    D = ((-1, 0, 0), (0, 0, 1)); return [tube(arc(RH), 0.075, 8 if q else 4, "shell", ("shell", "shell"), turn=22.5 if q else 45, dirs=D), post(a[0], a[2], q)] + [tube(arc(0.52), 0.032, 6, "colour", ("colour", "colour"), dirs=D) if q else tube(arc(0.52), 0.045, 3, "colour", dirs=D)]


def rail_end(q=1):
    k = 5 if q else 2; A = [(0.12 + 0.3 * math.sin(rad(90 * i / k)), RH - 0.3 + 0.3 * math.cos(rad(90 * i / k)), 0) for i in range(k + 1)]
    s = [tube([(0, RH, 0)] + A + [(0.42, 0.05 if q else 0.0, 0)], 0.075, 8 if q else 4, "shell", ("shell", "shell"), up=(0, 0, 1), turn=22.5 if q else 45, dirs=((1, 0, 0), (0, -1, 0)))]
    if q: s += [lathe([(0, 0), (0.15, 0), (0.14, 0.05), (0.08, 0.08)], 8, ["dark", "metal", "metal"], [0.7, 0.7, 0.9, 1]).tf(t=(0.42, 0, 0)), tube([(0, 0.52, 0), (0.38, 0.52, 0)], 0.032, 6, "colour", ("colour", None))]
    else: s.append(tube([(0, 0.52, 0), (0.38, 0.52, 0)], 0.045, 3, "colour"))
    return s


# ---------- pipes (thickness 0.5, middle line in y 0, along z)
PR = 0.25


def flange(z, d, q=1, cap=True):
    """collar at a joint: d = direction to the outside"""
    n = 12 if q else 6; return lathe([(PR - 0.01, 0.10), (0.325, 0.09), (0.325, 0.0)] + ([(0, 0.0)] if cap else []), n, ["metal", "metal"] + (["dark"] if cap else []), [0.8, 1, 1, 0.8][: 4 if cap else 3]).tf(rot("x", 90 * -d)).tf(t=(0, 0, z))


def pipe(l, q=1):
    if not q: return [tube([(0, 0, -l / 2), (0, 0, l / 2)], PR + 0.01, 6, "shell", ("dark", "dark"))]
    return [tube([(0, 0, -l / 2 + 0.08), (0, 0, l / 2 - 0.08)], PR, 12, "shell"), flange(-l / 2, -1), flange(l / 2, 1)]


def pipe_bend(q=1):
    k = 5 if q else 2; A = [(0.5 - 0.5 * math.cos(rad(90 * i / k)), 0, -0.5 + 0.5 * math.sin(rad(90 * i / k))) for i in range(k + 1)]; s = [tube(A, PR if q else PR + 0.01, 12 if q else 6, "shell", (None, None) if q else ("dark", "dark"), dirs=((0, 0, 1), (1, 0, 0)))]
    return s + ([flange(-0.5, -1), flange(0, 1).tf(rot("y", 90)).tf(t=(0.5, 0, 0))] if q else [])


def pipe_end(q=1):
    n = 12 if q else 6; d = lathe([(PR, 0.0), (PR + 0.05, 0.02), (PR + 0.05, 0.14), (0.2, 0.28), (0, 0.32)] if q else [(PR, 0), (PR, 0.15), (0, 0.32)], n, ["metal", "colour", "colour", "colour"] if q else ["colour", "colour"], 1.0, 60, start=90).tf(rot("x", 90)).tf(t=(0, 0, -0.32))
    return [p.tf(t=(0, 0, 0.5)) for p in [d, tube([(0, 0, -0.5), (0, 0, -0.32)], PR, n, "shell")] + ([flange(-0.5, -1)] if q else [])]      # (pivot = the joint)


def pipe_mouth(q=1):
    n = 14 if q else 6; s = lathe([(PR, 0.0), (PR, 0.45), (0.36, 0.72), (0.42, 0.90), (0.42, 1.0), (0.36, 1.0), (0.28, 0.74), (0.2, 0.55), (0, 0.55)] if q else [(PR, 0), (PR, 0.5), (0.42, 1.0), (0.34, 1.0), (0, 0.6)], n, ["shell", "shell", "colour", "colour", "glow", "dark", "dark", "dark"] if q else ["shell", "colour", "glow", "dark"], [1, 1, 1, 1, 1, 0.9, 0.6, 0.4, 0.3] if q else 1.0, 60, start=90).tf(rot("x", 90)).tf(t=(0, 0, -0.5)).heal()
    return [s] + ([flange(-0.5, -1)] if q else [])


def ring(r, t, n, m, mat, ao=1.0):
    """a ring round y"""
    s = Part(80); R = [s.add([((r + t * math.cos(rad(360 * j / m))) * math.cos(a), t * math.sin(rad(360 * j / m)), (r + t * math.cos(rad(360 * j / m))) * math.sin(a)) for j in range(m)], ao) for a in [2 * math.pi * i / n for i in range(n)]]
    u = 0
    for i in range(n): 
        a, b = R[i], R[(i + 1) % n]; v = u + 2 * math.pi * r / n
        for j in range(m): k = (j + 1) % m; s.face([a[j], a[k], b[k], b[j]], mat, [(u, j / m), (u, (j + 1) / m), (v, (j + 1) / m), (v, j / m)] if mat == "glow" else None)
        u = v
    return s.heal()


def pipe_valve(q=1):
    b = [lathe([(0.0, -0.30), (0.26, -0.27), (0.34, -0.12), (0.34, 0.12), (0.26, 0.27), (0.12, 0.34), (0.08, 0.36), (0.07, 0.52)], 12, ["dark"] * 5 + ["metal", "metal"], [0.7, 0.8, 1, 1, 1, 1, 0.8, 1], 60)] if q else [lathe([(0.0, -0.32), (0.34, -0.12), (0.34, 0.12), (0, 0.36)], 6, "dark")]
    w = [ring(0.30, 0.05, 14 if q else 7, 6 if q else 3, "colour")] + [tube([(0.03 * math.cos(a), 0, 0.03 * math.sin(a)), (0.29 * math.cos(a), 0, 0.29 * math.sin(a))], 0.032, 5 if q else 3, "colour") for a in (0.5, 0.5 + 2.094, 0.5 + 4.189)] + ([lathe([(0.09, -0.05), (0.09, 0.04), (0.05, 0.07), (0, 0.075)], 8, "metal", 1.0, 60)] if q else [])
    return pipe(1, q) + b, w


# ---------- things to use
def button(q=1):
    n = 20 if q else 8
    base = lathe([(0, 0), (0.80, 0.0), (0.80, 0.08), (0.74, 0.14), (0.68, 0.14), (0.60, 0.12), (0.58, 0.03), (0, 0.03)] if q else [(0, 0), (0.8, 0), (0.75, 0.14), (0.6, 0.12), (0, 0.03)], n, ["dark", "shell", "shell", "dark", "glow", "dark", "dark"] if q else ["dark", "shell", "glow", "dark"], [0.7, 0.7, 1, 1, 1, 0.8, 0.5, 0.5] if q else 1.0, 60)
    base = [base]
    cap = lathe([(0.55, -0.16), (0.55, 0.08), (0.50, 0.15), (0.38, 0.19), (0.0, 0.21)] if q else [(0.55, -0.16), (0.5, 0.15), (0, 0.21)], n, "colour", [0.6, 1, 1, 1, 1] if q else 1.0, 60); return base, [cap]


def star(r, r2, y, n=5):
    s = Part(); I = s.add([((r if i % 2 == 0 else r2) * math.sin(math.pi * i / n), y, -(r if i % 2 == 0 else r2) * math.cos(math.pi * i / n)) for i in range(2 * n)]); s.cap(I, "glow"); I, m, t = s.F[0]
    if newell(np.array([s.V[i] for i in I]))[1] < 0: s.F[0] = (I[::-1], m, t)
    return s


def lever(q=1):
    O = lambda i: rrect(0.62, 0.86, 0.22, 3 if q else 1, i); b = Part(60).loft([flat(O(0), 0), flat(O(0), 0.10), flat(O(0.05), 0.15), flat(O(0.10), 0.15), flat(O(0.13), 0.13)], ["metal", "metal", "shell", "glow"], [0.7, 1, 1, 1, 1], ("dark", "shell")).out()
    h = Part(70); half = [(0.30 * math.cos(rad(a)), 0.10 + 0.24 * math.sin(rad(a))) for a in range(0, 181, 30 if q else 60)]; I = h.add([(-0.13, y, z) for z, y in half], 0.9); J = h.add([(0.13, y, z) for z, y in half], 0.9); h.strip(I, J, "dark", False); h.cap(I, "shell"); h.cap(J, "shell"); h.heal()
    arm = [tube([(0, 0.05, 0), (0, 0.86, 0)], [0.06, 0.05], 8 if q else 4, "metal"), lathe([(0, 0.78), (0.11, 0.82), (0.16, 0.93), (0.11, 1.04), (0, 1.08)], 10 if q else 5, "colour", 1.0, 80)]
    return [b, h], arm


def wheel(q=1):
    n = 18 if q else 8; st = [lathe([(0, 0), (0.34, 0), (0.34, 0.07), (0.27, 0.13), (0.12, 0.18), (0.09, 0.62), (0.14, 0.72)], 12 if q else 6, ["dark", "metal", "metal", "shell", "shell", "shell"], [0.7, 0.7, 1, 1, 0.9, 1, 1], 60), lathe([(0.0, -0.24), (0.15, -0.22), (0.20, -0.12), (0.20, 0.13), (0.14, 0.17)], 12 if q else 6, ["shell", "shell", "shell", "dark"], 1.0, 60).tf(rot("x", 90)).tf(rot("y", 180)).tf(t=(0, 0.86, 0.10))]
    w = [ring(0.52, 0.065, n, 7 if q else 3, "colour").tf(rot("x", 90)), lathe([(0.15, 0.06), (0.15, -0.05), (0.10, -0.09), (0, -0.10)], 10 if q else 5, ["metal", "metal", "metal"], 1.0, 60).tf(rot("x", 90))]
    for k in range(3): a = rad(90 + 120 * k); w.append(tube([(0.10 * math.cos(a), 0.10 * math.sin(a), 0), (0.50 * math.cos(a), 0.50 * math.sin(a), 0)], 0.045, 6 if q else 3, "metal"))
    if q: w += [lathe([(0.0, 0.10), (0.06, 0.09), (0.085, 0.0), (0.06, -0.09), (0, -0.10)], 8, "shell", 1.0, 80).tf(rot("x", 90)).tf(t=(0.52 * math.cos(rad(a)), 0.52 * math.sin(rad(a)), -0.07)) for a in (90, 210, 330)]
    return st, w


def handle(q=1):
    n = 14 if q else 7; b = lathe([(0, 0), (0.40, 0), (0.40, 0.06), (0.33, 0.12), (0.0, 0.14)], n, ["dark", "metal", "shell", "shell"], [0.7, 0.7, 1, 1, 1], 60)
    H = [(0.30 * math.cos(rad(a)), 0.34 + 0.30 * math.sin(rad(a)), 0) for a in range(0, 181, 20 if q else 45)]; g = tube([(0.30, 0.10, 0)] + H + [(-0.30, 0.10, 0)], 0.07, 8 if q else 4, "glow", up=(0, 0, 1))
    c = [lathe([(0.13, 0.08), (0.13, 0.24), (0.075, 0.27)], 8, "dark", [0.7, 1, 1]).tf(t=(x, 0, 0)) for x in (-0.30, 0.30)] if q else []
    return [b, uv_tube(g, 8 if q else 4)] + c


def uv_tube(s, n):
    """glow along a bar: u = metres along it"""
    k = 0; u = 0.0; F = []
    for I, m, t in s.F:
        P = np.array([s.V[i] for i in I]); F.append((I, m, None))
    rows = len(s.V) // n; L = [0.0]
    for r in range(1, rows): L.append(L[-1] + float(np.linalg.norm(np.mean(s.V[r * n:(r + 1) * n], 0) - np.mean(s.V[(r - 1) * n:r * n], 0))))
    s.F = [(I, m, [(L[i // n], (i % n) / n) for i in I]) for I, m, t in F]; return s


def spring(q=1):
    n = 18 if q else 8; base = lathe([(0, 0), (0.68, 0), (0.68, 0.07), (0.60, 0.13), (0.50, 0.13), (0.46, 0.09), (0, 0.09)], n, ["dark", "metal", "shell", "shell", "dark", "dark"], [0.7, 0.7, 1, 1, 0.8, 0.6, 0.6], 60)
    turns, k = 2.5, (10 if q else 6); m = int(turns * k); H = [(0.40 * math.cos(2 * math.pi * i / k), 0.03 + 0.50 * i / m, 0.40 * math.sin(2 * math.pi * i / k)) for i in range(m + 1)]; coil = tube(H, 0.055, 5 if q else 3, "metal", ("metal", "metal"))
    top = lathe([(0.0, -0.05), (0.50, -0.05), (0.62, 0.0), (0.62, 0.05), (0.54, 0.10), (0.44, 0.09), (0.40, 0.11), (0, 0.13)], n, ["dark", "dark", "colour", "colour", "glow", "colour", "colour"], [0.6, 0.6, 1, 1, 1, 1, 1, 1], 60); return [base], [coil], [top]


def lamp(q=1):
    n = 14 if q else 7; return [lathe([(0.0, 0.30), (0.05, 0.29), (0.06, 0.22), (0.22, 0.17), (0.33, 0.04), (0.35, -0.03), (0.30, -0.06)] if q else [(0, 0.26), (0.34, 0.0)], n, ["colour", "colour", "shell", "shell", "metal", "metal"] if q else ["shell"], 1.0, 60),
                                 lathe([(0.30, -0.06), (0.295, -0.18), (0.20, -0.33), (0.09, -0.39), (0, -0.40)] if q else [(0.34, 0.0), (0.24, -0.28), (0, -0.40)], n, "glow", 1.0, 80)] + ([ring(0.45, 0.028, 18, 5, "metal")] + [tube([(0.32 * math.cos(a), 0.0, 0.32 * math.sin(a)), (0.45 * math.cos(a), 0.0, 0.45 * math.sin(a))], 0.022, 4, "metal") for a in (0.5, 0.5 + 2.094, 0.5 + 4.189)] if q else [])


def sign_post(q=1):
    p = lathe([(0, 0), (0.24, 0), (0.24, 0.05), (0.16, 0.10), (0.06, 0.13), (0.05, 1.0)] if q else [(0.22, 0), (0.06, 0.12), (0.05, 1.0)], 10 if q else 5, ["dark", "metal", "metal", "shell", "shell"] if q else ["metal", "shell"], [0.7, 0.7, 1, 1, 0.8, 1] if q else 1.0); P, F = [p], []
    s, f, b = sign_box(1.1, 0.68, 0.18, 2 if q else 1, 0.07, bev=0.03)
    for x in (s, f, b): x.tf(t=(0, 1.28, 0))
    P.append(s); F += [f, b]
    return P, F


def nut(q=1):
    """for collecting: a hexagon nut standing up, turns about y; the line of light is in its hole"""
    s = Part(40); R = lambda r, z, o=0: [(r * math.cos(rad(60 * i + 30 + o)), r * math.sin(rad(60 * i + 30 + o)), z) for i in range(6)]
    if q: s.loft([R(0.15, -0.07), R(0.22, -0.08), R(0.28, -0.04), R(0.28, 0.04), R(0.22, 0.08), R(0.15, 0.07)], ["glow", "metal", "metal", "metal", "glow"]); s.strip(range(30, 36), range(0, 6), "metal")
    else: s.loft([R(0.15, -0.07), R(0.28, -0.05), R(0.28, 0.05), R(0.15, 0.07)], ["glow", "metal", "glow"]); s.strip(range(18, 24), range(0, 6), "metal")
    return [s.heal()]


def cage(q=1):
    """bubble for a lost Bip (0.5 m high, stands on y 0.16); middle of the bubble at y 0.62"""
    n = 14 if q else 7; C = 0.62; r = 0.50
    base = lathe([(0.0, 0.0), (0.26, 0.0), (0.36, 0.05), (0.40, 0.14), (0.34, 0.19), (0.29, 0.17), (0, 0.17)], n, ["dark", "dark", "colour", "metal", "glow", "dark"], [0.5, 0.6, 0.9, 1, 1, 0.8, 0.8], 60)
    top = lathe([(0.16, C + 0.46), (0.17, C + 0.52), (0.10, C + 0.60), (0.0, C + 0.61)], seg(10, q), "colour", 1.0, 60); ribs = []
    for a in (30, 150, 270): ribs.append(tube([np.array((math.cos(rad(a)) * (r + 0.02) * math.cos(rad(t)), C + (r + 0.02) * math.sin(rad(t)), math.sin(rad(a)) * (r + 0.02) * math.cos(rad(t)))) for t in ([-62, -38, -14, 10, 34, 58, 72] if q else [-60, 0, 70])], 0.028, 5 if q else 3, "metal"))
    hook = [ring(0.09, 0.025, 10, 5, "metal").tf(rot("x", 90)).tf(t=(0, C + 0.68, 0))] if q else []
    m = 5 if q else 3; b = lathe([(r * math.cos(rad(t)), C + r * math.sin(rad(t))) if abs(t) < 89 else (0, C + r * (1 if t > 0 else -1)) for t in [-90 + 180 * i / (2 * m) for i in range(2 * m + 1)]], 16 if q else 8, "glow", 1.0, 80); V = np.array(b.V)
    b.F = [(I, mt, [((math.atan2(b.V[i][2], b.V[i][0]) / (2 * math.pi)) % 1.0, (b.V[i][1] - C + r) / (2 * r)) for i in I]) for I, mt, t in b.F]
    return [base, top] + ribs + hook, [b]
