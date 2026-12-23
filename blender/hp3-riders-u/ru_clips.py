"""the new figure in his clips: python ru_clips.py <work> <today's full file> <out.png> [old] clip[:seconds] ...   views in one row per clip: front left, back, near; old: today's figure above him"""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import ru_glb as G, ru_build as B, ru_see as S, numpy as np; from ru_face import KEYS; K = S.K; R = G.R
def figure(D, r, T, Q0, face=dict(EyesClosed=.15)):
    it = B.items(D, face=face, drop=0., pose=lambda V, N, W: G.pose(r, T, Q0, V, N, W)); return it
def old(r, T, Q0): return [(s[2], s[3], s[4], K.picture(r, s[0], s[1]), .2) for s in r.skin(T, Q0)]
def at(r, T, Q0): P, Q = r.fk(T, Q0); return P[r.ix['Board']], P[r.ix['Hips']]
def shot(it, c, a, e, w, W=420, H=420): a = np.radians(a); return K.render(it, c + 3 * np.array([np.sin(a), e, np.cos(a)]), c, np.degrees(2 * np.arctan(w * H / W / 6)), W, H, ss=2, plane=((0, -.012, 0), (0, 1, 0)), back='show')
if __name__ == '__main__':
    D, f, out = sys.argv[1:4]; a = sys.argv[4:]; both = a[0] == 'old'; a = a[1:] if both else a; r = R.Rider(f); rows = []
    for q in a:
        c, _, t = q.partition(':'); t = float(t) if t else r.dur(c) * .5; T, Q0 = r.sample(c, t); b, h = at(r, T, Q0); m = (b + h) / 2 + [0, .18, 0]; V = [(m, 25, .15, .95), (m, 205, .25, .95), (h + [0, .22, 0], 10, .05, .55)]; row = [shot(figure(D, r, T, Q0), *v) for v in V]; row = [shot(old(r, T, Q0), *v) for v in V] + row if both else row; rows.append(row)
    n = max(1, 6 // len(rows[0])); rows = [sum(rows[i:i + n], []) for i in range(0, len(rows), n)]; rows[-1] += [np.ones_like(rows[0][0])] * (len(rows[0]) - len(rows[-1])); K.sheet(out, rows)
