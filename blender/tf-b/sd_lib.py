# sd_lib.py - shapes for the SPACE DINER kit (Blender B, 23 Dec 2026). Plain Python with numpy, no Blender needed: run it with Blender's own python.exe.
# x = side, y = up, z = front, metres of the game. Every shape is a Part: points with a normal, triangles, one material and a tint. Materials = the names that Coder 3's future.js reads (F_Shell ...);
# a glow in the colour of a meaning (turquoise, yellow, magenta) becomes F_Use, F_Way, F_Care by itself.
# Bevels: the points at both ends of a bevel carry the normals of the flat faces beside it, so flat faces stay flat and even a bevel of one step looks round.
import math, json, struct
import numpy as np

L = 0                                   # which distance is being built: 0 near, 1 far
def q(a, b):
    return a if L == 0 else b

def lin(h):
    """'#rrggbb' -> linear"""
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return np.array([x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c])

PEARL, CREAM, COOL, RED, DEEP, INK, RUBBER, STEEL = '#F5F1EA', '#FFF6E4', '#DDE3EC', '#E8392A', '#B7251E', '#232838', '#343B4E', '#CDD3DD'
TURQ, WAY, CARE, WARM = '#35F0E0', '#FFC23D', '#FF3FA6', '#FFF0D0'


class Part:
    def __init__(s, P, N, F, U=None):
        s.P, s.N, s.F = np.asarray(P, float).reshape(-1, 3), np.asarray(N, float).reshape(-1, 3), np.asarray(F, int).reshape(-1, 3)
        s.U = None if U is None else np.asarray(U, float).reshape(-1, 2)
        n = np.linalg.norm(s.N, axis=1, keepdims=True); s.N = s.N / np.maximum(n, 1e-12)
        s.mat, s.C = 'shell', np.tile(lin(PEARL), (len(s.P), 1)); s.face()

    def face(s):
        """every triangle looks where its normals look; empty ones go"""
        a, b, c = (s.P[s.F[:, i]] for i in range(3)); g = np.cross(b - a, c - a); n = s.N[s.F].sum(1); bad = (g * n).sum(1) < 0
        s.F[bad] = s.F[bad][:, ::-1]; s.F = s.F[np.linalg.norm(g, axis=1) > 1e-7]; return s

    def look(s, mat, tint=None, fn=None):
        """fn(p, n) -> factor or colour for a shade over the piece"""
        tint = tint or {'shell': PEARL, 'colour': RED, 'dark': INK, 'metal': STEEL, 'glow': TURQ, 'glass': '#DDF0FF'}[mat]; s.mat = {TURQ: 'use', WAY: 'way', CARE: 'care'}.get(tint, 'glow') if mat == 'glow' else mat; s.C = np.tile(lin(tint), (len(s.P), 1))
        if fn is not None:
            s.C = np.array([(lambda r: lin(r) if isinstance(r, str) else (s.C[i] * r if np.isscalar(r) else np.asarray(r)))(fn(s.P[i], s.N[i])) for i in range(len(s.P))])
        return s

    def at(s, x=0, y=0, z=0):
        s.P = s.P + np.array([x, y, z], float); return s

    def turn(s, axis, deg):
        a = math.radians(deg); c, d = math.cos(a), math.sin(a)
        R = {'x': [[1, 0, 0], [0, c, -d], [0, d, c]], 'y': [[c, 0, d], [0, 1, 0], [-d, 0, c]], 'z': [[c, -d, 0], [d, c, 0], [0, 0, 1]]}[axis]
        R = np.array(R); s.P = s.P @ R.T; s.N = s.N @ R.T; return s

    def size(s, x, y=None, z=None):
        k = np.array([x, x if y is None else y, x if z is None else z], float); s.P = s.P * k; n = s.N / k
        s.N = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
        if np.prod(k) < 0: s.F = s.F[:, ::-1]
        return s

    def lay(s):
        """a slab that faces +z comes to lie flat: its front looks up, its top looks to the back"""
        return s.turn('x', -90)

    def bend(s, f, e=1e-3):
        """moves every point with f(p) -> p and turns the normals with it"""
        P2 = np.array([f(p) for p in s.P]); N2 = []
        for p, n in zip(s.P, s.N):
            t = np.cross(n, [0, 1, 0] if abs(n[1]) < 0.9 else [1, 0, 0]); t /= np.linalg.norm(t); b = np.cross(n, t)
            m = np.cross(np.subtract(f(p + t * e), f(p - t * e)), np.subtract(f(p + b * e), f(p - b * e))); N2.append(m)
        s.P = P2; N2 = np.array(N2); s.N = N2 / np.maximum(np.linalg.norm(N2, axis=1, keepdims=True), 1e-12); return s.face()

    def copy(s):
        import copy as c; return c.deepcopy(s)

    def drop(s, bad):
        """leaves out the triangles whose middle and normal say bad(p, n) (faces that nobody can see)"""
        c, n = s.P[s.F].mean(1), s.N[s.F].mean(1); s.F = s.F[[not bad(p, m) for p, m in zip(c, n)]]; return s

    def __len__(s):
        return len(s.F)


# ---------- lines
def rnd(pts, r, seg=2, closed=False):
    """a flat line with round corners -> rows of (x, y, nx, ny). The outside is on the right hand of the way (so: outlines against the clock, profiles from the foot up).
    r = one radius or one for each point; 0 = a hard corner (the point comes twice)"""
    n = len(pts); R = r if isinstance(r, (list, tuple)) else [r] * n; S = seg if isinstance(seg, (list, tuple)) else [seg] * n; out = []; P = [np.array(p, float) for p in pts]
    for i in range(n):
        p = P[i]
        if not closed and i in (0, n - 1):
            d = P[1] - P[0] if i == 0 else P[-1] - P[-2]; d /= np.linalg.norm(d); out.append((*p, d[1], -d[0])); continue
        a, b = p - P[i - 1], P[(i + 1) % n] - p; la, lb = np.linalg.norm(a), np.linalg.norm(b); a, b = a / la, b / lb
        t = math.atan2(a[0] * b[1] - a[1] * b[0], a @ b); a0 = math.atan2(-a[0], a[1])
        if abs(t) < 1e-4: out.append((*p, a[1], -a[0])); continue
        ri = R[i]; k = abs(math.tan(t / 2))
        if ri <= 0: out += [(*p, a[1], -a[0]), (*p, b[1], -b[0])]; continue
        ri = min(ri, 0.499 * min(la, lb) / k); s = math.copysign(1, t); c = p - a * ri * k + np.array([-a[1], a[0]]) * ri * s
        for j in range(S[i] + 1):
            w = a0 + t * j / S[i]; nn = np.array([math.cos(w), math.sin(w)]); out.append((*(c + nn * ri * s), *nn))
    return out

def arc(cx, cy, r, a0, a1, n, out=True):
    """part of a circle, degrees, 0 = +x, against the clock"""
    s = 1 if out else -1; return [(cx + r * math.cos(w), cy + r * math.sin(w), s * math.cos(w), s * math.sin(w)) for w in (math.radians(a0 + (a1 - a0) * i / n) for i in range(n + 1))]

def ring_pts(r, n, ry=None):
    return arc(0, 0, r, 0, 360 - 360 / n, n - 1) if ry is None else rnd([(r * math.cos(6.2831853 * i / n), ry * math.sin(6.2831853 * i / n)) for i in range(n)], 1e-6, 1, True)

def rect(w, h, r, seg=2, cy=0):
    return rnd([(-w / 2, cy - h / 2), (w / 2, cy - h / 2), (w / 2, cy + h / 2), (-w / 2, cy + h / 2)], r, seg, True)


# ---------- flat areas
def ears(pts, holes=()):
    """triangles of a polygon (against the clock), also with holes (with the clock)"""
    P = [tuple(p[:2]) for p in pts]; I = list(range(len(P))); allp = list(P)
    for h in sorted(holes, key=lambda h: -max(p[0] for p in h)):
        h = [tuple(p[:2]) for p in h]; base = len(allp); allp += h; k = max(range(len(h)), key=lambda i: h[i][0]); x, y = h[k]
        def free(j):
            a = allp[I[j]]
            for u in range(len(I)):
                b, c = allp[I[u]], allp[I[(u + 1) % len(I)]]
                if a in (b, c): continue
                d1 = (x - a[0]) * (b[1] - a[1]) - (y - a[1]) * (b[0] - a[0]); d2 = (x - a[0]) * (c[1] - a[1]) - (y - a[1]) * (c[0] - a[0])
                d3 = (c[0] - b[0]) * (a[1] - b[1]) - (c[1] - b[1]) * (a[0] - b[0]); d4 = (c[0] - b[0]) * (y - b[1]) - (c[1] - b[1]) * (x - b[0])
                if d1 * d2 < 0 and d3 * d4 < 0: return False
            return allp[I[j]][0] > x
        j = min((j for j in range(len(I)) if free(j)), key=lambda j: math.hypot(allp[I[j]][0] - x, allp[I[j]][1] - y))
        I = I[:j + 1] + [base + (k + i) % len(h) for i in range(len(h) + 1)] + I[j:]
    out = []; cr = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    while len(I) > 3:
        best = None
        for i in range(len(I)):
            a, b, c = (allp[I[(i + d) % len(I)]] for d in (-1, 0, 1)); w = cr(a, b, c)
            if w <= 1e-12: continue
            if any(cr(a, b, p) >= 0 and cr(b, c, p) >= 0 and cr(c, a, p) >= 0 for p in (allp[j] for j in I) if p not in (a, b, c)): continue
            e = [math.dist(a, b), math.dist(b, c), math.dist(c, a)]; m = w / max(e) ** 2      # (fat ones first)
            if best is None or m > best[0]: best = (m, i)
        if best is None:
            i = min(range(len(I)), key=lambda i: abs(cr(*(allp[I[(i + d) % len(I)]] for d in (-1, 0, 1))))); I.pop(i); continue
        i = best[1]; out.append((I[i - 1], I[i], I[(i + 1) % len(I)])); I.pop(i)
    out.append(tuple(I)); return out


# ---------- solids
def lathe(prof, seg, a0=0.0, a1=360.0):
    """a profile of (r, y, nr, ny) turned round the upright axis; angle 0 = front"""
    full = a1 - a0 >= 359.99; m = seg if full else seg + 1; P, N, F, idx = [], [], [], []
    for r, y, nr, ny in prof:
        if r < 1e-6: idx.append([len(P)] * m); P.append((0, y, 0)); N.append((0, 1 if ny >= 0 else -1, 0)); continue
        row = []
        for i in range(m):
            w = math.radians(a0 + (a1 - a0) * i / seg); row.append(len(P)); P.append((r * math.sin(w), y, r * math.cos(w))); N.append((nr * math.sin(w), ny, nr * math.cos(w)))
        idx.append(row)
    for A, B in zip(idx, idx[1:]):
        for i in range(seg):
            j = (i + 1) % m; F += [(A[i], A[j], B[j]), (A[i], B[j], B[i])]
    return Part(P, N, F)

def turned(pts, r, seg, bev=None, a0=0.0, a1=360.0):
    """lathe from plain corner points with round corners"""
    return lathe(rnd(pts, r, bev or q(2, 1)), seg, a0, a1)

def soft(pts, n, ends=None):
    """a turned shape without hard corners: every point has the middle of the normals beside it (few triangles, round light). ends = its first and last normal"""
    P = [np.array(p, float) for p in pts]; E = []
    for a, b in zip(P, P[1:]): d = b - a; E.append(np.array([d[1], -d[0]]) / np.linalg.norm(d))
    N = [E[0]] + [(a + b) / np.linalg.norm(a + b) for a, b in zip(E, E[1:])] + [E[-1]]
    if ends: N[0], N[-1] = [np.array(e, float) if e else m for e, m in zip(ends, (N[0], N[-1]))]
    return lathe([(*p, *m) for p, m in zip(P, N)], n)

def slab(out, d, bev=0.0, seg=1, back=None, holes=(), z=0.0, caps=(1, 1)):
    """an outline (rows of rnd) made d thick, its middle at z, front = +z. bev, back = the bevel in front and behind; holes = outlines too, against the clock; they get the same bevel"""
    back = bev if back is None else back; rows = [('b', back, a) for a in (np.linspace(-90, 0, seg + 1) if back > 0 else [0])] + [('f', bev, a) for a in (np.linspace(0, 90, seg + 1) if bev > 0 else [0])]
    P, N, F = [], [], []
    def wall(o, s):
        first = None; prev = None; M = []                              # M = where a point goes for the bevel: at a hard corner (the point comes twice) along the middle of both sides, so that they still meet
        for i, (x, y, nx, ny) in enumerate(o):
            t = [p for p in (o[i - 1], o[(i + 1) % len(o)]) if math.dist(p[:2], (x, y)) < 1e-9]; k = 1 + nx * t[0][2] + ny * t[0][3] if t else 1; M.append(((nx + t[0][2]) / k, (ny + t[0][3]) / k) if t and k > 0.2 else (nx, ny))
        for side, b, a in rows:
            c, w = math.cos(math.radians(a)), math.sin(math.radians(a)); zz = z + (d / 2 - b if side == 'f' else -d / 2 + b) + b * w; k = len(P)
            for (x, y, nx, ny), (mx, my) in zip(o, M): P.append((x - s * mx * b * (1 - c), y - s * my * b * (1 - c), zz)); N.append((s * nx * c, s * ny * c, w))
            if prev is not None: F.extend(t for i in range(len(o)) for t in ((prev + i, prev + (i + 1) % len(o), k + (i + 1) % len(o)), (prev + i, k + (i + 1) % len(o), k + i)))
            first = k if first is None else first; prev = k
        return first, prev
    o0 = wall(out, 1); hs = [(h, wall(h, -1)) for h in holes]
    for on, e, nz, b in ((caps[0], 1, 1, bev), (caps[1], 0, -1, back)):
        if not on: continue
        loop = [P[o0[e] + i] for i in range(len(out))]; hl = [[P[w[e] + i] for i in range(len(h))] for h, w in hs]; ids = []; keep, seen = [], {}
        def uniq(l):
            r = []
            for p in l:
                if not r or math.dist(p, r[-1]) > 1e-6: r.append(p)
            return r[:-1] if len(r) > 1 and math.dist(r[0], r[-1]) < 1e-6 else r
        loop = uniq(loop); hl = [uniq(h)[::-1] for h in hl]; allp = loop + [p for h in hl for p in h]; k = len(P)
        P += allp; N += [(0, 0, nz)] * len(allp); F += [tuple(k + i for i in t) for t in ears(loop, hl)]
    return Part(P, N, F)

def box(w, h, d, r, seg=1, foot=True):
    """a box with round edges; its foot at y 0"""
    p = slab(rect(w, h, min(r, w / 2 - 1e-4, h / 2 - 1e-4), seg), d, min(r, d / 2 - 1e-4), seg); return p.at(0, h / 2 if foot else 0, 0)

def frames(path, closed=False, up=None):
    P = [np.array(p, float) for p in path]; n = len(P); T = []
    for i in range(n):
        a = P[i] - P[i - 1] if (closed or i) else P[1] - P[0]; b = P[(i + 1) % n] - P[i] if (closed or i < n - 1) else P[-1] - P[-2]; t = a / np.linalg.norm(a) + b / np.linalg.norm(b); T.append(t / np.linalg.norm(t))
    if up is not None:
        S = [np.cross(t, up) for t in T]; S = [s / np.linalg.norm(s) for s in S]; return P, T, S, [np.cross(s, t) for s, t in zip(S, T)]
    t = T[0]; s = np.cross(t, [0, 1, 0] if abs(t[1]) < 0.9 else [1, 0, 0]); s /= np.linalg.norm(s); S = [s]
    for i in range(1, n):
        v = np.cross(T[i - 1], T[i]); c = T[i - 1] @ T[i]; s = S[-1]; s = s * c + np.cross(v, s) + v * (v @ s) / (1 + c) if c > -0.99 else s      # (turned with the path, not laid flat on it: two sharp bends one after the other else twist the bar by half a turn)
        s = s - T[i] * (s @ T[i]); S.append(s / np.linalg.norm(s))
    if closed:                                                      # (the last frame must meet the first one)
        s = S[-1] - T[0] * (S[-1] @ T[0]); s /= np.linalg.norm(s); w = math.atan2(np.cross(s, S[0]) @ T[0], s @ S[0])
        for i in range(n):
            a = w * i / n; S[i] = S[i] * math.cos(a) + np.cross(T[i], S[i]) * math.sin(a)
    return P, T, S, [np.cross(s, t) for s, t in zip(S, T)]

def sweep(sec, path, closed=False, up=None, caps=True, size=None):
    """a closed section (rows of rnd: side, up) drawn along a path; mitred at its bends"""
    P0, T, S, V = frames(path, closed, up); P, N, F = [], [], []; m = len(sec); n = len(path)
    for i in range(n):
        k = 1 if size is None else size(i / (n - 1)); e = 1.0
        if closed or 0 < i < n - 1:
            a = P0[i] - P0[i - 1]; a /= np.linalg.norm(a); e = 1 / max(0.5, a @ T[i]); b = a - T[i] * (a @ T[i]); lb = np.linalg.norm(b); b = b / lb if lb > 1e-6 else None
        else: b = None
        for x, y, nx, ny in sec:
            d = (S[i] * x + V[i] * y) * k
            if b is not None: d = d + b * (d @ b) * (e - 1)
            P.append(P0[i] + d); N.append(S[i] * nx + V[i] * ny)
    for i in range(n if closed else n - 1):
        A, B = i * m, ((i + 1) % n) * m
        for j in range(m): F += [(A + j, A + (j + 1) % m, B + (j + 1) % m), (A + j, B + (j + 1) % m, B + j)]
    if caps and not closed:
        T3 = ears(sec)
        for i, sg in ((0, -1), (n - 1, 1)):
            k = len(P); P += [P[i * m + j] for j in range(m)]; N += [T[i] * sg] * m; F += [tuple(k + a for a in t) for t in T3]
    return Part(P, N, F)

def tube(path, r, sides=8, closed=False, dome=1, up=None, taper=None):
    """a round bar; dome = steps of its round ends (0 = flat ends)"""
    sec = arc(0, 0, r, 0, 360 - 360 / sides, sides - 1)
    if closed or not dome: return sweep(sec, path, closed, up, size=taper)
    P0, T, S, V = frames(path, False, up); k0, k1 = (1, 1) if taper is None else (taper(0), taper(1)); P, N, F = [], [], []; rows = []
    def row(c, s, v, t, rr, ct, wt):
        rows.append(len(P))
        for x, y, nx, ny in sec: d = s * nx + v * ny; P.append(c + d * rr); N.append(d * ct + t * wt)
    for j in range(1, dome + 1): a = math.pi / 2 * (1 - j / (dome + 1)); row(P0[0] - T[0] * r * k0 * math.sin(a), S[0], V[0], -T[0], r * k0 * math.cos(a), math.cos(a), math.sin(a))
    for i in range(len(P0)): row(P0[i], S[i], V[i], T[i], r * (1 if taper is None else taper(i / (len(P0) - 1))), 1, 0)
    for j in range(dome, 0, -1): a = math.pi / 2 * (1 - j / (dome + 1)); row(P0[-1] + T[-1] * r * k1 * math.sin(a), S[-1], V[-1], T[-1], r * k1 * math.cos(a), math.cos(a), math.sin(a))
    m = sides
    for A, B in zip(rows, rows[1:]):
        for j in range(m): F += [(A + j, A + (j + 1) % m, B + (j + 1) % m), (A + j, B + (j + 1) % m, B + j)]
    for A, c, t, rr in ((rows[0], P0[0], -T[0], r * k0), (rows[-1], P0[-1], T[-1], r * k1)):
        k = len(P); P.append(c + t * rr); N.append(t); F += [(A + j, A + (j + 1) % m, k) for j in range(m)]
    return Part(P, N, F)

def torus(r, t, n, m, a0=0, a1=360, ty=None):
    """a ring lying on the floor plane, its middle at y 0; t = how thick (half), ty = half height"""
    sec = arc(0, 0, t, 0, 360 - 360 / m, m - 1); ty = ty or t; sec = [(x, y * ty / t, nx, ny * t / ty) for x, y, nx, ny in sec]; prof = [(r + x, y, nx, ny) for x, y, nx, ny in sec]; prof.append(prof[0])
    return lathe(prof, n, a0, a1)

def ball(rx, ry=None, rz=None, n=12, m=None, y0=-90, y1=90):
    m = m or max(3, n // 2); p = lathe([(0 if abs(abs(w) - 90) < 1e-6 else math.cos(math.radians(w)), math.sin(math.radians(w)), math.cos(math.radians(w)), math.sin(math.radians(w))) for w in np.linspace(y0, y1, m + 1)], n)
    return p.size(rx, ry or rx, rz or rx)

def loft(rings, cap=(True, True), closed=True, smooth=True):
    """a skin over rings of points (all with the same number); normals from its own faces"""
    m = len(rings[0]); P = [p for r in rings for p in r]; F = []
    for i in range(len(rings) - 1):
        for j in range(m if closed else m - 1): a, b, c, d = i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j; F += [(a, b, c), (a, c, d)]
    for on, i in ((cap[0], 0), (cap[1], len(rings) - 1)):
        if on: k = len(P); P.append(np.mean(rings[i], axis=0)); F += [((i * m + (j + 1) % m, i * m + j, k) if i == 0 else (i * m + j, i * m + (j + 1) % m, k)) for j in range(m)]
    P = np.array(P, float); F = np.array(F); g = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N = np.zeros_like(P)
    for i in range(3): np.add.at(N, F[:, i], g)
    v = (P[F[:, 0]] * g).sum() ; N = N if v >= 0 else -N                       # (outwards)
    return Part(P, N, F)

def star(n, r0, r1, turn=90):
    return [(math.cos(math.radians(turn + 180 * i / n)) * (r0 if i % 2 == 0 else r1), math.sin(math.radians(turn + 180 * i / n)) * (r0 if i % 2 == 0 else r1)) for i in range(2 * n)]


# ---------- nodes and the file
class Node:
    def __init__(s, name, parts=(), at=(0, 0, 0), kids=()):
        s.name, s.parts, s.at, s.kids = name, [p for p in flat(parts)], at, list(kids)

    def tris(s):
        return sum(len(p) for p in s.parts) + sum(k.tris() for k in s.kids)

    def boxed(s, o=(0, 0, 0)):
        o = np.add(o, s.at); B = [np.vstack([p.P.min(0), p.P.max(0)]) + o for p in s.parts if len(p.P)] + [k.boxed(o) for k in s.kids]; B = [b for b in B if b is not None]
        return np.vstack([np.min([b[0] for b in B], 0), np.max([b[1] for b in B], 0)]) if B else None

def flat(x):
    for i in x:
        if isinstance(i, (list, tuple)): yield from flat(i)
        elif i is not None: yield i

ORDER = ['shell', 'colour', 'dark', 'metal', 'glow', 'use', 'way', 'care', 'glass', 'soft']; LIT = ('glow', 'use', 'way', 'care')
def weld(parts):
    P, N, C, F = (np.vstack([getattr(p, k) for p in parts]) if k != 'F' else np.vstack([p.F + o for p, o in zip(parts, np.cumsum([0] + [len(p.P) for p in parts[:-1]]))]) for k in 'PNCF')
    U = np.vstack([p.U if p.U is not None else np.zeros((len(p.P), 2)) for p in parts]) if any(p.U is not None for p in parts) else None
    key = np.hstack([np.round(P, 5), np.round(N, 3), np.round(C, 3)] + ([np.round(U, 4)] if U is not None else [])) + 0.0; _, a, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); F = inv.reshape(-1)[F]
    F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 2] != F[:, 0])]; used, F = np.unique(F, return_inverse=True); a = a[used]
    return P[a], N[a], C[a], None if U is None else U[a], F.reshape(-1, 3)

def any_soft(nodes):
    return any(p.mat == 'soft' for n in nodes for p in n.parts) or any(any_soft(n.kids) for n in nodes if n.kids)

def write(path, nodes):
    """GLB with one mesh for each node (one primitive for each material), pivots = node positions"""
    J = dict(asset=dict(version='2.0', generator='sd_lib (Space Diner)'), scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], accessors=[], bufferViews=[], buffers=[],
             materials=[dict(name='F_' + m.capitalize(), pbrMetallicRoughness=dict(metallicFactor=1.0 if m == 'metal' else 0.0, roughnessFactor=dict(shell=.3, colour=.28, dark=.12, metal=.32, glass=.05).get(m, .6), **(dict(baseColorFactor=[1, 1, 1, .28]) if m == 'glass' else {})), **(dict(emissiveFactor=[.6, .6, .6]) if m in LIT else {}), **(dict(alphaMode='BLEND') if m == 'glass' else {})) for m in ORDER[:None if any_soft(nodes) else -1]]); B = bytearray()
    def acc(a, ct, ty, tgt, mm=False):
        while len(B) % 4: B.append(0)
        d = a.tobytes(); J['bufferViews'].append(dict(buffer=0, byteOffset=len(B), byteLength=len(d), target=tgt)); B.extend(d); c = dict(bufferView=len(J['bufferViews']) - 1, componentType=ct, count=len(a) if ty != 'SCALAR' else a.size, type=ty)
        if mm: c.update(min=[float(x) for x in a.min(0)], max=[float(x) for x in a.max(0)])
        J['accessors'].append(c); return len(J['accessors']) - 1
    def node(n):
        o = dict(name=n.name); i = len(J['nodes']); J['nodes'].append(o)
        if any(n.at): o['translation'] = [float(x) for x in n.at]
        prim = []
        for k, m in enumerate(ORDER):
            ps = [p for p in n.parts if p.mat == m and len(p.F)]
            if not ps: continue
            P, N, C, U, F = weld(ps); at = dict(POSITION=acc(P.astype('<f4'), 5126, 'VEC3', 34962, True), NORMAL=acc(N.astype('<f4'), 5126, 'VEC3', 34962), COLOR_0=acc(np.clip(C, 0, 1).astype('<f4'), 5126, 'VEC3', 34962))
            if U is not None: at['TEXCOORD_0'] = acc(U.astype('<f4'), 5126, 'VEC2', 34962)
            prim.append(dict(attributes=at, indices=acc(F.astype('<u4').reshape(-1), 5125, 'SCALAR', 34963), material=k))
        if prim: J['meshes'].append(dict(primitives=prim)); o['mesh'] = len(J['meshes']) - 1
        ks = [node(k) for k in n.kids]
        if ks: o['children'] = ks
        return i
    J['scenes'][0]['nodes'] = [node(n) for n in nodes]; J['buffers'] = [dict(byteLength=len(B))]; js = json.dumps(J, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4); B.extend(b'\0' * (-len(B) % 4))
    with open(path, 'wb') as f: f.write(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(B)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(B), 0x004E4942) + bytes(B))
