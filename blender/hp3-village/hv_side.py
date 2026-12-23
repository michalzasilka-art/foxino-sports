"""The same moment from the side with the sizes (numpy only): python hv_side.py scene.npz fox.npz out.png
He flies from left to right; only what stands in this cut is drawn. The labels are put on by hv_sheet.py from side.json."""
import json
import sys

import numpy as np

sys.dont_write_bytecode = True
from hv_look import c_, fox, load, png, render

its, m = load(sys.argv[1])
d = np.load(sys.argv[2])
keep = ("ground", "roofA", "lipslab", "houseB", "engine", "track", "broken", "lantern")
out = []
for it in its:
    n = it["name"] or "x"
    if not n.startswith(keep):
        continue
    if n == "ground":                                               # cut open like a cake: the line of the ground under his flight
        V = it["V"]
        Y_ = np.arange(-12, 40, .25)
        z = np.array([np.percentile(V[(abs(V[:, 1] - y) < .45) & (V[:, 0] > -3) & (V[:, 0] < 2)][:, 2], 55) if ((abs(V[:, 1] - y) < .45) & (V[:, 0] > -3) & (V[:, 0] < 2)).any() else np.nan for y in Y_])
        z = np.interp(Y_, Y_[~np.isnan(z)], z[~np.isnan(z)])
        z = np.where((Y_ > 11.5) & (Y_ < 18.2), -2.12, z)           # the dam of the railway, cut at an angle
        z = np.convolve(np.pad(z, 3, mode='edge'), np.ones(7) / 7, 'valid')
        for (a, b), h, o in (((0, .55), 'AEBBEA', 1), ((.55, 30), '39478C', .8)):
            q = np.concatenate([np.stack([Y_ * 0 + 5.2, Y_, z - a], 1), np.stack([Y_ * 0 + 5.2, Y_, z - b], 1)])
            m_, i = len(Y_), np.arange(len(Y_) - 1)
            out.append(dict(V=q, N=np.tile([1., 0, .5], (len(q), 1)), F=np.concatenate([np.stack([i, i + 1, i + m_], 1), np.stack([i + 1, i + 1 + m_, i + m_], 1)]), C=np.tile(c_(h), (len(q), 1)), kind=2, cast=0, two=1, name="cut"))
        continue
    if n.startswith(("track", "lantern")):                          # nothing stands between the eye and the gap
        x, y = it["V"][it["F"], 0], it["V"][it["F"], 1]
        it["F"] = it["F"][(x.max(1) < 4.7) & (y.max(1) < 20) & (x.min(1) > -9)]
    out.append(it)
fx = fox(d, 'grab_tail:0.7', 142, 18, -24, 1.50, (0, 2.2, 13.33))
fx.update(kind=0, hero=1, cast=1)
W, H, span = 1900, 1060, 26.0                                       # span = metres from the lower to the upper border
c = np.array((40.0, 10.6, 5.2))
sp = [s for s in m["sprites"] if s["k"] == "beam" or (s["k"] == "puff" and s["p"][1] < 19 and s["p"][0] < 4 and not (s["p"][2] > 13 and s["p"][1] > 3))]
pic = sum(render(out + [fx], m["lights"], sp, tuple(c), tuple(c + (-1, 0, 0)), 0, W, H, 1, ortho=span, bg=c_('2A3568'), fogon=False, focus=(0, 10, 3), jit=j) / 2 for j in ((-.25, -.25), (.25, .25)))
png(sys.argv[3], pic)
k = H / span
P = lambda y, z: (round(W / 2 + (y - c[1]) * k, 1), round(H / 2 - (z - c[2]) * k, 1))
json.dump(dict(k=k, W=W, H=H, o=P(0, 0)), open(sys.argv[3][:-4] + ".json", "w"))
print("SIDE", pic.shape)
