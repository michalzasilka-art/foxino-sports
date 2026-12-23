"""The stand-in's grabs seen from below, as my picture sees him: one row of poses (to choose one)."""
import sys, json, numpy as np
sys.dont_write_bytecode = True
HERE, T = sys.argv[1:3]
sys.path.insert(0, HERE)
from nl_io import Scene
d = dict(np.load(T + '/fox.npz'))
S = Scene(); t = S.picture(d['tex'])
ks = [k[:-2] for k in d if k.endswith('|V')]
rx = np.radians(float(sys.argv[3])); rz = np.radians(float(sys.argv[4]))
A = np.array([[np.cos(rz), -np.sin(rz), 0], [np.sin(rz), np.cos(rz), 0], [0, 0, 1]]); B = np.array([[1, 0, 0], [0, np.cos(rx), -np.sin(rx)], [0, np.sin(rx), np.cos(rx)]])
M = B @ A
for i, k in enumerate(ks):
    V = d[k + '|V'] @ M.T; N = d[k + '|N'] @ M.T
    S.add('fox', V + [i % 6 * 1.35 - 3.4, 0, .9 - i // 6 * 1.5], N, d[k + '|F'], None, d[k + '|U'], mat='toy', tex=t)
    print(i, k)
S.save(T + '/foxsheet.scn')
json.dump(dict(name='s', W=1500, H=560, eye=[0, -9, .1], look=[0, 0, .3], fov=20, lights=[dict(p=[-6, -8, 7], to=[0, 0, 0], col='#FFF0D8', k=1.6, r=40, out=60, **{'in': 50}), dict(p=[5, 9, 6], to=[0, 0, 0], col='#9CC8FF', k=1.4, r=40, out=60, **{'in': 50})],
    amb=dict(up='#7F8FD8', side='#6A6FC0', down='#5A4A96', k=.6), rim=dict(col='#BFE0FF', k=.5, dir=[0, 1, .4]), sky=dict(top='#3A4A98', mid='#4C5CB0', low='#6A78C8', stars=0), haze=dict(**{'from': 50}, len=100, max=0, k=1)), open(T + '/foxsheet.json', 'w'))
