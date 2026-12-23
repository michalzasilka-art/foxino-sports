"""Quick pictures of his poses (no render queue): strip(A, clip, times, path, views)"""
from fm_pose import *
import fm_look as K
GRASS = ('8ECF6A', '3E8F48'); SKY = ('5AA6EE', 'CFE8F7'); BACK = ((-.5, 1.35, -4.6), (0, .78, 0), 24); FRONT = ((1.6, 1.0, 4.3), (0, .78, 0), 24); LEFT = ((4.7, 1.0, .5), (0, .78, 0), 24); RIGHT = ((-4.7, 1.0, .5), (0, .78, 0), 24)
_pic = {}
def purple(px):
    """the game's own colour change (pk2fox.js): the magenta fur becomes the purple of the poster"""
    d = px.astype(float); mx, mn = d.max(-1), d.min(-1); D = np.maximum(mx - mn, 1e-6); r, g, b = d[..., 0], d[..., 1], d[..., 2]; h = np.where(mx == r, 360 + 60 * (g - b) / D, 240 + 60 * (r - g) / D); sm = lambda a, c, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (c - a), 0, 1)); w = sm(276, 290, h) * (1 - sm(328, 344, h)) * (D >= 36) * (g == mn)
    H = 268 + (h - 308) * .35; V = np.minimum(255, mx * 1.16); S = np.minimum(1, D / np.maximum(mx, 1) * .98); lo = V * (1 - S); f = (H - 240) / 60; R = lo + (V - lo) * np.maximum(0, f); return np.clip(np.stack([r + (R - r) * w, g + (lo - g) * w, b + (V - b) * w], -1), 0, 255).astype(np.uint8)


def ball(c, r=.20, col='F7F4EC'):
    u, v = np.meshgrid(np.linspace(0, TAU, 25), np.linspace(0, np.pi, 13)); N = np.stack([np.sin(v) * np.cos(u), np.cos(v), np.sin(v) * np.sin(u)], -1).reshape(-1, 3); i = np.arange(12)[:, None] * 25 + np.arange(24)[None]; i = i.ravel(); F = np.concatenate([np.stack([i, i + 1, i + 25], 1), np.stack([i + 1, i + 26, i + 25], 1)]); C = np.tile(K.lin(K.h2(col)), (len(N), 1)); return N * r + np.array(c, float), N, F, C, .3


def tube(P, r, col, close=False, n=7):
    P = np.array(P, float); m = len(P); t = np.roll(P, -1, 0) - np.roll(P, 1, 0) if close else np.gradient(P, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); a = np.cross(t, [.3, .2, .93]); a /= np.linalg.norm(a, axis=1, keepdims=True); b = np.cross(t, a); w = np.arange(n) / n * TAU; N = (a[:, None] * np.cos(w)[None, :, None] + b[:, None] * np.sin(w)[None, :, None]).reshape(-1, 3); V = np.repeat(P, n, 0) + N * r; F = []
    for i in range(m if close else m - 1):
        for j in range(n): q = [i * n + j, i * n + (j + 1) % n, (i + 1) % m * n + (j + 1) % n, (i + 1) % m * n + j]; F += [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]
    return V, N, np.array(F), np.tile(K.lin(K.h2(col)), (len(V), 1)), .3
def racket(g, y, z):
    """a stand-in as big as in the game: g = grip, y = towards the head, z = the way the strings look"""
    x = np.cross(y, z); M = np.stack([x, y, z], 1); at = lambda t: M @ [np.sin(t) * .160, SWEET - np.cos(t) * .198, 0] + g; ln = lambda a, b: [M @ np.array(a) + g, M @ np.array(b) + g]; out = [tube([at(t) for t in np.arange(24) / 24 * TAU], .014, '7D3FF0', True), tube(ln((0, -.07, 0), (0, .13, 0)), .024, '2A2350'), tube(ln((0, .12, 0), (.055, .30, 0)), .012, 'FF8A2A'), tube(ln((0, .12, 0), (-.055, .30, 0)), .012, 'FF8A2A')]
    for q in np.arange(-3, 4) * .042: h = .19 * np.sqrt(1 - (q / .165) ** 2); out.append(tube(ln((q, SWEET - h, 0), (q, SWEET + h, 0)), .0028, 'FFFFFF', n=3))
    for q in np.arange(-4, 5) * .042: h = .155 * np.sqrt(1 - (q / .20) ** 2); out.append(tube(ln((-h, SWEET + q, 0), (h, SWEET + q, 0)), .0028, 'FFFFFF', n=3))
    return out


def items(A, TR, more=()):
    if A.body not in _pic: uv, px = K.picture(A.r, A.body); _pic[A.body] = (uv, purple(px))
    _, _, V, N, F = A.r.skin(*TR)[0]; return [((V - A.O) * A.k, N, F[A.keep], _pic[A.body], .08)] + list(more)


def shot(A, TR, view, W=230, H=290, more=(), ss=1, move=(0, 0, 0), **k): e, l, f = view; m = np.array(move, float); return K.render(items(A, TR, more), np.array(e) + m, np.array(l) + m, f, W, H, ss=ss, sky=SKY, snow=GRASS, **k)
def strip(A, rows, path, W=230, H=290, ss=1):
    """rows = [[(pose or (T, R), view, more), ...], ...]"""
    K.sheet(path, [[shot(A, A.local(p) if isinstance(p, dict) else p, v, W, H, *m, ss=ss) for p, v, *m in r] for r in rows])
