"""pictures: python fx_see.py <folder> out.png [az,el,cx,cy,cz,width ...] | sheet"""
import sys, os, numpy as np, fx_look as K
from fx_lib import normals
COL = dict(fur='8A3CCB', shirt='FBF8FF', trim='7B3BE0', shorts='F6F2FD', socks='FBF8FF', boots='8E45E6', toe='FBF5EE', sole='FBF5EE', accent='FF8A2A', lining='CFC6E6', shoein='5A2AA0', lace='FFF6E8', band='FF8A2A', button='7B3BE0', tongue='6A2FC4')
def new(D):
    Q = np.load(D + '/parts.npz'); V, N, T, p, uv, nh = Q['V'], Q['N'], Q['T'], Q['p'], Q['uv'], int(Q['nh']); ao = np.load(D + '/ao.npy')[:, None]; sh = np.array([.42, .30, .62]); tint = sh + (1 - sh) * np.clip(ao * 1.18, 0, 1); tx = np.load(D + '/face.npy'); H = T[:nh]; it = [(V[H].reshape(-1, 3), N[H].reshape(-1, 3), np.arange(nh * 3).reshape(-1, 3), (uv.reshape(-1, 2), tx, tint[H].reshape(-1, 3)))]
    for k in np.unique(p[nh:]): t = T[nh:][p[nh:] == k]; u, i = np.unique(t, return_inverse=True); it.append((V[u], N[u], i.reshape(-1, 3), K.lin(K.h2(COL[str(k)])) * tint[u]))
    return it
def old(D, repo):
    import fx_gl as G; m = G.load(repo + '/penalty/models/foxino-football.glb')[0][0]; B = m['bones']; c = B['Hips'][:3, 3].copy(); c[1] = 0; c[2] = B['Head'][2, 3]; P = m['P'] - c; tx = np.load(D + '/oldtennis.npy') if os.path.exists(D + '/oldtennis.npy') else np.load(D + '/foot.npy'); I = m['I']; q = P[I].mean(1); z = m['P'][I].mean(1); I = I[~((z[:, 2] < .095) & (z[:, 1] < .44))]; return [(P, m['N'], I, (m['TEXCOORD_0'].astype(float), tx))]
def shot(it, a, e, x, y, z, wd, W=560, H=560): a = np.radians(a); c = np.array([x, y, z]); return K.render(it, c + 3 * np.array([np.sin(a), e, np.cos(a)]), c, np.degrees(2 * np.arctan(wd * H / W / 6)), W, H, ss=2, shadow=False)
if __name__ == '__main__':
    D, o = sys.argv[1:3]
    if sys.argv[3] == 'sheet':
        a, b = old(D, sys.argv[4]), new(D); K.sheet(o, [[shot(i, *v, 460, 820) for v in ((0, .06, 0, .5, 0, .58), (38, .12, 0, .5, 0, .58), (180, .16, 0, .5, 0, .58))] + [shot(i, 22, .05, 0, .79, .02, .50, 820, 820)] for i in (a, b)])
    else:
        it = new(D); r = [shot(it, *map(float, q.split(','))) for q in sys.argv[3:]]; rows = [r[i:i + 3] for i in range(0, len(r), 3)]; rows[-1] += [np.ones_like(r[0])] * (len(rows[0]) - len(rows[-1])); K.sheet(o, rows)
