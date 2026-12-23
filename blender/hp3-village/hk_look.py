"""pieces -> npz -> pictures from a few sides, without a render. Blender part:  blender -b --factory-startup -P hk_look.py -- <module> <expression of a Bag> out.npz
python part:  python hk_look.py out.npz picture.png W H "ex,ey,ez lx,ly,lz fov" ...      (one row of pictures; file axes: he rides towards -y)"""
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import json
import numpy as np


def dump(bags, path):
    """bags: list of (Bag, Matrix or None)"""
    d, items, lamps, k = {}, [], [], 0
    for b, M in bags:
        from hk_lib import Bag
        w = Bag().add(b, M)
        V, N, Cc = np.array([tuple(v) for v in w.V], 'f4'), np.array([tuple(v) for v in w.N], 'f4'), np.array(w.C, 'f4')
        F, Mt = np.array(w.F, 'i4'), np.array(w.M)
        for m in 'TSGC':
            s = Mt == m
            if s.any():
                d['V%d' % k], d['N%d' % k], d['C%d' % k], d['F%d' % k], d['O%d' % k] = V, N, Cc, F[s], np.ones(len(V), 'f4')
                items.append(dict(kind='glow' if m == 'G' else 'toy', name={'T': 'toy', 'S': 'snow', 'G': 'glow', 'C': 'toy'}[m], spec=0, two=0, cast=int(m != 'G')))
                k += 1
        lamps += [((float(p.x), float(p.y), float(p.z)), (1, .60, .24), 2.2 * q, (0, 0, 0), float(r) * 1.4) for p, r, q in w.lamps]
    np.savez(path, meta=json.dumps(dict(items=items, lights=lamps, sprites=[], tris={}, total=sum(len(d['F%d' % i]) for i in range(k)))), **d)
    print('DUMP', path, sum(len(d['F%d' % i]) for i in range(k)))


if __name__ == '__main__':
    if '--' in sys.argv:
        a = sys.argv[sys.argv.index('--') + 1:]
        ns = {}
        exec('from hk_lib import *\nimport importlib\n' + a[0], ns)
        dump(ns['OUT'], a[1])
    else:
        import hv_look as L
        from ex_look import png
        a = sys.argv[1:]
        its, m = L.load(a[0])
        W, H = int(a[2]), int(a[3])
        pics = []
        for v in a[4:]:
            e, l, f = v.split()
            e, l = [tuple(map(float, q.split(','))) for q in (e, l)]
            st = {}
            cen = tuple(np.array(l, float))
            pics.append(L.render(its, m['lights'], [], e, l, float(f), W, H, 1, focus=cen, reach=30, stats=st, haze=(60, 400), exposure=1.25))
            print('LOOK', st)
        n = int(os.environ.get('COLS', len(pics)))
        rows = [np.concatenate(pics[i:i + n] + [np.zeros_like(pics[0])] * (n - len(pics[i:i + n])), 1) for i in range(0, len(pics), n)]
        png(a[1], np.concatenate(rows, 0))
