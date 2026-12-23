"""the land in pairs: f(P, q) gives the same outline for the hot side (P = HOT) and the cold side (P = COLD); q = 1 near, 0.5 middle (the far form in High), 0 light (the far form in Low)"""
from hc_lib import *

def rim(P, y): return np.stack([P[:, 0], np.broadcast_to(y, len(P)), P[:, 1]], 1)
LAYERS = {1: [1], 2: [0.62, 0.38], 3: [0.44, 0.16, 0.40], 4: [0.34, 0.12, 0.34, 0.20], 5: [0.30, 0.09, 0.27, 0.08, 0.26]}
def mesa(P, q, rx, rz, h, seed, k):
    """flat hill, its top exactly at h: one can stand on it. Thick round layers, between them thin ones that lie further in (the lowest of them shines: a vein of lava / a vein of clear ice). The sand / the snow hangs over its edge in soft drops"""
    n = 32 if q == 1 else 18 if q else 12; H_ = h - 0.42; soft = 52 if q else (60 if P.hot else 24); s = Part(soft); R, M, A = [], [], []; y, thick = 0.0, 0; B = blob(rx, rz, n, seed, 0.09)
    def row(d, yy, m, a=1.0): R.append(rim(inset(B, d), yy)); M.append(m); A.append(a)
    for i, f in enumerate(LAYERS[k]):
        g = H_ * f; thin = f < 0.2 and k > 1; d = 0.42 * thick + (0.34 if thin else 0); m = P.band if thin and i == 1 else (P.r2, P.r1)[thick % 2]; y0 = y - (0.4 if not i else 0); dark = 0.62 if not i else 0.85; r = min(0.36, g * 0.27)
        if thin: row(d, y, m, 0.8 if q else 0.95)
        elif q == 1: row(d + 0.16, y0, m, dark); row(d - 0.04, y + 0.8 * r, m); row(d + 0.02, y + g - r, m); row(d + 0.10, y + g - 0.36 * r, m); row(d + 0.28, y + g, m)
        elif q: row(d + 0.14, y0, m, dark); row(d - 0.04, y + r, m); row(d + 0.05, y + g - r, m); row(d + 0.24, y + g, m)
        else: row(d + 0.02, y0, m, 0.75 if not i else 0.95); row(d + 0.14, y + g, m)
        thick += not thin; y += g
    d = 0.42 * (thick - 1); a = np.linspace(0, 2 * PI, n, endpoint=False)
    if q: drop = 0.14 + 0.66 * (0.5 + 0.5 * np.sin(a * 5 + seed * 2.1 + 0.8 * np.sin(a * 2 + seed))) ** 1.6 * min(1, h / 4)
    if q == 1: row(d + 0.04, h - 0.36 - drop, P.top, 0.88); row(d - 0.13, h - 0.28 - drop * 0.85, P.top); row(d - 0.15, h - 0.12 - drop * 0.1, P.top); row(d - 0.03, h - 0.025, P.top); row(d + 0.22, h, P.top)
    elif q: row(d + 0.03, h - 0.36 - drop, P.top, 0.9); row(d - 0.14, h - 0.24 - drop * 0.7, P.top); row(d - 0.10, h - 0.07, P.top); row(d + 0.18, h, P.top)
    else: drop = 0.18 + 0.50 * np.clip(np.sin(a * 3 + seed * 2.1), 0, 1) * min(1, h / 4); row(d - 0.08, h - 0.34 - drop, P.top, 0.95); row(d + 0.10, h, P.top)
    s.loft(R, M[:-1], A, (None, P.top)); return [lit_uv(s.out())]

CONE = [(1.10, -0.03), (0.93, 0.07), (0.78, 0.22), (0.655, 0.42), (0.555, 0.64), (0.48, 0.86), (0.455, 0.95), (0.40, 1.0), (0.32, 0.985), (0.27, 0.90)]
CONE1 = [(1.10, -0.03), (0.93, 0.07), (0.85, 0.142), (0.78, 0.22), (0.655, 0.42), (0.555, 0.64), (0.48, 0.86), (0.445, 0.975), (0.40, 1.0), (0.355, 1.0), (0.32, 0.975), (0.27, 0.90)]
def cone(P, q, r, h, seed=0, streams=((200, 0.15, 0.16), (285, 0.12, 0.30), (330, 0.10, 0.44))):
    """volcano. Hot: glowing lake in its mouth and streams that run down; cold: the same in ice. streams = (where, how wide, how far down: 0 = the ground)"""
    a_, b_, t_ = P.r2, P.r1, P.top; n = 36 if q == 1 else 20 if q else 14; prof = CONE1 if q == 1 else CONE if q else [CONE[i] for i in (0, 2, 4, 5, 7, 9)]; m = [a_] * 3 + [b_, a_, b_] + [t_] * 4 + [P.deep] if q == 1 else [a_, a_, b_, a_, b_, t_, t_, t_, P.deep] if q else [a_, b_, a_, t_, t_]
    o = [0.7, 0.78, 0.84, 0.88] + [1] * 6 + [0.9, 0.7] if q == 1 else [0.7, 0.78, 0.88, 1, 1, 1, 1, 1, 0.9, 0.7] if q else [0.7, 0.9, 1, 1, 1, 0.7]
    A = [2 * PI * i / n for i in range(n)]; w = lambda a, t: 1 + 0.05 * (1 - t) * S(5 * a + seed) + 0.03 * S(3 * a + 2 * seed); s = Part(60); s.loft([[(r * k * w(a, t) * C(a), h * t, r * k * w(a, t) * S(a)) for a in A] for k, t in prof], m, o, (None, P.liq)); out = [lit_uv(s.out())]
    if q:
        up_ = [p for p in prof if 0.05 < p[1] and p[0] >= 0.40][::-1]; kt = lambda t: float(np.interp(t, [p[1] for p in up_][::-1], [p[0] for p in up_][::-1])); N_ = 9 if q == 1 else 5; X = [(-1, -0.025), (-0.72, 0.028), (0, 0.044), (0.72, 0.028), (1, -0.025)] if q == 1 else [(-1, -0.03), (-0.45, 0.042), (0.45, 0.042), (1, -0.03)]; MM = (P.liq, P.liq2, P.liq2, P.liq) if q == 1 else (P.liq, P.liq2, P.liq)
        for a0, ww, low in streams:                                              # from the rim down the slope: a rounded band that ends in a drop
            T = [0.90] + list(np.linspace(0.985, low + 0.03, N_)) + [low, low - 0.02]; last = len(T) - 1; W_ = np.interp(np.linspace(0, 1, last + 1), np.linspace(0, 1, 13), [0.75, 0.90, 0.92, 0.88, 0.80, 0.74, 0.72, 0.78, 0.92, 1.08, 1.12, 0.86, 0.35]); s = Part(80); I = []
            for j, (t, f) in enumerate(zip(T, W_)):
                k = 0.29 if j == 0 else kt(t) + (0.012 if j == 1 else 0); a = rad(a0 + 5 * S(12 * j / last * 0.42 + a0)); half = ww * f; e = 0.0 if j in (0, last) else 1.0; I.append(s.add([(r * (k + (dk * e if dk > 0 else dk)) * w(a + da * half / k, t) * C(a + da * half / k), h * t, r * (k + (dk * e if dk > 0 else dk)) * w(a + da * half / k, t) * S(a + da * half / k)) for da, dk in X]))
            for a, b in zip(I, I[1:]):
                for j, mm in enumerate(MM): s.face([a[j], b[j], b[j + 1], a[j + 1]], mm)
            out.append(lit_uv(sky(s)))
    else:
        for a0, ww, low in streams:                                              # far away: three flat steps of the same stream
            s = Part(80); I = []
            for t, f in [q_ for q_ in ((0.99, 0.90), (0.86, 0.85), (0.64, 0.75), (0.22, 0.95)) if q_[0] > low + 0.12] + [(low + 0.04, 1.05)]: k = float(np.interp(t, [0, 0.22, 0.64, 0.86, 1.0], [1.10, 0.78, 0.555, 0.48, 0.40])) + 0.012; a = rad(a0); I.append(s.add([(r * k * C(a + da * ww * f / k), h * t, r * k * S(a + da * ww * f / k)) for da in (-1, 1)]))
            for a, b in zip(I, I[1:]): s.face([a[0], b[0], b[1], a[1]], P.liq2)
            out.append(lit_uv(sky(s)))
    return out

def flat_plate(rx, rz, i, seed, plates, m):
    """far form of a plate: only its top"""
    a = 2.4 * i + seed; d = 0.80 * math.sqrt((i + 0.6) / plates); r = (0.42 + 0.15 * S(i * 2.1 + 1)) * min(rx, rz) * 0.50; s = Part(); s.face(s.add(flat(blob(r, r * 0.8, 6, i * 1.9 + seed, 0.16) + [rx * d * C(a), rz * d * S(a)], 0.09)), m); return s
def pool(P, q, rx, rz, seed, plates=8):
    """a lake with a soft rim. Hot: plates of dark crust swim on lava, light shows between them; cold: floes of snow on blue ice"""
    n = 36 if q == 1 else 22 if q else 16; B = blob(rx, rz, n, seed, 0.09); f = P.rim
    rows = [(-0.3, -0.72, f), (0.04, -0.56, f), (0.17, -0.38, f), (0.22, -0.16, f), (0.19, 0.04, f), (0.10, 0.18, f), (0.03, 0.27, P.liq)] if q == 1 else [(-0.3, -0.70, f), (0.12, -0.44, f), (0.22, -0.16, f), (0.15, 0.10, f), (0.03, 0.26, P.liq)] if q else [(-0.2, -0.55, f), (0.2, -0.15, f), (0.04, 0.24, P.liq)]
    out = [lit_uv(stack(B, rows, 62, True, 0.3))]; mp = P.deep if P.hot else "snow"
    if not q: return out + [up(flat_plate(rx, rz, i, seed, plates, mp)) for i in range(plates)]
    out.append(lit_uv(up(stack(blob(rx * 0.55, rz * 0.55, 24 if q == 1 else 16, seed + 2, 0.15), [(0.05, 0, P.liq2)], 50))))
    for i in range(plates):
        a = 2.4 * i + seed; d = 0.80 * math.sqrt((i + 0.6) / plates); r = (0.42 + 0.15 * S(i * 2.1 + 1)) * min(rx, rz) * 0.50; out.append(stack(blob(r, r * 0.8, 15 if q == 1 else 9, i * 1.9 + seed, 0.13), [(0.02, -0.04, mp), (0.115, 0.01, mp), (0.15, 0.12, mp)] if q == 1 else [(0.02, -0.02, mp), (0.15, 0.10, mp)], 60).tf(t=(rx * d * C(a), 0.03, rz * d * S(a))))
    return out

def cluster(P, q, L_):
    """six-sided columns that grow out of the ground. Hot: dark stones with glowing tips; cold: ice crystals. L_ = [(radius, height, lean x, lean z, x, z)]"""
    out = []
    for i, (r, h, a, b, x, z) in enumerate(L_ if q else L_[:3]):
        prof = [(r * 0.80, -0.35), (r, h * 0.30), (r * 0.92, h * 0.74), (r * 0.80, h * 0.82), (r * 0.40, h * 0.985), (0, h)] if q else [(r * 0.85, -0.3), (r * 0.95, h * 0.78), (0, h)]; m = [P.r2, P.r2 if i % 2 else P.r1, P.band if P.hot else "frost", P.tip, P.tip] if q else [P.r2, P.tip]
        out.append(lit_uv(lathe(prof, 6 if q else 5, m, [0.62, 0.9, 1, 1, 1, 1] if q else [0.7, 1, 1], 20, 17 * i).tf(rot("x", a) @ rot("z", b), (x, 0, z))))
    return out
BIG = [(0.66, 2.9, 4, -5, 0, 0), (0.50, 2.0, -11, 19, -0.80, 0.22), (0.46, 1.65, 21, -16, 0.74, -0.36), (0.36, 1.15, -26, -10, 0.16, 0.80), (0.30, 0.80, 24, 22, -0.60, -0.62)]
SMALL = [(0.36, 1.25, -5, 6, 0, 0), (0.30, 0.85, 14, -17, 0.46, 0.10), (0.25, 0.62, -18, 14, -0.40, -0.22), (0.20, 0.45, 10, 24, -0.18, 0.40)]

def dune(P, q, rx, rz, h, seed):
    """soft hill: sand or snow, its crest a little to one side"""
    n = 28 if q == 1 else 20 if q else 8; B = blob(rx, rz, n, seed, 0.07); s = Part(80); K = [(1.0, -0.10), (0.93, 0.22), (0.74, 0.62), (0.46, 0.92), (0.20, 1.0)] if q else [(1.0, -0.1), (0.72, 0.64), (0.30, 1.0)]; v = np.array([0.10 * rx, 0.12 * rz])
    s.loft([flat(B * k + v * (1 - k), h * y if y > 0 else y) for k, y in K], P.top, [0.80, 0.92, 1, 1, 1] if q else [0.82, 1, 1], (None, P.top)); return [s.out()]

def fall(P, q, w, h, seed=1):
    """lava that runs over an edge / the same fall in ice: one thick sheet with soft waves. It stands on the ground, its lip lies on the edge at h, the rock is behind z = 0.3; it comes out to -z"""
    n = 13 if q else 8; path = [(h + 0.02, 1.0, 0.94), (h + 0.13, 0.35, 0.95), (h + 0.05, -0.14, 0.97), (h - 0.34, -0.40, 0.98), (h * 0.62, -0.50, 0.97), (h * 0.26, -0.58, 1.02), (0.30, -0.82, 1.14), (-0.1, -1.15, 1.22)]; path = [path[i] for i in (0, 1, 2, 4, 5, 7)] if q == 0.5 else path if q else [(h + 0.10, 0.5, 0.95), (h, -0.2, 0.97), (h * 0.4, -0.52, 1), (-0.1, -1.0, 1.2)]
    s = Part(66 if P.hot else 26); I = []
    for j, (y, z, k) in enumerate(path):
        R = []
        for i in range(n + 1):
            u = i / n; e = u in (0.0, 1.0); wave = 0.17 * C(2 * PI * u * 4 + seed) if 1 < j else 0; wave = wave if q else 0; R.append((((u - 0.5) * w * k + (0.05 * S(j * 1.7 + i) if q and 2 < j < 7 and not e else 0)), y - (0.10 if e and j < 3 else 0), (z + wave) if not e else max(z, 0.36)))
        I.append(s.add(R, 0.8 if j == len(path) - 1 else 1))
    for j, (a, b) in enumerate(zip(I, I[1:])):
        for i in range(n): u = (i + 0.5) / n * 4 + seed / (2 * PI); c = (u % 1) if q else (0.5 if i % 2 else 0.9 if i % 4 == 0 else 0.1); m = (P.liq2 if 0.30 < c < 0.72 else P.liq) if P.hot else ("frost" if 0.30 < c < 0.62 else "ice2" if c > 0.86 else "ice"); s.face([a[i], b[i], b[i + 1], a[i + 1]], m)
    if newell(np.array([s.V[i] for i in s.F[len(s.F) // 2][0]]))[2] > 0: s.flip()
    out = [s, stack(blob(w * 0.80, 1.5, 24 if q == 1 else 14 if q else 6, seed), [(-0.2, -0.3, P.rim), (0.13, -0.08, P.rim), (0.18, 0.14, P.rim), (0.10, 0.32, P.liq2)] if q else [(-0.2, 0, P.rim), (0.12, 0.2, P.liq2)], 60).tf(t=(0, 0, -1.05))]
    if q:
        for x, z, r in ((-1.55, -1.45, 0.42), (-0.55, -1.75, 0.34), (0.62, -1.62, 0.44), (1.62, -1.35, 0.36)): out.append(lathe([(r, 0.0), (r * 0.86, r * 0.52), (r * 0.42, r * 0.86), (0, r * 0.92)], 8, P.liq2 if P.hot else "snow", [0.8, 1, 1, 1], 70 if P.hot else 30).tf(t=(x * w / 4, 0.08, z)))
    return [lit_uv(p) for p in out]

def drips(P, q, w=4.0):
    """hangs under an edge: thick drops of lava / blunt icicles. y = 0 is the edge"""
    H_ = [0.85, 1.45, 0.60, 1.75, 1.05, 0.70, 1.25]; n = len(H_); out = []
    for i, h in enumerate(H_):
        r = w / n * 0.50; x = (i - (n - 1) / 2) * w / n; s = lathe([(r, 0.12), (r * 0.94, -0.18 * h), (r * 0.60, -0.62 * h), (r * 0.42, -0.90 * h), (0, -h)] if q else [(r, 0.1), (r * 0.62, -0.70 * h), (0, -h)], 8 if q == 1 else 5 if q else 4, ([P.liq, P.liq, P.liq2, P.liq2] if P.hot else ["ice", "ice", "frost", "frost"]) if q else (P.liq if P.hot else "ice"), 1, 66 if P.hot else 34); out.append(lit_uv(s.tf(t=(x, 0, 0.10 * S(i * 2.7)))))
    return out

def vent(P, q):
    """the mouth of the geyser, with a turquoise line of light? no: only stone, one cannot use it, one stands in it"""
    n = 14 if q else 7; s = lathe([(1.70, -0.25), (1.45, 0.14), (1.12, 0.46), (0.92, 0.50), (0.78, 0.40), (0.74, 0.10)] if q else [(1.7, -0.2), (1.0, 0.5), (0.74, 0.1)], n, [P.r2, P.r1, P.top, P.top, P.deep] if q else [P.r1, P.deep], [0.7, 0.9, 1, 1, 0.9, 0.6] if q else [0.7, 1, 0.6], P.soft); lid = lathe([(0.76, 0.14), (0, 0.16)], n, "frost" if not P.hot else "ice", 1); return [s, lid]
def puff_(r, m, soft, q=1): return lathe([(0, -r), (0.93 * r, -0.40 * r), (0.90 * r, 0.45 * r), (0, r)], 7, m, [0.8, 0.9, 1, 1], soft) if q == 0.5 else lathe([(0, -r), (0.76 * r, -0.62 * r), (r, 0.05 * r), (0.74 * r, 0.68 * r), (0, r)] if q else [(0, -0.9 * r), (0.92 * r, -0.42 * r), (0.90 * r, 0.45 * r), (0, 0.9 * r)], 8 if q else 5, m, [0.75, 0.85, 1, 1, 1] if q else [0.8, 0.9, 1, 1], soft)
def jet(P, q):
    """hot: water and steam shoot up; cold: the same fountain frozen. 6.4 m high, its foot at y 0, so that scale y lets it rise; the round heads are clouds, not leaves"""
    a, b, c = ("frost", "snow", "snow") if P.hot else ("ice2", "ice", "snow"); so = 75 if P.hot else 20; n = 12 if q == 1 else 8 if q else 6
    s = lathe([(0.70, 0.0), (0.56, 0.35), (0.50, 1.6), (0.56, 2.9), (0.78, 4.0), (1.05, 4.9), (0, 5.2)] if q else [(0.7, 0), (0.5, 1.8), (1.0, 4.6), (0, 5.0)], n, [a, a, a, b, b, b] if q else [a, b, b], [0.75, 0.9, 1, 1, 0.95, 0.85, 0.85] if q else 1, so); out = [s]
    if not q: return out + [puff_(0.95, b if i % 2 else c, so, 0).tf(rot("y", 40 * i), (1.05 * C(2 * PI * i / 5), 4.85 + 0.25 * (i % 2), 1.05 * S(2 * PI * i / 5))) for i in range(5)] + [puff_(1.05, c, so, 0).tf(t=(0, 5.45, 0))]
    for i in range(6): d = 2 * PI * i / 6 + 0.25; f = 0.5 + 0.5 * S(i * 2.4); r = 0.74 + 0.20 * f; out.append(puff_(r, b if i % 2 else c, so, q).tf(rot("y", 33 * i), (1.15 * C(d), 4.75 + 0.35 * f, 1.15 * S(d))))
    for i in range(3): d = 2 * PI * i / 3 + 0.8; out.append(puff_(0.82 - 0.08 * i, c, so, q).tf(rot("y", 20 * i), (0.52 * C(d), 5.62 + 0.10 * i, 0.52 * S(d))))
    for i in range(5 if q == 1 else 0): d = 2 * PI * i / 5 + 0.6; out.append(puff_(0.20 + 0.05 * (i % 2), a, so, 1).tf(k=(1, 1.35, 1)).tf(t=(1.26 * C(d), 4.14 - 0.08 * (i % 2), 1.26 * S(d))))
    return out

def ground(P, w=16.0, d=16.0): s = Part(); s.face(s.add([(-w / 2, 0, -d / 2), (w / 2, 0, -d / 2), (w / 2, 0, d / 2), (-w / 2, 0, d / 2)]), P.top); return [up(s)]
def shore(P, q, l=16.0):
    """the ground bends down to the edge of the small planet. Inner side at x = 0, it falls away to +x (hot) / -x (cold)"""
    n = 4 if q else 1; A = [(0, 0), (3, -0.12), (6, -0.7), (8.6, -2.1), (10.2, -4.6), (10.4, -8)] if q else [(0, 0), (6, -0.7), (10.2, -4.6), (10.4, -8)]; s = Part(60); R = [s.add([(P.sg * (x + (0.5 * S(2 * PI * i / n + x) if x > 5 and q else 0)), y, -l / 2 + l * i / n) for x, y in A], [1, 1, 1, 0.95, 0.85, 0.7] if q else [1, 1, 0.9, 0.7]) for i in range(n + 1)]
    for a, b in zip(R, R[1:]):
        for j in range(len(A) - 1): s.face([a[j], a[j + 1], b[j + 1], b[j]], P.top if j < len(A) - 2 else P.r1)
    if newell(np.array([s.V[i] for i in s.F[0][0]]))[1] < 0: s.flip()
    return [s]
def hills(P):
    """the far land in one piece, 64 m long: only for the background"""
    out = []; sg = P.sg
    for x, z, rx, rz, h, k in ((4, -24, 7, 6, 7, 2), (15, -10, 9, 8, 12, 3), (3, 6, 6, 5, 5, 2), (17, 13, 10, 8, 15, 3), (6, 25, 7, 6, 9, 2)): out += [p.tf(t=(x, -0.2, z)) for p in mesa(P, 0, rx, rz, h, x, k)]
    return [p.tf(np.diag([sg, 1.0, 1.0])) for p in out + [p.tf(t=(27, -0.4, 0)) for p in cone(P, 0, 12, 19)]]
