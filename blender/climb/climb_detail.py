"""Tiling detail maps for the climb wall tiles (B3): one grain + normal pair per section, both from the same heights.

  import climb_detail; grain, normal, stats = climb_detail.make("S1", res=512)

Every map repeats every 2 m (REPEAT_M) and tiles seamlessly (all noise is periodic). Arrays run bottom-up (row 0 = the
image's bottom row, as Blender stores pixels), so +row is +V in Blender and the normal map is OpenGL style (+G up).
grain: linear 0..1, mostly near 1 with darker cracks, hollows and specks: it multiplies the tiles' vertex colours.
normal: tangent-space RGB 0..1. Pure numpy, no Blender needed.
"""
import numpy as np

REPEAT_M = 2.0


def _freqs(R):
    f = np.fft.fftfreq(R)                       # cycles per pixel
    return np.meshgrid(f, f)                    # fx along x (columns), fy along y (rows)


def spectral(R, rng, lam_min, lam_max, ax=1.0, ay=1.0, beta=1.0):
    """periodic noise with wavelengths lam_min..lam_max px (soft edges), std 1. ay > 1 stretches it vertically
    (streaks running up), ax > 1 sideways (bands)."""
    fx, fy = _freqs(R)
    fr = np.sqrt((fx * ax) ** 2 + (fy * ay) ** 2) + 1e-9
    lo, hi = 1.0 / lam_max, 1.0 / lam_min
    w = np.clip((fr - lo * 0.7) / (lo * 0.6), 0, 1) * np.clip((hi * 1.3 - fr) / (hi * 0.6), 0, 1) * fr ** -beta
    w[0, 0] = 0.0
    out = np.real(np.fft.ifft2(np.fft.fft2(rng.standard_normal((R, R))) * w))
    return (out / (out.std() + 1e-12)).astype(np.float32)


def blur(A, sigma):
    fx, fy = _freqs(A.shape[0])
    g = np.exp(-2 * (np.pi * sigma) ** 2 * (fx ** 2 + fy ** 2))
    return np.real(np.fft.ifft2(np.fft.fft2(A) * g)).astype(np.float32)


def voronoi_edge(R, rng, n, warp=0.0, sx=1.0, sy=1.0):
    """periodic cells: F2 - F1 in px (0 on a cell border). warp: px of periodic domain warp. sx/sy squash the cells."""
    yy, xx = np.mgrid[0:R, 0:R].astype(np.float32)
    if warp:
        xx = xx + warp * spectral(R, rng, 20, R / 3)
        yy = yy + warp * spectral(R, rng, 20, R / 3)
    F1 = np.full((R, R), 1e9, np.float32)
    F2 = np.full((R, R), 1e9, np.float32)
    for px, py in rng.random((n, 2)) * R:
        dx = (xx - px + R / 2) % R - R / 2
        dy = (yy - py + R / 2) % R - R / 2
        d = np.sqrt((dx * sx) ** 2 + (dy * sy) ** 2)
        F2 = np.where(d < F1, F1, np.minimum(F2, d))
        F1 = np.minimum(F1, d)
    return F2 - F1


def line(e, w):
    return np.exp(-(e / w) ** 2).astype(np.float32)


def sparse(R, rng, c, keep=0.5):
    """only part of a crack network shows (real cracks die out): a soft mask over ~keep of the area"""
    m = spectral(R, rng, 50, R / 2)
    t = np.quantile(m, 1 - keep)
    return thin(c) * sstep(t - 0.35, t + 0.35, m)


def thin(c):
    """no thick blots where two crack lines run together: repeated every 2 m they would read as a pattern"""
    return c * (1 - 0.8 * sstep(0.28, 0.55, blur(c, 2.5)))


def sstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


# ---------------------------------------------------------------- per section: heights (mm) and grain from them
def s1(R, rng):      # forest rock: rough boulder skin, small pits, hairline cracks, lichen blotches
    bump = spectral(R, rng, 10, 70)
    grain = spectral(R, rng, 2, 8)
    c1 = sparse(R, rng, line(voronoi_edge(R, rng, 14, warp=7), 1.5), 0.6)
    c2 = sparse(R, rng, line(voronoi_edge(R, rng, 40, warp=4), 0.9), 0.35)
    pits = sstep(1.9, 2.6, spectral(R, rng, 2, 5))
    lichen = sstep(0.7, 1.3, spectral(R, rng, 12, 60))
    H = 1.8 * bump + 0.45 * grain - 3.0 * c1 - 1.0 * c2 - 1.0 * pits
    G = 0.95 + 0.05 * bump + 0.03 * grain - 0.42 * c1 - 0.16 * c2 - 0.28 * pits - 0.10 * lichen
    return H, G


def s2(R, rng):      # grey granite slabs: crystal speckle, a few straight fractures, faint rain streaks
    bump = spectral(R, rng, 16, 90)
    xt = spectral(R, rng, 1.5, 4)
    dark = sstep(1.0, 1.6, xt)
    light = sstep(1.0, 1.6, -xt)
    c1 = sparse(R, rng, line(voronoi_edge(R, rng, 8, warp=3), 1.6), 0.55)
    c2 = sparse(R, rng, line(voronoi_edge(R, rng, 30, warp=2), 0.9), 0.25)
    streak = spectral(R, rng, 4, 60, ay=8)
    H = 2.4 * bump + 0.35 * xt - 3.5 * c1 - 1.0 * c2
    G = 0.93 + 0.04 * bump - 0.26 * dark + 0.07 * light - 0.45 * c1 - 0.18 * c2 - 0.04 * streak
    return H, G


def s3(R, rng):      # overhang strata: thin layers, each a tiny roof, dark bedding lines, horizontal banding
    yy = np.mgrid[0:R, 0:R][0].astype(np.float32)
    P = R / 23.0                                 # 23 layers a repeat: ~8.7 cm
    yw = yy + 5.0 * spectral(R, rng, 40, R, ay=2) + 1.5 * spectral(R, rng, 8, 40)
    ph = (yw / P) % 1.0
    roof = sstep(0.0, 0.85, ph)                  # each layer rises, then drops at its top edge
    bed = line(np.minimum(ph, 1 - ph) * P, 1.1)
    band = spectral(R, rng, 6, 60, ax=8)         # stretched sideways: horizontal bands
    grain = spectral(R, rng, 2, 7)
    c1 = thin(line(voronoi_edge(R, rng, 10, warp=5, sx=1.0, sy=0.6), 1.3))
    H = 1.6 * roof + 0.5 * band + 0.35 * grain - 1.4 * bed - 2.0 * c1
    G = 0.95 + 0.035 * band + 0.02 * grain - 0.30 * bed - 0.35 * c1 - 0.04 * (1 - roof)
    return H, G


def s4(R, rng):      # ice: vertical flow streaks, white fracture planes, bubbles, frosted patches
    flow = spectral(R, rng, 3, 50, ay=10)
    swell = spectral(R, rng, 40, 220, ay=3)
    c1 = sparse(R, rng, line(voronoi_edge(R, rng, 9, warp=9, sx=1.0, sy=0.55), 1.3), 0.6)
    c2 = sparse(R, rng, line(voronoi_edge(R, rng, 26, warp=5), 0.8), 0.3)
    bub = sstep(2.0, 2.7, spectral(R, rng, 1.5, 3.5)) * sstep(0.0, 1.0, spectral(R, rng, 30, 120))
    frost = sstep(0.6, 1.4, spectral(R, rng, 50, 260))
    fz = spectral(R, rng, 1.5, 5)
    H = 0.9 * flow + 1.8 * swell - 0.9 * c1 - 0.4 * c2 + 0.25 * bub + 0.35 * frost * fz
    G = 0.86 + 0.06 * flow + 0.03 * swell + 0.16 * c1 + 0.07 * c2 + 0.12 * bub + 0.12 * frost
    return H, G


def s5(R, rng):      # summit: frost-split rock, angular cracks, chips, snow grains
    chip = spectral(R, rng, 6, 34)
    grain = spectral(R, rng, 2, 6)
    c1 = sparse(R, rng, line(voronoi_edge(R, rng, 10, warp=2), 1.5), 0.55)
    c2 = sparse(R, rng, line(voronoi_edge(R, rng, 34, warp=1.5), 0.9), 0.3)
    snow = sstep(1.5, 2.2, spectral(R, rng, 2, 9))
    H = 1.6 * chip + 0.4 * grain - 3.4 * c1 - 1.1 * c2 + 0.5 * snow
    G = 0.95 + 0.045 * chip + 0.02 * grain - 0.38 * c1 - 0.15 * c2 + 0.07 * snow
    return H, G


# ---------------------------------------------------------------- Jungle Climb (climb2): one pair per zone, J1..J5 + G (grass)
# (each zone's grain is shared by its rock and its moss: a soft fluffy speckle reads as moss on green, as grit on rock)
def fluff(R, rng):
    """moss / grass: soft clumps of fine tufts, std ~1"""
    return 0.6 * spectral(R, rng, 1.5, 4) + 0.8 * spectral(R, rng, 4, 14)


def j1(R, rng):      # jungle floor rock: warm gritty boulder skin, pits, soil specks, root fibre streaks
    bump = spectral(R, rng, 10, 70)
    grain = spectral(R, rng, 2, 8)
    c1 = sparse(R, rng, line(voronoi_edge(R, rng, 12, warp=8), 1.6), 0.6)
    c2 = sparse(R, rng, line(voronoi_edge(R, rng, 36, warp=4), 0.9), 0.3)
    pits = sstep(1.8, 2.5, spectral(R, rng, 2, 5))
    soil = sstep(0.6, 1.4, spectral(R, rng, 6, 40))
    fib = sstep(1.2, 2.0, spectral(R, rng, 2, 30, ay=6))
    H = 1.8 * bump + 0.45 * grain - 3.0 * c1 - 1.0 * c2 - 1.0 * pits + 0.3 * fib
    G = 0.95 + 0.05 * bump + 0.035 * grain - 0.40 * c1 - 0.15 * c2 - 0.25 * pits - 0.10 * soil + 0.05 * fib
    return H, G


def j2(R, rng):      # huge grey boulders: granite speckle, deep fractures, moss fluff
    bump = spectral(R, rng, 16, 90)
    xt = spectral(R, rng, 1.5, 4)
    dark = sstep(1.0, 1.6, xt)
    light = sstep(1.0, 1.6, -xt)
    c1 = sparse(R, rng, line(voronoi_edge(R, rng, 8, warp=4), 1.8), 0.45)
    c2 = sparse(R, rng, line(voronoi_edge(R, rng, 28, warp=2), 0.9), 0.2)
    fl = fluff(R, rng)
    H = 2.4 * bump + 0.35 * xt - 4.0 * c1 - 0.5 * c2 + 0.5 * fl
    G = 0.93 + 0.04 * bump - 0.20 * dark + 0.06 * light - 0.40 * c1 - 0.07 * c2 + 0.04 * fl
    return H, G


def j3(R, rng):      # old weathered stone blocks: sandy grain, pitting, spalled patches, fine cracks
    bump = spectral(R, rng, 12, 80)
    grain = spectral(R, rng, 1.5, 5)
    pits = sstep(1.7, 2.4, spectral(R, rng, 2, 6))
    spall = sstep(0.8, 1.1, spectral(R, rng, 30, 160))          # flaked-off patches: a little lower, a little lighter
    c1 = sparse(R, rng, line(voronoi_edge(R, rng, 10, warp=3), 1.2), 0.4)
    H = 1.4 * bump + 0.5 * grain - 1.2 * pits - 1.0 * spall - 2.5 * c1
    G = 0.95 + 0.04 * bump + 0.04 * grain - 0.25 * pits + 0.05 * spall - 0.35 * c1
    return H, G


def j4(R, rng):      # misty canopy (ref7): wet slate, sharp chips, cleavage cracks, a little moss fluff
    chip = spectral(R, rng, 5, 30)
    grain = spectral(R, rng, 1.5, 5)
    cleave = spectral(R, rng, 3, 40, ax=0.4, ay=2.5)
    c1 = sparse(R, rng, line(voronoi_edge(R, rng, 11, warp=3, sx=1.0, sy=0.7), 1.3), 0.55)
    fl = fluff(R, rng)
    H = 1.6 * chip + 0.4 * grain + 0.6 * cleave - 3.0 * c1 + 0.3 * fl
    G = 0.93 + 0.05 * chip + 0.04 * grain + 0.03 * cleave - 0.38 * c1 + 0.03 * fl
    return H, G


def j5(R, rng):      # sunny rock: warm sandstone grain, lichen spots, chips and angular cracks
    chip = spectral(R, rng, 6, 34)
    grain = spectral(R, rng, 2, 6)
    c1 = sparse(R, rng, line(voronoi_edge(R, rng, 10, warp=2), 1.4), 0.5)
    c2 = sparse(R, rng, line(voronoi_edge(R, rng, 30, warp=1.5), 0.9), 0.3)
    lich = sstep(1.4, 2.0, spectral(R, rng, 3, 14))
    H = 1.5 * chip + 0.4 * grain - 3.0 * c1 - 1.0 * c2 + 0.3 * lich
    G = 0.95 + 0.045 * chip + 0.025 * grain - 0.36 * c1 - 0.14 * c2 + 0.06 * lich
    return H, G


def g(R, rng):       # grass (summit plateau, ledge tops): blades as fine streaks, clumps, a little soil
    fl = fluff(R, rng)
    blade = spectral(R, rng, 1.5, 6, ay=2.5)
    clump = spectral(R, rng, 20, 90)
    H = 0.8 * fl + 0.8 * blade + 1.0 * clump
    G = 0.93 + 0.05 * fl + 0.05 * blade + 0.03 * clump
    return H, G


SECTIONS = {"S1": (s1, 101), "S2": (s2, 202), "S3": (s3, 303), "S4": (s4, 404), "S5": (s5, 505),
            "J1": (j1, 111), "J2": (j2, 222), "J3": (j3, 333), "J4": (j4, 444), "J5": (j5, 555), "G": (g, 777)}


RELIEF = {"J1": 1.8, "J2": 1.8, "J3": 1.5, "J4": 1.5, "J5": 1.7, "G": 1.4}   # (jungle: a more rugged rock skin)


def make(key, res=512):
    fn, seed = SECTIONS[key]
    rng = np.random.default_rng(seed)
    H, G = fn(res, rng)
    H = H * RELIEF.get(key, 1.0)
    G = G - 0.30 * np.clip(blur(H, 3.0) - H, 0, None) / 4.0      # hollows a little darker (cavity), same heights
    G = np.clip(G, 0.0, 1.0).astype(np.float32)
    Hm = H.astype(np.float64) * 1e-3                             # mm -> m
    px = REPEAT_M / res
    dx = (np.roll(Hm, -1, 1) - np.roll(Hm, 1, 1)) / (2 * px)
    dy = (np.roll(Hm, -1, 0) - np.roll(Hm, 1, 0)) / (2 * px)     # rows run up: +row = +V
    n = np.stack([-dx, -dy, np.ones_like(dx)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    tilt = np.degrees(np.arccos(n[..., 2]))
    stats = {"grain_mean_linear": round(float(G.mean()), 4), "grain_p5_p95": [round(float(np.percentile(G, 5)), 3), round(float(np.percentile(G, 95)), 3)],
             "tilt_mean_deg": round(float(tilt.mean()), 1), "tilt_p99_deg": round(float(np.percentile(tilt, 99)), 1)}
    return G, (n * 0.5 + 0.5).astype(np.float32), stats


if __name__ == "__main__":
    for k in SECTIONS:
        print(k, make(k, 256)[2])
