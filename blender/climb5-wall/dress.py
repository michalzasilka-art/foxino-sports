"""What every world's wall shares: colours, openness, clean cushions, plants' ground, the parts and the file. P is always X (right), y (up), d (out of the wall)"""
import numpy as np
from mt_lib import write_glb, lerp
from rock import shade, sst, noise, hexl

NATURE = {k: hexl(v) for k, v in dict(stone="#adafa2", shade="#66689c", light="#eaeddd", grass="#4d8c42", grass_d="#1e5a4a", grass_l="#82b452").items()}


class Both:
    """several distance grids as one"""

    def __init__(self, *g):
        self.g = g

    def at(self, P):
        return np.minimum.reduce([g(P) if callable(g) else g.at(P) for g in self.g])


def rock_colour(g, P, N, pal):
    """one stone: warm and light on what looks up, violet in the corners, a soft change over metres and a paler worn edge"""
    y = 0.5 + 0.5 * noise(P[:, 0] / 3.1, P[:, 1] / 2.3, P[:, 2] / 3.1, 4)
    e = 0.10
    lap = sum(g.at(P + v * e) + g.at(P - v * e) for v in np.eye(3, dtype=np.float32)) - 6 * g.at(P)
    worn = np.clip((lap - 0.02) / 0.06, 0, 1)
    crease = np.clip((-lap - 0.015) / 0.06, 0, 1)
    c = pal["stone"] * (0.93 + 0.10 * y)[:, None]
    c = lerp(c, np.broadcast_to(pal["light"], P.shape), 0.06 + 0.30 * np.clip(N[:, 1], 0, 1) + 0.60 * worn * (0.45 + 0.55 * y))
    c = lerp(c, np.broadcast_to(pal["shade"], P.shape), np.clip(0.55 * crease + 0.25 * np.clip(-N[:, 1], 0, 1), 0, 0.8))
    return c


def grass_colour(P, N, pal):
    y = 0.5 + 0.5 * noise(P[:, 0] / 0.7, P[:, 1] / 0.7, P[:, 2] / 0.7, 8)
    return lerp(lerp(np.broadcast_to(pal["grass_d"], P.shape), np.broadcast_to(pal["grass"], P.shape), sst(-0.2, 0.55, N[:, 1])), np.broadcast_to(pal["grass_l"], P.shape), sst(0.6, 1.0, N[:, 1]) * (0.25 + 0.6 * y))


def tidy(P, N, C, O, I):
    a = np.linalg.norm(np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]), axis=1)
    I = I[a > 4e-5]
    u, i = np.unique(I, return_inverse=True)
    return P[u], N[u], C[u], O[u], i.reshape(-1, 3)


def islands(P, I, least):
    """without the crumbs: every piece of the mesh with fewer faces than `least` goes"""
    _, w = np.unique(np.round(P, 4), axis=0, return_inverse=True)
    w = w.reshape(-1)
    T = w[I]
    r = np.arange(w.max() + 1)
    while True:
        m = r[T].min(1)
        q = r.copy()
        for k in range(3):
            np.minimum.at(q, T[:, k], m)
        q = q[q]
        if (q == r).all():
            break
        r = q
    u, i, c = np.unique(r[T[:, 0]], return_inverse=True, return_counts=True)
    return I[c[i] >= least]


def game(P):
    return (P * np.array((-1, 1, -1))).astype(np.float32)


def soft(g, P, N, I):
    """the shade of a corner = the mean over the faces round it: no smudges where a big face meets a crease"""
    s, w = shade(g, P, N), np.zeros(len(P)) + 1.0
    o = s.copy()
    for a, b in ((0, 1), (1, 2), (2, 0)):
        for t in (0.25, 0.5):
            for i, j in ((I[:, a], I[:, b]), (I[:, b], I[:, a])):
                q, n = P[i] * (1 - t) + P[j] * t, N[i] * (1 - t) + N[j] * t
                v = shade(g, q, n / np.linalg.norm(n, axis=1, keepdims=True), (0.3, 0.7, 1.4))
                np.add.at(o, i, v * (1 - t)), np.add.at(w, i, 1 - t)
    return o / w


def rock_mesh(W, tris, hidden, pal=NATURE, near=None):
    P, N, I = W.g.mesh(tris, hidden)
    I = islands(P, I.reshape(-1, 3), 12)
    O = soft(near or W.g, P, N, I)
    return tidy(P, N, rock_colour(W.g, P, N, pal), O, I)


def cushion_mesh(W, G, tris, hidden, pal=NATURE, near=None, least=60):
    P, N, I = G.mesh(tris, lambda P: hidden(P) | (W.g.at(P) < -0.06))
    I = I.reshape(-1, 3)
    g = W.g.at(P)                                                                             # where a cushion runs out it dives into the rock: the two never lie in one plane
    grad = np.stack([W.g.at(P + v * 0.03) - W.g.at(P - v * 0.03) for v in np.eye(3, dtype=np.float32)], 1)
    grad /= np.maximum(np.linalg.norm(grad, axis=1, keepdims=True), 1e-6)
    P = (P - grad * (0.05 * np.clip((0.045 - g) / 0.045, 0, 1))[:, None]).astype(np.float32)
    I = I[(W.g.at(P)[I] > -0.012).any(1)]
    I = islands(P, I, least)
    O = shade(near or W.g, P, N)
    return tidy(P, N, grass_colour(P, N, pal), np.clip(0.30 + 0.75 * O, 0, 1), I)


def parts(name, meshes, CX, CY):
    """cut into the pieces the game can leave out when they are not in the picture. meshes: [(material, (P, N, C, O, I))]"""
    nodes = {}
    for mat, (P, N, C, O, I) in meshes:
        c = P[I].mean(1)
        k = np.searchsorted(CX, c[:, 0]) * 10 + np.searchsorted(CY, c[:, 1])
        for q in np.unique(k):
            u, i = np.unique(I[k == q], return_inverse=True)
            nodes.setdefault(int(q), []).append((mat, (game(P[u]), game(N[u]), np.concatenate([C[u], O[u][:, None]], 1), i.reshape(-1, 3))))
    return [dict(name="%s_%d%d" % (name, *divmod(q, 10)), mesh=m) for q, m in sorted(nodes.items())]
