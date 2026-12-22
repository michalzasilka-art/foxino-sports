"""Builds the four toy bikes: parts -> hidden faces off -> soft gradient and contact shade -> bike-<rider>.glb (plain, for QA and for tb_put.py).
blender -b --factory-startup -P tb_build.py -- <out folder> [riders]
Nodes as in the ride files (mtb_bike > frame, fork_bars > wheel_front, wheel_rear, crank > pedal_L, pedal_R), same places. The meshes hang below them:
<node>_LOD0 close, <node>_LOD1 medium; mtb_bike_LOD2 = the whole bike in one piece, far away. HeadGlow = the disc in the lamp.
The hidden-face test and the contact shade are Blender D's method (toy-jetski/tj_build.py)."""
import json, os, struct, sys
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from tb_bike import *
FLIP = np.array([-1, 1, -1.]); FB = np.array([0, .19, .203])
TREE = {'mtb_bike': (None, np.zeros(3)), 'frame': ('mtb_bike', np.zeros(3)), 'fork_bars': ('mtb_bike', FB), 'wheel_front': ('fork_bars', AF), 'wheel_rear': ('mtb_bike', AR), 'crank': ('mtb_bike', BB), 'pedal_L': ('crank', BB + [.072, 0, -PED]), 'pedal_R': ('crank', BB + [-.072, 0, PED])}


def normals(p):
    n = np.zeros_like(p.v)
    for f in p.f:
        a = p.v[list(f)]; c = np.zeros(3)
        for i in range(1, len(f) - 1): c += np.cross(a[i] - a[0], a[i + 1] - a[0])
        n[list(f)] += c
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)


bvh = lambda p: BVHTree.FromPolygons([tuple(v) for v in p.v], p.f)
LEVELS, TAG, LAMP = (0, 1, 2), {0: 'LOD0', 1: 'LOD1', 2: 'LOD2'}, True             # (tb_lite.py uses the same writer)
OPEN = ('tyre', 'rim', 'lens', 'disc', 'disc2')                                    # (not a closed body)


def inside(t, v):
    ok = 0
    for d in ((1, .013, .007), (-1, .011, .017), (.009, 1, .013), (.007, -1, .011), (.013, .009, 1), (.011, .007, -1)):
        o, d, k = Vector(v), Vector(d).normalized(), 0
        while k < 12:
            h = t.ray_cast(o, d)
            if h[0] is None: break
            k += 1; o = h[0] + d * 1e-5
        ok += k % 2
    return ok >= 4


def strip(P, depth=.0025):
    """take off faces that lie wholly inside another part of the same moving piece"""
    solid = {id(p): bvh(p) for p in P if p.name not in OPEN}; new = {}
    for p in P:
        memo = {}; keep = []; O = [(o, solid[id(o)]) for o in P if o is not p and o.node == p.node and id(o) in solid]
        def deep(o, t, key, x):
            if (id(o), key) not in memo:
                r = False
                if (x > o.v.min(0)).all() and (x < o.v.max(0)).all(): r = t.find_nearest(Vector(x))[3] > depth and inside(t, x)
                memo[(id(o), key)] = r
            return memo[(id(o), key)]
        for f in p.f:
            a = p.v[list(f)]
            if not any(all(deep(o, t, i, p.v[i]) for i in f) and all(deep(o, t, (min(f[i], f[i - 1]), max(f[i], f[i - 1])), (a[i] + a[i - 1]) / 2) for i in range(len(f))) and deep(o, t, ('c',) + tuple(f), a.mean(0)) for o, t in O): keep.append(f)
        new[id(p)] = keep
    for p in P: p.f = new[id(p)]


def contact(P, dist=.10, rays=64):
    """0..1 = how much of the sky above a point is covered by the bike itself"""
    V, F, n = [], [], 0
    for p in P: V += [tuple(v) for v in p.v]; F += [tuple(i + n for i in q) for q in p.f]; n += len(p.v)
    t = BVHTree.FromPolygons(V, F); g = np.random.default_rng(3); d = g.normal(size=(rays // 2, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); d = np.vstack([d, d * [-1, 1, 1]]); out = []
    for p in P:
        k = np.zeros(len(p.v)); used = {i for f in p.f for i in f}
        for i in used:
            m = p.n[i]; q = np.where((d @ m)[:, None] < 0, -d, d) + m * .5; q /= np.linalg.norm(q, axis=1, keepdims=True)
            for e in q:
                h = t.ray_cast(Vector(p.v[i] + m * .004), Vector(e), dist)
                if h[0] is not None: k[i] += 1 - h[3] / dist
        out.append(np.clip(k / rays * 1.5, 0, .72))
    return out


SOFT = {'tyre': .5, 'rim': .55, 'hub': .6, 'lens': 0, 'cover': .45, 'fork': .7, 'pedalL': .5, 'pedalR': .5, 'guard': .55, 'lampbody': .4}


def colour(p, k, st):
    z = p.zone; r = lin(RAMP[st['MSA'.index(z)] if z in 'MSA' else {'T': 'tyre', 'L': 'lens'}[z]]); y = p.v[:, 1]
    if p.node == 'wheel':                                                        # (it turns: light from the rim outwards, not from above)
        d = np.hypot(p.v[:, 1], p.v[:, 2]); t = np.interp(d, [0, .03, .09, .118, .15, .19], [.75, .55, .62, .5, .45, .72]) if z != 'T' else np.interp(d, [.10, .13, .165, .19], [.32, .5, .62, .86])
    else:
        t = np.clip(.5 * (y - y.min()) / max(np.ptp(y), 1e-6) + .5 * (p.n[:, 1] * .5 + .5), 0, 1)
        if z == 'S': t = .25 + .75 * t                                           # (cream stays clean)
    c = np.stack([np.interp(t, [0, .36, .72, 1], r[[2, 1, 1, 0], j]) for j in range(3)], 1); k = (k * SOFT.get(p.name if not p.name.startswith('spoke') else 'hub', 1))[:, None]
    return np.clip(np.round((c * (1 - k) + r[3] * k) * 255), 0, 255).astype(np.uint8)


def level(who, L):
    P, W = bike(who, L)
    for p in P + W: p.n = normals(p)
    for p in P:
        if p.node == 'pegs': p.node = 'frame'                                     # (Rob's foot rest never moves: part of the frame)
    if L == 2:
        F = [Part(p.name + s, p.v + a, p.f, p.zone, node='frame') for p in W for s, a in (('F', AF), ('R', AR))]; C = [colour(p, k * 0, SETS[who]) for p, k in zip(W, contact(W)) for _ in range(2)]
        for p in F: p.n = normals(p)
    strip(P); strip(W); K = contact(P); out = {}
    for p, k in zip(P, K): out.setdefault('mtb_bike' if L == 2 else p.node, []).append((p, p.v, colour(p, k, SETS[who])))
    if L == 2: out['mtb_bike'] += [(p, p.v, c) for p, c in zip(F, C)]
    else:
        w = [(p, p.v, colour(p, k, SETS[who])) for p, k in zip(W, contact(W))]; out['wheel_front'] = w; out['wheel_rear'] = w
    return out


def write(who, path):
    j = dict(asset=dict(version='2.0', generator='toy bikes (Blender A)'), scene=0, scenes=[dict(nodes=[0])], nodes=[], meshes=[], accessors=[], bufferViews=[], materials=[dict(name='M_Toy', pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=.55)), dict(name='M_ToyGlow', emissiveFactor=[1, .9, .6], pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=1))])
    blob = bytearray(); ids = {}; info = {}; seen = {}
    def acc(a, comp, typ, norm=False, target=34962, mm=False, stride=None, count=None):
        while len(blob) % 4: blob.append(0)
        v = dict(buffer=0, byteOffset=len(blob), byteLength=a.nbytes, target=target); blob.extend(a.tobytes())
        if stride: v['byteStride'] = stride
        j['bufferViews'].append(v); d = dict(bufferView=len(j['bufferViews']) - 1, componentType=comp, count=count or len(a), type=typ)
        if norm: d['normalized'] = True
        if mm: d['min'], d['max'] = a.min(0).tolist(), a.max(0).tolist()
        j['accessors'].append(d); return len(j['accessors']) - 1
    def node(name, par, T, mesh=None):
        d = dict(name=name)
        if np.abs(T).max() > 1e-9: d['translation'] = [round(float(x), 6) for x in T * FLIP]
        if mesh is not None: d['mesh'] = mesh
        j['nodes'].append(d); i = len(j['nodes']) - 1
        if par is not None: j['nodes'][par].setdefault('children', []).append(i)
        return i
    def mesh(name, it, piv, mat=0):
        key = tuple(id(p) for p, _, _ in it)
        if key in seen: return seen[key]
        X, Nn, C, I, n = [], [], [], [], 0
        for p, v, c in it:
            if not p.f: continue
            u = np.unique(np.concatenate([np.array(f) for f in p.f])); m = -np.ones(len(v), int); m[u] = np.arange(len(u)) + n; X.append((v[u] - piv) * FLIP); Nn.append(p.n[u] * FLIP); C.append(c[u]); n += len(u)
            for f in p.f:
                V = v[list(f)]; a, b = (np.linalg.norm(V[1] - V[3]), np.linalg.norm(V[0] - V[2])) if len(f) == 4 else (1, 0); I += [m[list(t)] for t in ([(f[1], f[2], f[3]), (f[1], f[3], f[0])] if len(f) == 4 and (a < b - 1e-9 or abs(a - b) <= 1e-9 and V[:, 0].mean() < 0) else [(f[0], f[i], f[i + 1]) for i in range(1, len(f) - 1)])]
        X = np.vstack(X).astype('<f4'); I = np.array(I); t = X[I]; I = I[np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) > 1e-9]; q = np.zeros((len(X), 4), 'i1'); q[:, :3] = np.round(np.vstack(Nn) * 127); c = np.hstack([np.vstack(C), np.full((len(X), 1), 255, np.uint8)])
        j['meshes'].append(dict(name=name, primitives=[dict(attributes=dict(POSITION=acc(X, 5126, 'VEC3', mm=True), NORMAL=acc(q, 5120, 'VEC3', True, stride=4), COLOR_0=acc(c, 5121, 'VEC4', True)), indices=acc(I.astype('<u2').ravel(), 5123, 'SCALAR', target=34963), material=mat)]))
        seen[key] = len(j['meshes']) - 1; info[name] = (len(I), len(X)); return seen[key]
    for n, (par, at) in TREE.items(): ids[n] = node(n, ids.get(par), at - (TREE[par][1] if par else 0))
    for L in LEVELS:
        for n, it in level(who, L).items():
            piv = np.zeros(3) if n in ('wheel_front', 'wheel_rear') else TREE[n][1]; nm = f'{n}_{TAG[L]}'; m = mesh(nm, it, piv); node(nm, ids[n], np.zeros(3), m); info[nm] = info.get(nm) or info['wheel_front_' + TAG[L]]
    if LAMP: lens = [p for p in fork_bars(who, 0) if p.name == 'lens'][0]; ax = np.array([0, -.12, 1]); ax /= np.linalg.norm(ax); g = lens.v + ax * .002; lens.v = g; lens.n = normals(lens)
    if LAMP: node('HeadGlow', ids['fork_bars'], np.zeros(3), mesh('HeadGlow', [(lens, lens.v, np.full((len(g), 3), 255, np.uint8))], FB, 1))
    while len(blob) % 4: blob.append(0)
    j['buffers'] = [dict(byteLength=len(blob))]; js = json.dumps(j, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4)
    open(path, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(blob)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(blob), 0x004E4942) + bytes(blob)); return info


if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]
    for who in a[1].split() if len(a) > 1 else GRIP:
        info = write(who, f'{a[0]}/bike-{who}.glb'); print('BIKE', who, os.path.getsize(f'{a[0]}/bike-{who}.glb'), {L: sum(v[0] for k, v in info.items() if k.endswith(f'LOD{L}')) for L in range(3)}, {k: v for k, v in info.items()}, flush=True)
