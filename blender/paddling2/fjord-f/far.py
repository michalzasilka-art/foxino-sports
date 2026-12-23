"""PADDLING: the far mountains at both ends of the fjord (Blender F; the way of the Halfpipe's ring).
    blender -b --factory-startup -P far.py -- <out folder> [preview.png]
A real range is worked out in fine detail (peaks, spurs, couloirs, the shadows of the morning sun), seen once from the middle of the fjord, low over the water, and its light goes into one small picture: fjord-far.webp
(R = (light + rock) / 2, G = B = light), three strips, one for each wall of mountains. In the game three thin walls carry it (fjord-far.glb), cut exactly along the crests. Only ahead and behind: at the sides stand the slopes.
Keep in step with sports/snow/pd2land.js: STRIP (bottom and height of each strip in metres), uvOf (how the picture goes round), MID."""
import math
import os
import sys
import time
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import numpy as np  # noqa: E402
sys.path.insert(1, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from vol import noise, sst, smax, hexl  # noqa: E402
sys.path.insert(1, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pdl import write_glb  # noqa: E402

OUT, *PRE = sys.argv[sys.argv.index("--") + 1:]
T0 = time.time()
log = lambda *a: print("[%5.1f]" % (time.time() - T0), *a, flush=True)
EYE, TW, TH, FINE = 3.0, 2560, 256, 3                                                   # FINE: looks for each point of the picture, across
TW *= FINE
WALL = (455.0, 640.0, 860.0)                                                           # where the three walls stand, metres from the middle
BAND = ((400, 545), (545, 740), (740, 1000))                                           # what each one shows
STRIP = ((-8.0, 230.0), (-8.0, 350.0), (0.0, 460.0))
NW = len(WALL)
SUN = np.array((0.78, 0.55, 0.34)) / np.linalg.norm((0.78, 0.55, 0.34))
ARC = 66.0                                                                             # degrees to each side, ahead and behind
back = lambda u: np.where(u < 0.68, u / 0.68 * 2 * ARC - ARC, (u - 0.68) / 0.32 * 2 * ARC + 180 - ARC)

# ---- the range: [degrees (+ = his left), distance, top, steepness]; ahead by hand (the fjord ends in the middle, the great horn stands over it), behind him by chance
rs = np.random.RandomState(29)
PK = [(-60, 480, 150, 0.85), (-41, 470, 122, 0.80), (-23, 480, 86, 0.75), (-9, 492, 54, 0.70), (9, 488, 66, 0.70), (25, 475, 96, 0.75), (42, 470, 132, 0.80), (60, 480, 152, 0.85),
      (-51, 640, 250, 0.95), (-34, 650, 208, 0.90), (-18, 635, 172, 0.92), (-6, 665, 112, 0.80), (9, 640, 200, 1.05), (22, 645, 178, 0.90), (37, 640, 236, 0.95), (54, 640, 258, 0.95),
      (-57, 870, 352, 1.0), (-42, 880, 330, 1.0), (-28, 865, 352, 1.08), (-13, 875, 292, 1.02), (2.0, 880, 398, 1.22), (15, 890, 262, 0.95), (27, 865, 356, 1.05), (41, 870, 322, 1.0), (56, 870, 372, 1.0)]
for R, n, h0, h1, k0 in ((480, 7, 70, 150, 0.8), (645, 7, 150, 255, 0.93), (875, 8, 240, 380, 1.03)):
    PK += [(110 + 140 * (k + 0.5 + rs.uniform(-0.28, 0.28)) / n, R * rs.uniform(0.98, 1.03), rs.uniform(h0, h1), k0 * rs.uniform(0.92, 1.1)) for k in range(n)]
PK = [(a, R, h * (0.82 if R > 560 else 0.95), k * (0.86 if R > 560 else 0.95)) for a, R, h, k in PK]      # (he comes nearer to them the whole race: at the start they may look small)
G, HALF = 2.5, 1040.0
ax = np.arange(-HALF, HALF + G, G, dtype=np.float32)
X, Z = np.meshgrid(ax, ax, indexing="ij")
r0 = np.hypot(X, Z)
wx, wz = X + 30 * noise(X / 210, Z / 210, seed=70) + 9 * noise(X / 62, Z / 62, seed=75), Z + 30 * noise(X / 210, Z / 210, seed=71) + 9 * noise(X / 62, Z / 62, seed=76)
base = -14 + 6 * noise(X / 90, Z / 90, seed=72) + 60 * sst(430, 900, r0)
Y = base.copy()
for i, (a, R, top, k) in enumerate(PK):
    k *= 1.5
    px, pz, reach = math.sin(math.radians(a)) * R, math.cos(math.radians(a)) * R, (top + 30) / k * 2.0
    i0, i1, j0, j1 = [int(np.clip((v + HALF) / G, 0, len(ax) - 1)) for v in (px - reach, px + reach, pz - reach, pz + reach)]
    s = np.s_[i0:i1 + 1, j0:j1 + 1]
    x, z = wx[s] - px, wz[s] - pz
    d, an, ribs = np.hypot(x, z), np.arctan2(z, x), 5 + i % 3
    w = np.abs(((an * ribs / 2 / np.pi + 0.34 * noise(d / 120 + i * 7.3, an * 0.9, seed=80) + i * 0.37) % 1) * 2 - 1)        # 0 on a big spur, 1 in the gully between two
    w2 = np.abs(((an * ribs * 3 / 2 / np.pi + 0.55 * noise(d / 70 + i * 3.1, an * 2, seed=81) + i * 0.61) % 1) * 2 - 1)      # small ribs on their flanks
    h = top - d * k * (0.60 + 0.66 * w ** 0.85 * sst(0, 70, d)) * (1 - 0.24 * sst(80, 330, d)) - 15 * w2 * sst(10, 60, d) * sst(330, 170, d)
    Y[s] = smax(Y[s], h, 2.0)
up = sst(10, 90, Y - base)
for lam, amp, sd in ((115, 26, 73), (52, 11, 74), (24, 3.2, 77)):
    n = noise(X / lam + 0.5 * noise(X / lam, Z / lam, seed=sd + 9), Z / lam, seed=sd)
    Y += up * amp * ((1 - np.abs(n) * 1.5) - 0.45)
for _ in range(1):                                                                     # (sharp ridges that run across the grid would come out as strings of beads)
    for k in (0, 1):
        Y = 0.5 * Y + 0.25 * (np.roll(Y, 1, k) + np.roll(Y, -1, k))
log("range", Y.shape, "top", round(float(Y.max())))
gx, gz = np.gradient(Y, G)
bl = lambda A, x, z: _bl(A, (x + HALF) / G, (z + HALF) / G)


def _bl(A, u, v):
    u, v = np.clip(u, 0, A.shape[0] - 1.01), np.clip(v, 0, A.shape[1] - 1.01)
    i, j = u.astype(int), v.astype(int)
    a, b = u - i, v - j
    return A[i, j] * (1 - a) * (1 - b) + A[i + 1, j] * a * (1 - b) + A[i, j + 1] * (1 - a) * b + A[i + 1, j + 1] * a * b


ang = np.radians(back((np.arange(TW) + 0.5) / TW))
sn, cs = np.sin(ang), np.cos(ang)
EYE = np.full(TW, EYE)
light, rock, crest = np.zeros((NW, TH, TW), np.float32), np.zeros((NW, TH, TW), np.float32), np.zeros((NW, TW), np.float32)
hid = np.zeros((NW, TH, TW), np.float32)
SUNH = SUN / np.hypot(SUN[0], SUN[2])
for w, ((b0, b1), Rw, (y0, span)) in enumerate(zip(BAND, WALL, STRIP)):
    rr = np.arange(b0, b1, 1.5)
    H = bl(Y, sn[:, None] * rr, cs[:, None] * rr)
    el = (H - EYE[:, None]) / rr
    run = np.maximum.accumulate(el, 1)
    crest[w] = EYE + run[:, -1] * Rw
    yy = y0 + (np.arange(TH) + 0.5) / TH * span
    for c in range(TW):
        e = np.minimum((yy - EYE[c]) / Rw, run[c, -1] - 1e-5)                             # over the crest: the light of the crest goes on (so nothing dark comes in at the edge)
        k = np.clip(np.searchsorted(run[c], e), 1, len(rr) - 1)
        t = np.clip((e - run[c, k - 1]) / np.maximum(run[c, k] - run[c, k - 1], 1e-9), 0, 1)
        r = rr[k - 1] + (rr[k] - rr[k - 1]) * t
        # below the first thing this wall shows the picture knows nothing (the wall before it stands there): calm snow in the shade, for a lens that looks down from high up
        hid[w, :, c] = sst(0.0, -26.0, yy - (EYE[c] + run[c, 0] * Rw))
        light[w, :, c] = r                                                             # (for now: how far away)
    r = light[w].copy()
    x, z = sn[None] * r, cs[None] * r
    h, nx, nz = bl(Y, x, z), -bl(gx, x, z), -bl(gz, x, z)
    nl = np.sqrt(nx * nx + 1 + nz * nz)
    ndl = (nx * SUN[0] + SUN[1] + nz * SUN[2]) / nl
    sh = np.full(r.shape, 99.0, np.float32)                                            # the shadow of the next mountain
    for st in np.concatenate([np.arange(8, 60, 7), np.arange(60, 420, 20)]):
        sh = np.minimum(sh, (h + 2 + SUNH[1] * st - bl(Y, x + SUNH[0] * st, z + SUNH[2] * st)) / (3 + st * 0.05))
    sunny, sky = sst(0.04, 0.42, ndl) * sst(-0.6, 1.0, sh), (nx * -0.55 + 0.62 - nz * 0.56) / nl                       # (0.45 .. 1 in the sun, 0 .. 0.45 in the shade: there the sky gives it shape)
    light[w] = 0.42 * sst(-0.25, 0.95, sky) * (1 - sunny) + (0.60 + 0.40 * sst(0.2, 0.85, ndl)) * sunny
    steep = 1 - 1 / nl
    rock[w] = sst(0.43, 0.56, steep + 0.17 * noise(x / 26, h / 42, z / 26, seed=90) + 0.04 * noise(x / 8, h / 12, z / 8, seed=91)) * sst(-20, 60, h) * (1 - hid[w])
    light[w] += (0.24 - light[w]) * hid[w]
    log("wall", w, "crest", crest[w].min().round(), crest[w].max().round())
TW //= FINE                                                                            # (each point is the middle of its looks, and a breath softer up and down: no beads along steep edges)
soft = lambda a: a.reshape(NW, TH, TW, FINE).mean(3)
light, rock, crest = soft(light), soft(rock), crest.reshape(NW, TW, FINE).mean(2)
up1 = lambda a: 0.25 * np.concatenate([a[:, :1], a[:, :-1]], 1) + 0.5 * a + 0.25 * np.concatenate([a[:, 1:], a[:, -1:]], 1)
light, rock = up1(light), up1(rock)
A = np.ones((NW * TH, TW, 4), np.float32)
A[..., 0] = np.concatenate(0.5 * (light + rock))
A[..., 1] = A[..., 2] = np.concatenate(light)
im = bpy.data.images.new("far", TW, NW * TH)
im.colorspace_settings.name = "Non-Color"
im.pixels.foreach_set(A.ravel())
im.filepath_raw, im.file_format = os.path.join(OUT, "fjord-far.webp"), "WEBP"
im.save(quality=82)
(np.clip(A[..., :2], 0, 1) * 255 + 0.5).astype(np.uint8).tofile(os.path.join(OUT, "fjord-far.raw"))                                       # for pictures without a graphics card


# ---- the walls: along the crest only as many points as the line needs
def thin(x, y, tol):
    keep, st = {0, len(x) - 1}, [(0, len(x) - 1)]
    while st:
        a, b = st.pop()
        if b - a < 2:
            continue
        e = np.abs(y[a + 1:b] - (y[a] + (y[b] - y[a]) * (x[a + 1:b] - x[a]) / (x[b] - x[a]))) / tol[a + 1:b]
        k = int(e.argmax())
        if e[k] > 1:
            keep.add(a + 1 + k)
            st += [(a, a + 1 + k), (a + 1 + k, b)]
    return sorted(keep)


parts, deg = [[] for _ in range(6)], back((np.arange(TW) + 0.5) / TW)                    # (three pieces ahead, three behind: the lens can leave some out)
half = int(TW * 0.68)
for w, (Rw, (y0, span)) in enumerate(zip(WALL, STRIP)):
    n = 0
    for e, sl in enumerate((slice(0, half), slice(half, TW))):
        dg, cr = deg[sl], crest[w][sl] - 0.4
        K = thin(dg, cr, np.full(len(dg), (1.0, 1.5, 2.0)[w] * (1, 1.6)[e]))
        a, y = dg[K], cr[K]
        for c in np.array((-22.0, 22.0)) + 180 * e:
            k = np.searchsorted(a, c)
            y = np.insert(y, k, np.interp(c, a, y))
            a = np.insert(a, k, c)
        P = lambda a, y: np.stack([np.sin(np.radians(a)) * Rw, y, np.cos(np.radians(a)) * Rw], -1)
        for i in range(len(a) - 1):
            q = 3 * e + int(np.searchsorted((-22.0, 22.0), (a[i] + a[i + 1]) / 2 - 180 * e))
            V = np.stack([P(a[i], y[i]), P(a[i + 1], y[i + 1]), P(a[i], y0 + 1), P(a[i + 1], y0 + 1)])
            parts[q].append((V, np.repeat([[w / 2, 0, 0]], 4, 0), np.array([(0, 2, 1), (1, 2, 3)])))
        n += len(a)
    log("wall", w, "points", n)
nodes = []
for q, L in enumerate(parts):
    o, V, Cc, I = 0, [], [], []
    for v, c, i in L:
        f = np.cross(v[i[:, 1]] - v[i[:, 0]], v[i[:, 2]] - v[i[:, 0]])
        i = np.where((np.einsum("ij,ij->i", f, v[i].mean(1) * (1, 0, 1)) > 0)[:, None], i[:, ::-1], i)
        V.append(v), Cc.append(c), I.append(i + o)
        o += len(v)
    V = np.concatenate(V)
    nodes.append(dict(name="Far_%d" % q, at=(0, 0, 0), mesh=[("M_Far", [V, -V * (1, 0, 1), np.concatenate(Cc), np.concatenate(I)])]))
log("triangles", [len(n["mesh"][0][1][3]) for n in nodes], "picture", os.path.getsize(os.path.join(OUT, "fjord-far.webp")) // 1024, "KB")
write_glb(os.path.join(OUT, "fjord-far.glb"), nodes, {"M_Far": {}})
if PRE:                                                                                # a look at the strips themselves
    im.filepath_raw, im.file_format = PRE[0], "PNG"
    im.save()
