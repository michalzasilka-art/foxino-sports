"""Halfpipe ULTRA, the arena's finer pieces (Blender H, 23 Dec 2026): building blocks on top of kit_lib.py.
Directions as there: (d, a, h) = metres to his right, metres ahead, metres up; everything is built for the RIGHT side and mirrored for the left one.
Real round edges, soft snow with a rolled edge, icicles, lamps, bolts. Every point has its exact normal; the creases are painted dark by rays (paint)."""
import json
import random

from kit_lib import *

T.RAMPS.update({
    'white': ('#FFFFFF', '#EDF3FF', '#B7C6F0', '#7C8CCB'),         # fresh snow on things
    'ice': ('#F6FCFF', '#C2E3FB', '#86B0E8', '#5672C0'),
    'seat': ('#97A8F4', '#5E72D6', '#404DA6', '#262D70'),
    'pad': ('#5D70CC', '#36469C', '#273374', '#181E50'),           # the cushions of the boards
    'pad2': ('#7488DC', '#4659B4', '#303E88', '#1D245C'),
    'mark': ('#A9B8FF', '#7D90EE', '#5563BC', '#343E86'),          # the relief on them
    'sun': ('#FFE79A', '#FFC23E', '#D9803C', '#8A4A50'),
    'tar': ('#5A6286', '#3A4166', '#272C4E', '#171A36'),
    'zinc': ('#DCE4F6', '#A3AECB', '#6B76A2', '#3E4574'),          # bright pipes
    'woodk': ('#F0C48E', '#C08A58', '#8A5650', '#52344C'),
    'teal': ('#6FE0D0', '#22A096', '#166F72', '#174650'),          # cloth, as the people wear it
    'plum': ('#BE96FF', '#7E4EE2', '#5733AA', '#362171'),
})
T.LAB = {k: [T.oklab(T.s2l(T.hexrgb(h))) for h in v] for k, v in T.RAMPS.items()}
tau, pi = math.tau, math.pi
U3 = V3((0, 0, 1))


def lit(ramp, a=.40, up=.36, grad=None, ao=1.0):
    """painted by where a face looks: a = the middle tone, up = how much lighter from above; grad (z0, z1, k) = k lighter from z0 to z1. Creases stay dark"""
    def f(p, n, _, dark):
        h = a + up * n.z + (grad[2] * clamp((p.z - grad[0]) / (grad[1] - grad[0])) if grad else 0)
        return ramp, clamp(h), clamp(dark * ao)
    return f


def tone(g, ramp, a=.40, up=.36, grad=None, ao=1.0):
    return g.look(ramp, ao=1 if ao else 0, fn=lit(ramp, a, up, grad, ao))


def skin(rows, closed=False, out=None):
    """rows of points -> one smooth sheet; out = fn(point) -> a direction its normals must roughly look to"""
    P = np.array([[tuple(p) for p in r] for r in rows], float)
    du = np.gradient(P, axis=0) if len(P) > 2 else np.repeat((P[1] - P[0])[None], 2, 0)
    if closed:
        dv = np.roll(P, -1, 1) - np.roll(P, 1, 1)
    else:
        dv = np.gradient(P, axis=1)
    N = np.cross(du, dv)
    ln = np.linalg.norm(N, axis=2, keepdims=True)
    bad = ln[..., 0] < 1e-9
    N = N / np.maximum(ln, 1e-9)
    if out:
        s = sum(float(np.dot(N[i, j], out(P[i, j]))) for i in range(P.shape[0]) for j in range(P.shape[1]) if not bad[i, j])
        N *= 1 if s >= 0 else -1
    g = Geo()
    ids = [[g.v(P[i, j], N[i, j] if not bad[i, j] else (0, 0, 1)) for j in range(P.shape[1])] for i in range(P.shape[0])]
    for A, B in zip(ids, ids[1:]):
        g.strip(A, B, closed)
    return g


def bar(path, r, n=8, ramp='zinc', a=.42, up=.40, dome=True, ao=.8):
    """a round pipe along points, its ends closed with a low dome"""
    return tone(tube([V3(p) for p in path], r, n, dome=dome), ramp, a, up, ao=ao)


def box(sx, sy, sz, at, r=.03, seg=1, ramp='zinc', a=.40, up=.36, skip='', ao=1.0, rot=(0, 0, 0), taper=1.0, grad=None):
    """a rounded box; at = the middle of its bottom"""
    return tone(rbox(sx, sy, sz, r, seg=seg, skip=skip, taper=taper).move(at, rot), ramp, a, up, grad, ao)


def disc(c, axis, r, h, n=10, ramp='zinc', a=.42, up=.36, dome=.0, ao=.6, under=False):
    """a low round piece (a sleeve, a base plate, a bolt's head) from c along axis; dome = how far its top is pushed out"""
    g = lathe(([(0, 0)] if under else []) + [(r, 0), (r, h * .72), (r * .82, h), (0, h * (1 + dome))], n)
    R = X.frame(V3(axis), (0, 0, 1) if abs(V3(axis).normalized().z) < .9 else (0, 1, 0))
    return tone(X.aim(g, V3(c), R), ramp, a, up, ao=ao)


def collar(c, axis, r, w, n=10, ramp='iron2', a=.40, ao=.6, on=None):
    """a sleeve round a pipe; on = the pipe's radius, if the sleeve is much thicker"""
    e = on * .96 if on else r * .84
    ax = V3(axis).normalized()
    g = lathe([(e, -w / 2), (r, -w * .36), (r, w * .36), (e, w / 2)], n)
    return tone(X.aim(g, V3(c), X.frame(ax, (0, 0, 1) if abs(ax.z) < .9 else (0, 1, 0))), ramp, a, .36, ao=ao)


def snow(A, B, w, t, seed=0, step=.26, prof=7, over=.05, droop=.0, ends=.34, side=None, under=False):
    """snow that lies along an edge from A to B: w wide, t thick, uneven, soft over both sides, thin at the ends. droop = it hangs further down on its first side"""
    A, B = V3(A), V3(B)
    Ln = (B - A).length
    n = max(4, round(Ln / step))
    e = (B - A) / Ln
    s = V3(side) if side else e.cross(U3).normalized()
    r = random.Random(1000 + seed)
    f = [r.uniform(.66, 1.22) for _ in range(n + 1)]
    f = [(f[max(0, i - 1)] + 2 * f[i] + f[min(n, i + 1)]) / 4 for i in range(n + 1)]
    g_ = [r.uniform(-1, 1) for _ in range(n + 1)]
    PR = {7: [(-.50, -1, 0), (-.56, 0, .30), (-.36, 0, .84), (0, 0, 1), (.36, 0, .84), (.56, 0, .30), (.50, -1, 0)], 5: [(-.52, -1, 0), (-.40, 0, .72), (0, 0, 1), (.40, 0, .72), (.52, -1, 0)], 3: [(-.52, -1, 0), (0, 0, 1), (.52, -1, 0)]}[prof]
    rows = []
    for i in range(n + 1):
        u = i / n
        k = math.sin(pi / 2 * clamp(min(u, 1 - u) * Ln / ends)) ** .6 if 0 < i < n else .0
        ww, tt = w * (.45 + .55 * k) * (1 + .10 * g_[i]), t * f[i] * k
        c = A.lerp(B, u) - U3 * (0 if 0 < i < n else .025)        # (its ends go into what it lies on)
        if not 0 < i < n:
            rows.append([c + s * ww * (-.5 + j / (len(PR) - 1)) for j in range(len(PR))])
            continue
        rows.append([c + s * x * ww + U3 * (z * tt + o * over * k * (1 + (droop * (1 + .5 * g_[i]) if x < 0 else 0))) for x, o, z in PR])
    q = skin(rows, out=lambda p: (0, 0, 1))
    if under:                                                      # seen from below too: its underside
        q.add(skin([[r_[0], r_[-1]] for r_ in rows], out=lambda p: (0, 0, -1)))
    return q.look('white', ao=1, fn=lambda p, m, _, d: ('white', clamp(.50 + .46 * m.z), .5 * d))


def icicle(p, L_, r, n=5):
    p = V3(p)
    g = lathe([(0, -L_), (r * .45, -L_ * .55), (r, 0)], n).move(p)
    return g.look('ice', ao=0, fn=lambda q, m, _, d: ('ice', clamp(.45 + .5 * (p.z - q.z) / L_), 0))


def bulb(p, r, n=6):
    """a lamp for the glow part"""
    return lathe([(0, -r), (r * .84, -r * .5), (r * .84, r * .45), (r * .4, r)], n).move(p)


def lights(lp, g, col):
    """adds g to the lamps in one colour (or fn(point, normal))"""
    f = col if callable(col) else (lambda p, n, c=L(col): c)
    n0 = len(lp.V)
    lp.V += g.V; lp.N += g.N; lp.F += [tuple(i + n0 for i in t) for t in g.F]; lp.mat += ['M_ToyGlow'] * len(g.F); lp.M += [None] * len(g.V)
    lp.paint_glow = getattr(lp, 'paint_glow', []) + [f(p, m) for p, m in zip(g.V, g.N)]
    return lp


def flat(P, n, ramp, h, ao=0.0):
    """a flat shape from its corners, looking along n"""
    q = Geo()
    q.poly([q.v(p, n) for p in P])
    return q.look(ramp, ao=1 if ao else 0, fn=lambda p, m, _, d: (ramp, h(p) if callable(h) else h, clamp(d * ao)))


def bent(P, ramp, h, n=None, t=0.0):
    """a thin cloth or sheet seen from both sides: rows of points"""
    g = Geo()
    for s in (1, -1):
        q = skin(P)
        if s < 0:
            q.N = [-m for m in q.N]
            q.F = [f[::-1] for f in q.F]
        if t:                                                      # t = half its thickness
            q.V = [v + m * t for v, m in zip(q.V, q.N)]
        q.look(ramp, ao=0, fn=lambda p, m, _, d: (ramp, clamp(h + .25 * m.z), 0))
        g.add(q)
    return g


def mirror(o, name):
    """the same piece for the other side (Blender's x turned round)"""
    me = o.data
    V = [(-v.co.x, v.co.y, v.co.z) for v in me.vertices]
    N = [(0, 0, 0)] * len(V)
    for l, c in zip(me.loops, me.corner_normals):
        N[l.vertex_index] = (-c.vector.x, c.vector.y, c.vector.z)
    F = [tuple(p.vertices)[::-1] for p in me.polygons]
    C = np.zeros(len(V) * 4, 'f4')
    me.color_attributes[0].data.foreach_get('color', C)
    return mesh(name, V, N, F, C.reshape(-1, 4)[:, :3], mats=[m.name for m in me.materials], fm=[p.material_index for p in me.polygons])


def piece(name, g, lp=None, reach=.55):
    """painted with dark creases -> an object (with lamps: two materials)"""
    return pair(name, g, lp, reach=reach)


def arrays(o):
    """an object -> its points, normals, faces, colours, picture places, material names, material of each face (one normal and one place for each point, as kit_lib.mesh writes them)"""
    me = o.data
    n = len(me.vertices)
    V, N, U, C = np.zeros(n * 3, 'f4'), np.zeros((n, 3), 'f4'), np.zeros((n, 2), 'f4'), np.zeros(n * 4, 'f4')
    me.vertices.foreach_get('co', V)
    li = np.array([l.vertex_index for l in me.loops])
    N[li] = np.array([c.vector[:] for c in me.corner_normals], 'f4')
    if me.uv_layers:
        uv = np.zeros(len(li) * 2, 'f4')
        me.uv_layers[0].data.foreach_get('uv', uv)
        U[li] = uv.reshape(-1, 2)
    me.color_attributes[0].data.foreach_get('color', C)
    return V.reshape(-1, 3), N, [tuple(p.vertices) for p in me.polygons], C.reshape(-1, 4)[:, :3], U, [m.name for m in me.materials], [p.material_index for p in me.polygons]


def merge(name, objs):
    """several objects -> one with their materials (the pipe's snow with its picture and the things that stand on it)"""
    V, N, F, C, U, M, names = [], [], [], [], [], [], []
    k = 0
    for o in objs:
        v, n, f, c, u, m, fm = arrays(o)
        V.append(v), N.append(n), C.append(c), U.append(u)
        F += [tuple(i + k for i in t) for t in f]
        for x in m:
            if x not in names:
                names.append(x)
        M += [names.index(m[i]) for i in fm]
        k += len(v)
    for o in objs:
        bpy.data.objects.remove(o)
    return mesh(name, np.concatenate(V), np.concatenate(N), F, np.concatenate(C), np.concatenate(U), mats=names, fm=M)
