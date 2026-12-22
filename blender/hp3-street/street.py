"""blender -b --factory-startup -P street.py -- <out folder>     builds hp3-small.glb: the small things beside the village street, one node per chunk (st_1 .. st_7) and a light sister st_n_LOD1"""
import inspect
import json
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import st_parts as B  # noqa: E402
from st_lib import THING, SNOW, GLOW, M, Side, Straight, check, tris, stone, write, C  # noqa: E402

# chunk: from s, to s, [(piece, side, places ..)]. e = metres from the edge of the run. -1 = his left, 1 = his right
STREET = [
    (586, 605.9, [('cross_fence', -1, 594.6, 599.2, 1.0), ('woodpile', -1, 599.9, 602.9, 1.25), ('wall', 1, 587, 597.5, .82), ('barrel', 1, 599.3, 1.0), ('trough', 1, 601.6, .95), ('gate', 0, 605, .95, .95)]),
    (606, 622, [('rack', -1, 607, 612.6, 1.2), ('stadel', -1, 615.4, 618.8, 1.35), ('cross_fence', 1, 607, 611.6, 1.0), ('stadel', 1, 612.6, 615.6, 1.3), ('rack', 1, 616.6, 621.2, 1.2),
                ('masts', 0, 613.4, 1.0), ('masts', 0, 620.6, 1.0)]),
    (683, 700, [('wall', -1, 684, 697.6, .82), ('bank', 1, 684, 691.5, .58), ('plank_fence', 1, 692.6, 698.4, .95)]),
    (700, 718, [('barrel', -1, 699.6, 1.5), ('ladder', -1, 701.0, 2.45, 3.55, 3.4), ('woodpile', -1, 704.2, 707.0, 1.45), ('plank_fence', -1, 708.4, 717.0, .95), ('stadel', -1, 709.6, 712.8, 2.2),
                ('barrel', 1, 700.4, 1.25), ('barrel', 1, 701.15, 1.4), ('woodpile', 1, 702.4, 705.2, 1.02), ('wall', 1, 707, 716.5, .82), ('woodpile', 1, 710.6, 713.8, 2.5), ('string', 0, 701.5), ('string', 0, 708)]),
    (757, 778, [('cross_fence', -1, 758.5, 772.5, 1.0), ('wall', 1, 758.5, 764.2, .82), ('bank', 1, 765.2, 773.2, .58), ('cross_fence', 1, 775, 784.8, 1.0), ('string', 0, 770.6)]),
    (778, 798, [('bank', -1, 774.8, 783.2, .58), ('wall', -1, 784.6, 788.6, .82), ('woodpile', -1, 792.6, 795.2, 1.1), ('trough', -1, 800.4, 1.0),
                ('woodpile', 1, 778.6, 781.2, 1.9), ('barrel', 1, 786.2, 1.1), ('barrel', 1, 786.95, 1.25), ('skis', 1, 788.4, 1.2), ('stadel', 1, 793.6, 796.8, 1.2), ('bank', 1, 797.6, 803, .58), ('string', 0, 783), ('gate', 0, 791.2, .95, .95)]),
    (841, 860, [('plank_fence', -1, 842.6, 846.4, .95), ('bank', -1, 847.2, 854.2, .58), ('wall', -1, 859.6, 866.6, .82), ('cross_fence', 1, 842.6, 853.4, 1.0), ('bank', 1, 855.2, 860.6, .58)]),
    (860, 878, [('stadel', -1, 871.6, 874.8, 1.25), ('bank', 1, 861.4, 866.4, .58), ('woodpile', 1, 867.4, 870.2, 1.2), ('rack', 1, 871.8, 875.7, 1.2), ('string', 0, 862), ('masts', 0, 870.8, 1.0)]),
]
MORE = {('string', 701.5): dict(da=-6.6, db=5.3, ya=6.2, yb=6.4, n=4), ('string', 708): dict(da=-6.6, db=5.3, ya=6.4, yb=6.3, n=4, skew=1.2), ('string', 770.6): dict(da=-8.1, db=6.5, ya=6.15, yb=6.25, n=5, sag=.45), ('string', 783): dict(da=-7.4, db=6.3, ya=6.25, yb=6.0, n=5, sag=.42), ('stadel', 615.4): dict(h=2.4),
        ('string', 862): dict(da=-6.7, db=8.2, ya=6.3, yb=6.7, n=5, skew=-3, sag=.7),
        ('wall', 684): dict(h=.95), ('stadel', 612.6): dict(h=2.2), ('stadel', 709.6): dict(h=1.5, rise=.45, depth=1.9), ('stadel', 793.6): dict(h=1.55, rise=.5, depth=2), ('stadel', 871.6): dict(h=2.1),
        ('plank_fence', 708.4): dict(h=1.25), ('woodpile', 710.6): dict(h=1.45), ('woodpile', 792.6): dict(h=1.35), ('woodpile', 704.2): dict(h=1.6), ('woodpile', 867.4): dict(h=1.6),
        ('woodpile', 702.4): dict(h=1.5, depth=.36), ('bank', 797.6): dict(h=.5, rise=.3), ('bank', 684): dict(h=.32), ('bank', 765.2): dict(h=.32), ('bank', 774.8): dict(h=.32), ('bank', 847.2): dict(h=.32), ('bank', 855.2): dict(h=.32), ('bank', 861.4): dict(h=.32)}


def told(J, kind, sd, s, a, o, m, mid):
    """what the game must know about a piece: where the field keeps out, what the lens keeps away from, where a lamp throws its light"""
    r2 = lambda *L: [round(float(x), 2) for x in L]
    if kind not in ('string', 'gate', 'masts'):
        P = np.concatenate([q[0] for k, q in m if k != SNOW] or [q[0] for _, q in m])
        big = kind in ('woodpile', 'trough', 'barrel', 'skis', 'ladder', 'stadel', 'rack')
        J['free'].append(r2(P[:, 2].min() + mid, P[:, 2].max() + mid, -P[:, 0].max(), -P[:, 0].min()) + [1 if big else 0])
        if kind in ('woodpile', 'stadel'):
            J['solid'].append(r2((s + a[0]) / 2, -(P[:, 0].min() + P[:, 0].max()) / 2, 1.3, 1.9))
    if kind in ('gate', 'masts'):
        for d in (-(C.half_all(s) + a[0]), C.half_all(s) + a[-1]):
            J['free'].append(r2(s - .9, s + .9, d - .6, d + .6) + [1])
            J['solid'].append(r2(s, d, .45, 6))
    for k, q in m:                                                                  # one lamp for every lantern: the middle of its warm body
        if k == GLOW:
            c = q[0].mean(0)
            J['lamps'].append(r2(c[2] + mid, -c[0], 5.5 if kind == 'gate' else 4.5, .8 if kind == 'gate' else .5))


def make(out):
    nodes, names, J = [], [], dict(chunks=[], free=[], solid=[], lamps=[])
    for ci, (s0, s1, L) in enumerate(STREET):
        mid = (s0 + s1) / 2
        S, said = Straight(s=mid), []
        for far in (False, True):
            bag = {}
            for i, (kind, sd, s, *a) in enumerate(L):
                o, f = dict(MORE.get((kind, s), {})), getattr(B, kind)
                if 'seed' in inspect.signature(f).parameters:
                    o['seed'] = 11 * ci + i + 3
                m = f(mid, s, *a, far=far, **o) if kind in ('string', 'masts') else f(Side(mid, sd or 1), s, *a, far=far, **o)
                for k, q in m:
                    bag.setdefault(k, []).append(q)
                if not far:
                    told(J, kind, sd, s, a, o, m, mid)
                    said.append('%s %d' % (kind, sum(len(q[3]) for _, q in m)))
                    print('  ', kind, sd, s, check(S, np.concatenate([S.bend(q)[0] for _, q in m]), s0 - 5, s1 + 8), flush=True)
            mesh = [(k, stone.tidy(M.join(bag[k]))) for k in (THING, SNOW, GLOW) if k in bag]
            nodes.append(dict(name='st_%d%s' % (ci + 1, '_LOD1' if far else ''), mesh=[(k, S.bend(q)) for k, q in mesh]))
            names.append(tris(mesh))
        print('chunk', ci + 1, 's', s0, s1, 'origin', mid, 'triangles', names[-2], '/', names[-1], '|', ', '.join(said), flush=True)
        J['chunks'].append([mid, s0, s1])
    write(out, nodes)
    json.dump(J, open(os.path.join(out, 'street.json'), 'w'))
    print('all', sum(names[::2]), '/', sum(names[1::2]))


make(sys.argv[sys.argv.index('--') + 1])
