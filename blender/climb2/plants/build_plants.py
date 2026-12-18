# build_plants.py - Jungle Climb vegetation kit (B2, 18 Dec 2026) -> climb2-plants.glb
#   blender -b --factory-startup --threads 4 -P build_plants.py -- --out <dir>
# Writes <dir>/climb2-plants.glb (raw, before gltfpack), climb2-plants.blend, T_Plants.webp (the atlas) and plants.json.
#
# Conventions (glTF): +Y up, +Z out of the wall, origin at the attach point, metres. In Blender that is +Z up and -Y
# out of the wall, so every piece is built against the plane y = 0 and grows toward -Y.
# One 1024 px atlas painted here with numpy (no renders). Three materials share it:
#   M_Plant       opaque (moss cushions, roots)
#   M_Plant_Leaf  alpha MASK 0.5, double-sided (ferns, leaves, vines, flowers, palm, liana, butterfly)
#   M_Plant_Soft  alpha BLEND, double-sided (the out-of-focus foreground cards)
# Vertex colour COLOR_0 carries a soft AO (dark at the base, bright at the tips); three.js multiplies it in.
import bpy, bmesh, sys, os, math, random, json
import numpy as np
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
arg = lambda k, d=None: argv[argv.index(k) + 1] if k in argv else d
OUT = arg('--out'); os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(11)

# =====================================================================================================================
# Atlas: 4 x 4 cells of 256 px, painted at 512 px per cell and averaged down (anti-aliasing for free)
# =====================================================================================================================
CS, SS = 256, 2
N = CS * SS
CELL = {'fern': (0, 0), 'fern_b': (1, 0), 'palm': (2, 0), 'leaf': (3, 0),
        'vine': (0, 1), 'heart': (1, 1), 'flower_o': (2, 1), 'flower_b': (3, 1),
        'moss': (0, 2), 'bark': (1, 2), 'butterfly': (2, 2), 'blade': (3, 2),
        'card1': (0, 3), 'card2': (1, 3), 'card3': (2, 3), 'card4': (3, 3)}
OPAQUE_CELLS = {'moss', 'bark'}
SOFT_CELLS = {'card1', 'card2', 'card3', 'card4'}
_x = (np.arange(N) + 0.5) / N
S, T = np.meshgrid(_x, 1.0 - _x)          # s left->right, t bottom->top (row 0 is the top of the cell)
PX = 1.0 / N
C = lambda *c: np.array(c, dtype=np.float32)


def sstep(e0, e1, x):
    x = np.clip((x - e0) / (e1 - e0), 0, 1); return x * x * (3 - 2 * x)


def canvas():
    return np.zeros((N, N, 3), np.float32), np.zeros((N, N), np.float32)


def put(cv, cov, col, w=(slice(None), slice(None))):
    rgb, a = cv; cov = np.clip(cov, 0, 1)[..., None]
    rgb[w] = rgb[w] * (1 - cov) + col * cov; a[w] = np.maximum(a[w], cov[..., 0])


def window(s0, s1, t0, t1):
    x0, x1 = max(0, int(s0 * N) - 2), min(N, int(s1 * N) + 3); y0, y1 = max(0, int((1 - t1) * N) - 2), min(N, int((1 - t0) * N) + 3)
    return (slice(y0, y1), slice(x0, x1))


def box1(x, r, ax):
    p = [(0, 0)] * x.ndim; p[ax] = (r + 1, r); xp = np.pad(x, p, mode='edge'); c = np.cumsum(xp, axis=ax)
    hi = np.take(c, np.arange(2 * r + 1, xp.shape[ax]), axis=ax); lo = np.take(c, np.arange(0, xp.shape[ax] - 2 * r - 1), axis=ax)
    return (hi - lo) / (2 * r + 1)


def blur(x, r):
    for _ in range(3):
        x = box1(box1(x, r, 0), r, 1)
    return x


def leaf(cv, base, tip, wfun, c0, c1, rib=None, veins=0, vein_col=None, light=0.18, edge=0.3, gloss=0.0):
    """one leaf shape from base to tip; wfun(a) = half width in units of the leaf length"""
    B, Tp = np.array(base, float), np.array(tip, float); L = np.linalg.norm(Tp - B); D = (Tp - B) / L; P = np.array([-D[1], D[0]])
    wm = float(np.max(wfun(np.linspace(0, 1, 33)))) * L + 3 * PX
    w_ = window(min(B[0], Tp[0]) - wm, max(B[0], Tp[0]) + wm, min(B[1], Tp[1]) - wm, max(B[1], Tp[1]) + wm)
    Sw, Tw = S[w_], T[w_]
    if Sw.size == 0:
        return
    rx, ry = Sw - B[0], Tw - B[1]; a = (rx * D[0] + ry * D[1]) / L; d = (rx * P[0] + ry * P[1]) / L
    ac = np.clip(a, 0, 1); w = wfun(ac)
    cov = np.clip(((w - np.abs(d)) * L) / PX + 0.5, 0, 1) * np.clip(a * L / PX + 0.5, 0, 1) * np.clip((1 - a) * L / PX + 0.5, 0, 1)
    if cov.max() <= 0:
        return
    col = c0 + (c1 - c0) * (ac[..., None] ** 0.8)
    ratio = np.abs(d) / np.maximum(w, 1e-4)
    shade = np.where(d > 0, 1 + light, 1 - light * 0.4) * (1 - edge * sstep(0.7, 1.0, ratio))
    if gloss:
        shade = shade + gloss * np.exp(-((ratio - 0.45) / 0.18) ** 2) * (d > 0) * (1 - ac)
    col = col * shade[..., None]
    if veins:
        ph = (ac * veins - ratio * 0.9 * (veins / 6)) % 1.0
        v = (1 - sstep(0.0, 0.09, np.minimum(ph, 1 - ph))) * (ratio < 0.88) * (ac > 0.04)
        col = col + (vein_col - col) * (0.35 * v)[..., None]
    if rib is not None:
        r = np.clip(1 - np.abs(d) * L / (rib[1] * PX), 0, 1) * (ac < 0.985)
        col = col + (rib[0] - col) * (0.85 * r)[..., None]
    put(cv, cov, col, w_)


def W_lance(W, p=0.8):
    return lambda a: W * np.sin(np.pi * a) ** p * (1 - 0.25 * a)


def W_heart(W):
    return lambda a: W * np.sin(np.pi * np.clip(a * 1.08, 0, 1)) ** 0.55 * (1 - a) ** 0.25


def W_petal(W):
    return lambda a: W * np.sin(np.pi * a ** 0.75) ** 0.6


def frond(cv, n, lmax, ang, W, c0, c1, ribc, curve=0.0, t0=0.03, t1=0.97, tipc=None):
    """a pinnate frond: midrib up the cell, n leaflets a side, shrinking to the tip"""
    xr = lambda t: 0.5 + curve * math.sin(math.pi * (t - t0) / (t1 - t0))
    for i in range(n):
        u = 0.06 + 0.92 * i / n; t = t0 + (t1 - t0) * u
        l = lmax * min(1.0, (u + 0.2) * 1.6) * (1 - u) ** 0.65
        if l < 0.02:
            continue
        for sd in (-1, 1):
            th = math.radians(ang) * (1 + 0.15 * u)
            b = (xr(t), t); tp = (b[0] + sd * l * math.sin(th), t + l * math.cos(th))
            leaf(cv, b, tp, W_lance(W, 0.7), c0 * (0.85 + 0.15 * u), (tipc if tipc is not None else c1), veins=0, light=0.22, edge=0.35)
    # the midrib on top
    ts = np.clip((T - t0) / (t1 - t0), 0, 1); xs = 0.5 + curve * np.sin(np.pi * ts)
    wd = (3.5 - 2.5 * ts) * PX
    cov = np.clip((wd - np.abs(S - xs)) / PX + 0.5, 0, 1) * (T > t0) * (T < t1)
    put(cv, cov, ribc)


def noise(scale, seed):
    g = np.random.default_rng(seed).random((scale + 3, scale + 3)).astype(np.float32)
    up = np.kron(g, np.ones((N // scale, N // scale), np.float32))[:N + 2 * (N // scale), :N + 2 * (N // scale)]
    up = blur(up, max(1, N // scale // 2)); o = N // scale
    return up[o:o + N, o:o + N]


def fbm(seed, scales=(4, 8, 16, 32, 64), amps=(1, 0.6, 0.4, 0.25, 0.15)):
    f = sum(a * noise(s, seed + i) for i, (s, a) in enumerate(zip(scales, amps)))
    f = (f - f.min()) / (f.max() - f.min() + 1e-6); return f


def paint():
    cells = {}
    # --- ferns: bright, saturated (ref1) ---
    cv = canvas(); frond(cv, 22, 0.45, 56, 0.22, C(0.08, 0.40, 0.04), C(0.58, 0.95, 0.14), C(0.32, 0.58, 0.10), curve=0.0); cells['fern'] = cv
    cv = canvas(); frond(cv, 15, 0.46, 64, 0.27, C(0.14, 0.50, 0.05), C(0.70, 0.97, 0.22), C(0.40, 0.62, 0.12), curve=0.0); cells['fern_b'] = cv
    cv = canvas(); frond(cv, 22, 0.47, 38, 0.12, C(0.05, 0.36, 0.06), C(0.40, 0.82, 0.12), C(0.42, 0.40, 0.14), curve=0.0); cells['palm'] = cv
    # --- big jungle leaf with its stalk ---
    cv = canvas()
    cov = np.clip((2.5 * PX - np.abs(S - 0.5)) / PX + 0.5, 0, 1) * (T > 0.01) * (T < 0.24); put(cv, cov, C(0.30, 0.55, 0.10))
    leaf(cv, (0.5, 0.17), (0.5, 0.985), W_heart(0.52), C(0.05, 0.36, 0.06), C(0.30, 0.78, 0.10), rib=(C(0.62, 0.85, 0.35), 3.0),
         veins=7, vein_col=C(0.55, 0.88, 0.30), light=0.22, edge=0.35, gloss=0.35)
    cells['leaf'] = cv
    # --- small heart leaf (vines, flower beds) ---
    cv = canvas()
    cov = np.clip((2.0 * PX - np.abs(S - 0.5)) / PX + 0.5, 0, 1) * (T > 0.01) * (T < 0.2); put(cv, cov, C(0.25, 0.50, 0.10))
    leaf(cv, (0.5, 0.14), (0.5, 0.98), W_heart(0.56), C(0.10, 0.45, 0.06), C(0.45, 0.88, 0.14), rib=(C(0.60, 0.90, 0.35), 2.5),
         veins=5, vein_col=C(0.55, 0.92, 0.35), light=0.2, edge=0.3, gloss=0.3)
    cells['heart'] = cv
    # --- vine strip (tiles vertically): wavy stem, small leaves hanging off it ---
    cv = canvas()
    xs = 0.5 + 0.05 * np.sin(2 * np.pi * T); cov = np.clip((3.0 * PX - np.abs(S - xs)) / PX + 0.5, 0, 1); put(cv, cov, C(0.30, 0.42, 0.10))
    for k, t in enumerate((0.14, 0.39, 0.64, 0.89)):
        sd = -1 if k % 2 else 1; x0 = 0.5 + 0.05 * math.sin(2 * math.pi * t); th = math.radians(118 + 8 * (k % 3))
        tip = (x0 + sd * 0.40 * math.sin(th), t + 0.40 * math.cos(th) + 0.02)
        leaf(cv, (x0, t), tip, W_heart(0.5), C(0.10, 0.45, 0.06), C(0.42, 0.86, 0.14), rib=(C(0.55, 0.88, 0.30), 2.0),
             veins=4, vein_col=C(0.50, 0.90, 0.30), light=0.2, edge=0.3, gloss=0.25)
    cells['vine'] = cv
    # --- flowers ---
    cv = canvas()
    for k in range(6):
        th = math.radians(15 + 60 * k); tip = (0.5 + 0.47 * math.cos(th), 0.5 + 0.47 * math.sin(th))
        leaf(cv, (0.5, 0.5), tip, W_petal(0.3), C(1.0, 0.62, 0.04), C(0.98, 0.30, 0.0), rib=(C(0.90, 0.22, 0.0), 2.0), veins=0,
             light=0.12, edge=0.25)
    for k in range(6):
        th = math.radians(45 + 60 * k + rng.uniform(-10, 10)); tip = (0.5 + 0.2 * math.cos(th), 0.5 + 0.2 * math.sin(th))
        leaf(cv, (0.5, 0.5), tip, lambda a: 0.03 + 0 * a, C(0.85, 0.35, 0.05), C(0.55, 0.10, 0.04), light=0, edge=0)
        put(cv, np.clip((0.022 - np.hypot(S - tip[0], T - tip[1])) / PX + 0.5, 0, 1), C(0.45, 0.08, 0.05))
    r = np.hypot(S - 0.5, T - 0.5); put(cv, np.clip((0.055 - r) / PX + 0.5, 0, 1), C(1.0, 0.85, 0.2) * (1 - 2 * r)[..., None] + 0.1)
    cells['flower_o'] = cv
    cv = canvas()
    for k in range(5):
        th = math.radians(90 + 72 * k); tip = (0.5 + 0.46 * math.cos(th), 0.5 + 0.46 * math.sin(th))
        leaf(cv, (0.5, 0.5), tip, lambda a: 0.46 * np.sin(np.pi * a ** 0.65) ** 0.5, C(0.85, 0.93, 1.0), C(0.20, 0.45, 1.0),
             rib=(C(0.10, 0.22, 0.75), 1.5), light=0.12, edge=0.3)
    r = np.hypot(S - 0.5, T - 0.5); put(cv, np.clip((0.08 - r) / PX + 0.5, 0, 1), C(1.0, 1.0, 1.0))
    put(cv, np.clip((0.035 - r) / PX + 0.5, 0, 1), C(1.0, 0.82, 0.15))
    cells['flower_b'] = cv
    # --- moss: bright cushions of tufts (opaque) ---
    cv = canvas(); f = fbm(3)
    base = C(0.20, 0.52, 0.07) + (C(0.55, 0.86, 0.16) - C(0.20, 0.52, 0.07)) * f[..., None]; cv[0][:] = base; cv[1][:] = 1
    R = np.random.default_rng(5)
    for _ in range(1400):
        cx, cy, rr = R.random(), R.random(), R.uniform(0.008, 0.028)
        w_ = window(cx - rr, cx + rr, cy - rr, cy + rr); d = np.hypot(S[w_] - cx, T[w_] - cy)
        if d.size:
            m = np.clip((rr - d) / PX + 0.5, 0, 1); g = np.clip(1 - d / rr, 0, 1)[..., None]
            hi = C(0.72, 0.98, 0.26) * R.uniform(0.88, 1.04); lo = C(0.16, 0.48, 0.06)
            put(cv, m, lo + (hi - lo) * (0.25 + 0.75 * g ** 0.7), w_)
    cv[1][:] = 1; cells['moss'] = cv
    # --- bark / roots (opaque) ---
    cv = canvas(); f = fbm(9, scales=(4, 8, 16), amps=(1, 0.5, 0.3))
    st = noise(64, 21); st = np.repeat(st[N // 2:N // 2 + 1, :], N, axis=0)   # vertical streaks
    g = 0.55 * f + 0.45 * st; col = C(0.20, 0.12, 0.06) + (C(0.52, 0.36, 0.20) - C(0.20, 0.12, 0.06)) * g[..., None]
    groove = sstep(0.0, 0.05, np.abs(((S * 7 + 0.3 * f) % 1.0) - 0.5) - 0.42)
    col = col * (1 - 0.35 * groove)[..., None]
    mossy = 0.85 * sstep(0.78, 0.86, fbm(13, scales=(8, 16), amps=(1, 0.5)))[..., None]
    col = col * (1 - mossy) + (C(0.25, 0.60, 0.08) + 0.15 * f[..., None]) * mossy
    cv = (col.astype(np.float32), np.ones((N, N), np.float32)); cells['bark'] = cv
    # --- butterfly: left wing in the left half, mirrored on the right, the body down the middle ---
    cv = canvas()
    def wing_cov(cx, cy, rx, ry, rot):
        c, s_ = math.cos(rot), math.sin(rot); x, y = S - cx, T - cy; u = (x * c + y * s_) / rx; v = (-x * s_ + y * c) / ry
        return np.hypot(u, v)
    e1 = wing_cov(0.29, 0.66, 0.23, 0.13, math.radians(-32)); e1 = np.minimum(e1, wing_cov(0.36, 0.57, 0.13, 0.12, 0)); e2 = wing_cov(0.34, 0.36, 0.15, 0.16, math.radians(-30))
    e = np.minimum(e1, e2); half = (S < 0.5)
    cov = np.clip((1 - e) / 0.012 + 0.5, 0, 1) * half
    inner = C(0.20, 0.72, 1.0); outer = C(0.02, 0.22, 0.85)
    col = inner + (outer - inner) * np.clip(e, 0, 1)[..., None] ** 1.5
    col = col * (1 - 0.92 * sstep(0.84, 0.90, e))[..., None]                   # dark border
    put(cv, cov, col)
    dx, dy = math.cos(math.radians(-32)), math.sin(math.radians(-32))     # three white spots near the forewing tip
    for k in (-1, 0, 1):
        px_, py_ = 0.29 - 0.165 * dx + 0.035 * k * (-dy), 0.66 - 0.165 * dy + 0.035 * k * dx
        put(cv, np.clip((0.013 - np.hypot(S - px_, T - py_)) / PX + 0.5, 0, 1) * half, C(1, 1, 1))
    rgb, a = cv; rgb[:, N // 2:] = rgb[:, :N // 2][:, ::-1]; a[:, N // 2:] = a[:, :N // 2][:, ::-1]
    body = np.clip((0.018 - np.abs(S - 0.5)) / PX + 0.5, 0, 1) * (T > 0.28) * (T < 0.78)
    put(cv, body, C(0.08, 0.06, 0.10))
    cells['butterfly'] = cv
    # --- grass blades (stems and flower beds) ---
    cv = canvas()
    for k in range(9):
        x0 = 0.5 + rng.uniform(-0.06, 0.06); th = math.radians(-35 + 70 * k / 8 + rng.uniform(-5, 5)); l = rng.uniform(0.75, 0.95)
        leaf(cv, (x0, 0.02), (x0 + l * math.sin(th), 0.02 + l * math.cos(th)), W_lance(0.035, 0.5), C(0.12, 0.45, 0.06), C(0.50, 0.88, 0.15),
             light=0.15, edge=0.2)
    cells['blade'] = cv
    # --- foreground cards: big leaf silhouettes, heavily blurred (out of focus), soft alpha ---
    dark0, dark1 = C(0.03, 0.22, 0.05), C(0.16, 0.52, 0.10)
    def card(spec, seed):
        cv = canvas()
        for (b, t, W) in spec:
            leaf(cv, b, t, W_heart(W), dark0, dark1, rib=(C(0.30, 0.60, 0.20), 4.0), veins=6, vein_col=C(0.28, 0.62, 0.18), light=0.25, edge=0.4)
        rgb, a = cv; k = int(0.022 * N)
        pa = blur(a, k); prgb = blur(rgb * a[..., None], k) / np.maximum(pa, 1e-4)[..., None]
        return soft_edges(prgb, pa, spec[0][0][1] > 0.5)
    def soft_edges(prgb, pa, top):
        e = lambda x: sstep(0.025, 0.13, x)
        edges = e(S) * e(1 - S) * e(T) * e(1 - T)
        keep = 1 - sstep(0.16, 0.38, np.hypot(S, (1 - T) if top else T))    # only the anchor corner may stay solid
        fade = np.maximum(edges, keep) * e(1 - S) * (e(T) if top else e(1 - T))
        return (prgb.astype(np.float32), np.clip(pa * 1.15 * fade, 0, 1).astype(np.float32))
    cells['card1'] = card([((0.02, 0.02), (0.48, 0.86), 0.30), ((0.02, 0.02), (0.84, 0.58), 0.30), ((0.02, 0.02), (0.84, 0.16), 0.24)], 1)
    cells['card2'] = card([((0.05, 0.98), (0.40, 0.14), 0.28), ((0.05, 0.98), (0.84, 0.34), 0.30), ((0.30, 0.98), (0.86, 0.72), 0.22)], 2)
    cv = canvas()
    for k in range(6):
        th = math.radians(8 + 15 * k); l = 0.86 - 0.1 * abs(k - 2.5) / 2.5
        leaf(cv, (0.02, 0.02), (0.02 + l * math.cos(th), 0.02 + l * math.sin(th)), W_lance(0.09, 0.6), dark0, dark1, rib=(C(0.30, 0.60, 0.20), 3.0), light=0.25, edge=0.4)
    rgb, a = cv; k = int(0.02 * N); pa = blur(a, k); prgb = blur(rgb * a[..., None], k) / np.maximum(pa, 1e-4)[..., None]
    cells['card3'] = soft_edges(prgb, pa, False)
    cells['card4'] = card([((0.03, 0.03), (0.86, 0.86), 0.36)], 4)
    return cells


def build_atlas():
    cells = paint()
    atlas = np.zeros((4 * CS, 4 * CS, 4), np.float32)
    for name, (cx, cy) in CELL.items():
        rgb, a = cells[name]
        if name not in OPAQUE_CELLS and name not in SOFT_CELLS:          # alpha-test cells: bleed leaf colour into the gaps (no dark fringes in mips)
            pa = blur(a, 24); fill = blur(rgb * a[..., None], 24) / np.maximum(pa, 1e-4)[..., None]
            rgb = rgb * a[..., None] + fill * (1 - a[..., None])
        if name in SOFT_CELLS:
            rgb = np.where(a[..., None] > 1e-3, rgb, C(0.05, 0.30, 0.07))
        small = lambda x: x.reshape(CS, SS, CS, SS, *x.shape[2:]).mean(axis=(1, 3))
        atlas[cy * CS:(cy + 1) * CS, cx * CS:(cx + 1) * CS, :3] = np.clip(small(rgb), 0, 1)
        atlas[cy * CS:(cy + 1) * CS, cx * CS:(cx + 1) * CS, 3] = np.clip(small(a), 0, 1)
    img = bpy.data.images.new('T_Plants', 4 * CS, 4 * CS, alpha=True)
    img.pixels.foreach_set(np.flipud(atlas).ravel())
    path = os.path.join(OUT, 'T_Plants.png'); img.filepath_raw = path; img.file_format = 'PNG'; img.save()
    img.filepath = path; img.reload()
    return img


# =====================================================================================================================
# Geometry
# =====================================================================================================================
OUTV, UP, RIGHT, DOWN = Vector((0, -1, 0)), Vector((0, 0, 1)), Vector((1, 0, 0)), Vector((0, 0, -1))
INS = 3.0 / (4 * CS)                                       # keep UVs 3 px inside their cell


def cuv(cell, s, t):
    cx, cy = CELL[cell]; s = INS * 4 + s * (1 - 8 * INS); t = INS * 4 + t * (1 - 8 * INS)
    return ((cx + s) / 4.0, 1.0 - (cy + 1 - t) / 4.0)


class MB:
    def __init__(self):
        self.v, self.uv, self.col, self.f = [], [], [], []

    def vert(self, co, uv, c=1.0):
        self.v.append(Vector(co)); self.uv.append(uv); self.col.append(c); return len(self.v) - 1

    def face(self, *ix):
        self.f.append(ix)

    def obj(self, name, mat):
        me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in self.v], [], self.f)
        uvl = me.uv_layers.new(name='UVMap')
        for lp in me.loops:
            uvl.data[lp.index].uv = self.uv[lp.vertex_index]
        ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
        for i, c in enumerate(self.col):
            cc = c if isinstance(c, tuple) else (c, c, c)
            ca.data[i].color = (cc[0], cc[1], cc[2], 1.0)
        me.color_attributes.active_color = ca; me.color_attributes.render_color_index = 0
        for p in me.polygons:
            p.use_smooth = True
        me.validate(); me.update()
        o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
        me.materials.append(mat); return o


def rot_toward(d, g, ang):
    k = d.cross(g)
    if k.length < 1e-6:
        return d
    return (Matrix.Rotation(ang, 3, k.normalized()) @ d).normalized()


def blade(mb, cell, base, d0, npref, length, width, nseg=4, droop=0.0, crease=0.0, t=(0.0, 1.0), ao=(0.55, 1.0),
          wscale=None, twist=0.0, s=(0.0, 1.0)):
    """a bent card along a midrib (leaf, frond, petal); crease pushes the midrib out for a V section"""
    p, d = Vector(base), Vector(d0).normalized(); seg = length / nseg; rows = []
    for i in range(nseg + 1):
        u = i / nseg; n = (npref - d * npref.dot(d)); n = n.normalized() if n.length > 1e-6 else OUTV.copy()
        if twist:
            n = (Matrix.Rotation(twist * u, 3, d) @ n).normalized()
        side = d.cross(n).normalized(); w = width * (wscale(u) if wscale else 1.0)
        tt = t[0] + (t[1] - t[0]) * u; c = ao[0] + (ao[1] - ao[0]) * u
        row = [mb.vert(p - side * w / 2, cuv(cell, s[0], tt), c)]
        if crease:
            row.append(mb.vert(p + n * crease * w, cuv(cell, (s[0] + s[1]) / 2, tt), c))
        row.append(mb.vert(p + side * w / 2, cuv(cell, s[1], tt), c))
        rows.append(row)
        p = p + d * seg; d = rot_toward(d, DOWN, droop / nseg)
    for r0, r1 in zip(rows, rows[1:]):
        for j in range(len(r0) - 1):
            mb.face(r0[j], r0[j + 1], r1[j + 1], r1[j])


def tube(mb, cell, pts, radii, sides=6, ao=(0.7, 1.0), trep=1.0, srep=1.0):
    """a tube along points (roots, liana, palm trunk); UV wraps once round, t runs trep times along its length"""
    n = len(pts); rows = []; prev = None
    lens = [0.0]
    for i in range(1, n):
        lens.append(lens[-1] + (pts[i] - pts[i - 1]).length)
    for i in range(n):
        d = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        ref = prev if prev is not None else (OUTV if abs(d.dot(OUTV)) < 0.9 else UP)
        a = (ref - d * ref.dot(d)).normalized(); b = d.cross(a); prev = a
        tt = (lens[i] / lens[-1]) * trep; tt = 1 - abs((tt % 2) - 1)
        c = ao[0] + (ao[1] - ao[0]) * (i / (n - 1))
        row = []
        for k in range(sides + 1):
            th = 2 * math.pi * k / sides; off = a * math.cos(th) + b * math.sin(th)
            row.append(mb.vert(pts[i] + off * radii[i], cuv(cell, k / sides, tt), c))
        rows.append(row)
    for r0, r1 in zip(rows, rows[1:]):
        for k in range(sides):
            mb.face(r0[k], r0[k + 1], r1[k + 1], r1[k])
    # close the far end with a small cap (a point), the near end sits in the wall or the parent
    tip = mb.vert(pts[-1] + (pts[-1] - pts[-2]).normalized() * radii[-1] * 0.8, cuv(cell, 0.5, tt), ao[1])
    for k in range(sides):
        mb.face(rows[-1][k], rows[-1][k + 1], tip)


def curve(p0, p1, sag, n, wiggle=0.0, seed=0, out=0.0):
    r = random.Random(seed); pts = []
    for i in range(n + 1):
        u = i / n; p = p0.lerp(p1, u) + DOWN * sag * 4 * u * (1 - u) + OUTV * out * 4 * u * (1 - u)
        if wiggle and 0 < i < n:
            p += Vector((r.uniform(-1, 1), 0, r.uniform(-1, 1))) * wiggle
        pts.append(p)
    return pts


def fan(i, n, a0, a1, r):
    return math.radians(a0 + (a1 - a0) * (i + 0.5) / n + r.uniform(-8, 8))


# ---------- the pieces ----------
def p_fern(name, cell, n, L, a0, a1, droop, seed, out=0.65, nseg=5):
    mb = MB(); r = random.Random(seed)
    for i in range(n):
        phi = fan(i, n, a0, a1, r); d0 = (OUTV * r.uniform(out * 0.8, out * 1.2) + RIGHT * math.cos(phi) + UP * math.sin(phi)).normalized()
        L_ = L * r.uniform(0.75, 1.05)
        blade(mb, cell, OUTV * 0.02 + RIGHT * r.uniform(-0.02, 0.02), d0, (OUTV + UP * 0.6).normalized(), L_, L_ * 0.55, nseg=nseg,
              droop=droop * r.uniform(0.8, 1.2), crease=0.10, twist=r.uniform(-0.3, 0.3), wscale=lambda u: 0.75 + 0.25 * math.sin(math.pi * min(1, u + 0.2)))
    return mb


def p_leaf(name, seed):
    mb = MB(); r = random.Random(seed)
    for k, (L, phi, out) in enumerate(((0.95, 70, 0.6), (0.7, 120, 0.8), (0.75, 25, 0.7), (0.5, 160, 0.9))):
        d0 = (OUTV * out + RIGHT * math.cos(math.radians(phi)) + UP * math.sin(math.radians(phi))).normalized()
        blade(mb, 'leaf', OUTV * 0.02, d0, (OUTV + UP * 0.4).normalized(), L, L * 0.78, nseg=6, droop=0.9, crease=0.12, twist=r.uniform(-0.25, 0.25))
    return mb


def p_palm(name, seed):
    mb = MB(); r = random.Random(seed)
    pts = [OUTV * 0.03 + UP * 0.0]
    for i in range(1, 6):
        u = i / 5; pts.append(OUTV * (0.03 + 0.35 * u ** 1.4) + UP * (0.95 * u) + RIGHT * 0.05 * math.sin(u * 3))
    tube(mb, 'bark', pts, [0.075 - 0.03 * (i / 5) for i in range(6)], sides=6, ao=(0.55, 0.95), trep=2.0)
    top = pts[-1]
    for i in range(7):
        phi = math.radians(360 * i / 7 + r.uniform(-12, 12)); d0 = (UP * 0.9 + (RIGHT * math.cos(phi) + OUTV * math.sin(phi)) * 1.0).normalized()
        blade(mb, 'palm', top, d0, (OUTV + UP).normalized(), 0.85 * r.uniform(0.85, 1.05), 0.5, nseg=5, droop=1.5, crease=0.08, ao=(0.6, 1.0))
    return mb


def p_vine(name, length, seed):
    mb = MB(); r = random.Random(seed); W = 0.30; nseg = max(2, round(length / W))
    pts = [OUTV * 0.03]
    for i in range(1, nseg + 1):
        u = i / nseg; pts.append(OUTV * (0.03 + 0.05 * math.sin(u * 2.5)) + DOWN * length * u + RIGHT * 0.08 * math.sin(u * 5 + seed))
    for rib, side in ((0, RIGHT), (1, (RIGHT * 0.35 + OUTV).normalized())):
        for i in range(nseg):
            a, b = pts[i], pts[i + 1]; w0 = W * (1 - 0.35 * (i / nseg)) / 2; w1 = W * (1 - 0.35 * ((i + 1) / nseg)) / 2
            c0, c1 = 0.7 + 0.3 * (i / nseg), 0.7 + 0.3 * ((i + 1) / nseg)
            v = [mb.vert(a - side * w0, cuv('vine', 0, 1), c0), mb.vert(a + side * w0, cuv('vine', 1, 1), c0),
                 mb.vert(b + side * w1, cuv('vine', 1, 0), c1), mb.vert(b - side * w1, cuv('vine', 0, 0), c1)]
            mb.face(v[0], v[3], v[2], v[1])
    for k in range(max(2, int(length * 2.2))):                                # a few bigger heart leaves along it
        u = (k + 0.6) / (int(length * 2.2) + 0.5); i = min(int(u * nseg), nseg - 1); p = pts[i].lerp(pts[i + 1], u * nseg - i)
        sd = 1 if k % 2 else -1; d0 = (OUTV * 0.6 + RIGHT * sd * 0.8 + DOWN * 0.5).normalized()
        blade(mb, 'heart', p, d0, OUTV, 0.16 * r.uniform(0.85, 1.2), 0.14, nseg=1, ao=(0.75, 1.0))
    return mb


def p_liana(name, seed):
    mb = MB(); r = random.Random(seed)
    pts = curve(OUTV * 0.03, OUTV * 0.03 + RIGHT * 3.0 + UP * 0.25, 0.85, 14, wiggle=0.015, seed=seed, out=0.28)
    tube(mb, 'bark', pts, [0.04 - 0.008 * abs(0.5 - i / 14) for i in range(15)], sides=6, ao=(0.75, 1.0), trep=5.0)
    for k, u in enumerate((0.22, 0.45, 0.62, 0.8)):                           # short vines hanging off it
        p = pts[int(u * 14)]
        for side in (RIGHT, (RIGHT * 0.35 + OUTV).normalized()):
            L = 0.45 * r.uniform(0.8, 1.2)
            v = [mb.vert(p - side * 0.13, cuv('vine', 0, 1), 0.8), mb.vert(p + side * 0.13, cuv('vine', 1, 1), 0.8),
                 mb.vert(p + DOWN * L + side * 0.1, cuv('vine', 1, 0), 1.0), mb.vert(p + DOWN * L - side * 0.1, cuv('vine', 0, 0), 1.0)]
            mb.face(v[0], v[3], v[2], v[1])
    return mb


def p_roots(name, seed):
    mb = MB(); r = random.Random(seed)
    main = [OUTV * 0.05 + DOWN * 1.7 * (i / 10) + RIGHT * 0.12 * math.sin(i * 0.9) + OUTV * 0.03 * math.sin(i * 1.3) for i in range(11)]
    tube(mb, 'bark', main, [0.09 - 0.068 * (i / 10) for i in range(11)], sides=5, ao=(0.6, 1.0), trep=3.0)
    for k, (u, sd, L) in enumerate(((0.22, -1, 0.75), (0.42, 1, 0.65), (0.62, -1, 0.5))):
        p0 = main[int(u * 10)]
        pts = [p0 + (RIGHT * sd * 0.6 + DOWN * 0.8).normalized() * L * (i / 5) + OUTV * (0.02 - 0.03 * (i / 5)) + DOWN * 0.04 * math.sin(i) for i in range(6)]
        tube(mb, 'bark', pts, [0.048 - 0.034 * (i / 5) for i in range(6)], sides=5, ao=(0.7, 1.0), trep=1.5)
    return mb


def p_flowers(name, cell, n, size, seed):
    mb = MB(); r = random.Random(seed)
    for i in range(6):                                                        # a bed of leaves
        phi = fan(i, 6, 0, 360, r); d0 = (OUTV * 0.9 + RIGHT * math.cos(phi) + UP * math.sin(phi)).normalized()
        blade(mb, 'heart', OUTV * 0.02, d0, (OUTV + UP * 0.5).normalized(), 0.40 * r.uniform(0.85, 1.15), 0.30, nseg=3, droop=0.6, crease=0.12)
    for i in range(n):                                                        # flowers on short stems
        phi = fan(i, n, 0, 360, r); rr = r.uniform(0.17, 0.33) if i else 0.06   # never 0: a stem straight out of the wall has no side
        head = OUTV * r.uniform(0.18, 0.30) + (RIGHT * math.cos(phi) + UP * math.sin(phi)) * rr
        blade(mb, 'blade', OUTV * 0.03, (head - OUTV * 0.03).normalized(), OUTV, (head - OUTV * 0.03).length, 0.05, nseg=1, s=(0.42, 0.58), t=(0.02, 0.6))
        sz = size * r.uniform(0.85, 1.15); nrm = (OUTV * 1.0 + UP * 0.35 + (head - OUTV * head.dot(OUTV)) * 1.5).normalized()
        a = (UP - nrm * UP.dot(nrm)).normalized(); b = nrm.cross(a)
        for (aa, bb) in ((a, b), ((a + nrm * 0.9).normalized(), b)):          # two crossed cards: reads from the front and the side
            v = [mb.vert(head - aa * sz / 2 - bb * sz / 2, cuv(cell, 0, 0)), mb.vert(head - aa * sz / 2 + bb * sz / 2, cuv(cell, 1, 0)),
                 mb.vert(head + aa * sz / 2 + bb * sz / 2, cuv(cell, 1, 1)), mb.vert(head + aa * sz / 2 - bb * sz / 2, cuv(cell, 0, 1))]
            mb.face(v[0], v[3], v[2], v[1])
    return mb


def p_moss(name, w, h, depth, segs, rings, seed):
    """a thick, puffy moss cushion on the wall: a domed body with steep soft sides and a lumpy top, a scalloped fringe that
    hangs over the lower edge, and an under-ring tucked 1.5 cm into the rock. COLOR_0 runs from a light top to a dark base."""
    mb = MB(); r = random.Random(seed); ph = [r.uniform(0, 6.28) for _ in range(6)]
    lumps = [(r.uniform(-0.6, 0.6), r.uniform(-0.5, 0.6), r.uniform(0.25, 0.45), r.uniform(0.10, 0.22)) for _ in range(5)]
    def outline(th):
        o = 1 + 0.07 * math.sin(3 * th + ph[0]) + 0.05 * math.sin(5 * th + ph[1])
        lo = max(0.0, -math.sin(th))                                       # lower half: scalloped lobes that hang down
        return o + 0.10 * lo * (0.5 + 0.5 * math.cos(segs * 0.5 * th + ph[2]))
    def height(u, v, rr):                                                  # u, v in -1..1 over the ellipse
        dome = (max(0.0, 1 - rr ** 2.2)) ** 0.42                         # steep, puffy sides
        bump = sum(a_ * math.exp(-((u - cx) ** 2 + (v - cy) ** 2) / (rad * rad)) for cx, cy, rad, a_ in lumps)
        bump += 0.05 * math.sin(5 * u + ph[3]) * math.sin(4 * v + ph[4])
        return depth * dome * (1 + bump)
    LIGHT, DARK = (1.0, 1.0, 0.82), (0.36, 0.48, 0.30)
    def col(rr, v, y):
        t = max(0.0, min(1.0, 0.55 * (1 - rr ** 1.6) + 0.30 * (0.5 + 0.5 * v) + 0.15 * (-y / max(depth, 1e-3))))
        return tuple(DARK[i] + (LIGHT[i] - DARK[i]) * t for i in range(3))
    cy0 = 0.08                                                             # dome peak sits a little above centre
    y = height(0, cy0, 0); ctr = mb.vert((0, -y, h / 2 * cy0), cuv('moss', 0.5, 0.5), col(0, cy0, -y))
    rows = []
    for k in range(1, rings + 1):
        rr = k / rings; row = []
        for j in range(segs):
            th = 2 * math.pi * j / segs + (0.5 / segs if k % 2 else 0); o = outline(th) * rr
            u, v = math.cos(th) * o, math.sin(th) * o
            yy = height(u, v, rr); x, z = u * w / 2, v * h / 2 + cy0 * h / 2 * (1 - rr)
            if v < 0:
                z -= h * 0.10 * rr ** 3 * (-v)                               # the lower fringe sags
            row.append(mb.vert((x, -yy, z), cuv('moss', 0.5 + 0.42 * u, 0.5 + 0.42 * v), col(rr, v, -yy)))
        rows.append(row)
    under = []                                                             # the fringe curls back under into the rock
    for j in range(segs):
        th = 2 * math.pi * j / segs + (0.5 / segs if rings % 2 else 0); o = outline(th) * 0.97
        u, v = math.cos(th) * o, math.sin(th) * o
        z = v * h / 2 - (h * 0.10 * (-v) if v < 0 else 0) + (0.02 if v < 0 else -0.01)
        under.append(mb.vert((u * w / 2 * 0.98, 0.015, z), cuv('moss', 0.5 + 0.44 * u, 0.5 + 0.44 * v), DARK))
    rows.append(under)
    for j in range(segs):
        mb.face(ctr, rows[0][j], rows[0][(j + 1) % segs])
    for r0, r1 in zip(rows, rows[1:]):
        for j in range(segs):
            j1 = (j + 1) % segs
            mb.face(r0[j], r1[j], r1[j1], r0[j1])
    return mb


def p_butterfly(name):
    mb = MB(); W, H = 0.09, 0.14                                              # span 0.18, height 0.14, body along +Z (glTF +Y)
    a, b = mb.vert((0, 0, -H / 2), cuv('butterfly', 0.5, 0)), mb.vert((0, 0, H / 2), cuv('butterfly', 0.5, 1))
    l0, l1 = mb.vert((-W, -0.025, -H / 2), cuv('butterfly', 0, 0)), mb.vert((-W, -0.025, H / 2), cuv('butterfly', 0, 1))
    r0, r1 = mb.vert((W, -0.025, -H / 2), cuv('butterfly', 1, 0)), mb.vert((W, -0.025, H / 2), cuv('butterfly', 1, 1))
    mb.face(l0, a, b, l1); mb.face(a, r0, r1, b)
    return mb


def p_card(name, cell, anchor):
    """a 1 x 1 m soft leaf card facing +Z (glTF) with its origin at the anchor corner"""
    mb = MB(); x0, z0 = {'bl': (0, 0), 'tl': (0, -1)}[anchor]
    v = [mb.vert((x0, 0, z0), cuv(cell, 0, 0)), mb.vert((x0 + 1, 0, z0), cuv(cell, 1, 0)),
         mb.vert((x0 + 1, 0, z0 + 1), cuv(cell, 1, 1)), mb.vert((x0, 0, z0 + 1), cuv(cell, 0, 1))]
    mb.face(*v)
    return mb


# =====================================================================================================================
def mat(name, img, mode):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes.get('Principled BSDF')
    tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = img; tx.interpolation = 'Linear'
    nt.links.new(tx.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.62 if mode != 'OPAQUE' else 0.9
    if mode == 'MASK':
        rd = nt.nodes.new('ShaderNodeMath'); rd.operation = 'ROUND'; nt.links.new(tx.outputs['Alpha'], rd.inputs[0]); nt.links.new(rd.outputs[0], b.inputs['Alpha'])
    elif mode == 'BLEND':
        nt.links.new(tx.outputs['Alpha'], b.inputs['Alpha'])
    m.use_backface_culling = mode == 'OPAQUE'
    return m


bpy.ops.wm.read_factory_settings(use_empty=True)
img = build_atlas()
M_OP, M_LEAF, M_SOFT = mat('M_Plant', img, 'OPAQUE'), mat('M_Plant_Leaf', img, 'MASK'), mat('M_Plant_Soft', img, 'BLEND')

PIECES = [
    ('SM_Plant_Fern_1', lambda: p_fern('', 'fern', 8, 0.70, -30, 210, 1.3, 1), M_LEAF, 'wall fern, fronds all round, upper half fuller'),
    ('SM_Plant_Fern_2', lambda: p_fern('', 'fern_b', 6, 1.00, 20, 160, 1.0, 2, out=0.5), M_LEAF, 'tall upright fern fan'),
    ('SM_Plant_Fern_3', lambda: p_fern('', 'fern', 7, 0.80, 195, 345, 1.8, 6, out=0.8), M_LEAF, 'hanging fern under a ledge or bulge'),
    ('SM_Plant_Moss_1', lambda: p_moss('', 0.38, 0.30, 0.15, 10, 3, 1), M_OP, 'moss cushion S, 0.35 m'),
    ('SM_Plant_Moss_2', lambda: p_moss('', 0.68, 0.48, 0.24, 13, 3, 2), M_OP, 'moss cushion M, 0.65 m'),
    ('SM_Plant_Moss_3', lambda: p_moss('', 1.08, 0.70, 0.33, 16, 4, 3), M_OP, 'moss cushion L, 1.05 m'),
    ('SM_Plant_Moss_4', lambda: p_moss('', 1.60, 0.95, 0.42, 18, 5, 4), M_OP, 'moss cushion XL, 1.6 m'),
    ('SM_Plant_Vine_1', lambda: p_vine('', 1.0, 1), M_LEAF, 'hanging vine 1 m'),
    ('SM_Plant_Vine_2', lambda: p_vine('', 2.0, 2), M_LEAF, 'hanging vine 2 m'),
    ('SM_Plant_Vine_3', lambda: p_vine('', 3.5, 3), M_LEAF, 'hanging vine 3.5 m'),
    ('SM_Plant_Liana_1', lambda: p_liana('', 1), M_LEAF, 'woody liana swag, 3 m to the right (+X), sags 0.85 m, short vines off it'),
    ('SM_Plant_FlowerOrange_1', lambda: p_flowers('', 'flower_o', 6, 0.27, 1), M_LEAF, 'orange flower cluster, 6 blooms on a leaf bed'),
    ('SM_Plant_FlowerBlue_1', lambda: p_flowers('', 'flower_b', 7, 0.21, 2), M_LEAF, 'blue flower cluster, 7 blooms on a leaf bed'),
    ('SM_Plant_Leaf_1', lambda: p_leaf('', 1), M_LEAF, 'big jungle leaves, 4, up to 0.95 m'),
    ('SM_Plant_Palm_1', lambda: p_palm('', 1), M_LEAF, 'small palm growing out of a ledge or crack, about 1.4 m'),
    ('SM_Plant_Roots_1', lambda: p_roots('', 1), M_OP, 'tree roots down the rock, 1.7 m, three branches'),
    ('SM_Plant_Butterfly_1', lambda: p_butterfly(''), M_LEAF, 'butterfly: two wing quads hinged on the body line (x = 0), wings at x < 0 and x > 0'),
    ('SM_Plant_Card_1', lambda: p_card('', 'card1', 'bl'), M_SOFT, 'foreground leaves from the bottom-left corner (1 x 1 m, origin bottom-left)'),
    ('SM_Plant_Card_2', lambda: p_card('', 'card2', 'tl'), M_SOFT, 'foreground leaves hanging from the top-left corner (origin top-left)'),
    ('SM_Plant_Card_3', lambda: p_card('', 'card3', 'bl'), M_SOFT, 'foreground fern frond leaning in from the bottom-left'),
    ('SM_Plant_Card_4', lambda: p_card('', 'card4', 'bl'), M_SOFT, 'one big foreground leaf, bottom-left to top-right'),
]

report = {}
for i, (name, fn, m, about) in enumerate(PIECES):
    o = fn().obj(name, m)
    me = o.data; tris = sum(len(p.vertices) - 2 for p in me.polygons)
    bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
    lo = [min(v[k] for v in bb) for k in range(3)]; hi = [max(v[k] for v in bb) for k in range(3)]
    # report in glTF axes: x, y = Blender z, z = -Blender y
    report[name] = {'tris': tris, 'material': m.name, 'about': about,
                    'gltf_min': [round(lo[0], 3), round(lo[2], 3), round(-hi[1], 3)], 'gltf_max': [round(hi[0], 3), round(hi[2], 3), round(-lo[1], 3)]}
print('PLANTS_REPORT ' + json.dumps({k: v['tris'] for k, v in report.items()}))

# export every piece at its origin (the attach point), then lay them out for the .blend
for o in bpy.context.scene.objects:
    o.select_set(True)
kw = dict(filepath=os.path.join(OUT, 'climb2-plants.glb'), export_format='GLB', use_selection=True, export_yup=True, export_apply=True,
          export_texcoords=True, export_normals=True, export_materials='EXPORT', export_image_format='WEBP', export_image_quality=90,
          export_vertex_color='ACTIVE', export_animations=False)
bpy.ops.export_scene.gltf(**kw)
for i, o in enumerate(sorted(bpy.context.scene.objects, key=lambda o: o.name)):
    o.location = ((i % 6) * 2.2, 0, -(i // 6) * 2.4)
json.dump({'about': 'Jungle Climb plant kit: glTF +Y up, +Z out of the wall, origin at the attach point, metres. Bounds in glTF axes.',
           'atlas': 'T_Plants (1024 px WebP in the GLB), cells ' + ', '.join(f'{k} {v}' for k, v in CELL.items()),
           'pieces': report}, open(os.path.join(OUT, 'plants.json'), 'w'), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'climb2-plants.blend'), compress=True)
print('PLANTS_DONE')
