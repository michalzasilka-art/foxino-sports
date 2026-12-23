"""drops the faces of a farmhouse that no lens of the real game can ever see (their front turned away in every ride, or always behind something of the same house).
The lens places come from hu_lens.cjs (four rides), thinned to one per metre and moved a step to every side, so that a slightly other ride sees no hole either: hu_lens.json next to this file.
    blender -b --factory-startup -P hu_seen.py -- thin <raw lens.json>      writes hu_lens.json
    blender -b --factory-startup -P hu_seen.py -- [name ...]                counts and checks: rays from the raw lens places (raw file as LENS=...) must meet the same face with and without the dropped ones"""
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
STEP = [(0, 0, 0), (1.3, 0, .3), (-1.3, 0, .3), (0, 1.0, 1.1), (0, -1.0, -.5)]          # the same lens, a step aside, higher, lower


def lenses(name):
    L = json.load(open(FILE))[name]
    return [(V(l[:3]) + V(s), V(l[3:]).normalized()) for l in L for s in STEP]


def seen(b, L, cone=.30, seed=3):
    """a list with True for every face that some lens sees; cone = cosine of the half angle that counts as 'in the picture' (73 degrees: far more than a phone sideways shows)"""
    P = [tuple(p) for p in b.V]
    t = BVHTree.FromPolygons(P, b.F)
    L = list(L)
    random.Random(seed).shuffle(L)
    out, last = [], []
    for k in b.F:
        p, q, r = (b.V[i] for i in k)
        n = (q - p).cross(r - p)
        if n.length < 1e-10:
            out.append(False)
            continue
        n.normalize()
        c = (p + q + r) / 3
        S = [c] + [c + (x - c) * .82 for x in (p, q, r)] + [c + ((x + y) / 2 - c) * .85 for x, y in ((p, q), (q, r), (r, p))]
        m_ = min(7, math.ceil(max((p - q).length, (q - r).length, (r - p).length) / .22))      # (a long face can look out at one end only)
        if m_ > 2:
            S += [c + (p + (q - p) * (i / m_) + (r - p) * (j / m_) - c) * .94 for i in range(m_ + 1) for j in range(m_ + 1 - i)]
        ok = False
        for m, (e, d) in enumerate(last + L):                         # (the lens that saw the last faces first: neighbours are mostly seen by the same one)
            w = e - c
            D = w.length
            if n.dot(w) < .004 * D or -w.dot(d) < cone * D:
                continue
            for s in S:
                s = s + n * .003
                w2 = e - s
                D2 = w2.length
                h = t.ray_cast(s, w2 / D2, D2)
                if h[0] is None:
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


def area(b, k):
    p, q, r = (b.V[i] for i in k)
    return (q - p).cross(r - p).length / 2


def drop(b, name, big=.7):
    """the bag without the faces nobody sees; big faces stay (they cost nothing and keep the house closed)"""
    S = seen(b, lenses(name))
    keep = [i for i, k in enumerate(b.F) if S[i] or area(b, k) > big]
    b.F = [b.F[i] for i in keep]
    b.M = [b.M[i] for i in keep]
    use = sorted({i for k in b.F for i in k})
    at = {i: j for j, i in enumerate(use)}
    for x in 'VNC':
        A = getattr(b, x)
        assert len(A) > use[-1]
        setattr(b, x, [A[i] for i in use])
    b.F = [tuple(at[i] for i in k) for k in b.F]
    return b


if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    if a and a[0] == 'thin':
        out = {}
        for k, L in json.load(open(a[1])).items():
            G = {}
            for l in L:
                G.setdefault((round(l[0]), round(l[1]), round(l[2]), round(l[3] * 1.5), round(l[4] * 1.5)), l)
            out[k] = list(G.values())
        json.dump(out, open(FILE, 'w'), separators=(',', ':'))
        print('THIN', {k: len(L) for k, L in out.items()}, os.path.getsize(FILE))
        sys.exit()
    import time
    import hu_home
    from hu_lib import trim
    raw = json.load(open(os.environ['LENS']))
    for n in a or ['home_' + x for x in ('l1', 'l2', 'l3', 'r1', 'r2', 'r3', 'bl', 'br')]:
        b = trim(hu_home.uhome(n, 0))
        t0, n0 = time.time(), len(b.F)
        P0, F0 = [tuple(p) for p in b.V], list(b.F)
        A = BVHTree.FromPolygons(P0, F0)
        drop(b, n)
        P1 = [tuple(p) for p in b.V]
        B = BVHTree.FromPolygons(P1, b.F)
        rnd, hit, other, back = random.Random(5), 0, [], 0
        for _ in range(60000):
            l = rnd.choice(raw[n])
            e, d = V(l[:3]) + V((rnd.uniform(-.8, .8), rnd.uniform(-.6, .6), rnd.uniform(-.4, .8))), V(l[3:])
            i = rnd.randrange(len(F0))
            q = V(P0[F0[i][0]]) + (V(P0[F0[i][1]]) - V(P0[F0[i][0]])) * rnd.random() * .5 + (V(P0[F0[i][2]]) - V(P0[F0[i][0]])) * rnd.random() * .5
            w = (q - e).normalized()
            if w.dot(d) < .5 or e.length > 75:
                continue
            h, g = front(A, e, w), front(B, e, w)
            if h[0] is None:
                continue
            hit += 1
            if g[0] is None or (g[0] - h[0]).length > .012:
                other.append((tuple(round(x, 1) for x in h[0]), tuple(round(x, 1) for x in h[1]), tuple(round(x, 1) for x in e), round((g[0] - h[0]).length, 2) if g[0] else None))
        other.sort(key=lambda o: V(o[2]).length)
        print('SEEN %s %d -> %d   rays %d, other face behind it %d (%.3f%%) %s  %.0f s' % (n, n0, len(b.F), hit, len(other), 100 * len(other) / hit, other[:4], time.time() - t0), flush=True)
