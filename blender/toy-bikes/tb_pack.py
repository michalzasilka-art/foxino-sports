"""The finished files: python tb_pack.py <old ride folder (models/mtb)> <folder with bike-*.glb, lite-*.glb, *-light.*> <folder with <rider>-moves.pkl and <rider>-dec.glb> <new folder (models/mtb2)> [riders]
<rider>-ride.glb and -m.glb = the old rider with all his clips + the toy bike (tb_put.py) + the new clips (tb_clips.py) + Foxino's face key 'Surprise' (tb_face.py).
<rob|bear|hare>-lite.glb and -m.glb = the same skeleton and the same clips on the light body (tb_light.py) and the light bike (tb_lite.py).
The new clips lie uncompressed behind the rest; keys that a straight line replaces are left out."""
import os, pickle, sys
import numpy as np
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'jetski-carve')]
from tb_put import put
from jr_rig import Rider, add_clips, slerp, qinv, qmul, qlog
import tb_face
ORDER = ('carve_left', 'carve_right', 'pump_roll', 'land_deep', 'crouch', 'spring', 'land_drop', 'cruise', 'pedal_sit', 'tuck_low', 'hang', 'wipeout_air', 'wipeout_fall')


def thin(t, v, p, tol):
    """keeps only the keys that are needed: tol = degrees or metres"""
    keep = [0, len(v) - 1]; st = [(0, len(v) - 1)]
    while st:
        a, b = st.pop()
        if b - a < 2: continue
        i = np.arange(a + 1, b); w = ((t[i] - t[a]) / (t[b] - t[a]))[:, None]
        e = np.degrees(np.linalg.norm(qlog(qmul(qinv(slerp(np.repeat(v[a][None], len(i), 0), np.repeat(v[b][None], len(i), 0), w)), v[i])), axis=1)) if p == 'rotation' else np.abs(v[a] * (1 - w) + v[b] * w - v[i]).max(1)
        if e.max() > tol or (p == 'rotation' and b - a > 1 and np.degrees(np.linalg.norm(qlog(qmul(qinv(v[a]), v[b])))) > 100): k = int(i[e.argmax()]) if e.max() > tol else (a + b) // 2; keep.append(k); st += [(a, k), (k, b)]
    k = np.array(sorted(set(keep))); return t[k], v[k]


def surprise(r):
    """Foxino's new face key for every point and its weights in the two fall clips"""
    s = next(x for x in r.skins() if x[4] is not None); m = r.j['meshes'][r.N[s[0]]['mesh']]; T = m['primitives'][s[1]]['targets']; nm = m['extras']['targetNames']; g = lambda k: {n: r.acc(t[k]).astype(float) for n, t in zip(nm, T)}
    d, dn = tb_face.delta(s[2], g('POSITION')), tb_face.normal(g('NORMAL')); N = len(nm) + 1; c, e = nm.index('MouthClosed'), nm.index('EyesClosed')
    def w(keys): v = np.zeros((len(keys), N)); v[:, c], v[:, e] = 1, .15; v[:, -1] = [k[1] for k in keys]; return np.array([k[0] for k in keys]), v
    return ('Surprise', d, dn), {'wipeout_air': w([(0, 0), (.10, 0), (.22, .8), (.5, .8)]), 'wipeout_fall': w([(0, .8), (.10, .5), (.30, .5), (.56, .6), (.70, .45), (.82, 1), (1.12, 1), (1.24, .7), (1.44, .7), (1.60, .15), (1.75, 0), (2.2, 0)])}


if __name__ == '__main__':
    old, bikes, moves, new = sys.argv[1:5]; os.makedirs(new, exist_ok=True)
    for who in sys.argv[5:] or ('foxino', 'rob', 'bear', 'hare'):
        C = pickle.load(open(f'{moves}/{who}-moves.pkl', 'rb')); miss = [n for n in ORDER if n not in C]; assert not miss, miss; face, W = surprise(Rider(f'{moves}/{who}-dec.glb')) if who == 'foxino' else (None, {})
        for kind, m in (('ride', ''), ('ride', '-m'), ('lite', ''), ('lite', '-m')):
            if kind == 'lite' and who == 'foxino': continue
            a, o = f'{old}/{who}-ride{m or ("-m" if kind == "lite" else "")}.glb', f'{new}/{who}-{kind}{m}.glb'
            if kind == 'ride': put(a, f'{bikes}/bike-{who}.glb', o, face=face)
            else: put(a, f'{bikes}/lite-{who}.glb', o, body=(f'{bikes}/{who}-light.npz', f'{bikes}/{who}-light{m}.jpg'))
            mid = os.path.getsize(o); r = Rider(o); ix = {n: i for i, n in enumerate(r.name) if n}; body = next(i for i, x in enumerate(r.N) if 'skin' in x); T = {}
            for n in ORDER:
                T[n] = []
                for (node, p), v in C[n][1].items():
                    t = np.linspace(0, C[n][0], len(v))
                    if n not in ORDER[:6]: t, v = thin(t, v, p, (.2 if 'wipeout' in n else .03) if p == 'rotation' else 2e-4)          # (the first six are out in the game: byte for byte as they were)
                    T[n].append((ix[node], p, t, v))
                if n in W: T[n].append((body, 'weights', *W[n]))
            add_clips(r, T, o, True); print(who, kind + m, os.path.getsize(a), '-> with the bike', mid, '-> with the clips', os.path.getsize(o), flush=True)
