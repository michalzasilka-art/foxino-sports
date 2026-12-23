"""python fm_check.py ball|tennis [name ...]: reads the finished file and looks at every move: under the grass? feet that slide? snaps? loops closed? arms and legs through the body, the head or each other?"""
from fm_pack import *
G = dict(head=('Head', 'Neck'), body=('Hips', 'Spine', 'Spine1', 'Spine2'), handL=('LeftForeArm', 'LeftHand'), handR=('RightForeArm', 'RightHand'), legL=('LeftUpLeg', 'LeftLeg', 'LeftFoot', 'LeftToeBase'), legR=('RightUpLeg', 'RightLeg', 'RightFoot', 'RightToeBase'))
PAIR = [('handL', 'head'), ('handR', 'head'), ('handL', 'body'), ('handR', 'body'), ('handL', 'legL'), ('handL', 'legR'), ('handR', 'legL'), ('handR', 'legR'), ('handL', 'handR'), ('handR', 'handL'), ('legL', 'legR'), ('legR', 'legL'), ('legL', 'head'), ('legR', 'head')]


def winding(P, T):
    """how often the surface T goes round each point (about 1 = inside)"""
    a, b, c = (T[None, :, i] - P[:, None] for i in range(3)); la, lb, lc = (np.linalg.norm(v, axis=2) for v in (a, b, c)); return (2 * np.arctan2(np.einsum('ijk,ijk->ij', a, np.cross(b, c)), la * lb * lc + (a * b).sum(2) * lc + (b * c).sum(2) * la + (c * a).sum(2) * lb)).sum(1) / (4 * np.pi)


def groups(A):
    g = A.r.skins()[0]; J = np.array([A.r.name[q].split(':')[-1] for q in A.r.J]); dom = J[g[4][np.arange(len(g[2])), g[5].argmax(1)]]; F = g[6][A.keep]; name = lambda d: next((k for k, v in G.items() if any(d == x or (k[:4] == 'hand' and d.startswith(x)) for x in v)), ''); grp = np.array([name(d) for d in dom]); far = np.array([not d.endswith('UpLeg') for d in dom]); T = {k: F[(grp[F] == k).all(1)] for k in G}; return {k: ([i for i in np.unique(f) if far[i]], f) for k, f in T.items()}


def look(A, M, n, gr, step=2):
    J_ = np.array([A.r.name[q].split(':')[-1] for q in A.r.J]); g_ = A.r.skins()[0]; dm = J_[g_[4][np.arange(len(g_[2])), g_[5].argmax(1)]]; thumb = np.array(['Thumb' in d for d in dm])      # (a thumb's tip inside the ball is hidden by it)
    m = M.h['moves'][n]; k = A.k; rack = 'grip' in M.h; rin, rlow = (0, 0, ''), (9, 0); BF = A.r.skins()[0][6][A.keep]; BF = BF[~np.array([d.startswith('RightHand') or d.startswith('LeftHand') or d == 'RightForeArm' for d in dm])[BF].any(1)] if rack else BF; d_ = m.get('dir', [0, 1])
    ring = np.array([[np.sin(a) * .172, .4786 - np.cos(a) * .212, 0] for a in np.arange(20) / 20 * TAU] + [[0, y, 0] for y in np.arange(-.07, .27, .04)])
    low = (9, 0); deep = {}; off = (0, 0); slide = (0, 0); prev = None; turn = (0, 0, ''); R0 = None; T_ = m['T']; dt = T_ / (m['n'] - 1); v = m.get('speed', 0)
    for f in range(m['n']):
        T, R = M.frame(n, f); V = A.skin(T, R); y = V[A.used, 1].min() * k; t = f * dt; low = min(low, (y, t))
        if R0 is not None: a = 2 * np.degrees(np.arccos(np.abs((R * R0).sum(1)).clip(0, 1))) / dt / 60; i = int(a.argmax()); turn = max(turn, (a[i], t, A.r.name[i].split(':')[-1]))
        feet = [A.place(T, R, 'toe' + s) for s in 'LR']
        if prev is not None:
            for a, b in zip(prev, feet):
                if not m.get('lies') and max(a[1], b[1]) < .051 + .004: slide = max(slide, (np.hypot(b[0] - a[0] + v * d_[0] * dt, b[2] - a[2] + v * d_[1] * dt) / dt, t))
        prev = feet; R0 = R
        if f % step: continue
        W = (V - A.O) * k
        if rack:
            g, y, z = A.racket(T, R); Q = g + ring @ np.stack([np.cross(y, z), y, z]); rlow = min(rlow, (Q[:, 1].min(), t)); w = winding(Q, W[BF]); j = np.nonzero(w > .5)[0]
            if len(j): d = [np.linalg.norm(W[BF].mean(1) - Q[i], axis=1) for i in j]; i = int(np.argmax([x.min() for x in d])); q = float(d[i].min()); rin = max(rin, (q, t, dm[BF[d[i].argmin()][0]]))
        if 'held' in m and m['held'][0] - .001 <= t <= m['held'][1] + .001:                  # is the ball in his hands? (distance of its skin to the nearest point of him; + = floats, - = he is in it)
            d = np.linalg.norm(W[A.used & ~thumb] - M.ball, axis=1) - m.get('r', .2); hands = [np.linalg.norm(A.place(T, R, 'palm' + s) - M.ball) - m.get('r', .2) for s in 'LR']; d = min(hands) if min(hands) > .03 else d.min(); off = max(off, (abs(d), t, d)) if not m.get('free') else off
        for a, b in PAIR:
            P, F = W[gr[a][0]], W[gr[b][1]]; lo, hi = F.min((0, 1)), F.max((0, 1)); i = np.nonzero(((P > lo) & (P < hi)).all(1))[0]
            if not len(i): continue
            w = winding(P[i], F); j = i[w > .55]
            if len(j): c = F.mean(1); d = np.linalg.norm(P[j][:, None] - c[None], axis=2).min(1).max(); deep[(a, b)] = max(deep.get((a, b), (0, 0)), (d, t))
    a, b = M.frame(n, 0), M.frame(n, m['n'] - 1); gap = max(np.abs(a[0] - b[0]).max() * k, (2 * np.arccos(np.abs((a[1] * b[1]).sum(1)).clip(0, 1))).max()) if m['loop'] else 0
    bad = [q for q, x in (('racket', rack and (rin[0] > .02 or rlow[0] < .01)), ('under the grass', low[0] < -.012), ('slides', slide[0] > .25), ('snap', turn[0] > 55), ('loop open', gap > .02), ('ball', off[0] > .07), ('through', any(d > .04 for d, _ in deep.values()))) if x]
    return '%-16s %-5s lowest %6.3f at %.2f | slide %.2f m/s at %.2f | fastest %4.1f deg a frame (%s, %.2f)%s | %s' % (n, 'FINE' if not bad else 'LOOK', *low, *slide, turn[0], turn[2], turn[1], (' | loop %.3f' % gap if m['loop'] else '') + (' | racket: lowest %.2f at %.2f%s' % (*rlow, ', in him %.0f mm at %.2f (%s)' % (rin[0] * 1000, *rin[1:]) if rin[0] else '') if rack else ''), ('ball off by %.0f mm at %.2f | ' % (off[2] * 1000, off[1]) if off[0] > .02 else '') + ', '.join('%s in %s %.0f mm at %.2f' % (*p, d * 1000, t) for p, (d, t) in sorted(deep.items(), key=lambda q: -q[1][0]) if d > .015)) + ' ' + str(bad or '') + '\n'


def one(q): A = Athlete(); print(look(A, Moves(A, os.path.join(ROOT, OUT[q[0]][0])), q[1], groups(A)), end='', flush=True)


if __name__ == '__main__':
    import multiprocessing as mp; L = json.load(open(os.path.join(ROOT, OUT[sys.argv[1]][0] + '.json'))); L = [n for n in L if len(sys.argv) < 3 or n in sys.argv[2:]]
    with mp.Pool(2) as p: p.map(one, [(sys.argv[1], n) for n in L], 1)
