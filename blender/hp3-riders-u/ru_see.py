"""quick pictures of parts while modelling: python ru_see.py <out.png> <part list> view view ...   view = az,el,cx,cy,cz,width"""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'hp3-riders')); sys.dont_write_bytecode = True
import numpy as np, hr_look as K
COL = dict(boltrim='F0782A', rim='5A249C', side2='F0A21E', cuff='2D2834', jacket='8C2EA8', band='66207E', lining='481660', hoodin='561E74', tape='2C2536', metal='B9BCCB', cord='2C2536', stopper='8D90A3', pants='35323D', pband='2A2731', plining='1E1B24', pocket='423E4C', knee='2A2731', strap='57545F', glove='35303F', palm='4A4456', grip='6A6478', boot='74299A', cap='2D2834', sole='8B8797', tread='6F6B7B', accent='F08A24', lace='F6952E', tongue='561F76', bind='3B3845', bindhi='4A4756', ladder='77748A', buckle='B9BCCB', deck='7A35C6', bolt='FFC928', base='3A1470', edge='C9CEDC', side='241046', goggle='2B2832', gfoam='4B4756', lens='F79A1E', gstrap='F08A24', gband='2B2832')
def shot(it, a, e, x, y, z, wd, w=700, h=700, **k): a = np.radians(a); c = np.array([x, y, z]); return K.render(it, c + 3 * np.array([np.sin(a), e, np.cos(a)]), c, np.degrees(2 * np.arctan(wd * h / w / 6)), w, h, ss=2, shadow=False, plane=((0, -3, 0), (0, 1, 0)), **k)
def items(L, col=COL):
    it = []
    for m in L:
        for p in np.unique(m.p):
            t = m.t[m.p == p]; u, i = np.unique(t, return_inverse=True); it.append((m.v[u], m.n[u], i.reshape(-1, 3), np.tile(K.lin(K.h2(col[str(p)])), (len(u), 1)), .2))
    return it
def sheet(out, L, views, n=3, w=700, h=700, **k): it = items(L) if not isinstance(L[0], tuple) else L; r = [shot(it, *v, w, h, **k) for v in views]; rows = [r[i:i + n] for i in range(0, len(r), n)]; rows[-1] += [np.ones_like(r[0])] * (len(rows[0]) - len(rows[-1])); K.sheet(out, rows)
