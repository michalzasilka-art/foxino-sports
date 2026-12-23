"""World 3, dark and snowy: steep slate, thick snow on every step, icicles, a cave with a fire. blender -b --factory-startup -P world3.py -- <out folder> [rock triangles] [grid cm]
Up his route: a calm slab · a step beside the cave (floor 6.55 m, the game's flames stand in it) · the crevasse he leaps over (9.7 to 10.7 m), its upper lip hangs out · two great aslant plates up to the ledge full of snow."""
import os
import sys
import time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rock import Block, Stone, Wall, shade, smax, sst, noise, hexl  # noqa
from dress import write_glb, rock_mesh, cushion_mesh, parts, Both, NATURE  # noqa
from rules import Rules, LANES, ME, ROW  # noqa
from forms import answers, Arch, gloom, clean, apart, lies_flat, foot, spin, join  # noqa
import plants  # noqa
A = sys.argv[sys.argv.index("--") + 1:]
OUT, TRIS, VOX = A[0], int(A[1]) if len(A) > 1 else 24000, float(A[2]) / 100 if len(A) > 2 else 0.06
t0 = time.time()
B = Block
PAL = {**NATURE, **{k: hexl(v) for k, v in dict(stone="#5a6078", shade="#403c6c", light="#8f99b3", grass="#eaf0fb", grass_d="#a9b8de", grass_l="#ffffff").items()}}
R = Rules(3, ledges=[(6.20, 6.52), (10.98, 11.32)], hollows=[(9.72, 10.72)])
W = Wall((-9.4, -1.2, -2.6), (9.4, 18.7, 2.7), VOX)

# --- the mass behind, open where the chimneys are
W.add(B(-6.9, 6.9, -3, 21, -1.95, e=0.3, swell=0, sl=0.6, sr=0.6, back=-4), k=0)
W.add(B(-5.60, -3.40, -3, 21, -0.60, sr=0.12, sl=0.12), B(-2.80, 2.92, -3, 21, -0.60, sl=0.12, sr=0.12), B(3.72, 5.66, -3, 21, -0.60, sl=0.12, sr=0.12), k=0.04)

P_ = dict(e=0.085, fac=0.10)                                                                    # plates on the routes
# --- his route
W.add(B(0.42, 3.10, -2, 3.05, -0.05, ty=-0.015, rt=-0.22, cut=dict(tl=(0.45, 0.6), tr=0.2), **P_),
      B(0.20, 2.95, 2.75, 6.30, -0.06, tx=0.014, rb=-0.22, rt=0.10, cut=dict(tr=(0.5, 0.4), bl=0.2), **P_),
      B(0.85, 3.05, 6.05, 6.52, 0.15, st=0.06, sb=1.5, sl=0.6, sr=0.8, e=0.06, fac=0.03, cut=dict(br=(0.5, 0.14))),
      B(1.02, 2.98, 6.40, 9.72, -0.07, ty=0.012, rt=0.16, sl=0.5, cut=dict(tr=(0.4, 0.5)), **P_),
      B(0.28, 3.06, 10.70, 12.55, -0.03, sb=0.55, rb=0.10, rt=-0.10, cut=dict(bl=(0.4, 0.4), br=(0.35, 0.3)), **P_),
      B(0.20, 3.10, 10.92, 11.32, 0.16, st=0.06, sb=1.4, sl=0.9, sr=0.9, e=0.06, fac=0.03, rb=0.06, cut=dict(bl=(0.5, 0.14))),
      B(0.32, 2.90, 12.25, 19.5, -0.08, rb=-0.10, cut=dict(bl=0.3), **P_))
W.cut(B(0.30, 3.12, 9.66, 10.76, 0.6, sl=-0.25, sr=-0.25, st=-0.45, sb=-0.10, e=0.10, swell=0, fac=0, rt=0.12, rb=-0.12, more=[((0, 0, -1), (0, 0, -1.62))]), k=0.12)     # the crevasse

# --- the cave: a block that stands out between the two middle routes, hollow, with a brow over it
W.add(B(-1.06, 0.98, 5.30, 9.75, 0.62, tx=0.03, ty=0.03, sl=0.30, sr=0.18, sb=0.8, rt=0.22, rb=-0.10, cut=dict(bl=(0.4, 0.5), br=(0.5, 0.4), tl=0.35), e=0.13, fac=0.12),
      B(-1.12, 0.90, 9.05, 9.95, 0.95, tx=0.05, st=0.35, sb=0.55, sl=0.35, sr=0.40, rt=0.25, rb=0.10, cut=dict(bl=(0.2, 0.3), br=(0.25, 0.35)), e=0.10, fac=0.10),
      B(-1.04, 0.90, 5.75, 6.52, 0.86, st=0.03, sb=0.7, sl=0.35, sr=0.4, rb=0.12, cut=dict(bl=(0.3, 0.4), br=(0.35, 0.3)), e=0.09, fac=0.05))
W.cut(Arch(-0.18, 6.50, 7.35, 0.74, 1.55, d0=-1.75, e=0.16, wob=0.20, flare=0.05, seed=4, lean=0.05), k=0.16)
W.cut(Arch(0.14, 6.50, 7.10, 0.46, 0.70, d0=-1.2, e=0.14, wob=0.08, flare=0.03, seed=9), k=0.20)
# under it and over it, on his left
W.add(B(-0.98, 0.30, -2, 2.70, 0.74, tx=0.10, ty=-0.04, sl=0.45, sr=0.30, st=0.30, rt=-0.35, cut=dict(tr=(0.4, 0.3)), e=0.10, fac=0.16),
      B(-0.90, 0.02, 2.2, 5.6, 0.40, tx=-0.10, sl=0.4, sr=0.24, rt=0.7, rl=0.03, e=0.09, fac=0.12),
      B(-1.02, 0.34, 11.05, 12.35, 0.70, tx=0.09, sb=0.9, st=0.12, sl=0.4, sr=0.34, rb=-0.30, rt=0.12, cut=dict(bl=0.3, br=(0.35, 0.4)), e=0.09, fac=0.12),
      B(-0.80, 0.02, 12.2, 19.5, 0.46, tx=-0.10, ty=-0.02, sl=0.36, sr=0.26, rl=0.02, e=0.09, fac=0.14))

# --- the chimney on his right: a tooth of rock, a roof with icicles, a stuck stone
W.add(B(2.78, 3.98, -2, 1.45, 0.55, tx=-0.12, st=0.25, rt=0.30, cut=dict(tr=0.3), e=0.10, fac=0.12),
      Stone(3.40, 4.75, -0.45, 0.55, 0.42, 0.55, 5, e=0.10),
      B(2.76, 3.98, 7.75, 9.05, 0.92, tx=-0.10, sb=0.75, st=0.30, sl=0.40, sr=0.40, rb=0.30, rt=-0.22, cut=dict(bl=(0.4, 0.4), br=(0.3, 0.4)), e=0.09, fac=0.12),
      Stone(3.36, 12.0, -0.60, 0.50, 0.42, 0.5, 11, e=0.10), B(3.28, 3.86, 13.6, 14.6, 0.10, sb=0.9, st=0.3, sl=0.3, sr=0.3, rb=0.3, e=0.08, fac=0.05))

# --- the route on the far right
W.add(B(3.98, 5.80, -2, 4.60, -0.05, rt=0.25, cut=dict(tr=0.3), **P_), B(3.90, 5.62, 4.2, 8.90, -0.07, tx=0.02, rb=0.25, rt=-0.12, cut=dict(tl=0.3), **P_),
      B(3.94, 5.78, 8.6, 14.4, -0.03, sb=0.5, rb=-0.12, rt=0.22, cut=dict(bl=(0.3, 0.4)), **P_), B(3.92, 5.66, 14.0, 19.5, -0.08, rb=0.22, **P_))
# --- his neighbour on the left
W.add(B(-2.86, -0.92, -2, 5.20, -0.05, rt=-0.25, cut=dict(tl=0.4), **P_), B(-2.72, -0.86, 4.8, 8.2, -0.08, rb=-0.25, rt=0.22, **P_), B(-2.84, -0.80, 7.8, 13.9, -0.04, sb=0.5, rb=0.22, rt=-0.22, cut=dict(br=(0.3, 0.4)), **P_),
      B(-2.70, -0.86, 13.5, 19.5, -0.08, rb=-0.22, **P_))
# --- the rib between the two on the left: three teeth over each other, each with its own snow
W.add(B(-3.86, -2.66, -2, 4.30, 0.88, tx=0.10, ty=-0.04, sl=0.34, sr=0.38, rt=0.45, cut=dict(tl=0.3), e=0.10, fac=0.16),
      B(-3.74, -2.60, 3.6, 8.60, 0.52, tx=-0.08, ty=-0.02, sl=0.3, sr=0.36, rt=-0.40, e=0.10, fac=0.16),
      B(-3.98, -2.52, 8.5, 9.75, 1.12, tx=0.08, sb=0.8, st=0.30, sl=0.42, sr=0.45, rb=0.22, rt=0.20, cut=dict(bl=0.4, br=0.3), e=0.10, fac=0.14),
      B(-3.76, -2.62, 11.0, 19.5, 0.62, tx=0.09, sb=0.9, sl=0.36, sr=0.36, rb=-0.35, cut=dict(br=0.4), e=0.10, fac=0.18))
# --- the route on the far left
W.add(B(-5.74, -3.66, -2, 5.0, -0.05, rt=0.25, cut=dict(tr=0.4), **P_), B(-5.60, -3.52, 4.6, 10.3, -0.08, rb=0.25, rt=-0.2, **P_), B(-5.76, -3.60, 9.9, 14.8, -0.04, sb=0.5, rb=-0.2, rt=0.25, cut=dict(bl=(0.3, 0.4)), **P_), B(-5.60, -3.56, 14.3, 19.5, -0.08, rb=0.25, **P_))

# --- the ends: on the left a horn of rock, on the right a long roof; behind them only air
T = dict(e=0.12, fac=0.42)
W.add(B(-9.2, -5.98, -2, 5.4, 1.35, tx=0.20, ty=-0.08, sr=0.40, sl=0.8, st=0.5, rt=0.55, cut=dict(tr=(0.6, 0.4), tl=1.2), **T), B(-8.3, -6.02, 4.4, 11.4, 0.90, tx=0.16, ty=-0.03, sr=0.34, sl=0.8, rt=0.65, rl=0.07, cut=dict(tl=0.8), **T),
      B(-7.7, -5.98, 10.0, 19.5, 0.50, tx=0.12, sr=0.30, sl=0.8, rl=0.08, **T), B(-9.0, -6.7, -2, 2.4, 2.15, tx=0.18, st=0.4, rt=0.4, cut=dict(tr=0.5, tl=0.8), **T))
W.add(B(6.00, 9.2, -2, 4.8, 1.00, tx=-0.16, ty=-0.05, sl=0.40, sr=0.8, st=0.5, rt=-0.50, cut=dict(tl=(0.5, 0.4), tr=1.0), **T), B(6.02, 8.5, 4.0, 8.9, 0.62, tx=-0.12, sl=0.34, sr=0.8, rt=-0.2, rr=0.05, **T),
      B(6.02, 8.8, 8.6, 11.0, 1.55, tx=-0.12, sb=0.9, st=0.45, sl=0.40, sr=0.8, rb=0.22, rt=-0.30, cut=dict(bl=(0.5, 0.5), tr=0.7), **T), B(6.04, 8.0, 10.2, 19.5, 0.70, tx=-0.12, sl=0.34, sr=0.8, rr=0.06, **T), B(6.7, 9.0, -2, 1.9, 1.95, tx=-0.16, st=0.35, rt=-0.35, cut=dict(tl=0.5), **T))
print("blocks", round(time.time() - t0, 1), flush=True)
# thin plates that have split off: long aslant edges, all falling the same way
F = lambda *a, **k: B(*a, **{**dict(fac=0.05, nf=2, e=0.04, sl=0.1, sr=0.1, st=0.1, sb=0.1, back=-0.6), **k})
W.add(F(1.3, 3.0, 0.5, 2.4, 0.0, rl=0.5, rt=-0.4), F(0.3, 1.5, 4.4, 6.0, 0.0, rr=-0.45, rb=0.4), F(1.6, 2.95, 6.9, 8.9, 0.0, rl=-0.35, rt=0.45), F(0.5, 2.2, 11.4, 12.4, 0.0, rr=0.5, rt=-0.2), F(1.5, 3.0, 12.6, 14.6, -0.02, rl=0.55, rt=0.35), F(0.35, 1.5, 15.0, 16.8, -0.01, rr=-0.5, rb=-0.4),
      F(-2.75, -1.4, 1.2, 3.4, 0.0, rr=0.5, rt=-0.4), F(-2.2, -0.95, 6.0, 8.2, 0.0, rl=-0.5, rb=0.4), F(-2.8, -1.4, 11.5, 13.3, 0.0, rr=-0.45, rt=0.4), F(-2.2, -0.9, 14.6, 16.6, 0.0, rl=0.5, rb=-0.4),
      F(4.0, 5.2, 1.0, 3.2, 0.0, rr=0.5, rt=0.4), F(4.4, 5.6, 5.4, 7.6, 0.0, rl=-0.5, rb=-0.4), F(4.0, 5.4, 11.6, 13.5, 0.0, rr=0.4, rt=-0.4), F(4.4, 5.65, 14.9, 16.7, 0.0, rl=0.5, rb=0.4),
      F(-5.6, -4.3, 1.0, 3.2, 0.0, rr=-0.5, rt=0.4), F(-4.9, -3.65, 5.4, 7.7, 0.0, rl=0.5, rb=-0.4), F(-5.6, -4.2, 11.6, 13.6, 0.0, rr=0.5, rt=-0.4), F(-5.0, -3.65, 15.0, 16.8, 0.0, rl=-0.4, rb=0.4), k=0.015)
W.soften(0.014, 1.2, 3)
# --- the great ledge at 17.5 m (beside his route it reaches down to 16.5: the feet of world 4's towers end behind it)
D = dict(st=0.03, fac=0.10, nf=2, e=0.09)
W.add(B(-1.00, 0.86, 16.52, 17.5, 1.10, tx=0.08, sb=0.45, sl=0.4, sr=0.34, rb=0.10, cut=dict(bl=0.35, br=0.08), **D), B(2.56, 3.95, 16.52, 17.5, 1.02, tx=-0.08, sb=0.45, sl=0.4, sr=0.36, rb=-0.10, cut=dict(bl=0.08, br=0.3), **D),
      B(-4.05, -2.42, 16.6, 17.5, 1.18, tx=0.08, sb=0.8, sl=0.36, sr=0.4, rb=0.22, cut=dict(bl=0.4, br=0.4), **D), B(5.42, 8.2, 16.5, 17.5, 1.30, tx=-0.08, sb=0.7, sl=0.4, sr=0.8, rb=-0.18, cut=dict(bl=0.5, tr=0.5), **D),
      B(-8.0, -5.38, 16.6, 17.5, 1.22, tx=0.08, sb=0.7, sl=0.8, sr=0.4, rb=0.18, cut=dict(br=0.5, tl=0.5), **D), B(-7.2, 7.4, 16.80, 17.5, 0.16, st=0.03, sb=0.7, fac=0.03))
W.over(lambda X, Y: np.where(Y > 17.5, -0.6 - 0.0 * X, 9.0), 0.03, 1)
foot(W)
R.apply(W)
answers(W, R)
print("volume", W.g.n, round(time.time() - t0, 1), flush=True)


# --- snow: thick on every step between the routes, none by the fire
FLAT = lies_flat(W, 0.24)


def grows(x, y, d):
    m = np.where(y > 17.2, 0.3, 0.26 + 0.12 * noise(x / 1.6, y / 0.9, 0 * d, 5))
    fire = np.sqrt((x + 0.05) ** 2 + (0.8 * (y - 6.9)) ** 2) - 0.95
    return np.minimum(np.minimum(np.minimum(np.minimum(m, FLAT(x)), R.no_cushion(x, y, d)), 0.8 * (d + 0.75)), np.maximum(fire, 0.6 * (y - 8.6)))


G = W.cushion(0.42, 0.17, grows, puff=0.11)
hidden = lambda P: (P[:, 2] < -2.35) | (P[:, 1] < -0.36) | (P[:, 1] > 17.95)
near = Both(W.g, lambda P: P[:, 1] + 0.05)
def skins(n, least=26):
    r, c = rock_mesh(W, n, hidden, pal=PAL, near=near), cushion_mesh(W, G, int(n * 0.30), hidden, pal=PAL, near=near, least=least)
    r = gloom(gloom(r, [(-1.0, 0.9, 6.4, 9.4)], PAL, much=0.55), [(-1.3, 3.4, 9.4, 11.0)], PAL, d0=-0.12, d1=-0.80, much=0.72)
    P, N, C, O, I = r                                                                           # where no thick snow may lie (routes, small steps) the rock itself is white on top
    w = sst(0.34, 0.80, N[:, 1] + 0.10 * noise(P[:, 0] / 0.5, P[:, 1] / 0.5, P[:, 2] / 0.5, 31)) * sst(0.75, 1.15, np.hypot(P[:, 0], 0.8 * (P[:, 1] - 6.9))) * sst(-0.9, -0.3, P[:, 2])
    for k in range(2):                                                                          # a soft edge, not a row of teeth
        a, m = np.zeros(len(P)), np.zeros(len(P))
        for u, v in ((0, 1), (1, 2), (2, 0)):
            np.add.at(a, I[:, u], w[I[:, v]]), np.add.at(a, I[:, v], w[I[:, u]]), np.add.at(m, I[:, u], 1), np.add.at(m, I[:, v], 1)
        w = 0.5 * w + 0.5 * a / np.maximum(m, 1)
    w = sst(0.10, 0.75, w)
    r = clean((P, N, (C + (PAL["grass"] * 0.96 - C) * w[:, None]).astype(np.float32), O, I))
    return r, apart(clean(c, least // 2, W.g), r)


rock, snow = skins(TRIS)
rock_low, snow_low = skins(int(TRIS * 0.42), 12)                                              # for weak phones
print("rock", len(rock[4]), "snow", len(snow[4]), round(time.time() - t0, 1), flush=True)

# --- icicles: rows along the lower front edges of what hangs out, long and short by turns
rs, ice = np.random.RandomState(21), []
Pr, Nr = rock[0], rock[1]
O_at = lambda p: float(np.clip(shade(W.g, np.array([p]), np.array([[0, 0.3, 0.9]]))[0] * 1.15, 0.35, 1))
lane = np.min([np.abs(Pr[:, 0] - q) for q in LANES], 0)
under = (Nr[:, 1] < -0.35) & (lane > 0.84) & (Pr[:, 2] > 0.15) & (W.g.at(Pr + np.array((0, -0.45, 0.05))) > 0.10) & (W.g.at(Pr + np.array((0, 0.0, 0.30))) > 0.06) & (Pr[:, 1] > 1.2)
fire = np.hypot(Pr[:, 0], Pr[:, 1] - 7.2) < 1.35
spot = np.where(under & ~fire)[0]
rs.shuffle(spot)
spot = sorted(spot, key=lambda i: not (abs(Pr[i, 0]) < 1.0 and 5.0 < Pr[i, 1] < 6.3))              # first the ones under the cave
took, seats = [], []
for i in spot:
    p = Pr[i]
    if min([np.linalg.norm(p - q) for q in seats] + [9]) < 1.0 or len(seats) > 17 or not R.free(p[0], p[1] - 0.3):
        continue
    seats.append(p)
for p in seats:
    n, row = rs.randint(5, 8), []
    for k in range(n):
        x = p[0] + (k - (n - 1) / 2) * rs.uniform(0.13, 0.17)
        if abs(x) > 9.1 or min(abs(x - q) for q in LANES) < 0.80 or not R.free(x, p[1] - 0.3):
            continue
        hit = None
        for d in np.arange(p[2] + 0.12, p[2] - 0.30, -0.04):                                    # the front edge over this place
            y = p[1] + 0.35
            if W.g.at(np.array([[x, y, d]]))[0] < -0.01:
                d -= 0.10                                                                          # the root sits behind the edge, inside the rock: its cut top must not show
                while W.g.at(np.array([[x, y, d]]))[0] < 0 and y > p[1] - 0.5:
                    y -= 0.02
                hit = (y, d)
                break
        if hit is None or hit[0] <= p[1] - 0.5:
            continue
        y, d = hit
        if W.g.at(np.array([[x + a, y + 0.075, d - 0.01 + b] for a, b in ((0, 0), (0.07, 0), (-0.07, 0), (0, 0.07), (0.05, 0.05), (-0.05, 0.05))])).max() > -0.004:
            continue
        L, r = rs.uniform(0.22, 0.40) * (1.7 if k % 3 == 1 else 1.0), rs.uniform(0.040, 0.058)
        free = 0
        while free < L + 0.1 and W.g.at(np.array([[x, y - free - 0.04, d]]))[0] > 0:
            free += 0.04
        L = min(L, free - 0.04)
        if L < 0.12:
            continue
        r *= 0.7 + 0.8 * L
        row.append(spin(x, y - L, d - 0.01, [(0.0, 0.0), (r * 0.55, L * 0.36), (r * 1.0, L * 0.80), (min(r * 1.7, 0.075), L + 0.08)], 6, ["#ffffff", "#d9efff", "#b9dbf6", "#e4effb"], o=min(1.0, O_at((x, y - L / 2, d + 0.1)) + 0.15)))
    if len(row) > 2:                                                                            # a row, never one alone
        ice += row
print("icicles", len(ice), round(time.time() - t0, 1), flush=True)

# --- the camp in the cave: stones round the fire, logs, a kettle, a small lantern
FX, FY, FD = 0.0, 6.52, 0.42


def ground(x, d, y=6.9):
    while W.g.at(np.array([[x, y, d]]))[0] > 0 and y > 6.2:
        y -= 0.01
    return y


camp = []


def tube(p, q, r0, r1, col, end, n=8, o=0.9):
    """a log from p to q"""
    p, q = np.array(p, float), np.array(q, float)
    a = (q - p) / np.linalg.norm(q - p)
    u = np.cross(a, (0, 1, 0.01))
    u /= np.linalg.norm(u)
    v = np.cross(a, u)
    P, N, C, I = [], [], [], []
    for c, r, s in ((p, r0, -1), (q, r1, 1)):
        for j in range(n):
            t = 2 * np.pi * j / n
            w = u * np.cos(t) + v * np.sin(t)
            P.append(c + w * r), N.append(w), C.append(hexl(col))
    for j in range(n):
        k = (j + 1) % n
        I += [[j, k, n + k], [j, n + k, n + j]]
    for c, r, s in ((p, r0, -1), (q, r1, 1)):
        b = len(P)
        P.append(c), N.append(a * s), C.append(hexl(end))
        for j in range(n):
            t = 2 * np.pi * j / n
            P.append(c + (u * np.cos(t) + v * np.sin(t)) * r), N.append(a * s), C.append(hexl(end))
        I += [[b, b + 1 + j, b + 1 + (j + 1) % n] for j in range(n)]
    P, N, C, I = np.array(P), np.array(N), np.array(C), np.array(I)
    f = np.einsum("ij,ij->i", np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]), N[I].mean(1)) < 0
    I[f] = I[f][:, ::-1]
    return P, N, C, np.full(len(P), o), I


for i in range(8):                                                                             # stones: small round things, half sunk
    a = 2 * np.pi * i / 8 + 0.2
    s = 0.085 * (0.85 + 0.3 * ((i * 37) % 10) / 10)
    camp.append(spin(FX + 0.31 * np.cos(a), ground(FX + 0.31 * np.cos(a), FD + 0.24 * np.sin(a)) - 0.035, FD + 0.24 * np.sin(a), [(s * 0.9, 0), (s * 1.15, s * 0.5), (s * 0.95, s * 1.1), (s * 0.45, s * 1.45), (0, s * 1.5)], 7, ["#4a5069", "#67718c", "#8592ae", "#9fadc9", "#a9b8d2"], o=0.8))
for a, l in ((0.3, 0.20), (1.35, 0.19), (2.4, 0.21)):
    camp.append(tube((FX - l * np.cos(a), FY + 0.05, FD - l * 0.8 * np.sin(a)), (FX + l * np.cos(a), FY + 0.11, FD + l * 0.8 * np.sin(a)), 0.042, 0.038, "#6b4632", "#d9a873"))
for x, y, d, L in ((-0.62, ground(-0.6, 0.0) + 0.035, 0.02, 0.34), (-0.52, ground(-0.5, -0.1) + 0.035, -0.10, 0.34), (-0.57, ground(-0.56, -0.05) + 0.100, -0.04, 0.34)):   # firewood by the wall
    camp.append(tube((x - 0.1, y, d + L / 2), (x + 0.02, y, d - L / 2), 0.050, 0.050, "#7a5038", "#e0b27e"))
LX, LD = 0.45, 0.16                                                                             # the lantern: foot, glass, roof, and three thin rods that hold them together
LY = ground(LX, LD) - 0.012
glow = [spin(LX, LY + 0.04, LD, [(0.045, 0.030), (0.060, 0.06), (0.060, 0.15), (0.045, 0.175)], 8, ["#ffb84a", "#ffd873", "#ffe9a6", "#ffcf5e"])]
camp.append(spin(LX, LY, LD, [(0.0, 0.0), (0.085, 0.0), (0.085, 0.03), (0.062, 0.055), (0.056, 0.082), (0.0, 0.082)], 8, ["#3a2f66", "#3a2f66", "#54479a", "#54479a", "#54479a", "#54479a"], o=0.9))
camp.append(spin(LX, LY, LD, [(0.0, 0.205), (0.082, 0.205), (0.085, 0.215), (0.05, 0.26), (0.02, 0.275), (0.0, 0.30)], 8, ["#3a2f66", "#54479a", "#54479a", "#3a2f66", "#54479a", "#54479a"], o=0.9))
for i in range(3):
    a = 2 * np.pi * i / 3 + 0.5
    x, d = LX + 0.069 * np.cos(a), LD + 0.069 * np.sin(a)
    camp.append(tube((x, LY + 0.015, d), (x, LY + 0.225, d), 0.007, 0.007, "#54479a", "#54479a", n=4))

# --- small dark firs that hold out in the snow
b, rs = plants.Bag(), np.random.RandomState(12)


def floor(x, y, d):
    for h in np.arange(y, y - 2.6, -0.02):
        if min(W.g.at(np.array([[x, h, d]]))[0], G.at(np.array([[x, h, d]]))[0]) < 0:
            return h
    return y


plants.PIN0, plants.PIN1 = hexl("#1f4a4c"), hexl("#3d7a6c")
for x, y, d, H in ((-3.30, 10.3, 0.55, 1.15), (3.36, 9.6, 0.42, 1.0), (7.3, 11.8, 0.85, 1.6), (-8.2, 12.2, 0.05, 1.1), (3.62, 2.1, -0.08, 0.72), (-7.2, 18.0, 0.6, 1.7), (7.2, 18.0, 0.5, 1.5)):
    if R.free(x, y) or d < 0.3:
        y = floor(x, y, d)
        plants.pine(b, (x, y - 0.04, d), H, rs, o=O_at((x, y + 0.6, d + 0.3)))
leaf = [a if i < 3 else a.reshape(-1, 3) for i, a in enumerate(b.out())]
print("leaf", len(leaf[3]), "camp", sum(len(m[4]) for m in camp), "ice", sum(len(m[4]) for m in ice), flush=True)

os.makedirs(OUT, exist_ok=True)
CX, CY = (-3.2, 0.35, 3.3), (3.5, 7.0, 10.5, 14.0)
for tag, r, c in (("", rock, snow), ("-low", rock_low, snow_low)):
    stuff = [("M_ToyStone", join(r, *camp)), ("M_ToyGrass", join(c, *ice)), ("M_ToyLeaf", (leaf[0], leaf[1], leaf[2][:, :3], leaf[2][:, 3], leaf[3])), ("M_ToyGlow", join(*glow))]
    write_glb(os.path.join(OUT, "wall-3%s.glb" % tag), parts("W3", stuff, CX, CY), {"M_ToyStone": {}, "M_ToyGrass": {}, "M_ToyLeaf": dict(double=True), "M_ToyGlow": {}})
R.check(W)
print("done", round(time.time() - t0, 1), flush=True)
