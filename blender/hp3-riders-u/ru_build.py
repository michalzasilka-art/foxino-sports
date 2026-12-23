"""ULTRA Foxino, step 1: python ru_build.py in <work> -> all parts as one list (parts.npz); then ru_ao.py; step 2: python ru_build.py out <work> -> body.npz: V, N, F, part, group, colour (linear, shaded), weights, uv of the head, hidden faces gone"""
from ru_all import *
import ru_paint as P, sys
def one_bone(w): i = w.argmax(1); return np.where(w[np.arange(len(w)), i] > .999, i, -1)
def step1(D):
    G, hd, uv = parts(); c = count(G, hd); print(c, 'all', sum(c.values())); V, NN, F, C, WW, pf, gf, k = [], [], [], [], [], [], [], 0
    for g, L in G.items():
        for m in L:
            for v, n, t, p, col, w in P.colours(m): V.append(v); NN.append(n); F.append(t + k); C.append(col); WW.append(w); pf += [p] * len(t); gf += [g] * len(t); k += len(v)
    nb = len(np.concatenate(F)); V.append(hd.v); NN.append(hd.n); F.append(hd.t + k); C.append(np.ones((len(hd.v), 3))); WW.append(hd.w); pf += ['head'] * len(hd.t); gf += ['head'] * len(hd.t)
    V, NN, F, C, WW = [np.concatenate(q) for q in (V, NN, F, C, WW)]; WW = WW / WW.sum(1)[:, None]; b = one_bone(WW)[F]; rig = np.where((b == b[:, :1]).all(1), b[:, 0], -1); nh = int(HE._Q['nh']); hair = np.zeros(len(F), bool); hair[nb:nb + nh] = ~HE._Q['skin'][:nh]
    np.savez(D + '/parts.npz', V=V, N=NN, F=F, C=C, W=WW, part=np.array(pf), group=np.array(gf), rig=rig, hair=hair, uv=uv, nb=nb)
def step2(D):
    Q = dict(np.load(D + '/parts.npz')); A = np.load(D + '/ao.npz'); nb = int(Q['nb']); F, uv, keep = Q['F'], Q['uv'], ~A['hid']; b = np.nonzero(A['back'])[0]; V, NN, C, WW, ao = Q['V'], Q['N'], Q['C'], Q['W'], A['ao']; u, i = np.unique(F[b], return_inverse=True); Fb = i.reshape(-1, 3)[:, ::-1] + len(V)          # the backs of the hair: the same faces turned round
    V, NN, C, WW, ao = [np.concatenate([q, s * q[u]]) for q, s in ((V, 1), (NN, -1), (C, 1), (WW, 1), (ao, 1))]; body = np.arange(len(F)) < nb; f = np.concatenate([F[keep & body], F[keep & ~body], Fb]); U = np.concatenate([uv[keep[nb:]], uv[b - nb][:, ::-1]]); part, group = [np.concatenate([Q[k][keep & body], Q[k][keep & ~body], Q[k][b]]) for k in ('part', 'group')]
    used, i = np.unique(f, return_inverse=True); f = i.reshape(-1, 3); o = dict(V=V[used], N=NN[used], F=f, C=P.shade(C, ao)[used], ao=ao[used], W=WW[used], part=part, group=group, uv=U, nb=int((keep & body).sum())); np.savez(D + '/body.npz', **o); print('triangles', len(f), {k: int((group == k).sum()) for k in dict.fromkeys(group)})
def items(D, tex, drop=.010):
    """for the pictures"""
    Q = np.load(D + '/body.npz'); V, NN, F, C, part, group, uv, nb = [Q[k] for k in ('V', 'N', 'F', 'C', 'part', 'group', 'uv', 'nb')]; nb = int(nb); V = V.copy(); V[np.unique(F[group == 'board'])] -= [0, drop, 0]; h = F[nb:]; it = [(V[h].reshape(-1, 3), NN[h].reshape(-1, 3), np.arange(len(h) * 3).reshape(-1, 3), (uv.reshape(-1, 2), tex), .2)]; gl = np.isin(part[:nb], SHINY)
    for m, k in ((gl, .42), (~gl, .06)): u, i = np.unique(F[:nb][m], return_inverse=True); it.append((V[u], NN[u], i.reshape(-1, 3), C[u], k))
    return it
SHINY = ['lens', 'buckle', 'metal', 'deck', 'bolt', 'boltrim', 'goggle', 'rim', 'edge', 'side', 'side2', 'base', 'stopper']
if __name__ == '__main__': dict([('in', step1), ('out', step2)])[sys.argv[1]](sys.argv[2])
