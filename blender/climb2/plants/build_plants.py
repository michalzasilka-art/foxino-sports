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
TOON = True                               # cartoon-with-outline look: flat colour, 2 tone steps, one dark vein, crisp alpha, no AO gradients
CS, SS = 256, 2
N = CS * SS
CELL = {'fern': (0, 0), 'brom': (1, 0), 'palm': (2, 0), 'leaf': (3, 0),
        'vine': (0, 1), 'heart': (1, 1), 'flower_o': (2, 1), 'flower_b': (3, 1),
        'moss': (0, 2), 'bark': (1, 2), 'butterfly': (2, 2), 'strap': (3, 2),
        'cards': (0, 3), 'maiden': (1, 3), 'fringe': (2, 3), 'monstera': (3, 3)}
OPAQUE_CELLS = {'moss', 'bark'}
SOFT_CELLS = set() if TOON else {'cards'}                    # the four blurred foreground cards share one cell, a quadrant each (blur needs no pixels)
CARD_Q = {1: (0, 1), 2: (1, 1), 3: (0, 0), 4: (1, 0)}   # card -> (column, row from the bottom) quadrant
_x = (np.arange(N) + 0.5) / N
S, T = np.meshgrid(_x, 1.0 - _x)          # s left->right, t bottom->top (row 0 is the top of the cell)
PX = 1.0 / N
C = lambda *c: np.array(c, dtype=np.float32)
HEX = lambda h: C(*[int(h[i:i + 2], 16) / 255.0 for i in (1, 3, 5)])
MOSS_LIT, MOSS_DARK = HEX('#9ccc3c'), HEX('#4f8a2a')
LIME_LIT, LIME_SHD = HEX('#a6d93a'), HEX('#3f8f2a')                     # toon ref greens (toon1-gameplay, toon2-zones-summit)
MOSS_DRIP = MOSS_LIT + (MOSS_DARK - MOSS_LIT) * 0.45      # shadow half of the light drips (toon refs: lime moss draping over the rock)


def tones(c0, c1):
    """the lit and shadow tone of a c0 -> c1 ramp (lit is the brighter one)"""
    a, b = c0 + (c1 - c0) * 0.90, c0 + (c1 - c0) * 0.36
    lum = lambda c: float(c @ C(0.3, 0.59, 0.11))
    lit, shd = (a, b) if lum(a) >= lum(b) else (b, a)
    if lit[1] > lit[0] and lit[1] > lit[2]:                                    # greens: pull toward the toon refs' lime lit side and mid-green shadow
        lit = lit * 0.45 + LIME_LIT * 0.55; shd = shd * 0.45 + LIME_SHD * 0.55
    return lit, shd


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
    if TOON:                                                                   # cartoon: flat lit half, flat shadow half, one dark vein
        lit, shd = tones(c0, c1)
        col = shd + (lit - shd) * np.clip(d * L / PX + 0.5, 0, 1)[..., None]
        if rib is not None:
            r = np.clip((rib[1] * 0.75 * PX - np.abs(d) * L) / PX + 0.5, 0, 1) * (ac < 0.86) * (ac > 0.015)
            col = col + (shd * 0.55 - col) * r[..., None]
        put(cv, cov, col, w_)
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
            if TOON:                                                           # one flat tone per leaflet: lit on one side of the midrib, shadow on the other
                tn = tones(c0, tipc if tipc is not None else c1)[0 if sd < 0 else 1]; leaf(cv, b, tp, W_lance(W, 0.7), tn, tn)
                continue
            leaf(cv, b, tp, W_lance(W, 0.7), c0 * (0.85 + 0.15 * u), (tipc if tipc is not None else c1), veins=0, light=0.22, edge=0.35)
    # the midrib on top
    ts = np.clip((T - t0) / (t1 - t0), 0, 1); xs = 0.5 + curve * np.sin(np.pi * ts)
    wd = (3.5 - 2.5 * ts) * PX
    cov = np.clip((wd - np.abs(S - xs)) / PX + 0.5, 0, 1) * (T > t0) * (T < t1)
    put(cv, cov, tones(c0, c1)[1] * 0.55 if TOON else ribc)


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
    cv = canvas(); frond(cv, 10 if TOON else 22, 0.50 if TOON else 0.45, 56, 0.34 if TOON else 0.22, C(0.08, 0.40, 0.04), C(0.58, 0.95, 0.14), C(0.32, 0.58, 0.10), curve=0.0); cells['fern'] = cv
    # --- bromeliad strap leaves: green outer leaf in the left half, red-orange inner leaf in the right half ---
    cv = canvas(); W_strap = lambda a: 0.20 * np.sin(np.pi * np.clip(a, 0, 1) ** 0.7) ** 0.4 * (1 - 0.35 * a)
    leaf(cv, (0.25, 0.02), (0.25, 0.985), W_strap, C(0.10, 0.42, 0.06), C(0.48, 0.86, 0.16), rib=(C(0.30, 0.62, 0.12), 2.0),
         light=0.25, edge=0.3, gloss=0.45)
    leaf(cv, (0.75, 0.02), (0.75, 0.985), W_strap, C(0.98, 0.66, 0.08), C(0.92, 0.07, 0.04), rib=(C(1.0, 0.55, 0.10), 2.0),
         light=0.25, edge=0.3, gloss=0.45)
    cells['brom'] = cv
    cv = canvas(); frond(cv, 12 if TOON else 22, 0.47, 38, 0.18 if TOON else 0.12, C(0.05, 0.36, 0.06), C(0.40, 0.82, 0.12), C(0.42, 0.40, 0.14), curve=0.0); cells['palm'] = cv
    # --- elephant ear: a big glossy heart leaf with two lobes and a notch at the stalk (the stalk itself is geometry) ---
    HP, HA = (0.5, 0.40), 0.36                                                # stalk point and size of the big heart leaves
    def heart_r(th):                                                           # outline radius by angle from 'up' (th = 0 at the tip)
        q = (np.abs(th) / np.pi) ** 3
        return HA * (0.15 + 0.85 * (1 - q)) * (1 + 0.6 * np.maximum(0, np.cos(th)) ** 6)
    def big_heart(cv, c0, c1, ribc, veinc, split=False):
        """elephant ear / monstera: one heart outline around the stalk point, palmate veins, a glossy band; split cuts slits and holes"""
        dx, dy = S - HP[0], T - HP[1]; th = np.arctan2(dx, dy); rp = np.hypot(dx, dy); R_ = heart_r(th)
        cov = np.clip((R_ - rp) / PX + 0.5, 0, 1); u = np.clip(rp / R_, 0, 1)
        if TOON:
            lit, shd = tones(c0, c1); col = shd + (lit - shd) * np.clip(dx / PX + 0.5, 0, 1)[..., None]
            v = np.clip((2.6 * PX * (1.2 - 0.6 * u) - np.abs(dx)) / PX + 0.5, 0, 1) * (dy > 0) * (u < 0.9)
            col = col + (shd * 0.55 - col) * v[..., None]
        else:
            g = np.clip((dy + 0.2) / 0.8, 0, 1)[..., None]
            col = c0 + (c1 - c0) * g ** 0.8
            shade = (1 + 0.18 * np.sign(dx)) * (1 - 0.32 * sstep(0.75, 1.0, u)) + 0.35 * np.exp(-((u - 0.55) / 0.16) ** 2) * (dx > 0) * (dy > 0)
            col = col * shade[..., None]
        for k in (range(-4, 5) if not TOON else ()):                                                 # palmate veins from the stalk point
            va = k * math.radians(27) + (math.radians(6) * k / 4 if k else 0)
            if abs(va) > math.radians(150):
                continue
            dth = np.abs(((th - va + np.pi) % (2 * np.pi)) - np.pi) * rp
            wv = (3.0 if k == 0 else 1.8) * PX * (1.2 - 0.6 * u)
            v = np.clip((wv - dth) / PX + 0.5, 0, 1) * (u < 0.94) * (rp > 0.01)
            col = col + ((ribc if k == 0 else veinc) - col) * (0.8 * v)[..., None]
        if split:
            cut = np.zeros_like(cov)
            for k in (range(-3, 3) if TOON else range(-4, 4)):
                sa = (k + 0.5) * math.radians(34 if TOON else 27)
                if abs(sa) > math.radians(140):
                    continue
                dth = np.abs(((th - sa + np.pi) % (2 * np.pi)) - np.pi) * rp
                cut = np.maximum(cut, (dth < (0.032 if TOON else 0.024) * (0.4 + u)) * (u > (0.50 if TOON else 0.42)))             # slits from the edge in, between the veins
                hx, hy = HP[0] + 0.33 * float(heart_r(np.array(sa))) * math.sin(sa), HP[1] + 0.33 * float(heart_r(np.array(sa))) * math.cos(sa)
                if abs(sa) < math.radians(110):
                    cut = np.maximum(cut, np.hypot(S - hx, T - hy) < (0.040 if TOON else 0.034))    # holes beside the midrib
            cov = cov * (1 - sstep(0.3, 0.7, blur(cut.astype(np.float32), 1)))
        put(cv, cov, col)
    cv = canvas(); big_heart(cv, C(0.06, 0.40, 0.06), C(0.38, 0.82, 0.12), C(0.72, 0.94, 0.42), C(0.56, 0.90, 0.32)); cells['leaf'] = cv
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
    # --- orange hibiscus-like bloom: five broad round petals, a deeper centre, a yellow stamen column ---
    cv = canvas()
    for k in range(5):
        th = math.radians(90 + 72 * k + 8); tip = (0.5 + 0.48 * math.cos(th), 0.5 + 0.48 * math.sin(th))
        leaf(cv, (0.5, 0.5), tip, lambda a: 0.50 * np.sin(np.pi * np.clip(a, 0, 1) ** 0.6) ** 0.45, C(1.0, 0.60, 0.04), C(0.98, 0.32, 0.0),
             rib=None if TOON else (C(0.95, 0.28, 0.0), 1.5), veins=4, vein_col=C(1.0, 0.55, 0.08), light=0.14, edge=0.28)
    r = np.hypot(S - 0.5, T - 0.5); put(cv, np.clip((0.12 - r) / PX + 0.5, 0, 1) if TOON else sstep(0.16, 0.06, r), C(0.88, 0.12, 0.04) if TOON else C(0.92, 0.26, 0.02))
    col_t = np.clip((T - 0.5) / 0.18, 0, 1); xs = 0.5 + 0.10 * col_t
    put(cv, np.clip((0.012 - np.abs(S - xs)) / PX + 0.5, 0, 1) * (T > 0.5) * (T < 0.68), C(1.0, 0.88, 0.30))
    for dx_, dy_ in ((0.0, 0.0), (0.02, 0.015), (-0.018, 0.02), (0.012, -0.018), (-0.01, -0.012)):
        put(cv, np.clip((0.013 - np.hypot(S - 0.6 - dx_, T - 0.69 - dy_)) / PX + 0.5, 0, 1), C(1.0, 0.92, 0.25))
    cells['flower_o'] = cv
    cv = canvas()
    for k in range(5):
        th = math.radians(90 + 72 * k); tip = (0.5 + 0.46 * math.cos(th), 0.5 + 0.46 * math.sin(th))
        leaf(cv, (0.5, 0.5), tip, lambda a: 0.46 * np.sin(np.pi * a ** 0.65) ** 0.5, C(0.85, 0.93, 1.0), C(0.20, 0.45, 1.0),
             rib=None if TOON else (C(0.10, 0.22, 0.75), 1.5), light=0.12, edge=0.3)
    r = np.hypot(S - 0.5, T - 0.5); put(cv, np.clip((0.08 - r) / PX + 0.5, 0, 1), C(1.0, 1.0, 1.0))
    put(cv, np.clip((0.035 - r) / PX + 0.5, 0, 1), C(1.0, 0.82, 0.15))
    cells['flower_b'] = cv
    # --- moss: bright cushions of tufts (opaque) ---
    cv = canvas(); f = fbm(3)
    base = C(0.28, 0.58, 0.07) + (C(0.66, 0.90, 0.17) - C(0.28, 0.58, 0.07)) * f[..., None]; cv[0][:] = base; cv[1][:] = 1
    R = np.random.default_rng(5)
    for _ in range(1400):
        cx, cy, rr = R.random(), R.random(), R.uniform(0.008, 0.028)
        w_ = window(cx - rr, cx + rr, cy - rr, cy + rr); d = np.hypot(S[w_] - cx, T[w_] - cy)
        if d.size:
            m = np.clip((rr - d) / PX + 0.5, 0, 1); g = np.clip(1 - d / rr, 0, 1)[..., None]
            hi = C(0.84, 1.0, 0.30) * R.uniform(0.88, 1.0); lo = C(0.22, 0.52, 0.06)
            put(cv, m, lo + (hi - lo) * (0.25 + 0.75 * g ** 0.7), w_)
    cv[1][:] = 1
    if TOON:
        dx, dy = S - 0.5, T - 0.55; th = np.arctan2(dy, dx); rp = np.hypot(dx, dy)
        rb = 0.25 + 0.03 * np.abs(np.sin(5.5 * th))                     # scallops: rounded bumps round the cap edge
        cap = np.clip((rb - rp) / PX + 0.5, 0, 1)
        cv[0][:] = MOSS_DARK + (MOSS_LIT - MOSS_DARK) * cap[..., None]
        for cx, cy, rr in ((0.40, 0.66, 0.05), (0.58, 0.70, 0.04), (0.47, 0.55, 0.035), (0.63, 0.58, 0.03)):   # a few clean light puffs on the cap
            put(cv, np.clip((rr - np.hypot(S - cx, T - cy)) / PX + 0.5, 0, 1), MOSS_LIT * 1.08)
        cv[1][:] = 1
    cells['moss'] = cv
    # --- bark / roots (opaque) ---
    cv = canvas(); f = fbm(9, scales=(4, 8, 16), amps=(1, 0.5, 0.3))
    st = noise(64, 21); st = np.repeat(st[N // 2:N // 2 + 1, :], N, axis=0)   # vertical streaks
    g = 0.55 * f + 0.45 * st; col = C(0.20, 0.12, 0.06) + (C(0.52, 0.36, 0.20) - C(0.20, 0.12, 0.06)) * g[..., None]
    groove = sstep(0.0, 0.05, np.abs(((S * 7 + 0.3 * f) % 1.0) - 0.5) - 0.42)
    col = col * (1 - 0.35 * groove)[..., None]
    mossy = 0.85 * sstep(0.78, 0.86, fbm(13, scales=(8, 16), amps=(1, 0.5)))[..., None]
    col = col * (1 - mossy) + (C(0.25, 0.60, 0.08) + 0.15 * f[..., None]) * mossy
    if TOON:
        x = (S * 6 + 0.06 * np.sin(T * 2 * np.pi * 2)) % 1.0
        col = np.where((np.abs(x - 0.5) > 0.40)[..., None], C(0.42, 0.27, 0.13), C(0.74, 0.54, 0.31)) * np.ones((N, N, 1), np.float32)
        col = np.where(((S * 6) % 1.0 < 0.5)[..., None] & (np.abs(x - 0.5) <= 0.40)[..., None], C(0.62, 0.43, 0.23), col)
    cv = (col.astype(np.float32), np.ones((N, N), np.float32)); cells['bark'] = cv
    # --- butterfly: left wing in the left half, mirrored on the right, the body down the middle ---
    cv = canvas()
    def wing_cov(cx, cy, rx, ry, rot):
        c, s_ = math.cos(rot), math.sin(rot); x, y = S - cx, T - cy; u = (x * c + y * s_) / rx; v = (-x * s_ + y * c) / ry
        return np.hypot(u, v)
    e1 = wing_cov(0.29, 0.66, 0.23, 0.13, math.radians(-32)); e1 = np.minimum(e1, wing_cov(0.36, 0.57, 0.13, 0.12, 0)); e2 = wing_cov(0.34, 0.36, 0.15, 0.16, math.radians(-30))
    e = np.minimum(e1, e2); half = (S < 0.5)
    cov = np.clip((1 - e) / 0.012 + 0.5, 0, 1) * half
    inner = C(0.30, 0.86, 1.0); outer = C(0.03, 0.30, 0.95)                    # morpho blue, brightest near the body
    col = inner + (outer - inner) * np.clip(e, 0, 1)[..., None] ** 1.3
    col = col * (1 - 0.94 * sstep(0.70, 0.78, e))[..., None]
    if TOON:
        col = np.where((e < 0.45)[..., None], C(0.32, 0.82, 1.0), C(0.04, 0.42, 0.98)); col = np.where((e > 0.74)[..., None], C(0.06, 0.05, 0.10), col)                   # wide dark border
    put(cv, cov, col)
    def on_ring(cx, cy, rx, ry, rot, phi, k=0.86):                             # a point on the wing's border band
        c, s_ = math.cos(rot), math.sin(rot); u, v = k * math.cos(phi), k * math.sin(phi)
        return cx + rx * u * c - ry * v * s_, cy + rx * u * s_ + ry * v * c
    for wing, phis in (((0.29, 0.66, 0.23, 0.13, math.radians(-32)), (120, 140, 160, 180, 200)), ((0.34, 0.36, 0.15, 0.16, math.radians(-30)), (190, 215, 240, 265))):
        for ph_ in phis:
            px_, py_ = on_ring(*wing, math.radians(ph_))
            if e1[int((1 - py_) * N) % N, int(px_ * N) % N] < 0.70 and wing[1] < 0.5:
                continue                                                       # hidden under the forewing
            put(cv, np.clip((0.011 - np.hypot(S - px_, T - py_)) / PX + 0.5, 0, 1) * half, C(1, 1, 1))
    for t_ in np.linspace(0, 1, 40):                                           # antenna with a knob (left half, mirrored below)
        put(cv, np.clip((0.006 - np.hypot(S - (0.49 - 0.06 * t_), T - (0.77 + 0.16 * t_))) / PX + 0.5, 0, 1), C(0.06, 0.05, 0.07))
    put(cv, np.clip((0.012 - np.hypot(S - 0.43, T - 0.93)) / PX + 0.5, 0, 1), C(0.06, 0.05, 0.07))
    rgb, a = cv; rgb[:, N // 2:] = rgb[:, :N // 2][:, ::-1]; a[:, N // 2:] = a[:, :N // 2][:, ::-1]
    body = np.clip((0.022 - np.abs(S - 0.5) * (1 + 0.6 * np.abs(T - 0.52) / 0.25)) / PX + 0.5, 0, 1) * (T > 0.27) * (T < 0.77)
    put(cv, body, C(0.10, 0.08, 0.12))
    put(cv, np.clip((0.026 - np.hypot(S - 0.5, T - 0.765)) / PX + 0.5, 0, 1), C(0.10, 0.08, 0.12))
    cells['butterfly'] = cv
    # --- bird's-nest fern: one wide, wavy, glossy strap leaf with a dark midrib ---
    cv = canvas()
    leaf(cv, (0.5, 0.02), (0.5, 0.985), lambda a: 0.23 * np.sin(np.pi * np.clip(a, 0, 1) ** 0.8) ** 0.5 * (1 + 0.09 * np.sin(28 * a)),
         C(0.16, 0.52, 0.06), C(0.62, 0.93, 0.18), rib=(C(0.22, 0.34, 0.08), 2.5), veins=12, vein_col=C(0.55, 0.88, 0.25), light=0.25, edge=0.3, gloss=0.45)
    cells['strap'] = cv
    # --- maidenhair frond: a thin dark stem with round fan-shaped leaflets ---
    cv = canvas()
    stem_x = lambda t: 0.5 + 0.10 * np.sin(np.pi * np.clip(t, 0, 1) * 0.9)
    nl = 7 if TOON else 11
    for i in range(nl):
        t = 0.22 + (0.105 if TOON else 0.072) * i; x0 = float(stem_x(t)); sd = -1 if i % 2 else 1; l = (0.25 if TOON else 0.17) * (1 - 0.45 * i / (nl - 1))
        th = math.radians(62 - 3 * i)
        leaf(cv, (x0, t), (x0 + sd * l * math.sin(th), t + l * math.cos(th)), lambda a: 0.55 * np.sin(np.pi * np.clip(a, 0, 1) ** 0.45) ** 0.5,
             *((tones(C(0.40, 0.74, 0.10), C(0.74, 0.97, 0.28))[i % 2],) * 2 if TOON else (C(0.40, 0.74, 0.10), C(0.74, 0.97, 0.28))), veins=4, vein_col=C(0.82, 1.0, 0.40), light=0.2, edge=0.3)
    put(cv, np.clip(((2.6 - 1.5 * T) * PX - np.abs(S - stem_x(T))) / PX + 0.5, 0, 1) * (T > 0.01) * (T < 0.97), C(0.12, 0.10, 0.06))
    cells['maiden'] = cv
    # --- moss fringe: strands hanging from a solid top band, bristly, tips brighter ---
    cv = canvas(); R2 = np.random.default_rng(8)
    for i in range(14):
        x0 = 0.04 + 0.068 * i + R2.uniform(-0.025, 0.025); tb = R2.uniform(0.05, 0.55); x1 = x0 + R2.uniform(-0.07, 0.07)
        leaf(cv, (x0, 0.995), (x1, tb), W_lance(R2.uniform(0.035, 0.07), 0.4), C(0.40, 0.70, 0.09), C(0.78, 0.98, 0.28), light=0.15, edge=0.2)
        for k in range(int((0.99 - tb) / 0.045)):
            u = (k + 0.5) * 0.045 / (0.99 - tb); xb, tb_ = x0 + (x1 - x0) * u, 0.99 - (0.99 - tb) * u
            for sd in (-1, 1):
                l = 0.05 * (1 - 0.5 * u)
                leaf(cv, (xb, tb_), (xb + sd * l * 0.75, tb_ - l * 0.66), W_lance(0.12, 0.5), C(0.44, 0.74, 0.10), C(0.80, 0.98, 0.30), light=0.1, edge=0.2)
    if TOON:                                                                   # a moss skirt: solid band, a hem of round-ended tongues, lit left halves
        cv = canvas(); R2 = np.random.default_rng(8); k_ = 3; wdt = 1.0 / k_
        band = np.clip((T - 0.80) / PX + 0.5, 0, 1); put(cv, band, MOSS_DRIP)
        for i in range(-1, k_ + 1):
            cx = (i + 0.5) * wdt; ln = R2.uniform(0.45, 0.80); rx = wdt * 0.56
            body = np.clip((rx - np.abs(S - cx)) / PX + 0.5, 0, 1) * np.clip((T - (1 - ln + rx)) / PX + 0.5, 0, 1)
            cap = np.clip((rx - np.hypot((S - cx), (T - (1 - ln + rx)))) / PX + 0.5, 0, 1)
            cov = np.maximum(body, cap) * (T < 0.995)
            col = np.where((S < cx)[..., None], MOSS_LIT, MOSS_DRIP)
            put(cv, cov, col)
    cells['fringe'] = cv
    # --- monstera: the big heart leaf with split slits and holes ---
    cv = canvas(); big_heart(cv, C(0.05, 0.36, 0.06), C(0.28, 0.72, 0.12), C(0.60, 0.88, 0.36), C(0.44, 0.82, 0.28), split=True)
    cells['monstera'] = cv
    # --- foreground cards: big leaf silhouettes, heavily blurred (out of focus), soft alpha ---
    dark0, dark1 = C(0.03, 0.22, 0.05), C(0.16, 0.52, 0.10)
    def card(spec, seed):
        cv = canvas()
        for (b, t, W) in spec:
            leaf(cv, b, t, W_heart(W), dark0, dark1, rib=(C(0.30, 0.60, 0.20), 4.0), veins=6, vein_col=C(0.28, 0.62, 0.18), light=0.25, edge=0.4)
        rgb, a = cv; k = int(0.022 * N)
        if TOON:
            return soft_edges(rgb, a, spec[0][0][1] > 0.5)
        pa = blur(a, k); prgb = blur(rgb * a[..., None], k) / np.maximum(pa, 1e-4)[..., None]
        return soft_edges(prgb, pa, spec[0][0][1] > 0.5)
    def soft_edges(prgb, pa, top):
        e = lambda x: sstep(0.025, 0.13, x)
        edges = e(S) * e(1 - S) * e(T) * e(1 - T)
        keep = 1 - sstep(0.16, 0.38, np.hypot(S, (1 - T) if top else T))    # only the anchor corner may stay solid
        fade = np.maximum(edges, keep) * e(1 - S) * (e(T) if top else e(1 - T))
        if TOON:
            fade = (fade > 0.5).astype(np.float32)
        return (prgb.astype(np.float32), np.clip(pa * (1.0 if TOON else 1.15) * fade, 0, 1).astype(np.float32))
    cards = {1: card([((0.02, 0.02), (0.48, 0.86), 0.30), ((0.02, 0.02), (0.84, 0.58), 0.30), ((0.02, 0.02), (0.84, 0.16), 0.24)], 1),
             2: card([((0.05, 0.98), (0.40, 0.14), 0.28), ((0.05, 0.98), (0.84, 0.34), 0.30), ((0.30, 0.98), (0.86, 0.72), 0.22)], 2)}
    cv = canvas()
    for k in range(6):
        th = math.radians(8 + 15 * k); l = 0.86 - 0.1 * abs(k - 2.5) / 2.5
        leaf(cv, (0.02, 0.02), (0.02 + l * math.cos(th), 0.02 + l * math.sin(th)), W_lance(0.09, 0.6), dark0, dark1, rib=(C(0.30, 0.60, 0.20), 3.0), light=0.25, edge=0.4)
    rgb, a = cv; k = int(0.02 * N); pa = a if TOON else blur(a, k); prgb = rgb if TOON else blur(rgb * a[..., None], k) / np.maximum(pa, 1e-4)[..., None]
    cards[3] = soft_edges(prgb, pa, False)
    cards[4] = card([((0.03, 0.03), (0.86, 0.86), 0.36)], 4)
    crgb, ca = canvas(); H2 = N // 2                                          # each card at half size in its quadrant
    for q, (qx, qt) in CARD_Q.items():
        r_, a_ = cards[q]; r_ = r_.reshape(H2, 2, H2, 2, 3).mean(axis=(1, 3)); a_ = a_.reshape(H2, 2, H2, 2).mean(axis=(1, 3))
        rows = slice(0, H2) if qt == 1 else slice(H2, N); cols = slice(0, H2) if qx == 0 else slice(H2, N)
        crgb[rows, cols] = r_; ca[rows, cols] = a_
    cells['cards'] = (crgb, ca)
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


def cuvq(q, s, t):
    """UV inside foreground card q's quadrant of the 'cards' cell (2 px inset)"""
    qx, qt = CARD_Q[q]; e = 2.0 / (CS / 2)
    return cuv('cards', (qx + e + s * (1 - 2 * e)) / 2, (qt + e + t * (1 - 2 * e)) / 2)


STALK = ('heart', 0.49, 0.51, 0.02, 0.12)                 # the heart leaf's green stalk: stems and petioles map here


class MB:
    def __init__(self):
        self.v, self.uv, self.col, self.f, self.fm = [], [], [], [], []
        self.m = 0                                        # material slot for the faces that follow

    def vert(self, co, uv, c=1.0):
        self.v.append(Vector(co)); self.uv.append(uv); self.col.append(c); return len(self.v) - 1

    def face(self, *ix):
        self.f.append(ix); self.fm.append(self.m)

    def obj(self, name, mat):
        mats = mat if isinstance(mat, (list, tuple)) else [mat]
        me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in self.v], [], self.f)
        uvl = me.uv_layers.new(name='UVMap')
        for lp in me.loops:
            uvl.data[lp.index].uv = self.uv[lp.vertex_index]
        ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
        for i, c in enumerate(self.col):
            cc = c if isinstance(c, tuple) else (c, c, c)
            if TOON:
                cc = (1.0, 1.0, 1.0)
            ca.data[i].color = (cc[0], cc[1], cc[2], 1.0)
        me.color_attributes.active_color = ca; me.color_attributes.render_color_index = 0
        for p in me.polygons:
            p.use_smooth = True; p.material_index = self.fm[p.index]
        me.validate(); me.update()
        o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
        for m in mats:
            me.materials.append(m)
        return o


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
    """a tube along points (roots, liana, palm trunk, stalks); UV wraps once round, t runs trep times along its length.
    cell may be a box (cell, s0, s1, t0, t1) to map the whole tube into part of a cell."""
    if isinstance(cell, tuple):
        cname, s0, s1, t0, t1 = cell; _cuv = lambda c_, s, t: cuv(cname, s0 + (s1 - s0) * s, t0 + (t1 - t0) * t)
    else:
        _cuv = cuv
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
            row.append(mb.vert(pts[i] + off * radii[i], _cuv(cell, k / sides, tt), c))
        rows.append(row)
    for r0, r1 in zip(rows, rows[1:]):
        for k in range(sides):
            mb.face(r0[k], r0[k + 1], r1[k + 1], r1[k])
    # close the far end with a small cap (a point), the near end sits in the wall or the parent
    tip = mb.vert(pts[-1] + (pts[-1] - pts[-2]).normalized() * radii[-1] * 0.8, _cuv(cell, 0.5, tt), ao[1])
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


# ---------- the pieces ----------
def fan(i, n, a0, a1, r):
    return math.radians(a0 + (a1 - a0) * (i + 0.5) / n + r.uniform(-8, 8))


def p_fern(cell, n, L, a0, a1, droop, seed, out=0.65, nseg=5, wf=0.55, crease=0.10, base_spread=0.02):
    """a fan of fronds or leaves from one base (Boston fern, bird's-nest fern, maidenhair)"""
    mb = MB(); r = random.Random(seed)
    for i in range(n):
        phi = fan(i, n, a0, a1, r); d0 = (OUTV * r.uniform(out * 0.8, out * 1.2) + RIGHT * math.cos(phi) + UP * math.sin(phi)).normalized()
        L_ = L * r.uniform(0.75, 1.05)
        blade(mb, cell, OUTV * 0.02 + RIGHT * r.uniform(-base_spread, base_spread), d0, (OUTV + UP * 0.6).normalized(), L_, L_ * wf, nseg=nseg,
              droop=droop * r.uniform(0.8, 1.2), crease=crease, twist=r.uniform(-0.3, 0.3), wscale=lambda u: 0.75 + 0.25 * math.sin(math.pi * min(1, u + 0.2)))
    return mb


def rosette_dir(axis, az, el):
    a = axis.normalized(); u1 = (RIGHT - a * RIGHT.dot(a)).normalized(); u2 = a.cross(u1)
    d = (a * math.cos(el) + (u1 * math.cos(az) + u2 * math.sin(az)) * math.sin(el)).normalized()
    if d.dot(OUTV) < 0.08:                                    # never into the rock
        d = (d + OUTV * (0.08 - d.dot(OUTV)) * 1.5).normalized()
    return d


def p_bromeliad(seed):
    """a bromeliad rosette sitting on a shelf or a moss cushion: green outer leaves, red-orange inner leaves"""
    mb = MB(); r = random.Random(seed); axis = UP * 0.65 + OUTV * 0.76
    for i in range(8):
        d = rosette_dir(axis, 2 * math.pi * (i + r.uniform(-0.2, 0.2)) / 8, math.radians(r.uniform(52, 66)))
        L = 0.58 * r.uniform(0.85, 1.1)
        blade(mb, 'brom', OUTV * 0.03, d, axis, L, L * 0.26, nseg=4, droop=0.8, crease=0.18, s=(0.0, 0.5), ao=(0.5, 1.0))
    for i in range(6):
        d = rosette_dir(axis, 2 * math.pi * (i + 0.5 + r.uniform(-0.2, 0.2)) / 6, math.radians(r.uniform(22, 34)))
        L = 0.50 * r.uniform(0.9, 1.1)
        blade(mb, 'brom', OUTV * 0.05, d, axis, L, L * 0.26, nseg=3, droop=0.45, crease=0.20, s=(0.5, 1.0), ao=(0.65, 1.0))
    return mb


def p_bigleaf(cell, leaves, seed):
    """big heart leaves (elephant ear, monstera) on curved stalks; the blade's notch sits on the stalk tip"""
    mb = MB(); r = random.Random(seed)
    for (Lb, phi, rise, stalk) in leaves:
        dirn = (OUTV * 0.55 + RIGHT * math.cos(math.radians(phi)) + UP * math.sin(math.radians(phi))).normalized()
        pts = [OUTV * 0.01]
        for k in range(1, 5):
            u = k / 4; pts.append(OUTV * 0.01 + (dirn * 0.55 + OUTV * 0.45 * (1 - u) + UP * rise * 0.3).normalized() * stalk * u)
        tube(mb, STALK, pts, [0.022 - 0.008 * k / 4 for k in range(5)], sides=4, ao=(0.55, 0.9))
        tip = pts[-1]; d0 = (dirn + UP * 0.25 + OUTV * 0.35).normalized()
        blade(mb, cell, tip - d0 * 0.40 * Lb, d0, (OUTV + UP * 0.35).normalized(), Lb, Lb * 0.95, nseg=5, droop=0.85, crease=0.10,
              twist=r.uniform(-0.2, 0.2), ao=(0.6, 1.0))
    return mb


def p_palm(seed):
    mb = MB(); r = random.Random(seed)
    pts = [OUTV * 0.03 + UP * 0.0]
    for i in range(1, 6):
        u = i / 5; pts.append(OUTV * (0.03 + 0.35 * u ** 1.4) + UP * (0.95 * u) + RIGHT * 0.05 * math.sin(u * 3))
    tube(mb, 'bark', pts, [0.075 - 0.03 * (i / 5) for i in range(6)], sides=6, ao=(0.55, 0.95), trep=2.0)
    top = pts[-2].lerp(pts[-1], 0.8)                                       # fronds start inside the trunk top
    for i in range(9):
        phi = math.radians(360 * i / 9 + r.uniform(-10, 10)); d0 = (UP * 1.0 + (RIGHT * math.cos(phi) + OUTV * math.sin(phi)) * 1.0).normalized()
        blade(mb, 'palm', top, d0, (OUTV + UP).normalized(), 0.9 * r.uniform(0.85, 1.05), 0.56, nseg=5, droop=1.6, crease=0.08, ao=(0.6, 1.0))
    return mb


def p_vine(length, seed):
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


def p_liana(seed):
    mb = MB(); r = random.Random(seed)
    pts = curve(OUTV * 0.03, OUTV * 0.03 + RIGHT * 3.0 + UP * 0.25, 0.85, 14, wiggle=0.015, seed=seed, out=0.28)
    tube(mb, 'bark', pts, [0.045 - 0.008 * abs(0.5 - i / 14) for i in range(15)], sides=6, ao=(0.75, 1.0), trep=5.0)
    for k, u in enumerate((0.22, 0.45, 0.62, 0.8)):                           # short vines hanging off it
        p = pts[int(u * 14)]
        for side in (RIGHT, (RIGHT * 0.35 + OUTV).normalized()):
            L = 0.45 * r.uniform(0.8, 1.2)
            v = [mb.vert(p - side * 0.13, cuv('vine', 0, 1), 0.8), mb.vert(p + side * 0.13, cuv('vine', 1, 1), 0.8),
                 mb.vert(p + DOWN * L + side * 0.1, cuv('vine', 1, 0), 1.0), mb.vert(p + DOWN * L - side * 0.1, cuv('vine', 0, 0), 1.0)]
            mb.face(v[0], v[3], v[2], v[1])
    for k in range(9):                                                         # leaf sprigs along the top of the branch
        u = 0.08 + 0.1 * k; p = pts[int(u * 14)] + UP * 0.03
        d0 = (UP * 0.55 + OUTV * 0.3 + RIGHT * (1 if k % 2 else -1) * r.uniform(0.6, 0.9)).normalized()
        blade(mb, 'heart', p, d0, OUTV, 0.17 * r.uniform(0.8, 1.2), 0.15, nseg=1, ao=(0.75, 1.0))
    return mb


def p_roots(seed):
    mb = MB(); r = random.Random(seed)
    main = [OUTV * 0.05 + DOWN * 1.7 * (i / 8) + RIGHT * 0.12 * math.sin(i * 1.1) + OUTV * 0.03 * math.sin(i * 1.6) for i in range(9)]
    tube(mb, 'bark', main, [0.09 - 0.062 * (i / 8) for i in range(9)], sides=5, ao=(0.6, 1.0), trep=3.0)
    for k, (u, sd, L) in enumerate(((0.22, -1, 0.75), (0.42, 1, 0.65), (0.62, -1, 0.5))):
        p0 = main[int(u * 8)]
        pts = [p0 + (RIGHT * sd * 0.6 + DOWN * 0.8).normalized() * L * (i / 5) + OUTV * (0.02 - 0.03 * (i / 5)) + DOWN * 0.04 * math.sin(i) for i in range(6)]
        tube(mb, 'bark', pts, [0.048 - 0.034 * (i / 5) for i in range(6)], sides=4, ao=(0.7, 1.0), trep=1.5)
    for k in range(4):
        end = main[-2].lerp(main[-1], 0.55 + 0.15 * k)                       # staggered starts: no two rootlets share faces                                                         # thin rootlets fanning out at the end
        ang = math.radians(-60 + 40 * k + r.uniform(-8, 8)); dvec = (RIGHT * math.sin(ang) + DOWN * math.cos(ang)).normalized()
        pts = [end + dvec * 0.28 * (i / 2) + OUTV * (0.01 - 0.02 * i / 2) for i in range(3)]
        tube(mb, 'bark', pts, [0.026 - 0.002 * k, 0.016, 0.008], sides=3, ao=(0.8, 1.0))
    return mb


def p_flowers(cell, n, size, seed):
    """a mound of glossy heart leaves with n blooms on short stalks (two crossed cards each)"""
    mb = MB(); r = random.Random(seed)
    for i in range(9):
        phi = fan(i, 9, 0, 360, r); d0 = (OUTV * 0.85 + RIGHT * math.cos(phi) + UP * math.sin(phi)).normalized()
        blade(mb, 'heart', OUTV * 0.02, d0, (OUTV + UP * 0.5).normalized(), 0.44 * r.uniform(0.85, 1.15), 0.32, nseg=3, droop=0.7, crease=0.14)
    for i in range(n):
        phi = fan(i, n, 0, 360, r) if i else r.uniform(0, 6.28); rr = r.uniform(0.15, 0.27) if i else 0.05   # never 0: a stem straight out of the wall has no side
        head = OUTV * r.uniform(0.24, 0.34) + (RIGHT * math.cos(phi) + UP * math.sin(phi)) * rr
        blade(mb, STALK[0], OUTV * 0.03, (head - OUTV * 0.03).normalized(), OUTV, (head - OUTV * 0.03).length, 0.03, nseg=1,
              s=(STALK[1], STALK[2]), t=(STALK[3], STALK[4]))
        sz = size * r.uniform(0.9, 1.12); nrm = (OUTV * 1.0 + UP * 0.30 + (head - OUTV * head.dot(OUTV)) * 1.2).normalized()
        a = (UP - nrm * UP.dot(nrm)).normalized(); b = nrm.cross(a)
        for (aa, bb) in ((a, b), ((a + nrm * 0.9).normalized(), b)):          # two crossed cards: reads from the front and the side
            v = [mb.vert(head - aa * sz / 2 - bb * sz / 2, cuv(cell, 0, 0)), mb.vert(head - aa * sz / 2 + bb * sz / 2, cuv(cell, 1, 0)),
                 mb.vert(head + aa * sz / 2 + bb * sz / 2, cuv(cell, 1, 1)), mb.vert(head + aa * sz / 2 - bb * sz / 2, cuv(cell, 0, 1))]
            mb.face(v[0], v[3], v[2], v[1])
    return mb


def p_moss(w, h, depth, segs, rings, seed, lumpy=0.25):
    """a thick, puffy moss cushion: a domed, lobed body with a lumpy top (M_Plant, opaque) and hanging fringe strands
    over its lower edge and sides (M_Plant_Leaf, alpha-tested). The under-ring is tucked 1.5 cm into the rock.
    COLOR_0 runs from a light yellow-green top to a dark base."""
    mb = MB(); r = random.Random(seed); ph = [r.uniform(0, 6.28) for _ in range(6)]
    lumps = [(r.uniform(-0.6, 0.6), r.uniform(-0.3, 0.6), r.uniform(0.28, 0.45), r.uniform(lumpy * 0.6, lumpy)) for _ in range(5)]
    def outline(th):
        o = 1 + 0.06 * math.sin(3 * th + ph[0]) + 0.04 * math.sin(5 * th + ph[1])
        o += 0.09 * max(0.0, math.sin(th)) * math.cos(3 * th + ph[5])           # humps along the top edge
        lo = max(0.0, -math.sin(th))
        return o + 0.08 * lo * (0.5 + 0.5 * math.cos(segs * 0.5 * th + ph[2]))
    def height(u, v, rr):
        dome = (max(0.0, 1 - rr ** 2.2)) ** 0.42
        bump = sum(a_ * math.exp(-((u - cx) ** 2 + (v - cy) ** 2) / (rad * rad)) for cx, cy, rad, a_ in lumps)
        bump += 0.05 * math.sin(5 * u + ph[3]) * math.sin(4 * v + ph[4])
        return depth * dome * (1 + bump)
    LIGHT, DARK = (1.0, 1.0, 0.78), (0.34, 0.46, 0.28)
    def col(rr, v, y):
        t = max(0.0, min(1.0, 0.55 * (1 - rr ** 1.6) + 0.30 * (0.5 + 0.5 * v) + 0.15 * (-y / max(depth, 1e-3))))
        return tuple(DARK[i] + (LIGHT[i] - DARK[i]) * t for i in range(3))
    cy0 = 0.08
    y = height(0, cy0, 0); ctr = mb.vert((0, -y, h / 2 * cy0), cuv('moss', 0.5, 0.5), col(0, cy0, -y))
    rows = []; ringp = []
    for k in range(1, rings + 1):
        rr = k / rings; row = []; rp = []
        for j in range(segs):
            th = 2 * math.pi * j / segs + (0.5 / segs if k % 2 else 0); o = outline(th) * rr
            u, v = math.cos(th) * o, math.sin(th) * o
            yy = height(u, v, rr); x, z = u * w / 2, v * h / 2 + cy0 * h / 2 * (1 - rr)
            if v < 0:
                z -= h * 0.10 * rr ** 3 * (-v)
            row.append(mb.vert((x, -yy, z), cuv('moss', 0.5 + 0.42 * u, 0.5 + 0.42 * v), col(rr, v, -yy))); rp.append((Vector((x, -yy, z)), v))
        rows.append(row); ringp.append(rp)
    under = []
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
    # the fringe: strands hang from the second-outermost ring over the sides and the lower edge
    mb.m = 1; src = ringp[-2] if rings > 1 else ringp[-1]
    for j in range(segs):
        (p0, v0), (p1, v1) = src[j], src[(j + 1) % segs]
        if (v0 + v1) / 2 > 0.25:
            continue
        L = h * r.uniform(0.34, 0.60) * (1.0 if (v0 + v1) / 2 < -0.2 else 0.65)
        a = p0 + (p0 - p1) * 0.12 - OUTV * (p0.y * -0.45); b = p1 + (p1 - p0) * 0.12 - OUTV * (p1.y * -0.45)   # tops hidden inside the dome
        a += OUTV * (0.012 * (j % 2)); b += OUTV * (0.012 * (j % 2))          # neighbours at two depths: no coplanar overlap
        sag = OUTV * (0.03 - p0.y * 0.45) + DOWN * L; s0 = r.uniform(0.0, 0.45); s1 = s0 + 0.55
        v = [mb.vert(a, cuv('fringe', s0, 1.0), 0.7), mb.vert(b, cuv('fringe', s1, 1.0), 0.7),
             mb.vert(b + sag, cuv('fringe', s1, 0.0), 1.0), mb.vert(a + sag, cuv('fringe', s0, 0.0), 1.0)]
        mb.face(v[0], v[3], v[2], v[1])
    mb.m = 0
    return mb


def p_butterfly():
    mb = MB(); W, H = 0.09, 0.14                                              # span 0.18, height 0.14, body along +Z (glTF +Y)
    a, b = mb.vert((0, 0, -H / 2), cuv('butterfly', 0.5, 0)), mb.vert((0, 0, H / 2), cuv('butterfly', 0.5, 1))
    l0, l1 = mb.vert((-W, -0.025, -H / 2), cuv('butterfly', 0, 0)), mb.vert((-W, -0.025, H / 2), cuv('butterfly', 0, 1))
    r0, r1 = mb.vert((W, -0.025, -H / 2), cuv('butterfly', 1, 0)), mb.vert((W, -0.025, H / 2), cuv('butterfly', 1, 1))
    mb.face(l0, a, b, l1); mb.face(a, r0, r1, b)
    return mb


def p_card(q, anchor):
    """a 1 x 1 m soft leaf card facing +Z (glTF) with its origin at the anchor corner"""
    mb = MB(); x0, z0 = {'bl': (0, 0), 'tl': (0, -1)}[anchor]
    v = [mb.vert((x0, 0, z0), cuvq(q, 0, 0)), mb.vert((x0 + 1, 0, z0), cuvq(q, 1, 0)),
         mb.vert((x0 + 1, 0, z0 + 1), cuvq(q, 1, 1)), mb.vert((x0, 0, z0 + 1), cuvq(q, 0, 1))]
    mb.face(*v)
    return mb


# =====================================================================================================================
def mat(name, img, mode):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes.get('Principled BSDF')
    tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = img; tx.interpolation = 'Linear'
    nt.links.new(tx.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.55 if mode != 'OPAQUE' else 0.9
    if mode == 'MASK':
        rd = nt.nodes.new('ShaderNodeMath'); rd.operation = 'ROUND'; nt.links.new(tx.outputs['Alpha'], rd.inputs[0]); nt.links.new(rd.outputs[0], b.inputs['Alpha'])
    elif mode == 'BLEND':
        nt.links.new(tx.outputs['Alpha'], b.inputs['Alpha'])
    m.use_backface_culling = mode == 'OPAQUE'
    return m


bpy.ops.wm.read_factory_settings(use_empty=True)
img = build_atlas()
M_OP, M_LEAF = mat('M_Plant', img, 'OPAQUE'), mat('M_Plant_Leaf', img, 'MASK')
M_SOFT = M_LEAF if TOON else mat('M_Plant_Soft', img, 'BLEND')        # toon cards have crisp alpha: alpha-test, so they write depth and get outlines
MOSS = [M_OP, M_LEAF]

PIECES = [
    ('SM_Plant_Fern_1', lambda: p_fern('fern', 11, 0.75, -25, 205, 1.4, 7, wf=0.5), M_LEAF, 'Boston fern: arching fronds all round, fuller above'),
    ('SM_Plant_Fern_2', lambda: p_fern('strap', 9, 0.85, 25, 155, 0.7, 2, out=0.55, nseg=4, wf=0.42, crease=0.15), M_LEAF, "bird's-nest fern: wide wavy glossy leaves, an upright fan"),
    ('SM_Plant_Fern_3', lambda: p_fern('maiden', 9, 0.62, 15, 165, 1.2, 3, out=0.45, nseg=4, wf=0.6, crease=0.0, base_spread=0.04), M_LEAF, 'maidenhair fern: thin dark stems, round leaflets'),
    ('SM_Plant_Bromeliad_1', lambda: p_bromeliad(1), M_LEAF, 'bromeliad rosette: green outer leaves, red-orange heart; sits on a shelf or moss cushion'),
    ('SM_Plant_Moss_1', lambda: p_moss(0.38, 0.30, 0.15, 10, 3, 1, 0.15), MOSS, 'moss cushion S with fringe'),
    ('SM_Plant_Moss_2', lambda: p_moss(0.68, 0.48, 0.24, 13, 3, 2, 0.22), MOSS, 'moss cushion M with fringe'),
    ('SM_Plant_Moss_3', lambda: p_moss(1.08, 0.70, 0.33, 16, 4, 3, 0.32), MOSS, 'moss cushion L, lobed, with fringe'),
    ('SM_Plant_Moss_4', lambda: p_moss(1.60, 0.95, 0.42, 18, 5, 9, 0.38), MOSS, 'moss cushion XL, long and lobed, with fringe'),
    ('SM_Plant_Vine_1', lambda: p_vine(1.0, 1), M_LEAF, 'hanging vine 1 m'),
    ('SM_Plant_Vine_2', lambda: p_vine(2.0, 2), M_LEAF, 'hanging vine 2 m'),
    ('SM_Plant_Vine_3', lambda: p_vine(3.5, 3), M_LEAF, 'hanging vine 3.5 m'),
    ('SM_Plant_Liana_1', lambda: p_liana(1), M_LEAF, 'woody liana swag, 3 m to the right (+X), sags 0.85 m, leaf sprigs and short vines'),
    ('SM_Plant_FlowerOrange_1', lambda: p_flowers('flower_o', 6, 0.27, 1), M_LEAF, 'orange flower cluster: 6 hibiscus-like blooms on a mound of glossy leaves'),
    ('SM_Plant_FlowerBlue_1', lambda: p_flowers('flower_b', 6, 0.24, 2), M_LEAF, 'blue flower cluster: 6 blooms on a mound of glossy leaves'),
    ('SM_Plant_Leaf_1', lambda: p_bigleaf('leaf', ((0.85, 70, 0.6, 0.55), (0.65, 125, 0.4, 0.40), (0.55, 25, 0.3, 0.32)), 1), M_LEAF, 'elephant ears: 3 big heart leaves on curved stalks, up to 0.85 m'),
    ('SM_Plant_Monstera_1', lambda: p_bigleaf('monstera', ((1.05, 80, 0.6, 0.65), (0.85, 140, 0.4, 0.50), (0.75, 30, 0.3, 0.42)), 2), M_LEAF, 'monstera: 3 giant split leaves on stalks, up to 1.05 m'),
    ('SM_Plant_Palm_1', lambda: p_palm(1), M_LEAF, 'small palm growing out of a ledge or crack, about 1.4 m'),
    ('SM_Plant_Roots_1', lambda: p_roots(1), M_OP, 'tree roots down the rock, 1.7 m, three branches and rootlets at the end'),
    ('SM_Plant_Butterfly_1', lambda: p_butterfly(), M_LEAF, 'morpho butterfly: two wing quads hinged on the body line (x = 0), wings at x < 0 and x > 0'),
    ('SM_Plant_Card_1', lambda: p_card(1, 'bl'), M_SOFT, 'foreground leaves from the bottom-left corner (1 x 1 m, origin bottom-left)'),
    ('SM_Plant_Card_2', lambda: p_card(2, 'tl'), M_SOFT, 'foreground leaves hanging from the top-left corner (origin top-left)'),
    ('SM_Plant_Card_3', lambda: p_card(3, 'bl'), M_SOFT, 'foreground fan of long leaves from the bottom-left'),
    ('SM_Plant_Card_4', lambda: p_card(4, 'bl'), M_SOFT, 'one big foreground leaf, bottom-left to top-right'),
]

report = {}
for i, (name, fn, m, about) in enumerate(PIECES):
    o = fn().obj(name, m)
    me = o.data; tris = sum(len(p.vertices) - 2 for p in me.polygons)
    bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
    lo = [min(v[k] for v in bb) for k in range(3)]; hi = [max(v[k] for v in bb) for k in range(3)]
    # report in glTF axes: x, y = Blender z, z = -Blender y
    report[name] = {'tris': tris, 'material': (m.name if not isinstance(m, list) else ' + '.join(x.name for x in m)), 'about': about,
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
