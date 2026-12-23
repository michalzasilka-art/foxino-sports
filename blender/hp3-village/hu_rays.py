"""quick look for wrong faces straight from the scripts (no file needed): rays from where a lens can be; the first thing they meet must show its front.
    blender -b --factory-startup -P hu_rays.py -- [part of a name ...]        prints per piece: triangles, rays that met a back (share, and where most of them are), corners whose normal looks away from their face"""
import importlib
import math
import os
import random
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
os.environ.setdefault('COURSE', os.path.join(HERE, '..', '..', 'sports', 'snow', 'models', 'hp3', 'course.json'))
from mathutils import Vector as V  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

want = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []


def bags():
    import hu_home, hu_things, hu_forest, hu_house, hu_church, hu_trunk, hu_train, hk_train, hk_lib  # noqa: E401
    L = [('home_' + n, lambda n=n: hu_home.uhome('home_' + n, 0), .02) for n in ('l1', 'l2', 'l3', 'r1', 'r2', 'r3', 'bl', 'br')]
    L += [('lantern', hu_things.ulantern, 0), ('sledge', hu_things.usledge, 0)]
    L += [(n, lambda n=n: hu_forest.pieces()[n]['levels'][0], .0) for n in ('spruce', 'spruce_b', 'spruce_d', 'spruce_e', 'spruce_c')]
    L += [(n, lambda n=n: hu_house.uhouse(n).turned() if False else hu_house.pieces()[n]['levels'][0], .1) for n in ('house-a', 'house-b', 'house-c')]
    L += [('steps', lambda: hu_church.pieces()['steps']['levels'][0], .1), ('church', lambda: hu_church.pieces()['church']['levels'][0], .1), ('trunk', hu_trunk.utrunk, -.2), ('railway', hu_train.urailway, .1), ('railway old', lambda: hu_train.orailway(0), .1)]

    def tr():
        b = hk_lib.Bag()
        for x, M in hk_train.flatten(hu_train.utrain()[0]):
            b.add(x, M)
        return b
    L.append(('train', tr, .0))
    import hu_small as S
    for ci, (s0, s1, P) in enumerate(S.PLAN['STREET']):
        for i, (kind, sd, s, *a) in enumerate(P):
            o = dict(S.PLAN['MORE'].get((kind, s), {}))
            f = S.NEW[kind]
            if 'seed' in f.__code__.co_varnames[:f.__code__.co_argcount]:
                o['seed'] = 11 * ci + i + 3
            mid = (s0 + s1) / 2
            L.append(('st_%d %s %s' % (ci + 1, kind, s), lambda f=f, kind=kind, mid=mid, sd=sd, s=s, a=a, o=o: f(mid, s, *a, **o) if kind in ('string', 'masts') else f(S.Side(mid, sd or 1), s, *a, **o), .0))
    return L


from hu_lib import trim  # noqa: E402
for name, f, low in bags():
    if want and not any(w in name for w in want):
        continue
    b = trim(f())
    P, F = [tuple(p) for p in b.V], b.F
    t = BVHTree.FromPolygons(P, F)
    wrong = flat = 0
    ar = []
    for k in F:
        p, q, r = (b.V[i] for i in k)
        n = (q - p).cross(r - p)
        ar.append(n.length)
        if n.length < 1e-8:
            flat += 1
            continue
        n.normalize()
        wrong += sum(n.dot(b.N[i]) < -.05 for i in k)
    lo, hi = V([min(p[i] for p in P) for i in range(3)]), V([max(p[i] for p in P) for i in range(3)])
    c, R = (lo + hi) / 2, (hi - lo).length / 2
    rnd, back, seen, at = random.Random(2), 0, 0, Counter()
    ex = Counter()
    for _ in range(9000):
        i = rnd.choices(range(len(F)), k=1)[0]
        p = sum((b.V[j] for j in F[i]), V()) / 3
        a, e = rnd.uniform(0, math.tau), rnd.uniform(low, 1.1)
        d = V((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)))
        if name[:3] == 'st_' or name[:7] == 'railway':                        # the lens rides on the way (st_) or flies over the line: from there and from nowhere else
            e_ = V((rnd.uniform(-3.4, 3.4), p.y + rnd.uniform(2, 26), rnd.uniform(1, 5))) if name[:7] != 'railway' else V((rnd.uniform(-5, 5), rnd.uniform(5, 45), rnd.uniform(3, 15)))
            d = (e_ - p).normalized()
            h = t.ray_cast(e_, -d)
        else:
            h = t.ray_cast(p + d * (2 * R + 2), -d)
        if h[0] is None:
            continue
        seen += 1
        q, r_, s_ = (b.V[j] for j in F[h[2]])
        if (r_ - q).cross(s_ - q).dot(-d) > 0:
            back += 1
            at[tuple(round(x * 2) / 2 for x in h[0])] += 1
            i_ = F[h[2]]
            ex[(tuple(round(x, 1) for x in (r_ - q).cross(s_ - q).normalized()), b.M[h[2]], tuple(round(x, 1) for x in h[0]))] += 1
    print('RAYS %-26s tris %6d back %5.2f%% wrong normals %d flat %d  %s' % (name, len(F), 100 * back / max(1, seen), wrong, flat, at.most_common(4) if back > seen * .004 else ''), flush=True)
    if os.environ.get('WHY'):
        print('   WHY', ex.most_common(14))
