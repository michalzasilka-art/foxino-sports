"""the reef: scenery without moving parts. Every copy gets its own tint (coral, warm yellow, violet, deep green), the sand on it is the ground of the planet"""
from ocean_lib import *

def terrace(q, rx, rz, h, k, seed):
    """a hill of the reef in round steps that swell out like cushions; a line of light glows in the neck of every step; sand lies on top, one can stand on it"""
    n = (7, 11, 20)[q]; R = []; g = h / k
    for i in range(k):
        y = i * g * (1 + 0.10 * S(seed + 2 * i) * (0 < i)); y1 = (i + 1) * g * (1 + 0.10 * S(seed + 2 * i + 2) * (i + 1 < k)); u = y1 - y; sh = A3(0.35 * S(seed * 2.1 + i * 1.9), 0.35 * C(seed * 1.3 + i * 2.3)) * i * 0.6; w = 0.13 * rx * i + 0.10 * (i % 2)
        P = blob(rx, rz, n, seed + i * 0.35, 0.16, 0.3 * seed) + sh; o = lambda d: ins(P, d + w); b = y - (0.9 if not i else 0.02)
        if q == 2: R += [(o(1.00), b, "tint", 0.42), (o(0.92), y + 0.16, "lamp", 0.6), (o(0.84), y + 0.30, "tint", 0.62), (o(0.22), y + 0.40 * u, "tint", 0.80), (o(0.0), y + 0.66 * u, "tint", 0.95), (o(0.12), y + 0.88 * u, "tint", 1), (o(0.52), y1, "ground", 1)]
        elif q == 1: R += [(o(0.95), b, "tint", 0.46), (o(0.55), y + 0.26, "tint", 0.66), (o(0.0), y + 0.62 * u, "tint", 0.94), (o(0.42), y1, "ground", 1)]
        else: R += [(o(0.62), b, "tint", 0.5), (o(0.0), y + 0.72 * u, "tint", 0.95), (o(0.35), y1, "ground", 1)] if not i else [(o(0.45), b, "tint", 0.6), (o(0.12), y1, "ground", 1)]
    return [slab(R, "ground", 62)]

def pipe(r, h, q):
    if q == 2: p, a = rows([((r * 0.96, -0.4), 0.45), ((r * 0.80, h * 0.45), 0.8), ((r * 0.86, h - r), 0.95), ((r * 1.30, h - 0.16 * r), 1), ((r * 1.34, h + 0.06 * r), 1), ((r * 1.10, h + 0.10 * r), 1), ((r * 0.80, h - 0.6 * r), 0.7), ((0, h - 0.7 * r), 0.6)]); return lathe(p, 10, ["tint", "tint", "tint", "tint", "cream", "lamp", "deep"], a, 60)
    if q == 1: return lathe([(r * 0.90, -0.4), (r * 0.84, h - r), (r * 1.34, h), (0, h - 0.4 * r)], 6, ["tint", "tint", "lamp"], [0.5, 0.95, 1, 0.8], 60)
    return lathe([(r * 0.95, -0.4), (r * 1.2, h), (0, h - 0.4 * r)], 5, ["tint", "lamp"], [0.5, 1, 0.8], 60)
def pipes(q, seed):
    B = [(0, 0, 0.55, 5.2), (0.98, 0.35, 0.42, 3.9), (-0.92, 0.45, 0.46, 3.2), (0.35, -0.90, 0.36, 2.5), (-0.60, -0.80, 0.30, 1.7)][:(3, 5, 5)[q]]; T = Y(70 * seed)
    return [p for i, (x, z, r, h) in enumerate(B) for p in tf(pipe(r, h * (1 + 0.14 * S(i * 2.1 + seed * 1.9)), q), T @ X(5 * z) @ Z(-5 * x), T @ A3(x, 0, z))]

def table(q, seed, k):
    n = (7, 9, 16)[q]; H = 1.35 * k + 0.35; out = [lathe([(0.70, -0.4), (0.40, 0.7), (0.34, H - 0.2)], (4, 5, 8)[q], "tint", [0.42, 0.6, 0.75], 70)]
    for i in range(k):
        R = (2.6, 2.05, 1.45)[i + (3 - k)] * (1 + 0.1 * S(seed + i)); y = 1.4 + 1.35 * i; P = blob(R, R * 0.92, n, seed + i, 0.10); t = (0.42 * S(seed * 2 + i * 2.4), 0, 0.42 * C(seed + i * 2.4))
        r = [(ins(P, R * 0.72), y - 0.46, "tint", 0.5), (ins(P, 0.10), y - 0.12, "cream", 0.85), (P, y, "tint", 1), (ins(P, 0.12), y + 0.16, "tint", 1)] if q == 2 else [(ins(P, R * 0.70), y - 0.42, "tint", 0.55), (P, y, "tint", 1)] if q else [(P, y, "tint", 0.8)]
        if q: out.append(slab(r, "tint", 60, "tint" if q == 2 else None).tf(t=t))
        else: out.append(lathe([(0.3, y - 0.4), (R * 0.97, y), (0, y + 0.1)], n, "tint", [0.5, 1, 1], 60).tf(t=t))
    return out

def fan(q):
    A = [(-64, 2.7), (-43, 3.4), (-21, 3.9), (0, 4.2), (21, 3.9), (43, 3.4), (64, 2.7)]; A = A if q else A[::2] + []; m, s = ((3, 2), (3, 3), (5, 5))[q]; out = [lathe([(0.7, -0.3), (0.46, 0.35), (0, 0.62)], (5, 6, 10)[q], "tint", [0.45, 0.7, 0.9])]
    for a, h in A:
        p = lambda u: (S(rad(a * (0.55 + 0.45 * u))) * h * u, 0.35 + C(rad(a * (0.55 + 0.45 * u))) * h * u, 0.18 * S(u * 3) + 0.0003 * a); w = np.linspace(1, 0.55, s + 1) * (0.17 if q == 2 else 0.19 if q else 0.24); out.append(tube([p(u) for u in np.linspace(0.02, 1, s + 1)], list(w), m, "tint", (None, "tint") if q < 2 else (None, None), ao=0.95))
        if q == 2: out.append(bead(0.19, "lamp", 6, p(1.02)))
        elif q == 1: out.append(lathe([(0, -0.18), (0.17, 0), (0, 0.18)], 4, "lamp").tf(t=p(1.02)))
    for u in (0.46, 0.74) if q else (0.66,): out.append(tube([(S(rad(a)) * 3.75 * u * (1 - 0.05 * abs(a) / 60), 0.35 + C(rad(a)) * 3.85 * u, 0.135) for a in np.linspace(-58, 58, (4, 6, 9)[q])], 0.085 if q == 2 else 0.11, 3 if q < 2 else 4, "tint", ao=0.8))
    return out

def dome(q):
    if q == 2: P = [(1.86, -0.3), (1.95, 0.25), (1.84, 0.70), (1.74, 0.72), (1.60, 1.10), (1.48, 1.09), (1.18, 1.45), (1.05, 1.42), (0.62, 1.69), (0.48, 1.65), (0, 1.76)]; return [lathe(P, 18, ["tint", "tint", "lamp", "tint", "tint", "tint", "tint", "tint", "tint", "tint"], [0.45, 0.8, 1, 0.55, 1, 0.55, 1, 0.55, 1, 0.55, 1], 45)]
    if q: return [lathe([(1.88, -0.3), (1.90, 0.60), (1.72, 0.74), (1.16, 1.44), (0, 1.76)], 10, ["tint", "lamp", "tint", "tint"], [0.5, 0.95, 0.75, 0.9, 1], 60)]
    return [lathe([(1.9, -0.3), (1.80, 0.70), (0, 1.76)], 7, "tint", [0.5, 0.85, 1], 70)]

def kelp(q, seed=0):
    """a tall plant: stems that lean and swing, leaves on both sides, small floats of light"""
    out = [lathe([(0.75, -0.25), (0.55, 0.16), (0, 0.24)], (5, 6, 9)[q], "tint", [0.4, 0.6, 0.7])]
    for i, (x, z, h) in enumerate([(0, 0, 6.4), (0.42, 0.28, 5.0), (-0.40, 0.30, 4.1), (0.05, -0.45, 3.0)][:(3, 4, 4)[q]]):
        a = seed + i * 1.7; p = lambda u: A3(x * (1 + u) + 0.42 * u * S(3.4 * u + a), h * u, z * (1 + u) + 0.34 * u * C(3.0 * u + a)); s = (3, 4, 7)[q]; U = np.linspace(0, 1, s + 1)
        out.append(tube([p(u) for u in U], list(0.105 * (1 - 0.6 * U) * (1 if q == 2 else 1.4)), 5 if q == 2 else 3, "tint", ao=0.62))
        for j in range((3, 5, 7)[q] - (i > 1)):
            u = 0.14 + 0.84 * (j + 0.5) / ((3, 5, 7)[q] - (i > 1)); L_ = (1.75 if q == 2 else 1.95) * (1 - 0.42 * u) * (h / 6.4) ** 0.4; w = 0.33 if q == 2 else 0.40; b = a * 57 + j * 137.5
            
            if q == 2:   # a round leaf with a fold along its middle
                lf = Part(75); e = -0.10 + 0.26 * (j % 2); lf.add([(0.03, 0, 0), (L_ * 0.30, 0.12, w * 0.86), (L_ * 0.72, 0.12 + e * 0.4, w * 0.92), (L_, e, 0), (L_ * 0.72, 0.12 + e * 0.4, -w * 0.92), (L_ * 0.30, 0.12, -w * 0.86), (L_ * 0.34, 0.24, 0), (L_ * 0.72, 0.20 + e * 0.4, 0)], [0.6, 0.95, 1, 1, 1, 0.95, 0.9, 1])
                for f in ((0, 1, 6), (1, 2, 7, 6), (2, 3, 7), (3, 4, 7), (4, 5, 6, 7), (5, 0, 6)): lf.face(list(f)[::-1], "tint")
                lb = Part(75); lb.add([v - A3(0, 0.03, 0) * (0 < m < 3 or 3 < m < 6 or m > 5) for m, v in enumerate(lf.V)], 0.62)
                for f in ((0, 1, 6), (1, 2, 7, 6), (2, 3, 7), (3, 4, 7), (4, 5, 6, 7), (5, 0, 6)): lb.face(list(f), "tint")
                out += tf([lf, lb], Y(b) @ Z(18), p(u)); continue
            P = [(0.03, 0, 0), (L_ * 0.45, 0.16, w), (L_ * 0.45, 0.16, -w), (L_, -0.10 + 0.30 * (j % 2), 0)]; lf = Part(70); lf.add([P[0], P[1], P[3], P[2], (L_ * 0.45, 0.27, 0), (L_ * 0.45, 0.06, 0)], [0.6, 1, 1, 1, 1, 0.7])
            for f in ((0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)) if q > 1 else ((0, 1, 2), (0, 2, 3), (1, 0, 2), (2, 0, 3)): lf.face(list(f)[::-1], "tint")
            out.append(lf.tf(Y(b) @ Z(18), p(u)))
        if q: out.append(bead(0.17, "lamp", 6 if q == 2 else 4, p(1.0) + A3(0, 0.10, 0)))
    return out

def arch(q):
    """a gate of coral, 21 m wide, one swims or walks through"""
    k, m = ((8, 5), (12, 7), (20, 12))[q]; A = np.linspace(0, PI, k + 1); at = lambda a: (10.5 * C(a), 11.5 * S(a) - 1, 0.8 * S(3 * a)); w = lambda a: 1.62 + 0.85 * abs(C(a)) ** 1.6 + (0.13 * S(9 * a) if q == 2 else 0)
    out = [tube([at(a) for a in A], [w(a) for a in A], m, "tint", soft=75, ao=0.92)]
    if q: out += [tf([lathe([(w(a) - 0.12, -0.34), (w(a) + 0.20, -0.20), (w(a) + 0.24, 0), (w(a) + 0.20, 0.20), (w(a) - 0.12, 0.34)] if q == 2 else [(w(a) - 0.1, -0.3), (w(a) + 0.24, 0), (w(a) - 0.1, 0.3)], m, ["cream", "lamp", "lamp", "cream"] if q == 2 else ["cream", "lamp"], 1, 60)], Z(math.degrees(a)), at(a)) for a in (0.62, 1.24, 1.90, 2.52)]
    return out

def stone(q, r, seed):
    n, R = ((5, [(0.9, -0.2), (0.95, 0.35), (0, 0.80)]), (7, [(0.86, -0.25), (1.0, 0.25), (0.72, 0.66), (0, 0.82)]), (10, [(0.86, -0.25), (1.0, 0.14), (0.96, 0.42), (0.62, 0.74), (0, 0.84)]))[q]
    s = lathe([(r * a, r * b) for a, b in R], n, "tint", [0.45, 0.75, 0.95, 1, 1][:len(R)], 80); return [s.warp(lambda p: A3(p[0] * (1.12 + 0.12 * S(seed)), p[1] * (1 + 0.10 * S(1.3 * p[0] / r + seed)), p[2] * 0.92 + 0.12 * p[0] * S(seed * 2)))]
def stones(q, seed): return stone(q, 1.15, seed) + tf(stone(min(q, 1), 0.62, seed + 1), Y(50), (1.42, 0, -0.35 + 0.3 * S(seed))) + (tf(stone(q - 1, 0.40, seed + 2), Y(10), (-1.15, 0, -0.75)) if q else [])

def lampweed(q):
    """a light at the side of the way: a bulb on a bent stalk"""
    P = [(0, -0.1, 0), (0.05, 0.9, 0), (0.0, 1.75, 0), (0.24, 2.35, 0), (0.62, 2.42, 0)]; out = [tube(P if q == 2 else P[::2], [0.13, 0.10, 0.085, 0.07, 0.06] if q == 2 else [0.15, 0.10, 0.07], 6 if q == 2 else 4, "tint", ao=0.85), lathe([(0.42, -0.1), (0.30, 0.16), (0, 0.22)], 8 if q == 2 else 5, "tint", [0.5, 0.8, 0.9])]
    c = (0.70, 2.10, 0); return out + ([lathe([(0, -0.34), (0.20, -0.27), (0.32, 0.0), (0.22, 0.24)], 10, "lamp", 1, 80).tf(t=c), lathe([(0.27, 0.16), (0.30, 0.22), (0.18, 0.36), (0, 0.42)], 10, ["cream", "tint", "tint"], [0.8, 1, 1, 1], 60).tf(t=c)] if q == 2 else [lathe([(0, -0.34), (0.33, 0.02), (0, 0.38)], 6, ["lamp", "tint"], 1, 60).tf(t=c)])
def grass(q, seed):
    out = []; n = (4, 6, 9)[q]
    for i in range(n):
        a = i * 2.4 + seed; r = 0.10 + 0.34 * (i / n); h = 0.95 - 0.45 * (i / n) + 0.18 * S(i * 3 + seed); w = 0.085 if q == 2 else 0.12; k = Part(80); P = [(-w, 0, 0), (0, 0, w * 0.7), (w, 0, 0)]; Q = [(-w * 0.8, h * 0.6, 0.10 * h), (0, h * 0.6, 0.10 * h + w * 0.6), (w * 0.8, h * 0.6, 0.10 * h)]; T = (0, h, 0.36 * h); k.add(P + Q + [T], [0.5] * 3 + [0.9] * 3 + [1])
        for f in ((0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5), (3, 4, 6), (4, 5, 6), (5, 3, 6)): k.face(f, "tint")
        out.append(k.heal().tf(Y(math.degrees(a)), (r * S(a), -0.04, r * C(a))))
    return out

# ---------- the bottom of the sea
SEA = 16.0
def dunes(x, z): e = min(sm(0, 2.4, 8 - abs(x)), sm(0, 2.4, 8 - abs(z))); return e * (0.30 * S(x * 0.75 + 1.3 * S(z * 0.4)) + 0.24 * S(z * 0.62 + 0.8) + 0.10)
def sheet(xs, zs, f, mat="ground", grey=lambda x, y, z: 1.0):
    s = Part(80); G = [[int(s.add([(x, f(x, z), z)], grey(x, f(x, z), z))[0]) for x in xs] for z in zs]
    for i in range(len(zs) - 1):
        for j in range(len(xs) - 1): s.face([G[i][j], G[i + 1][j], G[i + 1][j + 1], G[i][j + 1]], mat)
    return s if newell(np.array([s.V[i] for i in s.F[0][0]]))[1] > 0 else s.flip()
def seabed(q): k = (1, 4, 9)[q]; a = np.linspace(-8, 8, k + 1); return [sheet(a, a, (lambda x, z: 0.0) if not q else dunes, grey=lambda x, y, z: 0.90 + 0.10 * sm(-0.35, 0.35, y))]
def flatbed(q): a = np.linspace(-8, 8, (2, 3, 5)[q]); return [sheet(a, a, lambda x, z: 0.0)]
def rise(q):
    """the side of the valley: x 0 lies at the bottom, at x 16 it is 7 m high. It fits to itself along z"""
    xs = [0, 4, 8, 12, 16] if q < 2 else [0, 2, 4, 6, 8, 10, 12, 14, 16]; zs = np.linspace(-8, 8, (2, 3, 7)[q]); f = lambda x, z: 7.0 * sm(0, 16, x) + (0.55 * S(PI * x / 16) * S(2 * PI * z / 16 + 0.6 * x) if q else 0) * sm(0, 1.5, 8 - abs(z)); return [sheet(xs, zs, f, grey=lambda x, y, z: 0.88 + 0.12 * C(y * 1.8))]
def road(q):
    """a way of pale sand, 7 m wide, 8 m long, fits to itself along z. It lies ON the flat sea bottom"""
    zs = np.linspace(-4, 4, (2, 3, 9)[q]); w = lambda z: 3.35 + (0.22 * S(2 * PI * z / 8) + 0.12 * S(4 * PI * z / 8 + 1) if q else 0); s = Part(60); rowz = []
    for i, z in enumerate(zs): a = w(z); rowz.append(s.add([(-a - 0.35, -0.12, z), (-a, 0.07, z), (a, 0.07, z), (a + 0.35, -0.12, z)], [0.8, 1, 1, 0.8] if i % 2 == 0 else [0.8, 0.94, 0.94, 0.8]))
    for a, b in zip(rowz, rowz[1:]):
        for j in range(3): s.face([a[j], b[j], b[j + 1], a[j + 1]], "road")
    return [s if newell(np.array([s.V[i] for i in s.F[1][0]]))[1] > 0 else s.flip()]
def ridge(q, seed):
    """far land, only for the back of the picture: 60 m wide, looks to -z"""
    n = (8, 12, 22)[q]; xs = np.linspace(-30, 30, n + 1); h = lambda x: (6 + 5 * S(x * 0.13 + seed) + 2.6 * S(x * 0.31 + seed * 2.2)) * sm(30, 20, abs(x)) - 0.5; s = Part(80); a = s.add([(x, -1.5, -5 + 0.02 * x * x * 0.3) for x in xs], 0.6); b = s.add([(x, 0.62 * h(x), -3.0 + 0.8 * S(x * 0.4)) for x in xs], 0.85); c = s.add([(x, h(x), 0) for x in xs], 1)
    for u, v in ((a, b), (b, c)):
        for i in range(n): s.face([u[i], u[i + 1], v[i + 1], v[i]], "tint")
    return [s if newell(np.array([s.V[i] for i in s.F[0][0]]))[2] < 0 else s.flip()]

# ---------- small things that lie about in hundreds and roll (scatter.js)
def bit(k):
    if k == "shell": return [lathe([(0.0, 0.0), (0.13, 0.02), (0.09, 0.08), (0, 0.11)], 7, ["cream", "tint", "tint"], [0.7, 0.8, 1, 1], 60).tf(k=(1.1, 1, 0.9))]
    if k == "pebble": return [lathe([(0, 0), (0.10, 0.04), (0.07, 0.10), (0, 0.115)], 5, "tint", [0.7, 0.9, 1, 1], 85)]
    if k == "pearl": return [lathe([(0, 0), (0.075, 0.035), (0.075, 0.105), (0, 0.14)], 6, "cream", [0.8, 0.9, 1, 1], 85)]
    s = Part(40); P = [(0.17 * S(PI * i / 5) * (1 if i % 2 == 0 else 0.45), 0.02, 0.17 * C(PI * i / 5) * (1 if i % 2 == 0 else 0.45)) for i in range(10)]; I = s.add(P, 0.8); t = s.add([(0, 0.075, 0)])[0]; b = s.add([(0, 0, 0)], 0.6)[0]
    for i in range(10): s.face([I[i], I[(i + 1) % 10], t], "tint"); s.face([I[(i + 1) % 10], I[i], b], "tint")
    return [s.heal()]

for i, (rx, rz, h, k) in enumerate(((6.4, 5.4, 5.2, 2), (7.4, 6.2, 7.8, 3), (8.4, 7.0, 10.4, 3), (10.5, 8.6, 15.6, 4))): add(f"terrace-{i + 1}", terrace, True, rx, rz, h, k, i + 1)
for i in range(3): add(f"coral-pipes-{i + 1}", pipes, True, i)
add("coral-table-1", table, True, 1, 3); add("coral-table-2", table, True, 4, 2); add("coral-fan", fan, True); add("coral-dome", dome, True); add("coral-arch", arch, True); add("kelp-1", kelp, True, 0); add("kelp-2", kelp, True, 2.6)
add("stones-1", stones, True, 0.4); add("stones-2", stones, True, 2.1); add("lampweed", lampweed); add("grass", grass, True, 0.3)
add("seabed", seabed, True); add("seabed-flat", flatbed); add("seabed-rise", rise, True); add("sand-way", road, True); add("ridge-1", ridge, True, 0.4); add("ridge-2", ridge, True, 2.7)
for k in ("shell", "pebble", "pearl", "star"): N.append(Node("bit-" + k, bit(k)))
