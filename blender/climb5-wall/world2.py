"""World 2, the desert: warm sandstone with an old house of columns cut into it. blender -b --factory-startup -P world2.py -- <out folder> [rock triangles] [grid cm]
Up his route: rock with a broken stair beside it · a tall blind arch between two columns (one broken) · a cornice · the window he leaps over · two more columns that carry the great ledge.
Left and right of the house plain sandstone in soft layers; at both ends of the wall a natural arch with the sky in it."""
import os
import sys
import time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rock import Block, Stone, Wall, shade, smax, sst, noise, hexl  # noqa
from dress import write_glb, rock_mesh, cushion_mesh, parts, Both, NATURE  # noqa
from rules import Rules, LANES, ME, ROW  # noqa
from forms import answers, Turned, Arch, Ring, cut_stone, layers, courses, gloom, clean, apart, lies_flat, foot, spin, join  # noqa
import plants  # noqa
A = sys.argv[sys.argv.index("--") + 1:]
OUT, TRIS, VOX = A[0], int(A[1]) if len(A) > 1 else 24000, float(A[2]) / 100 if len(A) > 2 else 0.06
t0 = time.time()
B, C_ = Block, cut_stone
PAL = {**NATURE, **{k: hexl(v) for k, v in dict(stone="#d6b493", shade="#75609a", light="#f6e3c4", grass="#ecc78f", grass_d="#d3a47a", grass_l="#fbe6bb").items()}}
R = Rules(2, ledges=[(4.14, 4.46), (8.30, 8.84), (10.86, 11.18), (12.10, 12.52)], hollows=[(11.18, 12.18)])
W = Wall((-9.4, -1.2, -2.6), (9.4, 18.7, 2.7), VOX)

# --- the mass behind
W.add(B(-6.6, 6.6, -3, 21, -1.95, e=0.4, swell=0, sl=0.6, sr=0.6, back=-4), k=0)
W.add(B(-5.66, -3.34, -3, 21, -0.55, sr=0.12, sl=0.12), B(-2.80, 3.9, -3, 21, -0.60, sl=0.12, sr=0.12), B(3.70, 5.72, -3, 21, -0.55, sl=0.12, sr=0.12), k=0.05)

S = dict(e=0.17, fac=0.07, sl=0.26, sr=0.26, st=0.35, sb=0.35)                                  # sandstone: long round backs
# --- his route: the foot, natural rock
W.add(B(0.10, 3.20, -2, 4.40, -0.05, ty=-0.012, rt=0.03, cut=dict(tr=(0.5, 0.4)), **S))
W.add(C_(0.02, 3.46, 4.14, 4.46, 0.13, sb=0.9, sl=0.4, sr=0.4, e=0.06))                         # the floor of the house
# the blind arch: the wall inside it lies 16 cm back
W.add(C_(-0.05, 3.90, 4.40, 10.95, -0.03, tx=0.0, e=0.06), k=0.03)
W.cut(Arch(ME, 4.42, 7.32, 1.16, 1.08, d0=-0.145, e=0.045), k=0.04)
W.add(Ring(ME, 4.44, 7.32, 1.16, 1.08, w=0.30, d=0.030, n=0, leg=0.80, back=-0.3), k=0.02)
hood = Ring(ME, 7.22, 7.32, 1.20, 1.12, w=0.36, d=0.17, n=9, leg=9, back=-0.4)
W.add(hood, k=0.02)
W.add(C_(0.22, 0.70, 7.76, 8.02, 0.24, sb=0.55, e=0.05), C_(2.70, 3.18, 7.76, 8.02, 0.24, sb=0.55, e=0.05), C_(1.45, 1.95, 8.28, 8.86, 0.175, rl=0.10, rr=0.10, e=0.045), k=0.02)                      # the key stone
# the cornice, then the window he leaps over
W.add(C_(-0.05, 3.92, 10.62, 11.18, 0.15, sb=1.3, e=0.06), C_(0.0, 3.90, 10.40, 10.72, 0.02, sb=0.8, e=0.05))
W.add(C_(-0.05, 3.90, 11.10, 19.5, -0.07, e=0.07))
W.cut(Arch(ME, 11.19, 11.58, 1.02, 0.62, d0=-1.62, e=0.10, flare=0.02), k=0.06)
W.add(Ring(ME, 11.19, 11.58, 1.04, 0.64, w=0.28, d=0.15, n=7, leg=9, back=-0.20), k=0.02)
W.add(C_(-0.05, 3.90, 16.05, 17.30, 0.02, sb=0.7, e=0.05))
# behind the columns the hall is open and dark
for a, b, y0, y1, z in ((-0.90, -0.02, 4.52, 10.26, -1.5), (-0.90, -0.02, 11.20, 16.10, -1.5), (3.40, 3.96, 4.52, 10.30, -1.4), (3.40, 3.96, 11.20, 16.10, -1.4)):
    W.cut(B(a, b, y0, y1, 2.2, sl=-0.02, sr=-0.02, st=-0.02, sb=-0.02, swell=0, fac=0.0, e=0.06, more=[((0, 0, -1), (0, 0, z))]), k=0.05)

# --- the gap on his left: a stair comes up out of the grass of world 1 to a dark door; one step has gone. Over the door the columns
for i in range(6):
    if i != 2:
        W.add(C_(-1.0, 0.62 - 0.19 * i, -0.9, 0.50 + 0.25 * i, 0.84 - 0.02 * i, sl=0.25, sr=0.03, e=0.045), k=0.02)
W.add(B(-1.0, 0.27, -0.9, 0.84, 0.60, sl=0.25, sr=0.1, rt=0.3, cut=dict(tr=(0.2, 0.15)), e=0.07), Stone(0.36, 0.86, 0.66, 0.15, 0.11, 0.15, 3, e=0.05), k=0.02)
W.cut(Arch(-0.50, 1.76, 2.72, 0.33, d0=-1.1, e=0.05), k=0.04)
W.add(Ring(-0.50, 1.76, 2.72, 0.33, w=0.17, d=0.14, n=5, leg=0.55, back=-0.5), k=0.02)
W.add(C_(-1.00, 0.12, 4.02, 4.50, 0.92, sb=0.9, sl=0.3, sr=0.55, e=0.07))                       # what the column stands on
BASE = lambda y, r: [(y - 0.06, r + 0.12), (y + 0.10, r + 0.12), (y + 0.13, r + 0.05), (y + 0.24, r + 0.09), (y + 0.32, r + 0.01), (y + 0.42, r)]
HEAD = lambda y, r: [(y - 0.62, r * 0.90), (y - 0.56, r * 0.90 + 0.06), (y - 0.48, r * 0.90 + 0.05), (y - 0.44, r * 0.90), (y - 0.20, r + 0.13), (y - 0.12, r + 0.16)]
W.add(Turned(-0.45, 0.44, BASE(4.50, 0.29) + HEAD(10.42, 0.29), joints=(6.15, 7.75, 9.05)), k=0.03)
W.add(C_(-0.95, 0.09, 10.28, 10.52, 0.90, e=0.05, back=-1.0), C_(-1.02, 0.14, 10.46, 11.18, 0.98, tx=0.03, sb=0.25, sl=0.12, sr=0.3, e=0.06))
W.add(Turned(-0.45, 0.42, BASE(11.18, 0.29) + [(13.6, 0.28), (15.0, 0.28)], joints=(12.55,), top=(13.62, 0.75, -0.35)), k=0.03)                              # this one is broken

# --- the gap on his right: the lower column is broken, the upper one stands
W.add(B(2.96, 3.96, -2, 1.75, 0.46, tx=-0.12, st=0.14, rt=-0.35, cut=dict(tl=(0.5, 0.25), tr=0.2), e=0.13), Stone(3.50, 2.62, -0.62, 0.50, 0.50, 0.5, 7, e=0.14),
      C_(2.94, 4.00, 3.92, 4.50, 0.86, sb=0.9, sl=0.4, sr=0.4, e=0.07))
W.add(Turned(3.63, 0.36, BASE(4.50, 0.25) + [(7.6, 0.245), (9.0, 0.245)], joints=(6.05,), top=(7.42, -0.90, -0.35)), k=0.03)
W.add(C_(3.00, 4.00, 10.46, 11.18, 0.80, sb=0.55, sl=0.40, sr=0.4, e=0.06))
W.add(Turned(3.63, 0.36, [(9.55, 0.16), (9.75, 0.245), (10.0, 0.245)] + HEAD(10.48, 0.25), joints=()), k=0.03)            # what is left hanging of the broken one
W.add(Turned(3.63, 0.32, BASE(11.18, 0.25) + HEAD(16.40, 0.25), joints=(12.75, 14.35)), k=0.03)
W.add(C_(-0.05, 3.94, 16.30, 16.52, 0.05, e=0.05))

# --- the route on the far right: sandstone, two long backs over each other, a small arch in the lower one's side
W.add(B(3.98, 5.78, -2, 5.6, -0.04, rt=-0.07, cut=dict(tr=0.5), **S), B(3.92, 5.62, 5.3, 11.4, -0.07, tx=0.015, rt=0.10, rb=-0.07, **S), B(4.02, 5.80, 11.1, 19.5, -0.03, rb=0.10, cut=dict(bl=(0.3, 0.4)), **S),
      Stone(5.98, 3.7, -0.5, 0.52, 0.45, 0.5, 15, e=0.2), Stone(5.95, 12.6, -0.6, 0.5, 0.5, 0.5, 18, e=0.2))
# --- his neighbour on the left
W.add(B(-2.92, -0.88, -2, 6.6, -0.05, rt=0.08, cut=dict(tl=(0.6, 0.4)), **S), B(-2.74, -0.84, 6.3, 12.9, -0.08, rb=0.08, rt=-0.09, tx=0.012, **S), B(-2.90, -0.80, 12.6, 19.5, -0.03, rb=-0.09, **S))
# --- a rib between the two on the left; high up it opens into a natural arch that one looks through from the side
W.add(B(-3.78, -2.66, -2, 9.4, 0.62, tx=0.07, ty=-0.015, sl=0.30, sr=0.36, rt=0.2, cut=dict(tl=0.4), e=0.22, fac=0.10),
      B(-3.92, -2.52, 8.7, 10.1, 1.02, tx=0.06, st=0.10, sb=0.7, sl=0.42, sr=0.45, rb=0.12, e=0.22, fac=0.08),
      B(-3.80, -2.62, 13.4, 19.5, 0.60, tx=-0.05, sb=0.7, sl=0.36, sr=0.36, rb=-0.2, e=0.22, fac=0.10))
W.cut(Arch(-3.22, 2.2, 4.4, 0.34, 0.5, d0=-0.9, e=0.16, wob=0.05), k=0.16)
# --- the route on the far left
W.add(B(-5.72, -3.62, -2, 7.3, -0.05, rt=-0.09, **S), B(-5.58, -3.54, 7.0, 13.6, -0.08, rb=-0.09, rt=0.08, **S), B(-5.75, -3.58, 13.3, 19.5, -0.04, rb=0.08, **S), Stone(-5.90, 6.4, -0.6, 0.5, 0.45, 0.5, 25, e=0.2), Stone(-5.92, 14.2, -0.7, 0.45, 0.5, 0.5, 28, e=0.2))

# --- the ends: on the left a natural arch leans on the wall, on the right a needle with a cap; behind them only air
T = dict(e=0.30, fac=0.22, sl=0.45, sr=0.40)
W.add(B(-9.2, -6.05, -2, 4.6, 1.25, tx=0.12, ty=-0.05, st=0.5, rt=0.22, cut=dict(tr=(0.6, 0.4), tl=1.1), **T),
      B(-7.35, -6.0, 3.8, 13.0, 0.85, tx=0.10, ty=-0.01, rl=0.02, back=-2.3, **T), B(-9.3, -8.35, 3.4, 10.2, 0.55, tx=0.05, rl=-0.05, rr=-0.10, back=-1.4, **T),
      B(-9.1, -6.1, 9.3, 12.2, 0.75, rt=0.32, rb=0.18, tx=0.05, cut=dict(tl=1.3), back=-1.6, **T), B(-7.6, -6.05, 11.6, 19.5, 0.45, tx=0.08, rl=0.05, back=-2.3, **T), k=0.22)
W.cut(Arch(-7.86, 4.9, 8.2, 0.62, 1.15, d0=-4, d1=4, e=0.3, wob=0.10, lean=0.03), k=0.35)
W.add(B(6.30, 9.2, -2, 6.4, 0.95, tx=-0.12, ty=-0.03, st=0.4, rt=-0.22, cut=dict(tl=(0.5, 0.4), tr=1.2), **T), B(6.40, 8.7, 5.8, 11.6, 1.30, tx=-0.10, sb=0.7, rt=0.16, rb=0.14, **T),
      B(6.36, 8.1, 10.9, 19.5, 0.66, tx=-0.10, rr=0.03, **T), B(6.7, 8.9, -2, 2.3, 1.75, tx=-0.12, st=0.25, rt=-0.15, cut=dict(tl=0.5), **T), k=0.14)
W.cut(Arch(7.42, 6.75, 8.55, 0.66, 0.85, d0=-0.35, e=0.22, wob=0.08, flare=0.12), k=0.25)               # an alcove the wind has made
print("blocks", round(time.time() - t0, 1), flush=True)

# long flat shells, as sandstone breaks
F = lambda *a, **k: B(*a, **{**dict(fac=0.04, nf=2, e=0.055, sl=0.12, sr=0.12, st=0.12, sb=0.12, back=-0.6), **k})
W.add(F(1.5, 3.1, 0.6, 2.0, 0.0, rl=0.5, rt=-0.12), F(0.3, 1.9, 2.5, 3.7, 0.0, rr=-0.5, rb=0.10), F(3.95, 5.4, 1.5, 3.0, 0.02, rr=0.6, rt=0.12), F(4.5, 5.7, 3.7, 5.2, 0.0, rl=-0.5, rb=-0.12), F(3.95, 5.1, 6.6, 8.3, 0.0, rr=-0.4, rt=0.14), F(4.3, 5.6, 9.2, 10.8, 0.0, rl=0.4, rb=0.10),
      F(4.1, 5.5, 12.2, 13.8, 0.02, rr=0.4, rt=-0.12), F(4.6, 5.8, 14.6, 16.2, 0.0, rl=-0.4, rb=0.12), F(-2.8, -1.5, 1.4, 3.0, 0.0, rr=0.5, rt=-0.12), F(-2.3, -0.9, 4.0, 5.6, 0.0, rl=-0.5, rb=0.12), F(-2.7, -1.3, 7.2, 8.7, 0.0, rr=-0.4, rt=0.12), F(-2.2, -0.9, 9.9, 11.6, 0.0, rl=0.5, rb=-0.12), F(-2.8, -1.4, 13.4, 15.2, 0.02, rr=0.4, rt=0.12),
      F(-5.6, -4.2, 1.2, 2.9, 0.0, rr=-0.5, rt=0.12), F(-5.0, -3.7, 4.6, 6.2, 0.0, rl=0.5, rb=-0.12), F(-5.5, -4.1, 8.4, 10.1, 0.0, rr=0.5, rt=-0.12), F(-5.1, -3.7, 11.2, 12.8, 0.0, rl=-0.4, rb=0.12), F(-5.6, -4.2, 14.6, 16.4, 0.02, rr=0.4, rt=0.12), k=0.02)
house = lambda x, y, d: sst(-0.15, 0.05, x) * sst(4.05, 3.85, x) * sst(4.0, 4.5, y)                 # built walls have no layers
layers(W, 0.085, 0.07, 5, where=lambda x, y, d: 1 - 0.92 * np.maximum(house(x, y, d), sst(-1.05, -0.95, x) * sst(0.1, 0.0, x) * sst(1.0, 1.4, y)))
courses(W, -0.05, 3.95, 12.42, 16.0, 0.90, 1.55, 0.036, 6, 0.02)
courses(W, -0.05, 3.95, 9.0, 10.4, 0.70, 1.3, 0.036, 9, 0.10)
courses(W, 0.48, 2.92, 4.5, 8.7, 0.95, 1.6, 0.030, 14, -0.10)
W.soften(0.016, 1.5, 3)
# --- the great ledge at 17.5 m: over his route a lintel on the two columns, elsewhere rock
D = dict(st=0.03, fac=0.05, nf=2)
W.add(C_(-1.02, 0.86, 16.58, 17.5, 1.08, tx=0.02, sb=0.25, sl=0.15, sr=0.34, e=0.07), C_(2.60, 3.98, 16.58, 17.5, 0.95, sb=0.4, sl=0.45, sr=0.36, e=0.07),
      B(-4.05, -2.42, 16.6, 17.5, 1.15, tx=0.05, sb=0.8, sl=0.36, sr=0.4, rb=0.12, e=0.16, **D), B(5.42, 8.4, 16.6, 17.5, 1.25, tx=-0.05, sb=0.7, sl=0.4, sr=0.8, rb=-0.10, cut=dict(tr=0.5), e=0.16, **D),
      B(-8.0, -5.40, 16.6, 17.5, 1.2, tx=0.05, sb=0.7, sl=0.8, sr=0.4, rb=0.1, cut=dict(tl=0.5), e=0.16, **D), B(-7.0, 7.4, 16.80, 17.5, 0.16, st=0.03, sb=0.7, fac=0.03))
W.over(lambda X, Y: np.where(Y > 17.5, -0.6 - 0.0 * X, 9.0), 0.03, 1)
foot(W)
R.apply(W)
answers(W, R)
print("volume", W.g.n, round(time.time() - t0, 1), flush=True)


# --- sand: drifts on the steps between the routes
FLAT = lies_flat(W)


def grows(x, y, d):
    m = np.where((y > 17.2) | ((y > 4.3) & (y < 4.9) & (x > -1.1) & (x < 4.1)) | ((y > 11.0) & (y < 11.6) & (x > -1.1) & (x < 4.1)) | ((y > 9.6) & (y < 10.6) & (x < -2.4)), 0.3, 0.10 + 0.30 * noise(x / 1.3, y / 0.9, 0 * d, 5))
    stump = np.maximum(np.hypot(x + 0.45, (y - 13.6) * 0.5), 0) - 0.55, np.hypot(x - 3.63, (y - 7.4) * 0.5) - 0.55          # none on the broken columns
    return np.minimum(np.minimum(np.minimum(m, R.no_cushion(x, y, d)), 0.8 * (d + 0.75)), np.minimum(np.minimum(*stump), FLAT(x)))


G = W.cushion(0.24, 0.12, grows, puff=0.09)
hidden = lambda P: (P[:, 2] < -2.35) | (P[:, 1] < -0.36) | (P[:, 1] > 17.95)
near = Both(W.g, lambda P: P[:, 1] + 0.05)
def skins(n, least=26):
    r = rock_mesh(W, n, hidden, pal=PAL, near=near)
    r = clean(gloom(r, [(-1.05, 4.05, 4.3, 16.6), (-1.0, 0.0, 1.6, 3.2)], PAL))
    return r, apart(clean(cushion_mesh(W, G, n // 6, hidden, pal=PAL, near=near, least=least), least // 2, W.g), r)


rock, sand = skins(TRIS)
rock_low, sand_low = skins(int(TRIS * 0.42), 12)                                              # for weak phones
print("rock", len(rock[4]), "sand", len(sand[4]), round(time.time() - t0, 1), flush=True)


def face(x, y, a=1.9, z=-0.7):
    for d in np.arange(a, z, -0.03):
        if W.g.at(np.array([[x, y, d]]))[0] < 0:
            return d
    return z


def floor(x, y, d):
    """the first ground under this place"""
    for h in np.arange(y, y - 2.6, -0.02):
        if min(W.g.at(np.array([[x, h, d]]))[0], G.at(np.array([[x, h, d]]))[0]) < 0:
            return h
    return y


O_at = lambda p: float(np.clip(shade(W.g, np.array([p]), np.array([[0, 0.6, 0.8]]))[0] * 1.1, 0.25, 1))
# --- pots, cactus: round things
things = []


def pot(x, y, d, s, body, rim, lean=None):
    y = floor(x, y, d) - 0.02
    pr = [(0.0, 0.0), (0.10, 0.0), (0.16, 0.03), (0.235, 0.16), (0.25, 0.27), (0.20, 0.40), (0.115, 0.47), (0.105, 0.52), (0.15, 0.565), (0.155, 0.59), (0.115, 0.585), (0.09, 0.50)]
    things.append(spin(x, y, d, [(r * s, h * s) for r, h in pr], 12, [body, body, body, body, rim, body, body, body, rim, rim, "#5a3a5c", "#3b2a52"], o=O_at((x, y + 0.3, d + 0.2))))


def cactus(x, y, d, s, arms=()):
    y = floor(x, y, d) - 0.03
    o = O_at((x, y + 0.4, d + 0.2))
    for ax, y0, y1, r in ((0, 0, 1.0, 0.13),) + tuple(arms):
        k = [(0.0, y0), (0.75 * r, y0), (r * 0.98, y0 + 0.10), (r * 1.05, (y0 + y1) / 2), (r * 0.98, y1 - r), (r * 0.72, y1 - r * 0.38), (r * 0.30, y1 - r * 0.06), (0.0, y1)]
        things.append(spin(x + ax * s, y, d, [(a * s, h * s) for a, h in k], 9, ["#35645a", "#35645a", "#4a7d5f", "#5b8f66", "#6a9b68", "#8bb177", "#a8c78a", "#b6d096"], o=o))
        if ax:
            things.append(spin(x + ax * s * 0.5, y + (y0 + 0.02) * s, d, [(0.0, 0.0), (r * 0.8 * s, 0.0), (r * 0.95 * s, 0.08 * s), (r * 0.7 * s, 0.15 * s)], 8, ["#35645a", "#35645a", "#4a7d5f", "#5b8f66"], o=o, squash=0.9))


pot(-0.80, 5.0, 0.72, 0.95, "#1f9c94", "#f3e2c0")
pot(-3.0, 10.6, 0.70, 1.1, "#c8643c", "#f3e2c0")
cactus(3.78, 5.0, 0.42, 0.95, ((0.24, 0.34, 0.74, 0.085), (-0.22, 0.46, 0.80, 0.08)))
cactus(-3.42, 10.6, 0.66, 1.15, ((-0.25, 0.32, 0.80, 0.09), (0.24, 0.44, 0.72, 0.085)))
cactus(7.4, 12.2, 0.75, 1.5, ((-0.26, 0.30, 0.78, 0.09), (0.25, 0.42, 0.84, 0.09)))
cactus(-7.95, 6.2, 0.25, 1.3, ((0.25, 0.36, 0.80, 0.09),))
stuff_round = join(*things)

# --- cloth and dry grass
b, rs = plants.Bag(), np.random.RandomState(12)


def cloth(x0, x1, y, d, L, c0, c1, seed=1, n=6, m=7):
    """a long strip that hangs from a beam, a little wind in it, torn at the end"""
    P, Cc, I = [], [], []
    for i in range(m + 1):
        for j in range(n + 1):
            u, v = j / n, i / m
            tear = (0.10 * ((j * 7 + seed) % 3) - 0.09) if i == m else 0
            P.append((x0 + (x1 - x0) * u, y - L * v + tear, d + 0.06 * np.sin(u * 9 + v * 3 + seed) * (0.3 + v) + 0.10 * v * v))
            Cc.append(hexl(c1 if j in (1, n - 1) or i == m - 1 else c0) * (0.90 + 0.10 * np.sin(u * 9 + v * 3 + seed + 1.2)))
    for i in range(m):
        for j in range(n):
            a = i * (n + 1) + j
            I += [[a, a + n + 1, a + n + 2], [a, a + n + 2, a + 1]]
    P = np.array(P)
    du, dv = np.gradient(P.reshape(m + 1, n + 1, 3), axis=1), np.gradient(P.reshape(m + 1, n + 1, 3), axis=0)
    N = np.cross(dv, du).reshape(-1, 3)
    N *= np.sign(N[:, 2:3])
    b.add(P, N, Cc, I, o=O_at((x0, y - 0.4, d + 0.3)))


cloth(3.42, 3.92, 10.98, 0.86, 1.35, "#2aa79c", "#f4e6c8", 1)
cloth(-3.55, -2.95, 16.75, 0.95, 1.9, "#2aa79c", "#f4e6c8", 2)
G0, G1, G2 = plants.G0, plants.G1, plants.G2
plants.G0, plants.G1, plants.G2 = hexl("#8a6a4c"), hexl("#c9a45c"), hexl("#f0d990")                # dry grass
Ps, Ns = sand[0], sand[1]
lane = np.min([np.abs(Ps[:, 0] - q) for q in LANES], 0)
rs = np.random.RandomState(14)
spot = np.where((Ns[:, 1] > 0.55) & (W.g.at(Ps + np.array((0, -0.30, 0.24))) > 0.02) & (lane > 0.82) & (Ps[:, 2] > -0.5))[0]
rs.shuffle(spot)
took = []
for i in spot:
    p = Ps[i]
    if min([np.linalg.norm(p - q) for q in took] + [9]) < 0.80 or len(took) > 34 or not (R.free(p[0], p[1]) or p[2] < 0.05):
        continue
    took.append(p)
    plants.tuft(b, p - (0, 0.03, 0), rs, rs.uniform(0.18, 0.34), 6, o=O_at(p + (0, 0.1, 0.1)))
plants.G0, plants.G1, plants.G2 = G0, G1, G2
leaf = [a if i < 3 else a.reshape(-1, 3) for i, a in enumerate(b.out())]
print("round", len(stuff_round[4]), "leaf", len(leaf[3]), len(took), flush=True)

os.makedirs(OUT, exist_ok=True)
CX, CY = (-3.2, 0.35, 3.3), (3.5, 7.0, 10.5, 14.0)
for tag, r, c in (("", rock, sand), ("-low", rock_low, sand_low)):
    stuff = (("M_ToyStone", join(r, stuff_round)), ("M_ToyGrass", c), ("M_ToyLeaf", (leaf[0], leaf[1], leaf[2][:, :3], leaf[2][:, 3], leaf[3])))
    write_glb(os.path.join(OUT, "wall-2%s.glb" % tag), parts("W2", stuff, CX, CY), {"M_ToyStone": {}, "M_ToyGrass": {}, "M_ToyLeaf": dict(double=True)})
R.check(W)
print("done", round(time.time() - t0, 1), flush=True)
