"""quick pictures of the body while modelling: python look_body.py out.png [az,el,cx,cy,cz,width ...]"""
import sys; from fx_body import *; import fx_look as K
COL = dict(fur='8A3FC4', shirt='F4F1F8', trim='7B3BE0', shorts='EFECF6', socks='F4F1F8', boots='9A4BEE', sole='F6F2EE', accent='FF8A2A', lining='C9C2DA', shoein='6A35B0', lace='FFF4E4', tongue='7430C8', band='FF8A2A', button='7B3BE0', stripe='7B3BE0')
C = {k: K.lin(K.h2(v)) for k, v in COL.items()}
def build():
    M = Mesh(np.zeros((0, 3)), np.zeros((0, 3)), np.zeros((0, 3), int), np.zeros(0, 'U8')); L = []
    a = smooth(arm()); l = smooth(leg()); so = smooth(sock()); L += [a, a.mirror(), l, l.mirror(), so, so.mirror()]
    c = shirt(); st = c.stripe; s = smooth(c, 1, shirt_folds, lambda f, v: 'trim' if v in st and c.p[f] == 'shirt' else None); L.append(s); L.append(smooth(collar())); L += [smooth(placket(s)), buttons(s), smooth(band()).mirror()]
    c2 = shorts(); L.append(smooth(c2, 1, shorts_folds, lambda f, v: 'trim' if v in c2.stripe and c2.p[f] == 'shorts' else None))
    u = upper(); b = smooth(u, 1, None, lambda f, v: 'sole' if v in u.toe and u.p[f] == 'boots' else 'tongue' if v in u.eye and u.p[f] == 'boots' else 'accent' if v in u.heel and u.p[f] == 'boots' else None); w = sole(); l2 = laces(b); L += [b, b.mirror(), w, w.mirror(), l2, l2.mirror()]
    for x in L: M = M + x
    return M, L
def items(M):
    out = []
    for p in np.unique(M.p): q = M.pick(M.p == p); out.append((q.v, q.n, q.t, np.repeat(C[str(p)][None], len(q.v), 0)))
    return out
if __name__ == '__main__':
    M, L = build(); print('triangles', len(M.t), {str(p): int((M.p == p).sum()) for p in np.unique(M.p)}); it = items(M); V = [tuple(map(float, a.split(','))) for a in sys.argv[2:]] or [(0, .1, 0, .34, 0, .62), (35, .15, 0, .34, 0, .62), (180, .2, 0, .34, 0, .62)]
    r = []
    for a, e, x, y, z, wd in V: a = np.radians(a); c = np.array([x, y, z]); r.append(K.render(it, c + 3 * np.array([np.sin(a), e, np.cos(a)]), c, np.degrees(2 * np.arctan(wd / 6)), 640, 640, ss=2, shadow=False))
    rows = [r[i:i + 3] for i in range(0, len(r), 3)]; rows[-1] += [np.ones_like(r[0])] * (len(rows[0]) - len(rows[-1])); K.sheet(sys.argv[1], rows)
