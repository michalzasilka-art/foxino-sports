"""The course and Coder 1's land for the pieces of the fjord (PADDLING, Blender D). Pieces are built in "straight space": x = metres to the side (LEFT > 0), y = height over the water, z = metres along the course from
the piece's own s; Strip.bend() lays them on the course. How high the ground is comes from his own sums: node look/land.cjs <out>/land.glb first."""
import json
import math
import os
import struct
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.abspath(__file__))
_c = json.load(open(os.path.join(HERE, "course.json")))
ROWS = np.array(_c["rows"] if isinstance(_c, dict) else _c, float)                       # s, x, z, a, left shore, right shore, rough


def _at(s, k):
    return np.interp(s, ROWS[:, 0], ROWS[:, k])


def heading(s):
    return _at(s, 3)


def shore(s, sd):
    return _at(s, 4 if sd > 0 else 5)


def world(s, d):
    """-> x, z of the game"""
    a = heading(s)
    return _at(s, 1) + d * np.cos(a), _at(s, 2) - d * np.sin(a)


class Land:
    def __init__(self, path):
        b = open(path, "rb").read()
        n = struct.unpack_from("<I", b, 12)[0]
        J, o = json.loads(b[20:20 + n]), 28 + n
        V, F, k = [], [], 0
        for q in J["nodes"]:
            if q["name"] != "pdLand":
                continue
            p = J["meshes"][q["mesh"]]["primitives"][0]
            a = J["accessors"][p["attributes"]["POSITION"]]
            P = np.frombuffer(b, np.float32, a["count"] * 3, o + J["bufferViews"][a["bufferView"]]["byteOffset"]).reshape(-1, 3)
            V.append(P)
            F.append(np.arange(len(P)).reshape(-1, 3) + k)
            k += len(P)
        self.t = BVHTree.FromPolygons(np.concatenate(V).tolist(), np.concatenate(F).tolist())

    def h(self, x, z):
        r = self.t.ray_cast(Vector((x, 400, z)), Vector((0, -1, 0)))
        return r[0].y if r[0] is not None else -1.5


class Strip:
    def __init__(self, s):
        self.s = float(s)
        self.x0, self.z0 = (float(v) for v in world(self.s, 0))

    def bend(self, m):
        P, N, K, I = m
        P, N = np.asarray(P, float), np.asarray(N, float)
        s = self.s + P[:, 2]
        x, z = world(s, P[:, 0])
        a = heading(s)
        c, k = np.cos(a), np.sin(a)
        return [np.stack([x - self.x0, P[:, 1], z - self.z0], 1), np.stack([N[:, 0] * c + N[:, 2] * k, N[:, 1], -N[:, 0] * k + N[:, 2] * c], 1), K, I]

    def ground(self, L, z0, z1, reach, ds=0.6, dd=0.5):
        zs, xs = np.arange(z0, z1 + ds, ds), np.arange(-reach, reach + dd, dd)
        H = np.empty((len(zs), len(xs)))
        for i, z in enumerate(zs):
            X, Z = world(self.s + z, xs)
            H[i] = [L.h(float(a), float(b)) for a, b in zip(X, Z)]

        def f(x, z):
            a, b = np.broadcast_arrays(np.clip((np.asarray(z, float) - z0) / ds, 0, len(zs) - 1.001), np.clip((np.asarray(x, float) + reach) / dd, 0, len(xs) - 1.001))
            i, j = a.astype(int), b.astype(int)
            u, v = a - i, b - j
            return (H[i, j] * (1 - v) + H[i, j + 1] * v) * (1 - u) + (H[i + 1, j] * (1 - v) + H[i + 1, j + 1] * v) * u
        return f
