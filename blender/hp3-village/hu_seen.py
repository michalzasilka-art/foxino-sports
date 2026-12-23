"""drops the faces of the fine models that no lens of the real game can ever see: their front turned away in every ride, or always behind something of the same piece.
The lens places come from hu_lens.cjs (four rides: right and wrong answers, upright and sideways), thinned, and each one also a random step beside its place, so that a slightly other ride sees no hole either: hu_lens.json next to this file.
    blender -b --factory-startup -P hu_seen.py -- thin <raw lens.json>      writes hu_lens.json
    LENS=<raw lens.json> blender -b --factory-startup -P hu_seen.py -- [name ...]      checks: rays from the raw lens places must meet the same front with and without the dropped faces"""
import json
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
from mathutils import Vector as V  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

FILE = os.path.join(HERE, 'hu_lens.json')
HAVE = set(json.load(open(FILE))) if os.path.exists(FILE) else set()
FAR = 62            # (the fine model is there up to 30 to 40 m from the lens to its middle, nothing of it is further away than this)


def lenses(name):
    L, rnd = json.load(open(FILE))[name], random.Random(8)
    return [(V(l[:3]), V(l[3:]).normalized()) for l in L] + [(V(l[:3]) + V((rnd.uniform(-1.3, 1.3), rnd.uniform(-1, 1), rnd.uniform(-.5, 1.2))), V(l[3:]).normalized()) for l in L]


def seen(P, F, L, cone=.30, seed=3):
    """a list with True for every face that some lens sees; cone = cosine of the half angle that counts as 'in the picture' (73 degrees: far more than a phone sideways shows)"""
    P = [V(p) for p in P]
    t = BVHTree.FromPolygons([tuple(p) for p in P], F)
    L = list(L)
    random.Random(seed).shuffle(L)
    out, last = [], []
    for k in F:
        p, q, r = (P[i] for i in k)
        n = (q - p).cross(r - p)
        if n.length < 1e-10:
            out.append(False)
            continue
        n.normalize()
        c = (p + q + r) / 3
        m_ = max(1, min(6, math.ceil(max((p - q).length, (q - r).length, (r - p).length) / .24)))      # (a long face can look out at one end only)
        S = [c] + [c + (p + (q - p) * (i / m_) + (r - p) * (j / m_) - c) * .90 for i in range(m_ + 1) for j in range(m_ + 1 - i)]
        ok = False
        for e, d in last + L:                         # (the lens that saw the last faces first: neighbours are mostly seen by the same one)
            w = e - c
            D = w.length
            if n.dot(w) < .003 * D or -w.dot(d) < cone * D:
                continue
            for s in S:
                s = s + n * .003
                w2 = e - s
                D2 = w2.length
                if t.ray_cast(s, w2 / D2, D2)[0] is None:
                    ok = True
                    break
            if ok:
                last = ([(e, d)] + [x for x in last if x[0] is not e])[:6]
                break
        out.append(ok)
    return out


def front(t, e, w):
    """the first face that shows its front to this lens (the game draws no backs)"""
    e = e.copy()
    for _ in range(60):
        h = t.ray_cast(e, w)
        if h[0] is None or h[1].dot(w) < 0:
            return h
        e = h[0] + w * .0005
    return (None, None, None, None)


def area(P, k):
    p, q, r = (V(P[i]) for i in k)
    return (q - p).cross(r - p).length / 2


def keep(P, F, name, big=.7):
    """the numbers of the faces that stay; big faces always stay (they cost nothing and keep the piece closed)"""
    S = seen(P, F, lenses(name))
    return [i for i, k in enumerate(F) if S[i] or area(P, k) > big]


def drop(b, name):
    """a Bag without the faces nobody sees"""
    K = keep(b.V, b.F, name)
    n0, b.F, b.M = len(b.F), [b.F[i] for i in K], [b.M[i] for i in K]
    print('SEEN', name, n0, '->', len(K), flush=True)
    return b


def drop_mesh(mesh, name):
    """the same for [(material, [P, N, K, I]) ..] in the axes of the game (y up)"""
    import numpy as np
    P, F, at = [], [], []
    for _, q in mesh:
        o = len(P)
        P += [(x, -z, y) for x, y, z in q[0].tolist()]
        F += [tuple(o + i for i in k) for k in q[3].tolist()]
        at.append(len(F))
    K = set(keep(P, F, name))
    out, a = [], 0
    for (m, q), e in zip(mesh, at):
        I = q[3][[i - a for i in range(a, e) if i in K]]
        a = e
        if len(I):
            use, inv = np.unique(I, return_inverse=True)
            out.append((m, [q[0][use], q[1][use], q[2][use], inv.reshape(I.shape)]))
    print('SEEN', name, len(F), '->', len(K), flush=True)
    return out


def check(P0, F0, K, raw, name, n=60000):
    """rays from the raw lens places: how many meet another front (or none) without the dropped faces"""
    A, B = BVHTree.FromPolygons([tuple(p) for p in P0], F0), BVHTree.FromPolygons([tuple(p) for p in P0], [F0[i] for i in K])
    rnd, hit, other, raw = random.Random(5), 0, [], [l for l in raw if V(l[:3]).length < FAR - 8]
    for _ in range(n):
        l, k = rnd.choice(raw), F0[rnd.randrange(len(F0))]
        e, d = V(l[:3]) + V((rnd.uniform(-.8, .8), rnd.uniform(-.6, .6), rnd.uniform(-.4, .8))), V(l[3:])
        p = V(P0[k[0]])
        q = p + (V(P0[k[1]]) - p) * rnd.random() * .5 + (V(P0[k[2]]) - p) * rnd.random() * .5
        w = (q - e).normalized()
        if w.dot(d) < .5:
            continue
        h, g = front(A, e, w), front(B, e, w)
        if h[0] is None:
            continue
        hit += 1
        if g[0] is None or (g[0] - h[0]).length > .012:
            other.append((round((h[0] - e).length), tuple(round(x, 1) for x in h[0]), tuple(round(x, 1) for x in h[1]), round((g[0] - h[0]).length, 2) if g[0] else None))
    other.sort()
    print('CHECK %-8s %d -> %d   rays %d, another front behind it %d (%.3f%%), nothing behind it %d   %s' % (name, len(F0), len(K), hit, len(other), 100 * len(other) / hit, sum(o[3] is None for o in other), other[:3]), flush=True)


if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    if a and a[0] == 'thin':
        out = {}
        for k, L in json.load(open(a[1])).items():
            G = {}
            for l in L:
                if V(l[:3]).length < FAR:
                    G.setdefault((round(l[0] / 1.5), round(l[1] / 1.5), round(l[2] / 1.2), round(l[3]), round(l[4])), l)
            out[k] = list(G.values())
        json.dump(out, open(FILE, 'w'), separators=(',', ':'))
        print('THIN', {k: len(L) for k, L in out.items()}, os.path.getsize(FILE))
        sys.exit()
    import hu_church
    import hu_home
    import hu_house
    from hu_lib import trim
    raw = json.load(open(os.environ['LENS']))
    for n in a or [k for k in raw if k[:3] != 'st_']:
        b = trim(hu_home.uhome(n, 0) if n[:4] == 'home' else hu_house.uhouse(n) if n[:5] == 'house' else getattr(hu_church, 'u' + n)() if n in ('church', 'steps') else __import__('hu_trunk').utrunk())
        check(b.V, b.F, keep(b.V, b.F, n), raw[n], n)
