"""contact sheets: every single piece of the built files from six sides and as a black shape.   python tn_sheet.py <npz made with only=...> <out.png> <size> [views: 6]"""
import sys

import numpy as np

from tn_look import *

its, m = scene(sys.argv[1])
S = int(sys.argv[3])
P = np.concatenate([i["V"][np.unique(i["F"])] for i in its])
lo, hi = P.min(0), P.max(0)
c, r = (lo + hi) / 2, np.linalg.norm(hi - lo) / 2
D = [(-.45, -1, .22), (.95, -.45, .15), (.40, 1, .25), (-1, .30, .60), (.2, -.6, 1.1), (.35, -.8, -.75)]
AA = [(-.375, -.125), (.125, -.375), (.375, .125), (-.125, .375)]
F = 28
pics = []
for d in D:
    d = np.array(d, float)
    d /= np.linalg.norm(d)
    e = c + d * r / np.sin(np.radians(F / 2)) * 1.02
    pics.append(sum(render(its, [], [], tuple(e), tuple(c), F, S, S, 1, jit=j, bg=c_('C9D3EA'), focus=tuple(c), reach=r * 1.5) / 4 for j in AA))
png(sys.argv[2], np.concatenate([np.concatenate(pics[:3], 1), np.concatenate(pics[3:], 1)], 0))
