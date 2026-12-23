"""numbers of a scene -> npz for tn_look.py.   blender -b --factory-startup -P tn_scene.py -- <python that fills OUT with (Bag, Matrix or None)> out.npz"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import numpy as np
from tn_lib import *


def dump(bags, path, more=()):
    d, items, k = {}, [], 0
    for b, M in bags:
        w = Bag().add(b, M)
        if not w.F:
            continue
        V, N, Cc = np.array([tuple(v) for v in w.V], 'f4'), np.array([tuple(v) for v in w.N], 'f4'), np.array(w.C, 'f4')
        base = dict(BASE, **getattr(b, 'base', {}))
        F, Mt = np.array(w.F, 'i4'), np.array(w.M)
        for m in MS:
            s = Mt == m
            if s.any():
                d['V%d' % k], d['N%d' % k], d['C%d' % k], d['F%d' % k] = V, N, Cc * np.array(col(base[m]), 'f4') if m in base else Cc, F[s]
                items.append(dict(kind='glow' if m == 'G' else 'toy', name=MATN[m], spec=dict(S=.5, L=.8, A=.5, B=.5).get(m, .05), two=0, cast=int(m not in 'G' and not getattr(b, 'nocast', 0))))
                k += 1
    for q in more:                                              # ready numbers (players, crowd): dict V N C F or U T
        for key in 'VNF':
            d['%s%d' % (key, k)] = q[key]
        d['C%d' % k] = q.get('C', np.ones((len(q['V']), 3), 'f4'))
        if 'T' in q:
            d['U%d' % k], d['T%d' % k] = q['U'], q['T']
        items.append(dict(kind='toy', name=q.get('name', ''), spec=.05, two=0, cast=1, hero=q.get('hero', 0), pic='T' in q))
        k += 1
    np.savez(path, meta=json.dumps(dict(items=items)), **d)
    print('DUMP', path, sum(len(d['F%d' % i]) for i in range(k)))


if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]
    ns = {}
    exec('from tn_lib import *\n' + (open(a[0], encoding='utf8').read() if a[0].endswith('.py') else a[0]), ns)
    dump(ns['OUT'], a[1], ns.get('MORE', ()))
