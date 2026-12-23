"""python fm_sheet.py ball|tennis out.png "name:t,t,t;name:t,t" views(B F L R K) [width]: pictures from the finished file"""
from fm_draw import *; from fm_pack import *
WIDE = ((.3, 1.0, 5.4), (.42, .75, 0), 24)
def rows(A, M, spec, views, W, balls=True, more=None):
    out = []
    for part in spec.split(';'):
        n, ts = part.split(':'); m = M.h['moves'][n]
        for v in views:
            r = []
            for t in map(float, ts.split(',')):
                q = M.at(n, t); it = list(more(A, q, n, t)) if more else []
                if balls and 'ball' in m and n[:2] != 'k_' and t <= m['hit'] + .001: it.append(ball(m['ball'], m.get('r', .2)))
                if balls and 'held' in m and m['held'][0] - .001 <= t <= m['held'][1] + .001: it.append(ball(M.ball, m.get('r', .2), 'F4F0FF' if 'grip' not in M.h else 'DCF23A'))
                if 'grip' in M.h: it += racket(*A.racket(*q))
                r.append(shot(A, q, dict(B=BACK, F=FRONT, L=LEFT, R=RIGHT, G=((0, 3.0, -7.6), (0, .75, 0), 15), D=((0, 1.5, 8.5), (0, 1.15, 0), 23), E=((0, 1.9, -8.5), (0, 1.15, 0), 23), K=WIDE if '_R' not in n else ((-.3, 1.0, 5.4), (-.42, .75, 0), 24))[v], W, int(W * 1.15), it, ss=2))
            out.append(r)
    return out
if __name__ == '__main__': A = Athlete(); M = Moves(A, os.path.join(ROOT, OUT[sys.argv[1]][0])); K.sheet(sys.argv[2], rows(A, M, sys.argv[3], sys.argv[4], int(sys.argv[5]) if len(sys.argv) > 5 else 200))
