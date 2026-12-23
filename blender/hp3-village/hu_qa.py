"""blender-asset-qa on the whole fine models, before hu_seen.py takes the hidden faces away (after that every open back would be told as a fault).
    blender -b --factory-startup -P hu_qa.py -- <group | small> ...        prints per piece the errors, and for faces in one plane where they are, how big and whether their colours differ (only then it flickers)"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.expanduser('~/.claude/skills/blender-asset-qa/scripts')]
sys.dont_write_bytecode = True
import qa_check  # noqa: E402
import hu_build as B  # noqa: E402
import hu_lib as L  # noqa: E402
from mathutils import Vector as V  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402


def planes(P, F, C):
    out, bv = {}, BVHTree.FromPolygons([tuple(p) for p in P], F, epsilon=0.0)
    nn = [(P[f[1]] - P[f[0]]).cross(P[f[2]] - P[f[0]]).normalized() for f in F]
    for i, f in enumerate(F):
        cen = (P[f[0]] + P[f[1]] + P[f[2]]) / 3
        for p in (cen, *(cen.lerp(P[k], .6) for k in f)):
            for _, _, j, _ in bv.find_nearest_range(p, .0008):
                if j != i and nn[i].dot(nn[j]) > .999 and not {tuple(round(x, 4) for x in P[k]) for k in f} & {tuple(round(x, 4) for x in P[k]) for k in F[j]} and qa_check._point_in_tri(p - nn[j] * nn[j].dot(p - P[F[j][0]]), *(P[k] for k in F[j]), nn[j]):
                    ca, cb = (sum((V(tuple(C[k])[:3]) for k in q), V()) / 3 for q in (f, F[j]))
                    out[tuple(round(x, 1) for x in p) + tuple(round(x, 1) for x in nn[i])] = (round((ca - cb).length, 2), round(((P[f[1]] - P[f[0]]).cross(P[f[2]] - P[f[0]])).length / 2, 3))
    return out


def look(b, nm):
    if len(b.F) < 1 or os.environ.get('ONLY', '') not in nm:
        return
    o = L.to_object(b, nm)
    r = qa_check.run(objects=[o.name], profile='game', eps=.0008, tol=.09, uv=False)
    e = [str(x)[:230] for x in r['errors'] if 'no UV map' not in str(x)]
    print('QA', nm, 'tris', len(b.F), 'OK' if not e else e, flush=True)
    if any('z-fight' in x for x in e):
        A = planes([V(p) for p in b.V], [tuple(f) for f in b.F], b.C)
        D = [(k, v) for k, v in A.items() if v[0] > .05]
        print('   PLANES same colour (nobody sees it): %d   other colour (place, normal): (colour apart, size): %d' % (len(A) - len(D), len(D)), D[:12])


for g in sys.argv[sys.argv.index('--') + 1:]:                          # (ONLY=part of a name)
    L.clear()
    if g == 'small':
        import hu_small as S
        for ci, (s0, s1, P) in enumerate(S.PLAN['STREET']):
            for i, (kind, sd, s, *a) in enumerate(P):
                o, f = dict(S.PLAN['MORE'].get((kind, s), {})), S.NEW[kind]
                if 'seed' in f.__code__.co_varnames[:f.__code__.co_argcount]:
                    o['seed'] = 11 * ci + i + 3
                mid = (s0 + s1) / 2
                look(L.trim(f(mid, s, *a, **o) if kind in ('string', 'masts') else f(S.Side(mid, sd or 1), s, *a, **o)), 'st_%d_%s_%s' % (ci + 1, kind, s))
        continue
    for n, d in B.GROUPS[g]().items():
        if isinstance(d['levels'][0], L.Bag):
            look(L.trim(d['levels'][0]), n)
        else:                                                              # a tree of nodes (the train): every part, and all together
            import hk_train
            b = L.Bag()
            for x, M in hk_train.flatten(d['levels'][0]):
                b.add(x, M)
            look(L.trim(b), n)
