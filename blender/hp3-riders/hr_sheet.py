"""The sheet for the lead: python hr_sheet.py <out folder> [draft]   stance, carves, board, the double cork in 6 pictures, the slam in 8 (numpy only, no render queue)."""
from hr_draft import *
import hr_moves as M, hr_board as BD
OUT = sys.argv[1] if len(sys.argv) > 1 else '.'; DR = 'draft' in sys.argv; Z = .5 if DR else 1.; SS = 1 if DR else 2; w_ = lambda v: int(round(v * Z / 2) * 2)
sm = lambda x: x * x * (3 - 2 * x)


def cloud(c, n, spread, r=(.05, .16), a=.7, seed=0, drift=(0, 0, 0), chips=0):
    """a burst of snow round c: soft balls, bigger and thinner outside; chips = small hard clumps thrown further"""
    n = int(n * 2.4); g = np.random.default_rng(seed); d = g.normal(size=(n, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); q = g.random((n, 1)) ** .6; P = np.array(c) + d * q * spread + np.array(drift) * q; P[:, 1] = np.abs(P[:, 1]); R = (r[0] + (r[1] - r[0]) * g.random((n, 1))) * 1.25; A = a * (1 - .6 * q); out = np.hstack([P, R, A])
    if chips: d = g.normal(size=(chips, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); d[:, 1] = np.abs(d[:, 1]); q = .7 + .8 * g.random((chips, 1)); out = np.vstack([out, np.hstack([np.array(c) + d * q * spread + np.array(drift) * q, .010 + .016 * g.random((chips, 1)), np.full((chips, 1), .95)])])
    return out


def wall(p0, out, back, h, n=130, seed=1, r=(.05, .17), a=.62, chips=60, low=0.):
    """the wall of snow behind an edge: thrown up and outwards from p0, longer and higher to the back"""
    n = int(n * 2.2); g = np.random.default_rng(seed); u, v = g.random((n + chips, 1)), g.random((n + chips, 1)); t = u ** .8; P = np.array(p0) + np.array(out) * t * (.35 + .65 * v) + np.array(back) * t + np.array([0, 1, 0]) * h * (4 * t * (1 - .55 * t) * .60) * (low + (1 - low) * v); P += g.normal(size=P.shape) * .035 * (1 + 2 * t); P[:, 1] = np.maximum(P[:, 1], .01); R = np.where(np.arange(n + chips)[:, None] < n, (r[0] + (r[1] - r[0]) * t * g.random((n + chips, 1)) + .01) * 1.25, .010 + .014 * g.random((n + chips, 1))); A = np.where(np.arange(n + chips)[:, None] < n, a * (1 - .55 * t), .95); return np.hstack([P, R, A])


TEXT = []
def label(I, text, size=20): TEXT.append((text, size)); return I


def fit(row, W, gap): d = W - (sum(p.shape[1] for p in row) + gap * (len(row) - 1)); return row


def main():
    f = Fox(); f.p.CONE = M.CORK_AXIS; W0 = w_(1800); rows = []; kw = dict(ss=SS, ridge=6.5)
    pic = lambda pose, view, w, h, y=None, **k: picture(f, pose, view, w_(w), w_(h), y=y, **{**kw, **k})
    # 1: the game's low camera, the side, the hard toe-side carve
    BK = ((0, 1.6, -4.5), (0, .53, 0), 21); track = [(-.15, .15)]
    A = pic(M.RIDE, BK, 600, 640, puffs=np.vstack([cloud((0, .03, -.62), 26, (.16, .07, .30), (.03, .09), .55, 4, (0, .04, -.35), 26)]), track=track)
    B = pic(M.RIDE, ((-4.0, .75, .5), (0, .56, .0), 22), 600, 640, puffs=cloud((0, .03, -.62), 30, (.12, .07, .30), (.03, .09), .55, 5, (0, .05, -.45), 30))
    tw = wall((.14, .02, -.05), (1.15, 0, .1), (0, 0, -1.0), .85, 120, 2, chips=100, a=.54)
    C_ = pic(M.TOE, ((.35, 1.35, -4.4), (-.12, .54, 0), 22), 600, 640, puffs=tw)
    rows.append([label(A, 'Stance: the low game camera'), label(B, 'Stance: low, wide, ready'), label(C_, 'Hard carve, toe side')])
    # 2: heel side, the board, the face
    hw = wall((-.16, .02, .10), (-1.15, 0, .15), (0, 0, -.75), .62, 95, 3, chips=80, a=.5)
    D = pic(M.HEEL, ((-.9, 1.25, -4.2), (.02, .50, 0), 22), 450, 470, puffs=hw); it = [(p.V, p.N, p.F, p.col, p.gloss) for p in f.board]; tilt = lambda q, o: [(qrot(q, V) + o, qrot(q, N), F, c, g) for V, N, F, c, g in it]
    q1 = qmul(axis(AX[2], 62), axis(AX[0], 20)); q2 = qmul(axis(AX[2], 62), axis(AX[0], 196)); E1 = K.render(tilt(qmul(axis(AX[0], 58), axis(AX[1], 58)), np.array([-.30, .55, 0])) + tilt(qmul(axis(AX[0], -122), axis(AX[1], -58)), np.array([.30, .55, 0])), (0, .75, 3.2), (0, .55, 0), 24.5, w_(450), w_(470), ss=SS, ridge=0, ground=False)
    P_h = M.P_(M.RIDE, head=(38, 4, -4)); F1 = pic(P_h, ((-2.3, .92, 2.3), (-.02, .74, .10), 15), 450, 470); F2 = pic(M.RIDE, ((-2.1, .80, 2.3), (0, .46, .05), 21), 450, 470)
    rows.append([label(D, 'Hard carve, heel side'), label(E1, 'New board: deck and base (rough)'), label(F1, 'Open helmet, goggles on the eyes'), label(F2, 'Stance 5 cm wider each side')])
    # 3: the double cork
    S3 = ((-4.1, .0, .6), (0, .42, 0), 23); names = ('Double cork 1080: 1  Pop', '2  Hang: question open', '3  First cork', '4  Second turn', '5  Second cork', '6  Stomp'); R = []
    for n, t in enumerate(M.CORK_SHOTS):
        land = n == 5; pf = np.vstack([cloud((0, .02, -.1), 60, (.75, .22, .80), (.05, .15), .60, 9, (0, .05, -.2), 60)]) if land else cloud((0, -.10, -.55), 26, (.18, .14, .35), (.03, .08), .5, 6, (0, -.15, -.45), 34) if n == 0 else None
        R.append(label(pic(at_time(M.CORK, t), S3 if not land else ((-4.1, .55, .6), (0, .50, 0), 23), 300, 380, ground=land, puffs=pf, y=0. if land else None), names[n], 17))
    rows.append(R)
    # 4 and 5: the slam
    S2 = ((-3.7, 1.0, 2.0), (0, .46, 0), 25); names = ('Slam, 2 s: 1  Edge catches', '2  Thrown over it', '3  Impact', '4  First roll', '5  Bounce', '6  Second roll', '7  Slide, edge bites', '8  Up in one go, 1.7 s'); R = []
    pf = [cloud((-.05, .02, .20), 30, (.30, .16, .20), (.03, .10), .6, 11, (0, .1, .25), 40), np.vstack([cloud((0, .03, .10), 55, (.45, .22, .30), (.04, .14), .65, 12, (0, .1, .10), 60)]), np.vstack([cloud((0, .04, .45), 90, (.62, .34, .42), (.06, .19), .72, 13, (0, .12, .15), 90), cloud((0, .03, -.45), 30, (.4, .2, .3), (.05, .15), .5, 14)]), np.vstack([cloud((0, .05, -.10), 85, (.62, .34, .55), (.07, .21), .66, 15, (0, .1, -.2), 80)]),
          np.vstack([cloud((0, .05, -.50), 60, (.55, .30, .50), (.08, .22), .55, 16, (0, .1, -.25), 60)]), np.vstack([cloud((.05, .04, 0), 90, (.66, .34, .55), (.07, .20), .66, 17, (0, .1, .1), 90)]), np.vstack([wall((-.05, .01, .28), (-.35, 0, .65), (.5, 0, .1), .42, 110, 18, chips=90, low=.2), cloud((.1, .04, -.35), 40, (.5, .2, .5), (.06, .17), .5, 19)]), cloud((0, .03, -.55), 40, (.35, .13, .45), (.04, .12), .5, 20, (0, .05, -.3), 40)]
    for n, t in enumerate(M.SLAM_SHOTS): R.append(label(pic(at_time(M.SLAM, t), S2, 450, 400, y=M.hop(t), puffs=pf[n]), names[n], 18))
    rows += [R[:4], R[4:]]
    g = 4; full = [np.concatenate([x for i, p in enumerate(r) for x in ((np.ones((p.shape[0], g, 3)), p) if i else (p,))], 1) for r in rows]; w = min(x.shape[1] for x in full); J = []; y = 0; it_ = iter(TEXT)
    for r in rows:
        x = 0
        for p in r: J.append((x, y + (w_(338) if len(r) == 6 else 0), p.shape[1], *next(it_))); x += p.shape[1] + g
        y += r[0].shape[0] + g
    import json; json.dump([dict(x=a, y=b, w=c, t=t, s=max(int(z * Z), 9)) for a, b, c, t, z in J], open(os.path.join(OUT, 'labels.json'), 'w')); K.png(os.path.join(OUT, 'extreme-1.png' if not DR else 'draft.png'), np.concatenate([y for i, x in enumerate(full) for y in ((np.ones((g, w, 3)), x[:, :w]) if i else (x[:, :w],))], 0))


def check():
    """for the lead: the true phone picture (4.5 m behind, 1.6 m high, 62 degrees), the same in grey, black shapes at 90 pixels"""
    f = Fox(); f.p.CONE = M.CORK_AXIS; G = ((0, 1.6, -4.5), (0, 1.02, 0), 62); kw = dict(ss=2, ridge=9.); w, h = 292, 632; row = []; gone = lambda I, a, b: np.concatenate([np.ones((a, I.shape[1], 3)), I, np.ones((b, I.shape[1], 3))], 0)
    P = [picture(f, p, G, w, h, y=None, puffs=q, **kw) for p, q in ((M.RIDE, None), (M.TOE, wall((.14, .02, -.05), (1.15, 0, .1), (0, 0, -1.0), .85, 120, 2, chips=60, a=.54)), (M.HEEL, wall((-.16, .02, .10), (-1.15, 0, .15), (0, 0, -.75), .62, 95, 3, chips=60, a=.5)))]; grey = [np.repeat(K.srgb((K.lin(p) @ [.2126, .7152, .0722]))[..., None], 3, 2) for p in P]
    S3 = ((-4.1, .0, .6), (0, .42, 0), 25); S2 = ((-3.7, 1.0, 2.0), (0, .46, 0), 27); B = ((0, 1.6, -4.5), (0, .60, 0), 22); sh = lambda p, v, y: 1 - np.any(np.abs(K.render([(V, N, F, np.zeros((len(V), 3)), 0) for V, N, F, *_ in f.items(p, y, glass=True)], *v, 146, 158, ss=2, ground=False, sky=('FFFFFF', 'FFFFFF')) - 1) > .02, 2, keepdims=True).astype(float).repeat(3, 2)
    A = [sh(p, v, y) for p, v, y in [(M.RIDE, B, None), (M.RIDE, ((-4.0, .75, .5), (0, .5, 0), 25), None), (M.TOE, B, None), (M.HEEL, B, None)] + [(at_time(M.CORK, t), S3, None) for t in M.CORK_SHOTS] + [(at_time(M.SLAM, t), S2, 0.) for t in M.SLAM_SHOTS[1:7]]]
    left = np.concatenate(P + grey, 1); cols = np.concatenate([np.concatenate(A[i:i + 4], 0) for i in range(0, 16, 4)], 1); K.png(os.path.join(OUT, 'extreme-1-check.png'), np.concatenate([left, cols[:left.shape[0]]], 1))
    for n, p in (('stance', M.RIDE), ('toe', M.TOE), ('heel', M.HEEL)): V = np.vstack([i[0] for i in f.items(p, None)]); e = np.array(G[0]); d = np.array(G[1]) - e; d /= np.linalg.norm(d); R = np.cross(d, [0, 1, 0]); R /= np.linalg.norm(R); U = np.cross(R, d); q = V - e; sy = (q @ U) / (q @ d) / np.tan(np.radians(31)) / 2; print(n, 'height in the phone picture %.0f %%' % (100 * np.ptp(sy)), 'size', np.round(np.ptp(V, axis=0), 2), 'lowest', round(V[:, 1].min(), 3))


if __name__ == '__main__' and 'check' in sys.argv: check(); sys.exit()
if __name__ == '__main__': import time; t = time.time(); main(); print('sheet', round(time.time() - t), 's')
