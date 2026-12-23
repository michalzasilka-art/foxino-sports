"""puts Foxino together: head + body -> parts.npz. python fx_build.py <folder with head3.npz> [tennis|football]"""
import sys; from fx_body import *
HS, HO = 1.05, A(0, .670, 0)          # the head's size and the place of its joint
def tennis():
    L = []; a = smooth(arm()); l = smooth(leg()); so = smooth(sock()); L += [a, a.mirror(), l, l.mirror(), so, so.mirror()]
    c = shirt(); s = smooth(c, 1, shirt_folds, lambda f, v: 'trim' if v in c.stripe and c.p[f] == 'shirt' else None); c2 = shorts(); L += [s, smooth(collar()), smooth(placket(s)), buttons(s), smooth(band()).mirror(), smooth(c2, 1, shorts_folds, lambda f, v: 'trim' if v in c2.stripe and c2.p[f] == 'shorts' else None)]
    u = upper(); b = smooth(u, 1, None, lambda f, v: u.p[f] if u.p[f] != 'boots' else 'toe' if v in u.toe else 'tongue' if v in u.eye else 'accent' if v in u.heel else None); w = sole(24); l2 = laces(b); L += [b, b.mirror(), w, w.mirror(), l2, l2.mirror()]; return L
def head(D):
    Q = np.load(D + '/head3.npz'); V, F = Q['V'] * HS + HO, Q['F']; N = normals(V, F); return Mesh(V, N, F, ['head'] * len(F)), Q['uv']
if __name__ == '__main__':
    D = sys.argv[1]; L = tennis(); h, uv = head(D); M = h
    for m in L: M = M + m
    nh = len(h.t); u, ct = np.unique(M.p, return_counts=True); print('triangles', len(M.t), 'head', nh, dict(zip(u.tolist(), ct.tolist()))); np.savez(D + '/parts.npz', V=M.v, N=M.n, T=M.t, p=M.p, uv=uv, nh=nh)
