"""More solid shapes for the walls of worlds 2 and 3 (Blender G), for Wall.add / Wall.cut: columns, arches, steps, plus round things as meshes. X right, y up, d out of the wall"""
import numpy as np
from dress import tidy, islands  # noqa
from rock import Block, smax, sst, noise, hexl

FL = dict(fac=0.0, nf=0)                                                                      # cut by hand: one flat front


def cut_stone(x0, x1, y0, y1, d, **k):
    """a dressed stone: straight sides, small round edges"""
    return Block(x0, x1, y0, y1, d, **{**dict(sl=0.02, sr=0.02, st=0.01, sb=0.02, e=0.05, fac=0.012, nf=2), **k})


class Turned:
    """a round thing on an upright axis: prof = [(y, radius)]. lean = metres right per metre up; top = (height, slope right, slope out): where it is broken off"""

    def __init__(self, x, d, prof, lean=0.0, top=None, e=0.05, joints=(), rough=0.0, seed=1):
        self.x, self.d, self.Y, self.R, self.lean, self.top, self.e, self.j, self.rough, self.seed = x, d, [p[0] for p in prof], [p[1] for p in prof], lean, top, e, joints, rough, seed
        r, h = max(self.R) + 0.5, (self.Y[-1] - self.Y[0]) * abs(lean)
        self.box = (x - r - h, x + r + h, self.Y[0] - 0.4, self.Y[-1] + 0.4, d - r, d + r)

    def __call__(self, X, Y, Z):
        dx, dz = X - self.x - self.lean * (Y - self.Y[0]), Z - self.d
        R = np.interp(Y, self.Y, self.R)
        for y in self.j:                                                                      # the seams between its drums
            R = R - 0.035 * np.exp(-((Y - y) / 0.055) ** 2)
        q = np.sqrt(dx * dx + dz * dz) - R
        if self.rough:
            q = q + self.rough * noise(X / 0.5, Y / 0.7, Z / 0.5, self.seed)
        q = smax(q, self.Y[0] - Y, self.e)
        if self.top:
            y, a, b = self.top
            return smax(q, (Y - y - a * dx - b * dz) * 0.85, 0.04)
        return smax(q, Y - self.Y[-1], self.e)


class Arch:
    """the hole of an arch: half width a, floor y0, straight up to spring, then a bow of height h (h = a: half a circle); from depth d1 back to d0. wob: natural, not built. Use with Wall.cut"""

    def __init__(self, x, y0, spring, a, h=None, d0=-1.0, d1=3.0, e=0.10, wob=0.0, seed=2, lean=0.0, flare=0.0):
        self.x, self.y0, self.s, self.a, self.h, self.d0, self.d1, self.e, self.wob, self.seed, self.lean, self.flare = x, y0, spring, a, h or a, d0, d1, e, wob, seed, lean, flare
        w = a + 0.6 + abs(lean) * (spring + self.h - y0) + abs(flare) * (d1 - d0)
        self.box = (x - w, x + w, y0 - 0.5, spring + self.h + 0.6, d0 - 0.5, d1 + 0.5)

    def edge(self, X, Y, Z=0.0):
        """how far outside the outline of the hole"""
        dx, dy = np.abs(X - self.x - self.lean * (Y - self.y0)), np.maximum(Y - self.s, 0)
        q = np.sqrt((dx * self.h / self.a) ** 2 + dy * dy + 1e-9)
        k = np.where(dy > 0, (q - self.h) * np.where(q > 1e-6, np.minimum(1.0, self.a / self.h), 1.0), dx - self.a)
        return k - self.flare * (Z - self.d0)

    def __call__(self, X, Y, Z):
        q = self.edge(X, Y, Z)
        if self.wob:
            q = q + self.wob * noise(X / 0.9, Y / 0.9, Z / 0.9, self.seed)
        q = smax(q, self.y0 - Y, self.e)
        return smax(smax(q, self.d0 - Z, self.e), Z - self.d1, self.e)


class Ring(Arch):
    """the frame of stones round such an arch: w wide, front at depth d; n stones in the bow (0: one piece), seams every `leg` metres in the sides. Use with Wall.add"""

    def __init__(self, x, y0, spring, a, h=None, w=0.4, d=0.05, back=-0.6, n=9, leg=0.75, e=0.05, key=0.0):
        super().__init__(x, y0, spring, a, h, back, d, e)
        self.w, self.n, self.leg, self.key, self.d = w, n, leg, key, d
        self.box = (x - a - w - 0.5, x + a + w + 0.5, y0 - 0.5, spring + self.h + w + 0.6, back - 0.4, d + 0.4)

    def __call__(self, X, Y, Z):
        p = self.edge(X, Y)
        q = smax(p - self.w, -p, self.e)
        s = np.zeros_like(q)
        if self.n:
            t = np.arctan2((Y - self.s) / self.h, (X - self.x) / self.a)                      # the seams run to the middle of the bow
            k = np.clip(np.round(t / np.pi * self.n), 0, self.n)
            m = np.abs(t - k * np.pi / self.n) * np.maximum(np.hypot(X - self.x, Y - self.s), 0.3)
            s = np.where(Y > self.s - 0.02, np.exp(-(m / 0.05) ** 2), 0)
            v = np.abs((self.s - Y) / self.leg - np.round((self.s - Y) / self.leg)) * self.leg
            s = np.maximum(s, np.where(Y < self.s, np.exp(-(v / 0.05) ** 2), 0))
        q = smax(q, Z - self.d + 0.045 * s, self.e)
        return smax(smax(q, self.y0 - Y, self.e), self.d0 - Z, self.e)


def layers(W, amp=0.05, tilt=0.06, seed=5, where=None, y0=-1.0, y1=18.0, gap=(0.55, 1.5), wide=0.10):
    """sandstone: long soft grooves between its layers. They run a little aslant, wave, come and go"""
    rs = np.random.RandomState(seed)
    X, Y, Z = W.ax[0][:, None, None], W.ax[1][None, :, None], W.ax[2][None, None, :]
    L, y = [], y0
    while y < y1:
        y += rs.uniform(*gap)
        L.append((y, rs.uniform(0.6, 1.0), rs.uniform(0.8, 1.5) * wide, rs.randint(99)))
    for a in range(0, len(W.ax[0]), 32):
        x = X[a:a + 32]
        u = Y - tilt * x - 0.22 * noise(x / 2.6, 0 * Y, Z / 2.6, seed) - 0.05 * Z
        g = 0
        for y, s, w, k in L:
            t = (u - y) / w
            g = g + s * sst(-0.25, 0.35, noise(x / 1.9, 0 * Y + k * 1.7, Z / 2.5, seed + 1)) * np.where(t > 0, np.exp(-(t * 0.7) ** 2), np.exp(-(t * 1.8) ** 2))      # a sharp upper lip, soft below
        g = amp * np.minimum(g, 1.2)
        if where is not None:
            g = g * where(x, Y, Z)
        W.g.D[a:a + 32] += g.astype(np.float32)
    return W


def spin(x, y, d, prof, n, col, o=1.0, squash=1.0, cap=True):
    """a turned thing as a mesh (pots, cactus): prof [(radius, height)] from the bottom up, col [hex per ring] -> P, N, C, O, I"""
    r, h = np.array([p[0] for p in prof], float), np.array([p[1] for p in prof], float)
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    P = np.stack([(np.outer(r, np.cos(t)) + x), np.repeat(h[:, None], n, 1) + y, np.outer(r, np.sin(t)) * squash + d], -1)
    dr, dh = np.gradient(r), np.gradient(h)
    N = np.stack([np.outer(dh, np.cos(t)), np.repeat(-dr[:, None], n, 1), np.outer(dh, np.sin(t))], -1)
    N /= np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-9)
    C = np.repeat(np.array([hexl(c) for c in col])[:, None], n, 1)
    I = []
    for i in range(len(r) - 1):
        for j in range(n):
            a, b = i * n + j, i * n + (j + 1) % n
            I += [[a, a + n, b + n], [a, b + n, b]]
    P, N, C, I = P.reshape(-1, 3), N.reshape(-1, 3), C.reshape(-1, 3), np.array(I)
    n0 = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]])
    keep = np.linalg.norm(n0, axis=1) > 1e-7
    flip = np.einsum("ij,ij->i", n0, N[I].mean(1)) < 0
    I[flip] = I[flip][:, ::-1]
    return P, N, C, np.full(len(P), float(o)) * np.clip(0.45 + 0.55 * np.repeat((h - h.min()) / max(np.ptp(h), 1e-6), n), 0, 1), I[keep]


def join(*M):
    """several meshes (P, N, C, O, I) as one"""
    k, out = 0, [[], [], [], [], []]
    for m in M:
        for i in range(4):
            out[i].append(np.asarray(m[i], np.float32))
        out[4].append(np.asarray(m[4]).reshape(-1, 3) + k)
        k += len(m[0])
    return tuple(np.concatenate(a) for a in out)


def courses(W, x0, x1, y0, y1, h=0.85, w=1.5, amp=0.035, seed=4, much=0.0):
    """the seams of big cut stones in a wall somebody built. They come and go: most of them are worn away. much: -1 none .. 1 all"""
    X, Y, Z = W.ax[0][:, None, None], W.ax[1][None, :, None], W.ax[2][None, None, :]
    rs = np.random.RandomState(seed)
    off = rs.uniform(-0.3, 0.3, 60)
    for a in range(0, len(W.ax[0]), 32):
        x = X[a:a + 32]
        if x[-1, 0, 0] < x0 - 0.2 or x[0, 0, 0] > x1 + 0.2:
            continue
        v = (Y - y0) / h
        k = np.floor(v).astype(int)
        s = (x - x0) / w + 0.5 * (k % 2) + off[np.clip(k, 0, 59)]
        dy, dx = np.minimum(v - k, 1 - (v - k)) * h, np.minimum(s - np.floor(s), 1 - (s - np.floor(s))) * w
        g = np.exp(-(np.minimum(dx, dy) / 0.045) ** 2) * sst(-0.10, 0.25, noise(x / 1.7, Y / 1.3, 0 * Z, seed) + much)
        m = sst(x0 - 0.05, x0 + 0.05, x) * sst(x1 + 0.05, x1 - 0.05, x) * sst(y0 - 0.05, y0 + 0.05, Y) * sst(y1 + 0.05, y1 - 0.05, Y) * sst(-0.6, -0.4, Z)
        W.g.D[a:a + 32] += (amp * g * m).astype(np.float32)
    return W


def gloom(rock, boxes, pal, d0=-0.30, d1=-1.25, much=0.62):
    """inside a hole the light goes: from depth d0 on the rock gets darker and turns to the colour of shade. boxes: [(x0, x1, y0, y1)]"""
    P, N, C, O, I = rock
    w = np.zeros(len(P))
    for x0, x1, y0, y1 in boxes:
        w = np.maximum(w, (P[:, 0] > x0) & (P[:, 0] < x1) & (P[:, 1] > y0) & (P[:, 1] < y1))
    w = w * sst(d0, d1, P[:, 2])
    dark = np.asarray(pal["shade"])[None] * 0.42
    return P, N, (C + (dark - C) * (much * w)[:, None]).astype(np.float32), (O * (1 - 0.8 * w)).astype(np.float32), I


def clean(mesh, least=8, g=None):
    """without folds (a face that looks right against its own normals), without crumbs, and (g: the rock) without the faces of a cushion that lie in the rock's own surface.
    Rock: a face that only leans away from its normals stays and gets normals of its own: taken out it left a crack where the sky shone through"""
    P, N, C, O, I = mesh
    f = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]])
    f /= np.maximum(np.linalg.norm(f, axis=1, keepdims=True), 1e-12)
    t = (f * N[I].mean(1)).sum(1)
    I = I[t > (0 if g is not None else -0.5)]
    if g is not None:
        I = I[(g.at(P)[I] > 0.006).any(1)]
    P, N, C, O, I = tidy(P, N, C, O, islands(P, I, least))
    if g is None:
        f = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]])
        f /= np.maximum(np.linalg.norm(f, axis=1, keepdims=True), 1e-12)
        lean = np.where((f * N[I].mean(1)).sum(1) < 0.05)[0]
        if len(lean):
            v, k = I[lean].ravel(), len(P)
            I = I.copy()
            I[lean] = np.arange(k, k + len(v)).reshape(-1, 3)
            P, N, C, O = np.concatenate([P, P[v]]), np.concatenate([N, np.repeat(f[lean], 3, 0)]).astype(np.float32), np.concatenate([C, C[v]]), np.concatenate([O, O[v]])
            print("faces with their own normals", len(lean))
    return tidy(P, N, C, O, I)


def apart(c, r, near=0.006):
    """without the faces of a cushion that lie in one plane with a face of the rock (the two would flicker)"""
    from mathutils.bvhtree import BVHTree
    P, N, C, O, I = c
    t = BVHTree.FromPolygons(r[0].tolist(), r[4].tolist())
    f = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]])
    f /= np.maximum(np.linalg.norm(f, axis=1, keepdims=True), 1e-9)
    keep = np.ones(len(I), bool)
    for i, T in enumerate(I):
        for w in ((1 / 3, 1 / 3, 1 / 3), (0.8, 0.1, 0.1), (0.1, 0.8, 0.1), (0.1, 0.1, 0.8), (0.45, 0.45, 0.1), (0.1, 0.45, 0.45), (0.45, 0.1, 0.45)):
            _, n, _, d = t.find_nearest((np.array(w) @ P[T]).tolist(), 0.02)
            if n is not None and d < near and abs(float(np.dot(f[i], n))) > 0.985:
                keep[i] = False
                break
    return tidy(P, N, C, O, I[keep])


def lies_flat(W, flat=0.42):
    """for a cushion's where(): > 0 where the rock under it is flat enough to carry it, so none hangs in rags on a face that only leans back"""
    ny = np.gradient(W.g.D, W.g.v, axis=1).astype(np.float32)
    ny = (ny + np.roll(ny, 1, 1) + np.roll(ny, -1, 1)) / 3

    def f(x):
        i = np.searchsorted(W.ax[0], np.asarray(x).ravel() - 1e-4)
        return 0.9 * (ny[int(i[0]):int(i[-1]) + 1] - flat)
    return f


def answers(W, R, back=0.0):
    """after a fall a question may come at the spare rows too: there the three answers need the same flat field as everywhere (the rule lets rock stand out 20 cm at their ends, which hides half a word)"""
    def front(X, Y):
        L = np.full(X.shape, 9.0)
        for p in R.spare:
            y = sst(p - 0.50, p - 0.38, Y) * (1 - sst(p + 0.34, p + 0.44, Y))
            L = np.minimum(L, np.where(y > 0.01, 0.035 - back + 2.6 * np.maximum(np.abs(X - 1.7) - 1.55, 0) + 1.2 * (1 - y), 9.0))
        return L
    W.over(front, 0.04, 1)


def foot(W, wide=7.8, deep=0.95):
    """what stands out farther than the ledge of the world below gets an underside of its own"""
    W.cut(Block(-13, -wide, -4, -0.10, 6, sl=0, sr=0, st=0, sb=0, rr=-0.3, swell=0, fac=0, e=0.12), Block(wide, 13, -4, -0.10, 6, sl=0, sr=0, st=0, sb=0, rl=-0.3, swell=0, fac=0, e=0.12), k=0.16)
    W.cut(Block(-13, 13, -4, -0.10, 6, sl=0, sr=0, st=0.25, sb=0, swell=0, fac=0, e=0.12, more=[((0, 0, -1), (0, 0, deep))]), k=0.16)
