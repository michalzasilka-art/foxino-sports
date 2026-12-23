"""ULTRA rivals, step 1: python rv_build.py in <work> rob|bear|hare -> <who>-parts.npz (body + gear); then blender -b -P ru_ao.py -- <who>-parts.npz <who>-ao.npz; step 2: python rv_build.py out <work> <who> -> <who>-body.npz (hidden faces gone, corners shaded)
the first nb faces are the gear (colours at the points), the rest is the body with its picture"""
import sys; import rv_body as RB, rv_gear as RG; from ru_lib import *; import ru_paint as P
MOST = 12000; HEAD = dict(rob=.60, bear=.66, hare=.55); K = RG.BD.K
def light(D, who): r = RB.R.Rider(f'{D}/{who}-full.glb'); return r, next(n for n in r.j['nodes'] if n.get('name') == 'Board')['extras']['boots']
def lightweights(r, V, J):
    """weights of today's body at the places of the new points"""
    s = r.skin(r.T0, r.R0)[0]; p = r.j['meshes'][r.N[s[0]]['mesh']]['primitives'][0]['attributes']; j4 = r.acc(p['JOINTS_0']).astype(int); w4 = r.acc(p['WEIGHTS_0']).astype(float); w4 /= w4.sum(1, keepdims=True); W = np.zeros((len(j4), len(J)))
    for c in range(4): np.add.at(W, (np.arange(len(j4)), j4[:, c]), w4[:, c])
    T, S, e = RB.near(V, s[2], s[4]); return (W[s[4][T]] * S[:, :, None]).sum(1), e
def mix(r, b):
    """the weights: those of today's body, but the hands keep their own finer ones"""
    J = b['J']; w, e = lightweights(r, b['V'], J); hand = np.array([('Hand' in n) for n in J]); f = np.maximum(b['W'][:, hand].sum(1), ss(.006, .012, e))[:, None]; w = b['W'] * f + w * (1 - f); one = w.max(1) > .985; w[one] = (w[one] == w[one].max(1, keepdims=True)) * 1.; return w / w.sum(1, keepdims=True), one
def shoes(r, b, clip='ride'):
    """the body in his riding pose, seen from each foot, laid back to where that foot stands in the rest pose"""
    from ru_glb import world; w, _ = mix(r, b); T, S = r.sample(clip, r.dur(clip) * .5); M0, M = world(r, r.T0, r.R0), world(r, T, S); A = np.einsum('vj,jab->vab', w, M @ np.linalg.inv(M0)); P = np.einsum('vab,vb->va', A[:, :3, :3], b['V']) + A[:, :3, 3]; out = {}
    for s in ('Left', 'Right'):
        i = b['J'].index(s + 'Foot'); B = M0[i] @ np.linalg.inv(M[i]); own = (b['W'][:, [j for j, n in enumerate(b['J']) if n.startswith(s) and ('Foot' in n or 'Toe' in n or n.endswith('Leg'))]].sum(1) > .5); q = P @ B[:3, :3].T + B[:3, 3]; q[~own] = [9, 9, 9]; out[s] = (q, b['V'])
    return out
def step1(D, who):
    r, boots = light(D, who); b0 = RB.body(who, D, f'{D}/{who}-full.glb', 0, tex=False); L = RG.gear(who, b0['V'], b0['F'], r, boots, shoes(r, b0)); ng = sum(len(m.t) for m, *_ in L); room = MOST - ng - len(b0['F']) + SPARE[who]; b = RB.body(who, D, f'{D}/{who}-full.glb', room, HEAD[who], tex=False); J = b['J']; V, NN, F, C, WW, pf, gf, rig, sh, k = [], [], [], [], [], [], [], [], [], 0; cnt = {}
    for m, bone, cols, g in L:
        A = m.v[m.t]; ok = np.linalg.norm(np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]), axis=1) > 1e-9; m.t, m.p = m.t[ok], np.asarray(m.p)[ok]
        cnt[g] = cnt.get(g, 0) + len(m.t)
        for p in np.unique(m.p):
            t = m.t[m.p == p]; u, i = np.unique(t, return_inverse=True); c, s = cols[str(p)]; v = m.v[u]; C.append(c(v) if callable(c) else np.tile(np.asarray(c) if not isinstance(c, str) else RG.hx(c), (len(u), 1))); V.append(v); NN.append(m.n[u]); F.append(i.reshape(-1, 3) + k); w = np.zeros((len(u), len(J))); b1, b2, fn = bone if isinstance(bone, tuple) else (bone, bone, lambda q: np.zeros(len(q))); q = fn(v); w[:, J.index(b1)] += 1 - q; w[:, J.index(b2)] += q; WW.append(w); pf += [str(p)] * len(t); gf += [g] * len(t); rig += [J.index(b1) if b1 == b2 else -1] * len(t); sh += [s] * len(t); k += len(u)
    nb = len(pf); w, one = mix(r, b)
    V.append(b['V']); NN.append(b['N']); F.append(b['F'] + k); C.append(np.ones((len(b['V']), 3))); WW.append(w); pf += ['body'] * len(b['F']); gf += ['body'] * len(b['F']); sh += [0] * len(b['F']); i = np.where(one, w.argmax(1), -1)[b['F']]; rig += np.where((i == i[:, :1]).all(1), i[:, 0], -1).tolist()
    V, NN, F, C, WW = [np.concatenate(q) for q in (V, NN, F, C, WW)]; uv = np.concatenate([np.zeros((k, 2)), b['uv']]); np.savez(f'{D}/{who}-parts.npz', V=V, N=NN, F=F, C=C, W=WW, part=np.array(pf), group=np.array(gf), rig=np.array(rig), shiny=np.array(sh, bool), hair=np.zeros(len(F), bool), uv=uv, nb=nb, J=np.array(J)); print(who, cnt, 'gear', ng, 'body', b['n0'], '->', len(b['F']), 'all', len(F))
SPARE = dict(rob=0, bear=0, hare=0)          # so many triangles nobody can see are taken out in step 2: the body may use them
def step2(D, who):
    Q = dict(np.load(f'{D}/{who}-parts.npz')); A = np.load(f'{D}/{who}-ao.npz'); keep = ~A['hid']; nb = int(Q['nb']); f = Q['F'][keep]; used, i = np.unique(f, return_inverse=True); k0 = Q['F'][nb:].min(); ao = A['ao']; C = P.shade(Q['C'], ao); t = np.clip(ao / np.maximum(A['ao2'], .05) * 1.12, 0, 1)[:, None]; t = 1 - (1 - t) * .62; C[k0:] = (P.SH + (1 - P.SH) * t)[k0:]          # the body has its own shade in its picture: only what goggles, collar, shafts and straps throw on it comes on top
    np.savez(f'{D}/{who}-body.npz', V=Q['V'][used], N=Q['N'][used], F=i.reshape(-1, 3), C=C[used], W=Q['W'][used], uv=Q['uv'][used], part=Q['part'][keep], group=Q['group'][keep], shiny=Q['shiny'][keep], nb=int(keep[:nb].sum()), J=Q['J']); g = Q['group'][keep]; print(who, 'triangles', len(f), {str(k): int((g == k).sum()) for k in dict.fromkeys(g)}, 'hidden', int((~keep).sum()))
def items(D, who, tex, pose=None, name='body'):
    Q = np.load(f'{D}/{who}-{name}.npz'); V, NN, F, nb, sh = Q['V'], Q['N'], Q['F'], int(Q['nb']), Q['shiny'][:int(Q['nb'])]; V, NN = pose(V, NN, Q['W']) if pose else (V, NN); it = []
    u, i = np.unique(F[nb:], return_inverse=True); it.append((V[u], NN[u], i.reshape(-1, 3), (Q['uv'][u], tex), .2))
    for m, k in ((sh, .42), (~sh, .08)): u, i = np.unique(F[:nb][m], return_inverse=True); it.append((V[u], NN[u], i.reshape(-1, 3), Q['C'][u], k))
    return it
if __name__ == '__main__':
    for w in sys.argv[3:]: dict([('in', step1), ('out', step2)])[sys.argv[1]](sys.argv[2], w)
