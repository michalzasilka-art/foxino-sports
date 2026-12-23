"""Is any part of a rival INSIDE his board? python hr_solid.py <full rival.glb> <rob|bear|hare> [clip,clip] [compare.glb]
hr_through.py counts all that is under the deck, so a hand that goes round the edge and holds the base looks like a fault there. This one measures the depth in the board's own material (to the nearest of deck, base and edge), and how far
anything but a hand is under the base inside the outline. Millimetres as the game shows them (1.33 times the file)."""
from hr_draft import *
import hr_rival as RV
def look(path, who, clips=None, fps=30):
    r = Rider(path); r.skins(); kb = RV.FIT[who]['board']; b = r.ix.get('Board', next((i for k, i in r.ix.items() if k.endswith('Board')), None)); s = max(r._s, key=lambda q: len(q[2])); nm = np.array([r.name[q].split(':')[-1] for q in r.J]); dom = nm[s[4][np.arange(len(s[4])), s[5].argmax(1)]]; Q0 = r.fk(r.T0, r.R0)[1][b]; hand = np.array(['Hand' in d for d in dom]); foot = np.array(['Foot' in d or 'Toe' in d for d in dom]); out = {}
    for c in clips or r.clips:
        T_ = r.dur(c); n = max(8, int(T_ * fps)); w = dict(hand=(0, 0, ''), body=(0, 0, ''), foot=(0, 0, ''), under=(0, 0, '')); cnt = []
        for i in range(n + 1):
            TT, RR = r.sample(c, T_ * i / n); U = next(v for j, _, v, *_ in r.skin(TT, RR) if j == s[0]); P, Q = r.fk(TT, RR); L = qrot(qinv(qmul(Q[b], qinv(Q0))), U - P[b]); x = L[:, 0] / kb; ok = np.abs(x) < BD.LEN * .97; e = BD.half(np.clip(x, -BD.LEN, BD.LEN)) * kb - np.abs(L[:, 2]); lo = L[:, 1] - BD.rise(x) * kb; hi = BD.thick(x) * kb - lo; d = np.where(ok, np.minimum(np.minimum(e, lo), hi), -1) * 1330; u = np.where(ok & (e > .006) & (lo > -.16), -lo, -1) * 1330
            cnt.append((round(T_ * i / n, 2), int((d[hand] > 6).sum())))
            for k, m, v in (('hand', hand, d), ('body', ~hand & ~foot, d), ('foot', foot, u), ('under', ~hand & ~foot, u)):
                j = int(np.argmax(np.where(m, v, -9)));
                if v[j] > w[k][0]: w[k] = (round(float(v[j])), round(T_ * i / n, 2), dom[j])
        w['cnt'] = cnt; out[c] = w
    return out
if __name__ == '__main__':
    A = sys.argv; clips = A[3].split(',') if len(A) > 3 and A[3] != 'all' else None; a = look(A[1], A[2], clips); o = look(A[4], A[2], clips) if len(A) > 4 else None; f = lambda v: '%3d mm %s %s' % (v[0], v[2], v[1]) if v[0] else '  0'
    for c, w in a.items():
        g = lambda w: 'hand points in the board %4.1f on average, most %2d at %.2f, %3d %% of the time' % (np.mean([q for _, q in w['cnt']]), *max(w['cnt'], key=lambda q: q[1])[::-1], 100 * np.mean([q > 3 for _, q in w['cnt']]))
        print('%-17s %s | under the base: foot %s, body %s' % (c, g(w), f(w['foot']), f(w['under'])) + ('' if not o else '\n%-17s %s |%s body %s' % ('   before', g(o[c]), ' ' * 16, f(o[c]['under']))))
        if 'when' in A: print('      ', ' '.join('%.2f:%d' % q for q in w['cnt'] if q[1] > 3))
