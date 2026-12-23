"""World 1: the ground they start from and the drop below it. A broad shelf of the mountain at y = 0 (his feet stand on the grass at -0.035), 22 m of cliff under it, and far down the forest valley.
blender -b --factory-startup -P foot1.py -- <out folder> [rock triangles] [grid cm]"""
import os
import sys
import time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rock import Block, Stone, Wall, shade, smax, sst, noise, hexl  # noqa
from dress import write_glb, rock_mesh, cushion_mesh, parts, Both, lerp  # noqa
import plants  # noqa
A = sys.argv[sys.argv.index("--") + 1:]
OUT, TRIS, VOX = A[0], int(A[1]) if len(A) > 1 else 5000, (float(A[2]) if len(A) > 2 else 9) / 100
t0, B, LANES = time.time(), Block, (1.7, -1.7, 4.65, -4.65)
W = Wall((-11.2, -23.0, -4.0), (11.2, 0.7, 4.4), VOX)
wall = lambda P: np.where((np.abs(P[:, 0]) < 8.4) & (P[:, 1] > -0.1), P[:, 2] + 0.02, 9.0)       # the climbing wall behind, as a plain plane

# --- the shelf: three broad stones side by side, their undersides fall back
S = dict(e=0.22, st=0.0, fac=0.12, nf=2)
W.add(B(-9.3, 9.3, -26, -0.42, 0.9, sl=0.5, sr=0.5, back=-6, e=0.3, swell=0),
      B(-9.9, -5.7, -2.7, -0.40, 2.95, ty=0.02, tx=0.04, sb=0.7, sl=0.8, sr=0.5, rb=0.10, cut=dict(tl=1.2, br=0.7), **S),      # wider under the end tower: its foot stands on it
      B(-9.9, -2.9, -2.5, -0.40, 2.35, ty=0.02, tx=0.05, sb=0.7, sl=0.8, sr=0.3, rb=0.12, cut=dict(tl=1.4, br=0.8), **S),
      B(-3.5, 3.5, -1.7, -0.40, 1.98, tx=-0.03, sb=0.8, sl=0.3, sr=0.3, rb=-0.08, cut=dict(bl=0.7), **S),
      B(2.9, 9.9, -2.9, -0.40, 2.45, tx=-0.05, sb=0.75, sl=0.3, sr=0.8, rb=-0.10, cut=dict(tr=1.5, bl=0.9), **S), k=0.12)
# --- under it: big towers with chimneys between, two more shelves
W.add(B(-8.7, -4.3, -26, -1.9, 1.75, tx=0.08, sl=0.6, sr=0.5, e=0.25, fac=0.3), B(-3.7, 0.7, -26, -1.2, 1.30, tx=-0.06, sl=0.5, sr=0.5, e=0.25, fac=0.3),
      B(1.3, 4.9, -26, -1.2, 1.55, tx=0.05, sl=0.5, sr=0.5, e=0.25, fac=0.3), B(5.5, 8.9, -26, -2.0, 1.95, tx=-0.08, sl=0.5, sr=0.6, e=0.25, fac=0.3),
      B(-1.6, 5.4, -8.4, -6.6, 2.55, tx=0.04, sb=0.9, sl=0.6, sr=0.6, rt=0.05, rb=-0.15, cut=dict(bl=1.0, tr=0.6), **S), B(-8.2, -3.0, -13.6, -11.6, 2.9, tx=-0.05, sb=0.9, sl=0.6, sr=0.6, rt=-0.05, rb=0.12, cut=dict(tl=0.8), **S),
      B(3.4, 8.6, -17.8, -15.8, 3.1, tx=0.05, sb=0.9, sl=0.6, sr=0.6, rb=-0.1, **S), B(-7.0, 7.0, -26, -19.0, 2.6, sl=0.8, sr=0.8, st=0.5, e=0.4, fac=0.5), k=0.15)
W.soften(0.03, 2.4, 3)

flat = -0.035
G = W.cushion(0.36, 0.27, lambda x, y, d: np.where(y > -1.2, np.minimum(0.5, 0.75 * (d + 1.4)), 0.12 + 0.30 * noise(x / 2.0, y / 1.5, 0 * d, 5)))
X, Y, Z = np.meshgrid(*W.ax, indexing="ij", sparse=True)
G.D = np.where(Y > -1.2, smax(G.D, Y - flat, 0.06), G.D)                                          # level where people stand
print("volume", W.g.n, round(time.time() - t0, 1), flush=True)
hidden = lambda P: (P[:, 2] < -1.4) | (P[:, 1] < -21.5)
near = Both(W.g, wall)
rock = rock_mesh(W, TRIS, hidden, near=near)
rock = (rock[0], rock[1], rock[2], rock[3] * (0.45 + 0.55 * sst(-19, -3, rock[0][:, 1])), rock[4])
grass = cushion_mesh(W, G, TRIS // 3, lambda P: P[:, 2] < -0.7, near=Both(W.g, wall))
print("meshes", len(rock[4]), len(grass[4]), round(time.time() - t0, 1), flush=True)

# --- green things: along the front edge, at the foot of the wall between the routes, pines at both ends
b, rs, took = plants.Bag(), np.random.RandomState(5), []
FL = [hexl(h) for h in ("#f7a8c4", "#ffd34f", "#fff4e6", "#f7a8c4", "#b79bf0")]
Pg, Ng = grass[0], grass[1]
o_at = lambda p: float(np.clip(shade(near, np.array([p]), np.array([[0, 0.6, 0.8]]))[0] * 1.1, 0.25, 1))
edge = W.g.at(Pg + np.array((0, -0.45, 0.40))) > 0.02
lane = np.min([np.abs(Pg[:, 0] - q) for q in LANES], 0)
spot = np.where((Ng[:, 1] > 0.6) & (edge | ((lane > 0.95) & (Pg[:, 2] < 0.9))))[0]
rs.shuffle(spot)
for i in spot:
    p = Pg[i] - np.array((0, 0, 0.12))
    if min([np.linalg.norm(p - q) for q in took] + [9]) < 0.55 or len(took) > 46:
        continue
    took.append(p)
    o, k = o_at(p + (0, 0.12, 0.1)), rs.uniform()
    if k < 0.62:
        plants.tuft(b, p - (0, 0.03, 0), rs, rs.uniform(0.22, 0.42), 6, o=o)
    else:
        for _ in range(rs.randint(2, 4)):
            plants.flower(b, p + (rs.uniform(-0.12, 0.12), 0, rs.uniform(-0.08, 0.02)), rs, FL[rs.randint(5)], rs.uniform(0.07, 0.10), rs.uniform(0.14, 0.26), o=o)
for x, y, d, H in ((-7.6, flat, 1.75, 1.9), (7.7, flat, 1.85, 2.2), (8.4, flat, 1.0, 1.4), (-0.4, -6.62, 1.9, 1.9), (0.7, -6.62, 2.1, 1.4), (4.6, -6.6, 1.9, 2.1), (-6.8, -11.6, 2.2, 2.4), (-5.7, -11.6, 2.4, 1.7), (-3.9, -11.6, 2.0, 2.0), (5.0, -15.8, 2.4, 2.2), (6.9, -15.8, 2.4, 2.6)):
    plants.pine(b, (x, y - 0.05, d), H, rs, tiers=4 if y > -1 else 3, m=8, o=0.9 if y > -1 else 0.8)
leaf = [a if i < 3 else a.reshape(-1, 3) for i, a in enumerate(b.out())]

# --- the valley: forest hills far below, the air between is in the colours already (it is drawn without light)
SKY, DEEP, MID, SUNNY = (hexl(h) for h in ("#cbdff1", "#2f7a5c", "#57a35c", "#a9cf6c"))
stream = lambda x: 16 + 5 * np.sin(x / 15) + 2 * np.sin(x / 6.1 + 1)                                  # a river winds through it: one knows how wide a river is


def hill(x, z):
    h = -29 + 7.0 * noise(x / 34, 0 * x, z / 34, 21) + 2.5 * noise(x / 13, 0 * x, z / 13, 22) + 22 * sst(45, 150, np.hypot(x, z)) ** 1.4
    return h + (-32.5 - h) * (1 - sst(4.0, 13.0, np.abs(z - stream(x)))) * (1 - sst(70, 110, np.abs(x)))




def haze(P, c):
    r = np.linalg.norm(P - np.array((0, 6.0, 5.0)), axis=1)
    return lerp(c, np.broadcast_to(SKY, P.shape), np.clip(0.12 + 0.80 * sst(24, 150, r), 0, 1))


rr, na = np.array((0, 9, 15, 20, 25, 30, 36, 44, 55, 70, 90, 118, 150.0)), 44
P = np.array([(r * np.sin(2 * np.pi * (a + 0.5 * (i % 2)) / na), 0, r * np.cos(2 * np.pi * (a + 0.5 * (i % 2)) / na)) for i, r in enumerate(rr[1:]) for a in range(na)] + [(0, 0, 0)])
P[:, 1] = hill(P[:, 0], P[:, 2])
I = [(len(P) - 1, a, (a + 1) % na) for a in range(na)]
for i in range(len(rr) - 2):
    for a in range(na):
        p, q, u, v = i * na + a, i * na + (a + 1) % na, (i + 1) * na + a, (i + 1) * na + (a + 1) % na
        I += [(p, u, q), (q, u, v)] if i % 2 == 0 else [(p, u, v), (p, v, q)]
I = np.array(I)
e = 1.0
N = np.stack([hill(P[:, 0] - e, P[:, 2]) - hill(P[:, 0] + e, P[:, 2]), np.full(len(P), 2 * e), hill(P[:, 0], P[:, 2] - e) - hill(P[:, 0], P[:, 2] + e)], 1)
N /= np.linalg.norm(N, axis=1, keepdims=True)
SUN = np.array((-0.66, 0.62, 0.50)) / np.linalg.norm((-0.66, 0.62, 0.50))
lit = np.clip(N @ SUN, 0, 1)
far = [(P, N, haze(P, lerp(np.broadcast_to(MID * 0.75, P.shape), np.broadcast_to(SUNNY, P.shape), 0.9 * lit ** 1.5)), I)]
n = 0
for _ in range(6000):                                                                              # its trees: cones in groups, bigger and rarer with distance
    a, r = rs.normal(0, 1.1), 7 + 70 * rs.uniform() ** 1.4
    x, z = r * np.sin(a), r * np.cos(a)
    if noise(np.array([x / 16.0]), np.array([0.0]), np.array([z / 16.0]), 23)[0] < 0.0 or n > 250 or abs(z - stream(x)) < 5.5:
        continue
    n += 1
    H, k = rs.uniform(3.0, 5.2) * (1 + r / 90), 5
    p = np.array((x, hill(x, z) - 0.3, z))
    w = rs.uniform(0, 1.2)
    Q = [p + (0, H, 0)] + [p + (0.30 * H * np.sin(w + 6.283 * j / k), 0, 0.30 * H * np.cos(w + 6.283 * j / k)) for j in range(k)]
    M = [np.array((0, 1.0, 0))] + [(q - p) / (0.30 * H) + (0, 0.35, 0) for q in Q[1:]]
    Q, M = np.array(Q), np.array([m / np.linalg.norm(m) for m in M])
    c = lerp(np.broadcast_to(DEEP * rs.uniform(0.8, 1.15), Q.shape), np.broadcast_to(MID * 1.1, Q.shape), np.clip(M @ SUN, 0, 1) * 0.9)
    c[0] = MID * 1.15
    far.append((Q, M, haze(Q, c), np.array([(0, 1 + j, 1 + (j + 1) % k) for j in range(k)])))
x = np.arange(-84, 85, 4.0)                                                                       # the river
dx = np.gradient(stream(x), x)
s = np.stack([-dx, 0 * x, 1 + 0 * x], 1) / np.sqrt(1 + dx * dx)[:, None]
Q = np.stack([x, np.full(len(x), -32.15), stream(x)], 1)
w = (2.3 + 0.7 * np.sin(x / 9))[:, None]
Q = np.concatenate([Q - s * w, Q + s * w])
m = len(x)
far.append((Q, np.repeat([(0, 1.0, 0)], 2 * m, 0), haze(Q, np.repeat(hexl("#7cc4e6")[None], 2 * m, 0)), np.array([t for i in range(m - 1) for t in ((i, m + i, i + 1), (i + 1, m + i, m + i + 1))])))
o = np.cumsum([0] + [len(f[0]) for f in far])
far = (np.concatenate([f[0] for f in far]), np.concatenate([f[1] for f in far]), np.concatenate([f[2] for f in far]), np.ones(o[-1]), np.concatenate([f[3] + o[i] for i, f in enumerate(far)]))
k = np.einsum("ij,ij->i", np.cross(far[0][far[4][:, 1]] - far[0][far[4][:, 0]], far[0][far[4][:, 2]] - far[0][far[4][:, 0]]), far[1][far[4]].mean(1)) < 0     # every face looks the way of its normals
far[4][k] = far[4][k][:, ::-1]
print("plants", len(leaf[3]), "valley", len(far[4]), n, flush=True)

os.makedirs(OUT, exist_ok=True)
near = parts("F1", (("M_ToyStone", rock), ("M_ToyGrass", grass), ("M_ToyLeaf", (leaf[0], leaf[1], leaf[2][:, :3], leaf[2][:, 3], leaf[3]))), (-3.2, 3.2), (-9.0, -2.6))
write_glb(os.path.join(OUT, "foot-1.glb"), near + parts("V1", (("M_ToyFar", far),), (0.0,), ()), {"M_ToyStone": {}, "M_ToyGrass": {}, "M_ToyLeaf": dict(double=True), "M_ToyFar": {}})
print("done", round(time.time() - t0, 1), flush=True)
