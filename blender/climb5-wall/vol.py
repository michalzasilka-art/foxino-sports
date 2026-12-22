"""Shapes as solid volumes: a distance function on a grid -> a smooth mesh (openvdb) -> Blender's Decimate down to a budget -> normals from the volume itself,
so few triangles still shade smooth and every edge is round. Axes as in the game: y up, he rides to +z, +x is on the left of the picture."""
import bpy
import numpy as np
import openvdb as vdb

_rs = np.random.RandomState(11)
_PERM = np.concatenate([_rs.permutation(256)] * 3).astype(np.int32)
_VAL = _rs.uniform(-1, 1, 256).astype(np.float32)


def noise(x, y=0.0, z=0.0, seed=0):
    """soft value noise, about -1..1, one bump per unit"""
    x, y, z = np.broadcast_arrays(np.asarray(x, np.float32), np.asarray(y, np.float32), np.asarray(z, np.float32))
    fx, fy, fz = np.floor(x), np.floor(y), np.floor(z)
    ix, iy, iz = fx.astype(np.int32) & 255, fy.astype(np.int32) & 255, (fz.astype(np.int32) + seed * 17) & 255
    x, y, z = x - fx, y - fy, z - fz
    u, v, w = (t * t * t * (t * (t * 6 - 15) + 10) for t in (x, y, z))

    def h(a, b, c):
        return _VAL[_PERM[_PERM[_PERM[ix + a] + iy + b] + iz + c]]
    r = 0
    for c, wz in ((0, 1 - w), (1, w)):
        r = r + wz * ((h(0, 0, c) * (1 - u) + h(1, 0, c) * u) * (1 - v) + (h(0, 1, c) * (1 - u) + h(1, 1, c) * u) * v)
    return r


def sst(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def smax(a, b, k):
    h = np.clip(0.5 - 0.5 * (b - a) / k, 0, 1)
    return b + (a - b) * h + k * h * (1 - h)


def smin(a, b, k):
    return -smax(-a, -b, k)


def hexl(h):
    """hex -> linear"""
    c = np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


class Grid:
    """a distance function sampled in a box"""

    def __init__(self, lo, hi, vox):
        self.lo, self.v = np.array(lo, np.float32), float(vox)
        self.n = np.ceil((np.array(hi) - np.array(lo)) / vox).astype(int) + 1
        self.D = None

    def fill(self, f, step=24):
        """in slices, so it never needs much memory"""
        g = [(self.lo[i] + np.arange(self.n[i]) * self.v).astype(np.float32) for i in range(3)]
        self.D = np.empty(self.n, np.float32)
        for a in range(0, self.n[0], step):
            q = g[0][a:a + step]
            self.D[a:a + step] = np.broadcast_to(f(q[:, None, None], g[1][None, :, None], g[2][None, None, :]), (len(q), self.n[1], self.n[2]))
        return self

    def blur(self, k=1):
        """rounds every edge evenly"""
        for _ in range(k):
            for ax in range(3):
                D = np.moveaxis(self.D, ax, 0)
                E = D.copy()
                E[1:-1] = 0.25 * D[:-2] + 0.5 * D[1:-1] + 0.25 * D[2:]
                self.D = np.moveaxis(E, 0, ax)
        return self

    def at(self, P):
        q = (np.asarray(P, np.float32) - self.lo) / self.v
        c = np.clip(q, 0, self.n - 1.001).astype(np.float32)
        o = np.linalg.norm(q - c, axis=1) * self.v
        i = c.astype(np.int32)
        f = c - i
        r = 0
        for a in (0, 1):
            for b in (0, 1):
                for d in (0, 1):
                    w = (f[:, 0] if a else 1 - f[:, 0]) * (f[:, 1] if b else 1 - f[:, 1]) * (f[:, 2] if d else 1 - f[:, 2])
                    r = r + w * self.D[i[:, 0] + a, i[:, 1] + b, i[:, 2] + d]
        return r + o

    def grad(self, P, e=0.8):
        e *= self.v
        g = np.stack([self.at(P + d) - self.at(P - d) for d in np.eye(3, dtype=np.float32) * e], 1)
        return g / (np.linalg.norm(g, axis=1, keepdims=True) + 1e-9)

    def mesh(self, target, drop=None):
        """-> P, N, I; drop(P) says which points are hidden inside something else"""
        g = vdb.FloatGrid(9.0)
        g.copyFromArray(np.ascontiguousarray(self.D))
        P, Q = g.convertToQuads(isovalue=0.0)
        P, Q = np.asarray(P, np.float32) * self.v + self.lo, np.asarray(Q, np.int64)
        if drop is not None and len(Q):
            Q = Q[~drop(P)[Q].all(1)]
        if not len(Q):
            return np.zeros((0, 3), np.float32), np.zeros((0, 3), np.float32), np.zeros(0, np.int32)
        P, T = decimate(P, Q, target)
        n = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
        if (np.einsum("ij,ij->i", n, self.grad(P[T].mean(1))) < 0).mean() > 0.5:
            T = T[:, ::-1]
        return P, self.grad(P), T.reshape(-1).astype(np.int32)


def decimate(P, Q, target):
    me = bpy.data.meshes.new("t")
    k = Q.shape[1]
    used, inv = np.unique(Q, return_inverse=True)
    P, Q = P[used], inv.reshape(-1, k)
    me.vertices.add(len(P))
    me.vertices.foreach_set("co", P.ravel())
    me.loops.add(Q.size)
    me.loops.foreach_set("vertex_index", Q.ravel().astype(np.int32))
    me.polygons.add(len(Q))
    me.polygons.foreach_set("loop_start", np.arange(len(Q), dtype=np.int32) * k)
    me.update()
    ob = bpy.data.objects.new("t", me)
    bpy.context.scene.collection.objects.link(ob)
    tris = len(Q) * (k - 2)
    if tris > target:
        m = ob.modifiers.new("d", "DECIMATE")
        m.ratio = target / tris
        m.use_collapse_triangulate = True
    e = ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    r = e.to_mesh()
    r.calc_loop_triangles()
    p = np.empty(len(r.vertices) * 3, np.float32)
    r.vertices.foreach_get("co", p)
    t = np.empty(len(r.loop_triangles) * 3, np.int32)
    r.loop_triangles.foreach_get("vertices", t)
    e.to_mesh_clear()
    bpy.data.objects.remove(ob)
    bpy.data.meshes.remove(me)
    return p.reshape(-1, 3), t.reshape(-1, 3)
