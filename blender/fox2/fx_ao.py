"""how much sky every point sees (blender -b): parts.npz -> ao.npy, one value per point of every triangle's part"""
import sys, numpy as np
from mathutils.bvhtree import BVHTree
D = sys.argv[sys.argv.index('--') + 1]; Q = np.load(D + '/parts.npz'); V, N, T = Q['V'], Q['N'], Q['T']; bv = BVHTree.FromPolygons(V.tolist(), T.tolist()); k = 40; i = np.arange(k) + .5; z = 1 - i / k; f = np.pi * (1 + 5 ** .5) * i; S = np.stack([np.sqrt(1 - z * z) * np.cos(f), np.sqrt(1 - z * z) * np.sin(f), z], 1); R = .16; o = np.ones(len(V))
for v in range(len(V)):
    n = N[v]; a = np.cross(n, (0, 1, 0) if abs(n[1]) < .9 else (1, 0, 0)); a /= np.linalg.norm(a); b = np.cross(n, a); d = S[:, :1] * a + S[:, 1:2] * b + S[:, 2:] * n; p = (V[v] + n * .0012).tolist(); s = 0.
    for q, w in zip(d.tolist(), S[:, 2]): h = bv.ray_cast(p, q, R); s += w * (1. if h[0] is None else (h[3] / R) ** 1.0 * .8)
    o[v] = s / S[:, 2].sum()
np.save(D + '/ao.npy', o.astype(np.float32)); print('@@ ao', o.min().round(2), o.mean().round(2))
