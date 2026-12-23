"""World 4, the frozen wall: every route is a frozen waterfall in tiers (the axes bite into it), slate-blue pillars with snow on them between, a free ice column in the crevasse, curtains of icicles.
blender -b --factory-startup -P world4.py -- <out folder> [rock and ice triangles] [grid cm]"""
import os
import sys
import time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rock import Block, Stone, Wall, shade, smax, sst, noise, hexl  # noqa
from dress import write_glb, rock_mesh, cushion_mesh, parts, Both, lerp, soft, tidy  # noqa
from ice import Falls, icicle  # noqa
from forms import answers  # noqa
from rules import Rules, LANES, ME, ROW  # noqa
import plants  # noqa
A = sys.argv[sys.argv.index("--") + 1:]
OUT, TRIS, VOX = A[0], int(A[1]) if len(A) > 1 else 24000, (float(A[2]) if len(A) > 2 else 5) / 100
t0, B = time.time(), Block
BOX = (-9.4, -1.2, -2.6), (9.4, 18.7, 2.7)
R = Rules(4, hollows=[(10.95, 12.60)])

# --- the rock: the mass behind, pillars between the routes, a tower at each end
W = Wall(*BOX, VOX)
W.add(B(-7.9, 7.9, -3, 21, -1.95, e=0.4, swell=0, sl=0.6, sr=0.6, back=-4), k=0)
W.add(B(-7.4, -3.42, -3, 21, -0.55, sr=0.12, sl=0.5), B(-2.84, 2.96, -3, 21, -0.60, sl=0.12, sr=0.12), B(3.64, 7.3, -3, 21, -0.55, sl=0.12, sr=0.5), k=0.05)
W.cut(B(0.2, 3.2, 10.9, 12.7, 0.6, sl=-0.1, sr=-0.1, st=-0.1, sb=-0.05, back=-1.7, e=0.2, swell=0), k=0.15)
# the corner on his left: a pillar in three steps, the middle one a broad balcony
W.add(B(-1.02, -0.10, -2, 3.30, 0.86, tx=0.10, ty=-0.03, sl=0.3, sr=0.26, st=0.1, rt=0.10, cut=dict(tl=(0.4, 0.3)), e=0.13),
      B(-0.72, 0.01, 2.6, 7.9, 0.46, tx=-0.08, ty=0.03, sl=0.4, sr=0.24, rt=-0.25, e=0.12),
      B(-1.08, -0.22, 7.75, 8.70, 1.02, tx=0.10, st=0.05, sb=1.0, rb=-0.14, sl=0.45, sr=0.34, cut=dict(bl=(0.35, 0.4), br=(0.4, 0.45)), e=0.11),
      B(-0.72, 0.06, 8.6, 14.1, 0.40, tx=0.08, ty=-0.02, sl=0.36, sr=0.26, rt=0.3, e=0.13),
      B(-0.80, 0.10, 12.9, 14.35, 0.78, tx=-0.06, sb=1.0, sl=0.4, sr=0.28, rb=0.2, rt=0.12, cut=dict(br=(0.3, 0.3)), e=0.12),
      B(-0.62, 0.08, 14.2, 19.5, 0.50, tx=-0.05, sl=0.4, sr=0.28, e=0.13))
# the crevasse on his right: two ledges, between them hangs the ice column
W.add(B(3.06, 3.72, -2, 1.02, 0.42, tx=-0.12, st=0.1, rt=-0.2, sl=0.4, sr=0.4, e=0.12),
      Stone(3.52, 9.02, -0.28, 0.40, 0.36, 0.52, 17),
      Stone(3.34, 12.7, -0.55, 0.50, 0.44, 0.5, 5), B(3.0, 3.75, 14.6, 19.5, 0.10, sb=0.7, sl=0.35, sr=0.35, rb=-0.3, e=0.13))
# between the two on the left
W.add(B(-3.66, -2.74, -2, 4.95, 0.70, tx=-0.08, ty=-0.02, sl=0.36, sr=0.40, cut=dict(tr=0.3), rt=-0.12, e=0.13),
      B(-3.52, -2.86, 4.6, 11.4, 0.14, tx=0.05, sl=0.3, sr=0.3, e=0.12),
      B(-3.90, -2.62, 11.05, 12.05, 0.98, tx=-0.07, st=0.05, sb=0.9, sl=0.45, sr=0.5, rb=-0.1, cut=dict(bl=0.35, br=0.4), e=0.13),
      B(-3.60, -2.78, 11.8, 19.5, 0.34, tx=0.05, sl=0.35, sr=0.35, e=0.13))
# the towers at both ends
W.add(B(-9.3, -6.05, -2, 5.6, 1.25, tx=0.14, ty=-0.04, sr=0.36, sl=0.8, st=0.2, rt=-0.12, cut=dict(tr=(0.7, 0.5), tl=1.2), e=0.17, fac=0.35),
      B(-8.6, -6.12, 5.0, 12.4, 0.70, tx=0.10, sr=0.32, sl=0.8, rt=0.2, cut=dict(tl=0.8), e=0.16, fac=0.3), B(-7.9, -6.10, 11.6, 19.5, 0.95, tx=0.08, sb=1.0, sr=0.30, sl=0.8, rb=0.15, cut=dict(br=0.5), e=0.15, fac=0.25),
      B(6.22, 9.3, -2, 3.4, 1.55, tx=-0.12, sl=0.36, sr=0.8, st=0.15, rt=0.1, cut=dict(tl=(0.6, 0.45), tr=1.0), e=0.17, fac=0.3),
      B(6.28, 8.7, 2.9, 10.4, 0.70, tx=-0.08, sl=0.34, sr=0.8, e=0.16, fac=0.3), B(6.25, 8.5, 9.6, 11.5, 1.50, tx=-0.08, sb=0.9, st=0.1, sl=0.34, sr=0.8, rb=-0.12, cut=dict(bl=0.5, br=0.5), e=0.15, fac=0.2),
      B(6.30, 8.0, 11.0, 19.5, 0.65, tx=-0.08, sl=0.36, sr=0.8, e=0.15, fac=0.25))
# the great ledge under the summit
D = dict(st=0.03, fac=0.12, nf=2)
W.add(B(-0.72, 0.62, 16.75, 17.42, 1.05, tx=0.06, sb=0.9, sl=0.03, sr=0.03, rb=-0.10, cut=dict(bl=0.28, br=0.3), **D), B(2.78, 3.62, 16.80, 17.42, 0.95, tx=-0.06, sb=0.9, sl=0.03, sr=0.03, rb=0.12, cut=dict(bl=0.22, br=0.22), **D),
      B(-3.62, -2.74, 16.70, 17.42, 1.12, tx=0.05, sb=0.8, sl=0.03, sr=0.03, rb=0.12, cut=dict(bl=0.24, br=0.24), **D), B(5.68, 8.4, 16.65, 17.42, 1.25, tx=-0.05, sb=0.7, sl=0.03, sr=0.8, rb=-0.12, cut=dict(bl=0.5, tr=0.5), **D),
      B(-8.4, -5.68, 16.75, 17.42, 1.15, tx=0.06, sb=0.7, sl=0.8, sr=0.03, rb=0.1, cut=dict(br=0.5, tl=0.5), **D), B(-7.5, 7.5, 17.05, 17.42, 0.10, st=0.03, sb=0.7, fac=0.03))
W.over(lambda X, Y: np.where(Y > 17.42, -9.0 + 0.0 * X, 9.0), 0.03, 1)
# the end towers start ON world 3's ledge (its front: 1.30 at the right one, 1.22 at the left one) and grow out over it; what is below y 0 stays inside the ledge
foot_ = lambda X: np.where(X > 0, 1.15 - 0.9 * np.maximum(X - 7.4, 0), 1.05 - 0.9 * np.maximum(-7.2 - X, 0))
under = lambda X, Y: np.where(Y < -0.2, -0.90, 9.0)                                     # (the pillars between them end behind the hollows of the ledge)
W.over(lambda X, Y: np.where(np.abs(X) < 5.35, under(X, Y), foot_(X) + np.where(Y < 0, -0.25, 0.8 * Y)), 0.06, 1)
F = lambda *a, **k: B(*a, **{**dict(fac=0.05, nf=2, e=0.045, sl=0.1, sr=0.1, st=0.1, sb=0.1, back=-0.6), **k})
W.soften(0.014, 1.2, 3)
answers(W, R, 0.055)                                                                                           # (a question can come at the spare rows after a fall: no pillar before the left answer)
W.over(lambda X, Y: R.front(X, Y) - 0.05, 0.06, 1)                                                      # the ice always lies in front of the rock
print("rock", W.g.n, round(time.time() - t0, 1), flush=True)

# --- the ice: each route a fall in four or five tiers; what is above hangs a hand's breadth in front of what is below
V = Wall(*BOX, VOX)
for q, hems, half, seed in ((ME, (3.95, 7.75, 12.72, 16.45), (1.42, 1.36), 3), (-1.7, (2.75, 6.75, 11.15, 15.75), (0.92, 1.02), 14), (4.65, (3.25, 8.35, 12.75, 16.2), (1.05, 1.42), 27), (-4.65, (2.05, 6.15, 10.35, 14.75), (1.35, 1.12), 41)):
    rs, lo = np.random.RandomState(seed), (-2.0,) + hems
    for i, y0 in enumerate(lo):
        y1 = (hems + (19.6,))[i] + 0.55
        a, b = q - half[0] * rs.uniform(0.88, 1.08), q + half[1] * rs.uniform(0.88, 1.08)
        V.add(Falls(a, b, y0, y1, 0.015, w=rs.uniform(0.40, 0.56), amp=rs.uniform(0.11, 0.15), swell=0.15, hem=0.42, thick=0.55, seed=seed + 7 * i), k=0.015)
V.add(B(ME - 1.4, ME + 1.4, 10.4, 13.2, -0.5, sl=0, sr=0, st=0, sb=0, back=-2.0, e=0.1, fac=0), k=0.02)                         # the ice grotto he leaps over: thick ice, an uneven arch out of it
V.cut(Stone(ME - 0.42, 11.68, -0.25, 0.86, 0.60, 1.10, 12, n=14), Stone(ME + 0.36, 11.76, -0.20, 0.90, 0.72, 1.20, 7, n=14), Stone(ME - 0.02, 11.55, 0.2, 1.05, 0.50, 0.9, 21, n=14), k=0.10)
R.apply(V, k=0.05)
V.add(Falls(ME - 1.2, ME + 1.2, 10.6, 13.0, -1.02, w=0.34, amp=0.16, swell=0.10, hem=0.1, thick=0.6, seed=33, side=0), k=0.06)                              # a fall inside it
# free of the routes: the column in the crevasse, curtains on the towers and under the balconies
V.add(Falls(3.45, 3.75, 4.75, 8.95, 0.17, w=0.20, amp=0.08, swell=-0.08, hem=0.8, thick=0.55, seed=5, side=0.12, tip=1.4), Falls(3.05, 3.60, -1, 2.9, 0.10, w=0.30, amp=0.10, swell=0.35, hem=0.1, thick=0.8, seed=8),
      Falls(6.55, 8.35, 5.3, 11.2, 1.36, w=0.52, amp=0.26, swell=-0.30, hem=1.3, thick=0.9, seed=11, tip=0.9), Falls(-8.2, -6.35, 7.4, 13.0, 1.05, w=0.5, amp=0.24, swell=-0.15, hem=1.2, thick=0.8, seed=19, tip=0.9),
      Falls(-0.98, -0.16, 5.7, 8.3, 0.80, w=0.24, amp=0.12, swell=-0.22, hem=0.9, thick=0.5, seed=23, tip=1.3), Falls(-3.72, -2.76, 8.9, 11.6, 0.76, w=0.26, amp=0.12, swell=-0.22, hem=1.0, thick=0.6, seed=29, tip=1.3), k=0.05)
# deep in the crevasse on his right the ice goes on from top to bottom (else there is a dark slit beside his fall)
V.add(*[Falls(2.86, 3.80, a, b, d, w=0.26, amp=0.09, swell=0.06, hem=0.3, thick=0.9, seed=s) for a, b, d, s in ((-1.5, 5.6, -0.20, 37), (5.0, 11.4, -0.25, 38), (10.8, 17.6, -0.21, 39))], k=0.04)
V.over(lambda X, Y: np.where(Y > 17.34, -9.0 + 0.0 * X, under(X, Y) - 0.12), 0.03, 1)                        # (ice always a little behind or in front of the rock, never in one plane with it)
V.over(R.front, 0.05, 1)
answers(V, R)
print("ice", round(time.time() - t0, 1), flush=True)
both = Both(W.g, V.g)
near = both

# --- snow on every step
FROZEN = {k: hexl(v) for k, v in dict(stone="#7486aa", shade="#5a69a6", light="#c6d5ec", grass="#e6eef8", grass_d="#9cbbe4", grass_l="#ffffff").items()}
G = W.cushion(0.46, 0.235, lambda x, y, d: np.minimum(np.minimum(0.5, R.no_cushion(x, y, d) + 0.12), 0.8 * (d + 0.75)), puff=0.13)
print("snow", round(time.time() - t0, 1), flush=True)

hidden = lambda P: (P[:, 2] < -2.35) | (P[:, 1] < -0.75) | (P[:, 1] > 17.95)
rock = rock_mesh(W, int(TRIS * 0.46), lambda P: hidden(P) | (V.g.at(P) < -0.07), FROZEN, near)
snow = cushion_mesh(W, G, TRIS // 5, hidden, FROZEN, near)
ICE_D, ICE_M, ICE_L = (hexl(h) for h in ("#2b86c8", "#79c4e8", "#e2f5fc"))


def ice_colour(P, N):
    """deep blue in the grooves, white where it stands out and at the hems, bluer patches over metres"""
    lap = sum(V.g.at(P + v * 0.12) + V.g.at(P - v * 0.12) for v in np.eye(3, dtype=np.float32)) - 6 * V.g.at(P)
    y = 0.5 + 0.5 * noise(P[:, 0] / 0.9, P[:, 1] / 2.6, 0 * P[:, 0], 6)
    c = lerp(np.broadcast_to(ICE_M, P.shape), np.broadcast_to(ICE_D, P.shape), np.clip(-lap / 0.10, 0, 1) * 0.9 + 0.25 * (1 - y))
    c = lerp(c, np.broadcast_to(ICE_L, P.shape), np.clip((lap - 0.01) / 0.10, 0, 1) * 0.75 + 0.25 * np.clip(N[:, 1], 0, 1) + 0.12 * y)
    return lerp(c, np.broadcast_to(hexl("#38b6dd"), P.shape), 0.70 * (1 - sst(-0.95, -0.25, P[:, 2])))      # deep inside it glows turquoise


P, N, I = V.g.mesh(int(TRIS * 0.54), lambda P: hidden(P) | (W.g.at(P) < -0.07))
I = I.reshape(-1, 3)
ice = tidy(P, N, ice_colour(P, N), 0.32 + 0.68 * soft(both, P, N, I), I)                               # light goes through ice: its corners never get dark
print("meshes", len(rock[4]), len(ice[4]), len(snow[4]), round(time.time() - t0, 1), flush=True)

# --- icicles: rows under everything that hangs over, off the routes and never before a question
b, rs = plants.Bag(), np.random.RandomState(4)
o_at = lambda p: float(np.clip(shade(both, np.array([p], np.float32), np.array([[0, 0.3, 0.95]], np.float32))[0] * 1.1, 0.3, 1))
for xa, xb, yg, Lm in ((-0.95, 0.05, 7.75, 0.55), (-0.78, 0.08, 12.95, 0.8), (-3.85, -2.65, 11.1, 0.5), (6.3, 8.2, 9.7, 0.9), (-7.8, -6.15, 11.7, 1.1), (-0.95, 0.68, 16.8, 0.9), (2.75, 3.88, 16.85, 0.9), (-3.95, -2.5, 16.75, 1.1), (5.5, 7.9, 16.7, 1.1), (-7.9, -5.45, 16.8, 1.2), (3.0, 3.7, 14.7, 0.6),
                       (0.25, 0.95, 16.45, 0.5), (2.45, 3.0, 16.4, 0.5), (0.3, 0.9, 7.8, 0.5), (2.5, 3.0, 7.8, 0.45), (0.3, 0.9, 12.3, 0.5), (2.5, 3.0, 12.3, 0.45), (0.3, 0.9, 4.0, 0.4), (2.5, 3.0, 4.0, 0.4), (3.65, 4.0, 8.4, 0.5), (0.80, 2.60, 12.42, 0.42), (-0.88, 0.0, 5.55, 0.6), (3.42, 3.78, 4.6, 0.7), (6.5, 8.3, 5.2, 0.8), (-8.1, -6.4, 7.3, 0.9), (-3.7, -2.8, 8.75, 0.7), (5.3, 6.0, 8.4, 0.6), (5.3, 6.0, 12.8, 0.6), (-2.6, -2.35, 11.2, 0.5), (-5.9, -5.4, 10.4, 0.6), (-5.9, -5.4, 6.2, 0.6)):
    x = xa
    while x < xb:
        ys = np.arange(yg + 0.45, yg - 0.75, -0.03)
        best = None
        for d in np.arange(-0.32 if (xa, xb) == (0.80, 2.60) else 1.6, -0.8 if (xa, xb) == (0.80, 2.60) else -0.3, -0.06):                                                        # the frontmost place with ice or rock over it and air under it
            v = both.at(np.stack([np.full(len(ys), x), ys, np.full(len(ys), d)], 1).astype(np.float32))
            k = np.where((v[:-1] < 0) & (v[1:] >= 0))[0]
            if len(k):
                best = (x, ys[k[-1]], d - 0.09)
                break
        L = Lm * rs.uniform(0.25, 1.0) ** 1.3 + 0.10
        root = np.array([(best[0] + a, best[1] + 0.09, best[2] + c) for a, c in ((0, 0), (0.03, 0), (-0.03, 0), (0, 0.04))], np.float32) if best else None      # its root is really inside
        if best and both.at(root).max() < -0.03 and (best[2] < -0.3 or min(abs(x - q) for q in LANES) > 0.70) and R.free(x, best[1] - L) and R.free(x, best[1] - 0.1):
            rr, a = 0.030 + 0.055 * L * rs.uniform(0.8, 1.2), np.linspace(0, 6.283, 9)[:-1]
            for up, bk in ((0, 0), (0.04, 0), (0.04, 0.05), (0.09, 0.05), (0.09, 0.10), (0.15, 0.10), (0.15, 0.16), (0.22, 0.16)):                      # deeper, until its whole upper end is in the ice or the rock
                ring = np.stack([best[0] + 1.25 * rr * np.cos(a), np.full(8, best[1] + 0.10 * L + up), best[2] - bk + 1.25 * rr * np.sin(a)], 1).astype(np.float32)
                if both.at(ring).max() < -0.012:
                    break
            else:
                x += rs.uniform(0.07, 0.17)
                continue
            best = (best[0], best[1] + up, best[2] - bk)
            icicle(b, best, L + up, rr, rs, ICE_L, ICE_M * 0.9 + ICE_L * 0.1, o=o_at((x, best[1] - 0.2, best[2] + 0.1)))
        x += rs.uniform(0.07, 0.17)
for sx, sy, sd, sh, r in ((-0.80, 11.12, -0.50, 0.42, 0.075), (-0.60, 11.06, -0.66, 0.24, 0.06), (0.48, 11.08, -0.60, 0.50, 0.085), (0.66, 11.10, -0.44, 0.26, 0.06), (0.88, 11.16, -0.55, 0.36, 0.07)):          # stumps where it drips
    ys = np.arange(sy + 0.25, sy - 1.3, -0.01)
    v = both.at(np.stack([np.full(len(ys), ME + sx), ys, np.full(len(ys), sd)], 1).astype(np.float32))
    if not (v < -0.02).any():
        continue
    icicle(b, (ME + sx, ys[np.argmax(v < -0.02)] - 0.9 * r, sd), -sh - 0.9 * r, r, rs, ICE_L, ICE_L * 0.7 + ICE_M * 0.3, o=0.8)
hang = [a if i < 3 else a.reshape(-1, 3) for i, a in enumerate(b.out())]
print("icicles", len(hang[3]), flush=True)

os.makedirs(OUT, exist_ok=True)
stuff = (("M_ToyStone", rock), ("M_ToyIce", ice), ("M_ToyGrass", snow), ("M_ToyIce", (hang[0], hang[1], hang[2][:, :3], hang[2][:, 3], hang[3])))
write_glb(os.path.join(OUT, "wall-4.glb"), parts("W4", stuff, (-3.2, 0.35, 3.3), (3.5, 7.0, 10.5, 14.0)), {"M_ToyStone": {}, "M_ToyGrass": {}, "M_ToyIce": {}})


class Union:
    g = both


R.check(Union)
print("done", round(time.time() - t0, 1), flush=True)
