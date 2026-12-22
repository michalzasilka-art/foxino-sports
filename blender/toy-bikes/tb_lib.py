"""Toy bikes: the shape builder. Pure numpy. The ring, loft, tube and lathe functions are Blender D's (toy-jetski/tj_lib.py),
so that bikes and jet ski look alike; the wheel, the mudguard and the colours are new.
Frame = the bike: x left, y up, z forward, in the bike's own units (before mtb_bike's scale); the ground is at y -0.289."""
import numpy as np

class Part:
    def __init__(s, name, v, f, zone, node='frame', mat='M_Toy'):
        s.name, s.v, s.f, s.zone, s.node, s.mat = name, np.asarray(v, float), [tuple(int(i) for i in q) for q in f], zone, node, mat
    def tris(s): return sum(len(q) - 2 for q in s.f)

lerp = lambda a, b, t: a + (b - a) * t
def smooth(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def curve(pts):
    """smooth curve through (z, value) points: monotone cubic, no overshoot"""
    p = np.array(sorted(pts), float); x, y = p[:, 0], p[:, 1]; h = np.diff(x); d = np.diff(y) / h; m = np.zeros(len(x))
    if len(x) > 2:
        w1, w2 = 2 * h[1:] + h[:-1], h[1:] + 2 * h[:-1]; ok = d[:-1] * d[1:] > 0
        with np.errstate(divide='ignore', invalid='ignore'): m[1:-1] = np.where(ok, (w1 + w2) / (w1 / d[:-1] + w2 / d[1:]), 0)
    m[0], m[-1] = d[0], d[-1]
    def f(z):
        z = np.clip(np.asarray(z, float), x[0], x[-1]); i = np.clip(np.searchsorted(x, z) - 1, 0, len(h) - 1); t = (z - x[i]) / h[i]
        return ((2*t**3 - 3*t**2 + 1) * y[i] + (t**3 - 2*t**2 + t) * h[i] * m[i] + (-2*t**3 + 3*t**2) * y[i+1] + (t**3 - t**2) * h[i] * m[i+1])
    return f

def resample(P, n, closed=False):
    """n + 1 points along a polyline, evenly spaced by length and a little closer where it bends"""
    if closed: P = np.vstack([P, P[:1]])
    e = np.diff(P, axis=0); L = np.linalg.norm(e, axis=1); L = np.maximum(L, 1e-12); t = e / L[:, None]
    bend = np.zeros(len(L)); a = np.arccos(np.clip((t[1:] * t[:-1]).sum(1), -1, 1)); bend[1:] += a / 2; bend[:-1] += a / 2
    w = L / L.sum() + 0.9 * bend / max(bend.sum(), 1e-9); s = np.r_[0, np.cumsum(w)]; u = np.linspace(0, s[-1], n + 1)
    return np.stack([np.interp(u, s, P[:, k]) for k in range(P.shape[1])], 1)

def half_section(hw, yb, ym, yt, nb, nt, m):
    """right half of a super-ellipse, bottom centre to top centre; ym = height of the widest line"""
    a = np.linspace(0, np.pi / 2, 90); c, s = np.cos(a), np.sin(a)
    lo = np.stack([hw * s ** (2 / nb), ym - (ym - yb) * c ** (2 / nb)], 1); hi = np.stack([hw * c ** (2 / nt), ym + (yt - ym) * s ** (2 / nt)], 1)
    return resample(np.vstack([lo, hi[1:]]), m)

def rings_to_mesh(R, cap0=True, cap1=True):
    """R: list of rings (k, 3), all the same length; rings that shrink to a point become one pole vertex"""
    V, F, ids = [], [], []
    for r in R:
        r = np.asarray(r)
        if np.ptp(r, axis=0).max() < 1e-6: ids.append([len(V)]); V.append(r[0])
        else: ids.append(list(range(len(V), len(V) + len(r)))); V.extend(r)
    for a, b in zip(ids[:-1], ids[1:]):
        k = max(len(a), len(b))
        for i in range(k):
            j = (i + 1) % k
            if len(a) == 1: F.append((a[0], b[j], b[i]))
            elif len(b) == 1: F.append((a[i], a[j], b[0]))
            else: F.append((a[i], a[j], b[j], b[i]))
    if cap0 and len(ids[0]) > 1: F.append(tuple(ids[0][::-1]))
    if cap1 and len(ids[-1]) > 1: F.append(tuple(ids[-1]))
    return np.array(V), F

def orient(V, F):
    """make the faces look outwards (positive volume)"""
    vol = 0
    for q in F:
        for i in range(1, len(q) - 1): vol += np.dot(V[q[0]], np.cross(V[q[i]], V[q[i + 1]]))
    return F if vol > 0 else [q[::-1] for q in F]

def round_ends(z0, z1, l0, l1, p0=2.0, p1=2.0):
    """1 in the middle, closing like a super-ellipse over l0 at the back and l1 at the front"""
    def f(z):
        z = np.asarray(z, float); a = np.clip((z0 + l0 - z) / l0, 0, 1); b = np.clip((z - (z1 - l1)) / l1, 0, 1)
        return (1 - a ** p0) ** (1 / p0) * (1 - b ** p1) ** (1 / p1)
    return f

def stations(z0, z1, l0, l1, n, n0, n1):
    """ring places: close together in the rounded ends, n even steps between"""
    a = z0 + l0 * (1 - np.cos(np.linspace(0, np.pi / 2, n0 + 1))); b = z1 - l1 * (1 - np.sin(np.linspace(0, np.pi / 2, n1 + 1)))
    return np.r_[a, np.linspace(z0 + l0, z1 - l1, n + 1)[1:-1], b]

def loft(name, zone, z0, z1, l0, l1, hw, yb, ym, yt, nb=2.4, nt=2.4, m=10, n=8, n0=4, n1=4, p0=2.0, p1=2.0, cx=0.0, axis='z', **kw):
    """a swollen body along z. hw, yb, ym, yt: numbers, point lists or functions of z. cx: sideways shift (a function of z too)"""
    F = [g if callable(g) else (curve(g) if isinstance(g, (list, tuple)) else (lambda z, g=g: np.full_like(np.asarray(z, float), g))) for g in (hw, yb, ym, yt, cx)]
    e = round_ends(z0, z1, l0, l1, p0, p1); R = []
    for z in stations(z0, z1, l0, l1, n, n0, n1):
        w, b, y, t, c = [float(g(z)) for g in F]; k = float(e(z)); h = half_section(max(w * k, 1e-9), y - (y - b) * k, y, y + (t - y) * k, nb, nt, m)
        full = np.vstack([h, h[-2:0:-1] * [-1, 1]]); P = np.stack([full[:, 0] + c, full[:, 1], np.full(len(full), z)], 1)
        R.append(P if k > 1e-4 else np.repeat(P.mean(0)[None], len(P), 0))
    V, Q = rings_to_mesh(R)
    if axis == 'x': V = V[:, [2, 1, 0]]
    return Part(name, V, orient(V, Q), zone, **kw)

def tube(name, zone, path, rad, sides=10, n=24, closed=False, flat=1.0, up=(0, 1, 0), **kw):
    """a fat hose along path (list of points); rad: number or list of (t 0..1, radius); flat < 1 squashes it along up"""
    P = resample(dense(path, closed), n, False if not closed else False)
    if closed: P = P[:-1]
    r = curve(rad) if isinstance(rad, (list, tuple)) else (lambda t: np.full_like(np.asarray(t, float), rad)); N = len(P); up = np.array(up, float); R = []
    for i in range(N):
        d = P[(i + 1) % N] - P[i - 1] if closed or 0 < i < N - 1 else (P[1] - P[0] if i == 0 else P[-1] - P[-2]); d /= np.linalg.norm(d)
        s = np.cross(up, d); s /= np.linalg.norm(s); u = np.cross(d, s); a = np.arange(sides) / sides * 2 * np.pi + np.pi / sides; q = float(r(i / N if closed else i / (N - 1)))
        R.append(P[i] + q * (np.cos(a)[:, None] * s + flat * np.sin(a)[:, None] * u))
    if closed: V, Q = rings_to_mesh(R + [R[0]], False, False); k = len(R) * sides; V = V[:k]; Q = [tuple(i % k for i in q) for q in Q]
    else:                                                # rounded ends
        d0 = P[0] - P[1]; d0 /= np.linalg.norm(d0); d1 = P[-1] - P[-2]; d1 /= np.linalg.norm(d1); r0, r1 = float(r(0)), float(r(1)); c = [(0.55, 0.83), (0.9, 0.44)]
        A = [P[0] + d0 * r0 * flat * a + (R[0] - P[0]) * b for a, b in c[::-1]]; B = [P[-1] + d1 * r1 * flat * a + (R[-1] - P[-1]) * b for a, b in c]
        R = [np.repeat((P[0] + d0 * r0 * flat)[None], sides, 0)] + A + R + B + [np.repeat((P[-1] + d1 * r1 * flat)[None], sides, 0)]; V, Q = rings_to_mesh(R)
    return Part(name, V, orient(V, Q), zone, **kw)

def dense(path, closed, k=14):
    """Catmull-Rom through the points"""
    P = np.array(path, float); n = len(P); out = []
    for i in range(n if closed else n - 1):
        a, b, c, d = (P[(i - 1) % n], P[i], P[(i + 1) % n], P[(i + 2) % n]) if closed else (P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, n - 1)])
        for t in np.arange(k) / k: out.append(0.5 * (2*b + (c - a)*t + (2*a - 5*b + 4*c - d)*t*t + (3*b - a - 3*c + d)*t**3))
    out.append(P[0] if closed else P[-1]); return np.array(out)

def lathe(name, zone, prof, at, axis=(0, 0, 1), sides=20, squash=1.0, **kw):
    """turn the profile [(radius, along)] round an axis through at; a radius of 0 becomes a pole; the profile runs outside -> inside"""
    ax = np.array(axis, float); ax /= np.linalg.norm(ax); s = np.cross((0, 1, 0), ax) if abs(ax[1]) < 0.9 else np.cross((0, 0, 1), ax); s /= np.linalg.norm(s); u = np.cross(ax, s)
    a = np.arange(sides) / sides * 2 * np.pi + np.pi / sides; R = [np.array(at) + ax * z + r * (np.cos(a)[:, None] * s + squash * np.sin(a)[:, None] * u) for r, z in prof]
    V, F = rings_to_mesh(R, False, False); return Part(name, V, F, zone, **kw)

def ball(name, zone, at, r, m=10, n=8, **kw):
    """ellipsoid, r = (rx, ry, rz)"""
    p = [(np.sin(a) if 0 < i < n else 0.0, -np.cos(a)) for i, a in enumerate(np.linspace(0, np.pi, n + 1))]; P = lathe(name, zone, p, (0, 0, 0), sides=m, **kw)
    P.v = P.v * np.array(r) + np.array(at); P.f = orient(P.v, P.f); return P

def mirror(p, name=None):
    v = p.v * [-1, 1, 1]; return Part(name or p.name + '_R', v, [q[::-1] for q in p.f], p.zone, p.node, p.mat)


def turn(name, zone, prof, segs, wave=None, closed=False, **kw):
    """turn the profile [(radius, x)] round the x axis; wave(i, k) = extra radius at segment i, profile point k"""
    a = np.arange(segs) / segs * 2 * np.pi; prof = np.array(prof, float); m = len(prof); V, F = [], []
    for i in range(segs):
        r = prof[:, 0] + (np.array([wave(i, k) for k in range(m)]) if wave else 0); V.append(np.stack([prof[:, 1], r * np.cos(a[i]), r * np.sin(a[i])], 1))
    V = np.concatenate(V)
    for i in range(segs):
        j = (i + 1) % segs
        for k in range(m if closed else m - 1): l = (k + 1) % m; F.append((i * m + k, i * m + l, j * m + l, j * m + k))
    return Part(name, V, F, zone, **kw)


def sweep(name, zone, sect, frames, caps=True, **kw):
    """rings from a flat section [(u, v)] and frames [(origin, u axis, v axis, size)]"""
    S = np.array(sect, float); R = []
    for o, u, v, k in frames:
        q = np.array(o) + (S[:, :1] * np.array(u) + S[:, 1:] * np.array(v)) * k; R.append(q if k > 1e-4 else np.repeat(np.array(o)[None], len(S), 0))
    V, F = rings_to_mesh(R, caps, caps); return Part(name, V, orient(V, F), zone, **kw)


# ---------------------------------------------------------------- the colours: light, base, shade, deep (TOY-RULES.md)
RAMP = {'blue': '62A8FF 2F6BFF 3B3FCB 2F2585', 'coral': 'FFA07A FF6B5E CC3F6E 7D2A6B', 'leaf': '7ADC74 3DB66B 23877C 1A5468', 'magenta': 'FF86B4 E84FB5 AC3BB4 632A86',
        'orange': 'FFC45C FF9130 D9554A 8C2F63', 'violet': 'B583FF 8B5CF6 5B48D2 38298E', 'sky': '86E6FF 4CC3FF 388FE0 2A58A4', 'cream': 'FFFCEE FFF3DA F6D9C2 C79BB4',
        'tyre': '5A5398 3A3470 2C2658 1F1A42', 'lens': 'FFFFF4 FFF6CF FFE6A8 F2C08A'}
hexc = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])
def lin(c): c = np.asarray(c, float); return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
RAMP = {k: np.array([hexc(h) for h in v.split()]) for k, v in RAMP.items()}
SETS = {'foxino': ('blue', 'cream', 'orange'), 'rob': ('coral', 'cream', 'sky'), 'bear': ('leaf', 'cream', 'coral'), 'hare': ('magenta', 'cream', 'violet')}     # main, support, accent
