"""Pictures of the bent crews: python pc_bend.py <pose.json> <out.png> [size]  (rows = figures, columns = poses; the grey rod = the paddle's shaft)"""
import json, os, sys
sys.dont_write_bytecode = True; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from pc_lib import *
import pc_look as K
D = json.load(open(sys.argv[1])); S = int(sys.argv[3]) if len(sys.argv) > 3 else 300; rows = {}; cams = {'f': ((1.1, 1.25, 2.5), (0, .55, .15), 32), 'b': ((-.9, 1.5, -2.4), (0, .55, .15), 32), 'front': ((0, .85, 2.7), (0, .60, .1), 30)}
for d in D:
    if os.environ.get('POSES') and d['pose'] not in os.environ['POSES'].split(',') or os.environ.get('WHO') and d['name'] not in os.environ['WHO'].split(','): continue
    v, n, c = (np.array(d[k]).reshape(-1, 3) for k in 'vnc'); it = [(v, n, np.array(d['f']).reshape(-1, 3), c)]
    if d['top']: t, l = np.array(d['top']), np.array(d['low']); a = unit(t - l); p = tube('p', [t + a * .09, t - a * 1.5], [.021, .021], 6, 'x', 'Head', up=(1, .1, 0), tip=t - a * 1.5, root=t + a * .09); V, NN, _, _, F = corners(p); it.append((V, NN, F, np.tile([.6, .4, .1], (len(V), 1))))
    rows.setdefault(d['name'], []).append([K.render(it, *cams[w], S, S, ss=2, shadow=False) for w in ((('front',) if 'drum' in d['pose'] else ('f', 'b')) if d['pose'] != 'rest' else ())])
per = int(os.environ.get('PER', 99)); L = []
for r in rows.values(): r = sum(r, []); L += [r[i:i + per] for i in range(0, len(r), per)]
w = max(map(len, L)); K.sheet(sys.argv[2], [r + [np.ones((S, S, 3))] * (w - len(r)) for r in L])
