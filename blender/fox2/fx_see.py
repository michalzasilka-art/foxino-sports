"""pictures: python fx_see.py <folder> out.png [az,el,cx,cy,cz,width ...] | sheet <repo> | film ball|tennis az,el,cx,cy,cz,width[f] move@second ..."""
import sys, os, numpy as np, fx_look as K
from fx_lib import normals
def colours(kit, sport):
    """the same rule as in fox2.js"""
    k = {'tennis': dict(shirt='6A2BD0', trim='FBF8FF', shorts='F8F5FE', socks='FBF8FF', boots='7A33DA'), 'orange': dict(shirt='FF8A2C', trim='FFFFFF', shorts='F8F5FE', socks='FBF8FF', boots='FF7D22'), 'ball': dict(shirt='FFC91C', trim='FFFFFF', shorts='FF7D22', socks='7A35D8', boots='2C2E44')}[kit]; ten = sport == 'tennis'; w = 'FBF5EE'
    return dict(k, stripe=k['shirt'], ring=k['shirt'], bstripe=k['shirt'], band='FBF8FF', button=k['trim'], tongue=k['boots'], lining=k['shirt'], slining=k['shorts'], toe=w, sole=w if ten else 'FF8A2C', accent=w if ten else 'FF8A2C', stud='FF8A2C', lace='FFFBF2', shoein='4A2290' if ten else '3A2A62', strap='2CC09A', dial='1D1B30')
NAME, KIT = os.environ.get('FOX', 'tennis'), os.environ.get('KIT', '')
def new(D, P=None, racket=None):
    Q = dict(np.load(D + f'/parts-{NAME}.npz')); COL = colours(KIT or NAME.split('-')[0], NAME.split('-')[0])
    if P is not None: import fx_rig as R; Q['V'], Q['N'] = R.skin(Q['V'], Q['N'], Q['J'], Q['W'], P)
    V, N, T, p, uv, nh = Q['V'], Q['N'], Q['T'], Q['p'], Q['uv'], int(Q['nh']); ao = np.load(D + f'/ao-{NAME}.npy')[:, None]; sh = np.array([.42, .30, .62]); tint = sh + (1 - sh) * np.clip(ao * 1.18, 0, 1); tx = np.load(D + '/face.npy'); H = T[:nh]; it = [(V[H].reshape(-1, 3), N[H].reshape(-1, 3), np.arange(nh * 3).reshape(-1, 3), (uv.reshape(-1, 2), tx, tint[H].reshape(-1, 3)))]
    for k in np.unique(p[nh:]): t = T[nh:][p[nh:] == k]; u, i = np.unique(t, return_inverse=True); it.append((V[u], N[u], i.reshape(-1, 3), K.lin(K.h2(COL[str(k)])) * tint[u]))
    if racket is not None: G = racket; it.append((*G, K.lin(K.h2('E8E4F4')) * np.ones((len(G[0]), 1))))
    return it
MOVES = dict(ball='../pk2e/penalty/models/pk2/foxino-ball2.bin', tennis='../tn2/sports/tennis/models2/foxino-tennis3.bin')
def handle(M):
    """a plain racket (grip in the origin, head +Y), only to see how he holds it; sizes of the game in his units (/1.55 * his .995)"""
    from fx_lib import tubemesh, normals as nn; k = 1 / 1.55; t = np.linspace(0, 2 * np.pi, 17); m = tubemesh([[0, y * k, 0] for y in (-.11, 0, .13, .20)], [.0272 * k] * 3 + [.012 * k], 8, up=(0, 0, 1)) + tubemesh([[np.sin(a) * .13 * k, (.38 - np.cos(a) * .16) * k, 0] for a in t], .010 * k, 5); v = m.v @ M[:3, :3].T / np.linalg.norm(M[:3, 0]) + M[:3, 3]; import fx_rig as R; v = v - R.C; t = np.concatenate([m.t, m.t[:, ::-1]]); return np.concatenate([v, v]), np.concatenate([nn(v, m.t)] * 2) * np.repeat([1, -1], len(v))[:, None], np.concatenate([m.t, m.t[:, ::-1] + len(v)])
def film(D, o, which, view, cells, W=380, H=420, cols=6):
    """film strip: view az,el,cx,cy,cz,width (cx, cz follow his hips with f at the end, his right hand with h); cells move@second"""
    import fx_rig as R; fol = view[-1] in 'fh'; hb = view[-1] == 'h'; a, e, x, y, z, wd = map(float, view.rstrip('fh').split(',')); mv = {k: R.Moves(R.REPO + '/' + MOVES[k]) for k in ([which])}[which]; r = []
    if which == 'tennis' and os.path.exists(D + '/grip.json'): mv.use(D + '/grip.json')
    for c in cells:
        n, t = c.split('@'); P = mv.at(n, float(t)); h = P['#']['RightHandMiddle1' if hb else 'Hips'][:3, 3] - R.C if fol else [0, 0, 0]; dy = h[1] - (0 if hb else .4) if fol else 0; rk = handle(mv.grip(P)) if 'grip' in mv.H else None; r.append(shot(new(D, P, rk), a, e, x + h[0], y + dy, z + h[2], wd, W, H))
    rows = [r[i:i + cols] for i in range(0, len(r), cols)]; rows[-1] += [np.ones_like(r[0])] * (len(rows[0]) - len(rows[-1])); K.sheet(o, rows)
def old(D, repo):
    import fx_gl as G; m = G.load(repo + '/penalty/models/foxino-football.glb')[0][0]; B = m['bones']; c = B['Hips'][:3, 3].copy(); c[1] = 0; c[2] = B['Head'][2, 3]; P = m['P'] - c; tx = np.load(D + '/oldtennis.npy') if os.path.exists(D + '/oldtennis.npy') else np.load(D + '/foot.npy'); I = m['I']; q = P[I].mean(1); z = m['P'][I].mean(1); I = I[~((z[:, 2] < .095) & (z[:, 1] < .44))]; return [(P, m['N'], I, (m['TEXCOORD_0'].astype(float), tx))]
def shot(it, a, e, x, y, z, wd, W=560, H=560): a = np.radians(a); c = np.array([x, y, z]); return K.render(it, c + 3 * np.array([np.sin(a), e, np.cos(a)]), c, np.degrees(2 * np.arctan(wd * H / W / 6)), W, H, ss=2, shadow=False)
if __name__ == '__main__':
    D, o = sys.argv[1:3]
    if sys.argv[3] == 'film': film(D, o, sys.argv[4], sys.argv[5], sys.argv[6:])
    elif sys.argv[3] == 'sheet':
        a, b = old(D, sys.argv[4]), new(D); K.sheet(o, [[shot(i, *v, 460, 820) for v in ((0, .06, 0, .5, 0, .58), (38, .12, 0, .5, 0, .58), (180, .16, 0, .5, 0, .58))] + [shot(i, 22, .05, 0, .79, .02, .50, 820, 820)] for i in (a, b)])
    else:
        it = new(D); r = [shot(it, *map(float, q.split(','))) for q in sys.argv[3:]]; rows = [r[i:i + 3] for i in range(0, len(r), 3)]; rows[-1] += [np.ones_like(r[0])] * (len(rows[0]) - len(rows[-1])); K.sheet(o, rows)
