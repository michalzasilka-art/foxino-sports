"""World 1, the nature hill: 17.5 m of pale stone. blender -b --factory-startup -P world1.py -- <out folder> [rock triangles] [grid cm]
Routes at X = 1.7 (he), -1.7, 4.65, -4.65. On a route the rock stays between 0 and 16 cm behind the plane of the holds, his three questions hang on calm faces, between the routes it is free."""
import os
import sys
import time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rock import Block, Stone, Wall, shade, smax, sst, noise, hexl  # noqa
from dress import write_glb, rock_mesh, cushion_mesh, parts, Both  # noqa
from rules import Rules, LANES, ME, ROW  # noqa
import plants  # noqa
A = sys.argv[sys.argv.index("--") + 1:]
OUT, TRIS, VOX = A[0], int(A[1]) if len(A) > 1 else 24000, float(A[2]) / 100 if len(A) > 2 else 0.06
t0 = time.time()
B = Block
W = Wall((-9.4, -1.2, -2.6), (9.4, 18.7, 2.7), VOX)

# --- the mass behind: a closed face 0.55 m back, open where the chimneys are
W.add(B(-7.9, 7.9, -3, 21, -1.95, e=0.4, swell=0, sl=0.6, sr=0.6, back=-4), k=0)
W.add(B(-7.4, -3.42, -3, 21, -0.55, sr=0.12, sl=0.5, rl=0.03), B(-2.84, 2.96, -3, 21, -0.60, sl=0.12, sr=0.12), B(3.64, 7.3, -3, 21, -0.50, sl=0.12, sr=0.5, rr=0.03), k=0.05)

# --- his route
W.add(B(0.50, 3.05, -2, 3.55, -0.04, ty=-0.02, cut=dict(tr=0.55, tl=(0.25, 0.4)), rt=0.10, sr=0.2),
      B(0.18, 2.98, 3.30, 6.80, -0.05, tx=0.012, sl=0.35, sr=0.2, rt=-0.10, rb=0.12, cut=dict(tl=(0.5, 0.35), br=(0.3, 0.5))),
      B(0.12, 3.12, 7.86, 11.05, -0.03, ty=0.012, sb=0.62, sr=0.22, rb=-0.09, rt=0.03, cut=dict(bl=(0.55, 0.4), tr=(0.4, 0.6), br=(0.35, 0.3)), e=0.12),
      B(0.05, 3.30, 10.82, 11.32, 0.16, st=0.06, sb=1.7, sl=0.9, sr=0.9, e=0.07, fac=0.03, rt=-0.02, rb=0.05, cut=dict(br=(0.5, 0.12))),
      B(0.34, 2.92, 11.10, 15.02, -0.09, ty=-0.012, rt=0.10, cut=dict(tl=0.5, br=0.3)),
      B(0.05, 3.20, 15.72, 19.5, -0.02, sb=0.55, rb=0.08, cut=dict(bl=(0.4, 0.5), br=(0.5, 0.35))),
      B(0.70, 2.60, 14.7, 16.0, -0.13, rb=-0.1, rt=0.1))
W.cut(B(0.52, 2.98, 6.86, 7.80, 0.6, sl=-0.25, sr=-0.25, st=-0.62, sb=-0.10, back=-1.05, e=0.13, swell=0, rt=0.09, more=[((0, 0, -1), (0, 0, -1.02))]), k=0.18)      # the hollow he leaps over: smooth, nothing to hold on to

# --- the corner between him and his neighbour on the left, in three steps, and the big ledge over it
W.add(B(-0.92, 0.02, -2, 4.55, 0.80, tx=0.10, ty=-0.03, sl=0.5, sr=0.26, st=0.3, rt=0.45, cut=dict(tl=(0.5, 0.3)), e=0.13),
      B(-0.66, 0.06, 3.0, 8.55, 0.42, tx=-0.08, sl=0.4, sr=0.24, rt=-0.75, rl=0.02, e=0.12),
      B(-1.15, -0.05, -2, 1.35, 1.30, tx=0.12, rt=0.2, st=0.12, cut=dict(tl=0.35, tr=0.25), e=0.14),
      B(-0.98, 0.16, 10.35, 11.30, 0.98, tx=-0.10, st=0.05, sb=0.95, rb=0.12, sl=0.45, sr=0.34, cut=dict(bl=(0.3, 0.45), br=(0.4, 0.4)), e=0.11),
      B(-0.74, 0.06, 12.70, 15.6, 0.46, tx=0.08, sb=0.55, sl=0.36, sr=0.26, rb=0.35, rt=-0.4, cut=dict(bl=(0.4, 0.3)), e=0.13),
      B(-0.66, 0.10, 15.1, 19.5, 0.70, tx=-0.06, sb=0.6, sl=0.4, sr=0.28, rb=-0.3, cut=dict(br=(0.3, 0.3)), e=0.13))

# --- the chimney on his right: two stones stuck in it, a step at its foot, a roof on top
W.add(B(2.72, 3.92, -2, 1.25, 0.42, tx=-0.12, st=0.12, rt=-0.2, cut=dict(tl=0.3), e=0.12),
      Stone(3.31, 4.35, -0.42, 0.50, 0.42, 0.55, 5), Stone(3.36, 8.35, -0.50, 0.50, 0.38, 0.5, 11),
      B(3.30, 3.80, 10.30, 11.36, 0.60, tx=0.08, st=0.05, sb=1.0, sl=0.42, sr=0.36, rb=-0.10, cut=dict(bl=(0.35, 0.35), br=(0.45, 0.4)), e=0.11),
      Stone(3.36, 15.95, -0.62, 0.52, 0.50, 0.5, 8), Stone(3.30, 13.0, -0.75, 0.46, 0.36, 0.5, 31))

# --- the route on the far right
W.add(B(3.66, 6.25, -2, 4.95, -0.04, sl=0.10, rt=-0.12, cut=dict(tl=(0.6, 0.3), tr=0.4)),
      B(3.74, 5.95, 4.70, 8.35, -0.08, tx=0.02, sl=0.10, rt=0.12, rb=-0.1),
      B(3.62, 6.30, 8.10, 11.25, -0.02, sb=0.45, sl=0.12, rb=0.1, cut=dict(bl=(0.35, 0.4), br=(0.5, 0.4))),
      B(3.70, 6.05, 11.0, 14.45, -0.10, sl=0.3, rt=-0.1, cut=dict(tr=0.5)),
      B(3.50, 6.35, 14.2, 19.5, -0.02, sb=0.4, sl=0.3, rb=0.12, cut=dict(bl=(0.4, 0.5))),
      B(3.75, 5.75, 10.86, 11.34, 0.15, st=0.06, sb=1.7, sl=0.9, sr=1.4, e=0.07, fac=0.03, rb=-0.06, cut=dict(br=(0.9, 0.16))))

# --- his neighbour on the left
W.add(B(-2.90, -0.86, -2, 5.90, -0.05, ty=-0.01, rt=-0.12, cut=dict(tl=(0.6, 0.35), tr=(0.3, 0.4))),
      B(-2.72, -0.80, 5.62, 10.75, -0.08, tx=0.015, sl=0.12, sb=0.4, rb=-0.10, cut=dict(tr=(0.5, 0.3))),
      B(-2.88, -0.66, 10.50, 14.60, -0.03, sl=0.12, sb=0.5, rb=0.08, rt=0.1, cut=dict(bl=(0.3, 0.4), tr=(0.5, 0.35))),
      B(-2.70, -0.90, 14.3, 19.5, -0.10, sl=0.3, rb=-0.1),
      B(-2.75, -0.80, 10.84, 11.32, 0.15, st=0.06, sb=1.7, sl=1.4, sr=0.9, e=0.07, fac=0.03, rb=0.05, cut=dict(bl=(0.9, 0.16))))
# a rib with a balcony between the two on the left, over it their chimney with a roof
W.add(B(-3.72, -2.72, -2, 6.75, 0.72, tx=0.08, ty=-0.02, sl=0.32, sr=0.40, rl=-0.02, cut=dict(tl=0.3), e=0.13),
      B(-3.95, -2.55, 6.45, 7.40, 1.10, tx=0.07, st=0.05, sb=0.7, sl=0.45, sr=0.5, rb=0.1, cut=dict(bl=0.35, br=0.35), e=0.2),
      Stone(-3.10, 10.3, -0.35, 0.46, 0.40, 0.5, 21),
      B(-3.80, -2.62, 14.35, 19.5, 0.55, tx=-0.05, sb=0.8, sl=0.4, sr=0.4, rb=-0.25, cut=dict(bl=0.3), e=0.13))

# --- the route on the far left
W.add(B(-5.95, -3.66, -2, 4.40, -0.05, sr=0.3, rt=0.1, cut=dict(tr=(0.3, 0.5))),
      B(-5.70, -3.50, 4.15, 9.65, -0.09, sr=0.12, rt=-0.1, rb=0.1, cut=dict(tl=0.5)),
      B(-5.98, -3.44, 9.35, 13.15, -0.02, sb=0.5, sr=0.12, rb=-0.08, cut=dict(br=(0.35, 0.5), bl=0.4)),
      B(-5.72, -3.55, 12.9, 19.5, -0.09, sr=0.3, rb=0.1))

# --- the towers at both ends: the wall stops there, behind them is only air
W.add(B(-9.3, -6.02, -2, 7.3, 1.45, tx=0.16, ty=-0.05, sr=0.36, sl=0.8, st=0.35, rt=0.28, cut=dict(tr=(0.7, 0.5), tl=1.2), e=0.18, fac=0.35),
      B(-8.5, -6.12, 6.3, 13.0, 0.82, tx=0.12, sr=0.32, sl=0.8, rt=-0.30, rl=0.05, rb=0.1, cut=dict(tl=0.8), e=0.16, fac=0.35),
      B(-7.9, -6.10, 12.1, 19.5, 0.36, tx=0.10, sr=0.30, sl=0.8, rl=0.06, e=0.15),
      B(-9.0, -6.6, -2, 2.6, 2.25, tx=0.15, st=0.2, rt=0.15, cut=dict(tr=0.5, tl=0.8), e=0.18))
W.add(B(6.22, 9.3, -2, 5.5, 1.05, tx=-0.12, ty=-0.03, sl=0.36, sr=0.8, rt=-0.2, cut=dict(tl=(0.6, 0.45), tr=1.0), e=0.17, fac=0.35),
      B(6.35, 8.7, 4.9, 10.9, 1.62, tx=-0.10, sb=0.9, sl=0.34, sr=0.8, st=0.2, rb=0.18, rt=0.14, cut=dict(bl=(0.5, 0.5), tl=0.4), e=0.16, fac=0.35),
      B(6.24, 8.2, 10.3, 15.4, 0.62, tx=-0.08, sl=0.34, sr=0.8, rt=-0.35, rr=0.04, e=0.15),
      B(6.40, 8.0, 14.6, 19.5, 1.05, tx=-0.08, sb=0.9, sl=0.36, sr=0.8, rb=-0.2, rr=0.05, cut=dict(bl=0.4), e=0.15),
      B(6.9, 9.0, -2, 1.9, 1.9, tx=-0.12, st=0.15, rt=-0.12, cut=dict(tl=0.5), e=0.18))
# --- the great ledge at 17.5 m: broad between the routes, a step where they pass; the next world stands on it
D = dict(st=0.03, fac=0.12, nf=2)
W.add(B(-0.98, 0.86, 16.70, 17.5, 1.12, tx=0.06, sb=0.8, sl=0.4, sr=0.34, rb=0.12, cut=dict(bl=0.35, br=0.4), **D), B(2.55, 3.80, 16.75, 17.5, 1.00, tx=-0.06, sb=0.8, sl=0.4, sr=0.36, rb=-0.15, cut=dict(bl=0.4, br=0.3), **D),
      B(-4.0, -2.45, 16.65, 17.5, 1.18, tx=0.05, sb=0.8, sl=0.36, sr=0.4, rb=0.15, cut=dict(bl=0.4, br=0.4), **D), B(5.45, 8.4, 16.6, 17.5, 1.30, tx=-0.05, sb=0.7, sl=0.4, sr=0.8, rb=-0.12, cut=dict(bl=0.5, tr=0.5), **D),
      B(-8.4, -5.40, 16.7, 17.5, 1.22, tx=0.06, sb=0.7, sl=0.8, sr=0.4, rb=0.1, cut=dict(br=0.5, tl=0.5), **D), B(-7.5, 7.5, 17.05, 17.5, 0.16, st=0.03, sb=0.7, fac=0.03))
W.over(lambda X, Y: np.where(Y > 17.5, -0.6 - 0.0 * X, 9.0), 0.03, 1)
print("blocks", round(time.time() - t0, 1), flush=True)

# --- thin shells of rock that lie on the big faces: long clean steps of 5 to 9 cm
F = lambda *a, **k: B(*a, **{**dict(fac=0.05, nf=2, e=0.045, sl=0.1, sr=0.1, st=0.1, sb=0.1, back=-0.6), **k})
W.add(F(1.35, 3.0, 0.7, 2.75, 0.0, rl=0.35, rt=0.5, cut=dict(bl=0.4)), F(0.35, 1.55, 4.0, 5.6, 0.0, rr=-0.3, rb=0.5, cut=dict(tr=(0.7, 0.4))),
      F(0.4, 1.7, 8.15, 9.3, 0.0, rt=-0.45, rr=0.3), F(1.9, 3.05, 9.1, 10.9, 0.0, rl=-0.3, rb=0.6), F(1.5, 2.9, 12.0, 13.7, -0.02, rl=0.25, rt=0.4), F(0.4, 1.3, 13.4, 14.8, -0.02, rr=0.35, rb=-0.5), F(1.2, 3.1, 16.1, 17.4, 0.0, rl=-0.4, rb=0.3),
      F(-2.8, -1.5, 1.0, 3.2, 0.0, rr=0.3, rt=-0.5), F(-1.9, -0.9, 3.7, 5.6, 0.0, rl=-0.35, rb=-0.4), F(-2.7, -1.2, 6.3, 8.2, 0.0, rt=0.5, rr=-0.3), F(-2.0, -0.8, 8.9, 10.4, 0.0, rl=0.3, rb=0.5), F(-2.8, -1.4, 12.2, 14.2, 0.0, rt=-0.4, rr=0.3), F(-2.2, -0.9, 15.2, 17.0, 0.0, rl=0.3, rb=0.4),
      F(3.8, 5.0, 1.2, 3.4, 0.0, rr=-0.35, rt=0.4), F(4.7, 6.1, 5.2, 7.4, 0.0, rl=0.35, rb=-0.4), F(3.8, 5.2, 8.7, 10.5, 0.02, rt=-0.4, rr=0.3), F(4.5, 5.9, 11.9, 13.9, 0.0, rl=-0.3, rb=0.5), F(3.7, 5.0, 15.0, 17.0, 0.0, rr=0.35, rt=-0.5),
      F(-5.8, -4.5, 0.9, 3.0, 0.0, rr=0.35, rt=0.5), F(-4.9, -3.6, 4.9, 7.2, 0.0, rl=-0.3, rb=0.4), F(-5.8, -4.3, 10.0, 12.2, 0.02, rt=-0.5, rr=-0.3), F(-5.0, -3.7, 14.0, 16.4, 0.0, rl=0.3, rb=-0.4), k=0.02)

W.soften(0.014, 1.2, 3)
R = Rules(1, ledges=[(10.90, 11.30)], hollows=[(6.80, 7.80)])
R.apply(W)
print("volume", W.g.n, round(time.time() - t0, 1), flush=True)

# --- grass: thick soft cushions on the steps between the routes
def grows(x, y, d):
    m = np.where((y > 17.2) | ((y > 11.1) & (y < 11.7)) | ((y > 7.2) & (y < 7.9) & (x < -2.4)), 0.3, 0.16 + 0.30 * noise(x / 1.3, y / 0.9, 0 * d, 5))               # not on every step
    return np.minimum(np.minimum(m, R.no_cushion(x, y, d)), 0.8 * (d + 0.75))


G = W.cushion(0.30, 0.19, grows)
print("grass", round(time.time() - t0, 1), flush=True)

hidden = lambda P: (P[:, 2] < -2.35) | (P[:, 1] < -0.75) | (P[:, 1] > 17.95)
near = Both(W.g, lambda P: P[:, 1] + 0.05)                                               # the ground at his feet shades the foot of the wall
rock = rock_mesh(W, TRIS, hidden, near=near)
print("rock mesh", len(rock[4]), round(time.time() - t0, 1), flush=True)
grass = cushion_mesh(W, G, TRIS // 4, hidden, near=near)
print("grass mesh", len(grass[4]), round(time.time() - t0, 1), flush=True)

# --- green things along the edges of the cushions
b, rs = plants.Bag(), np.random.RandomState(12)
Pg, Ng = grass[0], grass[1]


def face(x, y):
    for d in np.arange(1.9, -0.7, -0.05):
        if W.g.at(np.array([[x, y, d]]))[0] < 0:
            return d
    return -0.7


free = R.free
up = Ng[:, 1] > 0.55
air = W.g.at(Pg + np.array((0, -0.30, 0.24))) > 0.02                                          # near the front edge: from below one sees only that
lane = np.min([np.abs(Pg[:, 0] - q) for q in LANES], 0)
spot = np.where(up & air & (lane > 0.82) & (Pg[:, 2] > -0.5))[0]
rs.shuffle(spot)
took, FL = [], [hexl(h) for h in ("#f7a8c4", "#ffd34f", "#fff4e6", "#f7a8c4", "#b79bf0")]
O_at = lambda p: float(np.clip(shade(W.g, np.array([p]), np.array([[0, 0.6, 0.8]]))[0] * 1.1, 0.25, 1))
for i in spot:
    p = Pg[i]
    near = min([np.linalg.norm(p - q) for q in took] + [9])
    if near < 0.34 or len(took) > 90 or not (free(p[0], p[1]) or p[2] < 0.05):
        continue
    took.append(p)
    o, k = O_at(p + (0, 0.1, 0.1)), rs.uniform()
    if k < 0.58:
        plants.tuft(b, p - (0, 0.03, 0), rs, rs.uniform(0.20, 0.34), 6, o=o)
    elif k < 0.86:
        for _ in range(rs.randint(1, 4)):
            plants.flower(b, p + (rs.uniform(-0.10, 0.10), 0, rs.uniform(-0.08, 0.0)), rs, FL[rs.randint(5)], rs.uniform(0.07, 0.10), rs.uniform(0.12, 0.24), o=o)
    else:
        plants.tuft(b, p - (0, 0.03, 0), rs, rs.uniform(0.34, 0.46), 8, o=o)
for x, y, L in ((-0.62, 11.22, 1.5), (-0.38, 11.24, 2.1), (-0.12, 11.24, 1.2), (3.30, 11.66, 0.3), (3.80, 11.34, 0.9), (-3.5, 7.35, 1.1), (-3.2, 7.38, 1.7), (-2.95, 7.38, 0.9), (-0.55, 17.42, 1.2), (0.2, 17.42, 1.7), (3.1, 17.42, 1.5), (-3.3, 17.42, 1.6), (-3.0, 17.42, 1.0),
                (-6.5, 7.2, 1.4), (-6.9, 7.25, 0.9), (6.8, 10.9, 1.5), (7.2, 10.95, 1.0), (6.4, 17.4, 1.6), (6.8, 17.4, 1.1), (-6.2, 17.4, 1.3), (-0.45, 4.5, 0.9)):
    ds = [d for d in np.arange(2.4, -0.6, -0.04) if W.g.at(np.array([[x, y - 0.10, d]]))[0] < 0.02]
    if ds:
        for k in range(2):
            plants.ivy(b, (x + 0.12 * k, y + 0.08, ds[0] + 0.07 + 0.045 * k), L * (1 - 0.3 * k), rs, face, o=O_at((x, y - 0.3, ds[0] + 0.1)), free=free)
for x, y, d, H in ((-3.35, 7.40, 0.55, 1.25), (7.1, 10.85, 0.9, 1.5), (-7.0, 7.5, 0.7, 1.7), (3.30, 11.33, 0.30, 0.95), (-7.3, 17.5, 0.6, 1.6)):
    plants.pine(b, (x, y, d), H, rs, o=O_at((x, y + 0.6, d + 0.3)))
leaf = [a if i < 3 else a.reshape(-1, 3) for i, a in enumerate(b.out())]
print("plants", len(leaf[3]), len(took), flush=True)

os.makedirs(OUT, exist_ok=True)
CX, CY = (-3.2, 0.35, 3.3), (3.5, 7.0, 10.5, 14.0)                                         # the parts the game can leave out when they are not in the picture
stuff = (("M_ToyStone", rock), ("M_ToyGrass", grass), ("M_ToyLeaf", (leaf[0], leaf[1], leaf[2][:, :3], leaf[2][:, 3], leaf[3])))
write_glb(os.path.join(OUT, "wall-1.glb"), parts("W1", stuff, CX, CY), {"M_ToyStone": {}, "M_ToyGrass": {}, "M_ToyLeaf": dict(double=True)})
R.check(W)
print("done", round(time.time() - t0, 1), flush=True)
