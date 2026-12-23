"""Tools for the Bips (numpy only). Metres, +Y up, +Z where the Bip looks, +X = its LEFT hand. y 0 = the ground."""
import numpy as np
A = lambda *a: np.array(a, float)
unit = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
lerp = lambda a, b, t: a + (b - a) * t
X3, Y3, Z3 = A(1, 0, 0), A(0, 1, 0), A(0, 0, 1)


class Mesh:
    """points, normals, triangles, one material name for each triangle"""
    def __init__(s, V, N, F, m): s.V, s.N, s.F = np.asarray(V, float).reshape(-1, 3), np.asarray(N, float).reshape(-1, 3), np.asarray(F, int).reshape(-1, 3); s.m = np.asarray([m] * len(s.F) if isinstance(m, str) else m, dtype=object)
    def __add__(a, b): return Mesh(np.r_[a.V, b.V], np.r_[a.N, b.N], np.r_[a.F, b.F + len(a.V)], np.r_[a.m, b.m])
    def move(s, R=np.eye(3), t=(0, 0, 0), k=1.): return Mesh(s.V @ np.asarray(R).T * k + np.asarray(t, float), s.N @ np.asarray(R).T, s.F, s.m)
    def mirror(s): f = A(-1, 1, 1); return Mesh(s.V * f, s.N * f, s.F[:, ::-1], s.m)
    def keep(s, ok): return Mesh(s.V, s.N, s.F[ok], s.m[ok])
    def clean(s, eps=1e-6):
        """points at the same place with the same direction become one, triangles without area go"""
        K = np.c_[np.round(s.V / eps / 10), np.round(s.N * 200)]; _, i, inv = np.unique(K, axis=0, return_index=True, return_inverse=True); F = inv.reshape(-1)[s.F]; V, N = s.V[i], s.N[i]; a = np.linalg.norm(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]), axis=1); ok = a > 1e-10; F, m = F[ok], s.m[ok]; u, inv = np.unique(F, return_inverse=True); return Mesh(V[u], N[u], inv.reshape(-1, 3), m)


def join(L):
    M = L[0]
    for m in L[1:]: M = M + m
    return M


def shade(V, F, crease=None):
    """normals weighted by area: the big faces stay flat-looking and the narrow bevels carry the light (points at the same place count as one)"""
    V, F = np.asarray(V, float), np.asarray(F, int); g = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); _, w = np.unique(np.round(V, 7), axis=0, return_inverse=True); w = w.reshape(-1); N = np.zeros((w.max() + 1, 3))
    for k in range(3): np.add.at(N, w[F[:, k]], g)
    return unit(N[w])


def loft(rows, mat, loop=True, flip=False, N=None):
    """rows of points (k, 3); a row of one point = a tip. mat = one name, or one for each strip between two rows. The outside is to the right when the rows go up and the points run to +X at the front; flip turns it"""
    rows = [np.asarray(r, float).reshape(-1, 3) for r in rows]; k = max(map(len, rows)); V, F, m, at = [], [], [], []
    for r in rows: at.append(sum(map(len, V))); V.append(r)
    for i in range(len(rows) - 1):
        a, b = rows[i], rows[i + 1]; n = k if loop else k - 1; q = mat if isinstance(mat, str) else mat[i]
        for j in range(n):
            p = at[i] + (0 if len(a) == 1 else j), at[i] + (0 if len(a) == 1 else (j + 1) % k), at[i + 1] + (0 if len(b) == 1 else (j + 1) % k), at[i + 1] + (0 if len(b) == 1 else j)
            if len(a) == 1: F.append((p[0], p[2], p[3])); m.append(q); continue
            if len(b) == 1: F.append((p[0], p[1], p[2])); m.append(q); continue
            x, y = np.linalg.norm(a[(j + 1) % k] - b[j]), np.linalg.norm(a[j] - b[(j + 1) % k]); cut = x < y - 1e-7 or (abs(x - y) <= 1e-7 and j * 2 < n)          # the shorter diagonal; equal ones: mirrored left and right
            F += [(p[0], p[1], p[3]), (p[1], p[2], p[3])] if cut else [(p[0], p[1], p[2]), (p[0], p[2], p[3])]; m += [q, q]
    V, F = np.concatenate(V), np.array(F); F = F[:, ::-1] if flip else F; return Mesh(V, shade(V, F) if N is None else np.concatenate([np.asarray(n, float).reshape(-1, 3) for n in N]), F, m)


def ring(c, u, v, r, n, start=0., r2=None):
    a = start + np.arange(n) * 2 * np.pi / n; return np.asarray(c, float) + np.outer(np.cos(a) * r, u) + np.outer(np.sin(a) * (r if r2 is None else r2), v)
def frame(d, up=Y3): d = unit(np.asarray(d, float)); u = unit(np.cross(up, d)); return u, np.cross(d, u), d          # right, up, forward
def turn(c, d, prof, n, mat, up=Y3, start=0., flip=False, oval=1.):
    """a turned piece round the axis d through c: prof = [(radius, height along d)], radius 0 = a tip"""
    u, v, d = frame(d, up); return loft([np.asarray(c, float) + d * h if r <= 0 else ring(np.asarray(c, float) + d * h, u, v, r, n, start, r * oval) for r, h in prof], mat, flip=flip)
def tube(P, r, n, mat, up=X3, caps=(True, True), flat=1.):
    """a round rod along the points P, r = one radius or one for each point; its ends are closed by a small dome"""
    P = np.asarray(P, float); r = np.broadcast_to(r, len(P)).astype(float); T = unit(np.gradient(P, axis=0)); R = []
    if caps[0]: R.append(P[:1] - T[:1] * r[0] * .55)
    for p, t, q in zip(P, T, r): u = unit(np.cross(up, t)); R.append(ring(p, u, np.cross(t, u), q, n, r2=q * flat))
    if caps[1]: R.append(P[-1:] + T[-1:] * r[-1] * .55)
    return loft(R, mat)
def rot(axis, deg): a = np.radians(deg); x, y, z = unit(np.asarray(axis, float)); c, s = np.cos(a), np.sin(a); K = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]]); return np.eye(3) + s * K + (1 - c) * K @ K


def cast(V, F, o, d):
    """first hit of rays o + d t with the triangles: distance (nan = none)"""
    a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; e1, e2 = b - a, c - a; o, d = np.broadcast_arrays(np.atleast_2d(o), np.atleast_2d(d)); D = np.full(len(o), np.nan)
    for i in range(len(o)):
        h = np.cross(d[i], e2); k = (e1 * h).sum(1); ok = abs(k) > 1e-14; k = np.where(ok, k, 1); s = o[i] - a; u = (s * h).sum(1) / k; q = np.cross(s, e1); v = (q @ d[i]) / k; t = (e2 * q).sum(1) / k; m = ok & (u >= -1e-7) & (v >= -1e-7) & (u + v <= 1 + 1e-7) & (t > 1e-7)
        if m.any(): D[i] = t[m].min()
    return D
