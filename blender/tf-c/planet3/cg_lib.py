"""planet 3, CARGO MOON: colours and small helpers. Axes as in the kit: y up, metres, players look to +z, +x is on their LEFT (Foxino).
A level of this planet is a sheet of cardboard with a fold at x = 0. Pieces of a side are built for the LEFT side (x 0 .. 14); turned by 180 degrees they are the right side, so everything on them is the same from both ends.
"colour" = the part of a parcel that every copy can have in its own colour (cardboard, pearl, or strong for the parcels of the task)."""
import sys, os, math
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H, ".."), os.path.join(H, "..", "planet2")]
import kit_lib as L
from hc_lib import *

for n, f, h in (("card", "F_Matt-51", 0xf8efdc), ("card2", "F_Matt-52", 0xecd2a4), ("kraft", "F_Matt-53", 0xd9a066), ("kraft2", "F_Matt-54", 0xa86f3e), ("box", "F_Matt-55", 0xf3c88e), ("moon", "F_Matt-56", 0xf6dcb4), ("moon2", "F_Matt-57", 0xe2b981),
                ("lemon", "F_Shell-58", 0xffe01c), ("lemon2", "F_Shell-59", 0xffc814), ("milk", "F_Shell-60", 0xfbf7ef), ("red", "F_Shell-61", 0xf4553f), ("peach", "F_Shell-62", 0xffb596), ("peach2", "F_Shell-63", 0xff9478), ("inside", "F_Matt-64", 0xc48a50)):
    if n not in L.MATS: L.MATS.append(n); L.FILE[n] = f; L.LOOK[n] = (lin(h), 0.5, 0.0)
PW, ROAD, TH, MOD = 14.0, 5.0, 0.50, 8.0              # one side of the box: how wide, how far the clear road goes, how thick the cardboard, how long one piece

def quad(P, m, ao=1.0): s = Part(); s.face(s.add(P, ao), m); return s
def look(s, v):
    """every face of an open sheet looks to the side v"""
    v = np.asarray(v, float); s.F = [(I, m, t) if np.dot(newell(np.array([s.V[i] for i in I])), v) >= 0 else (I[::-1], m, None if t is None else t[::-1]) for I, m, t in s.F]; return s
def lay(x0, x1, z0, z1, y, m, ao=1.0): return up(quad([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], m, ao))
def both(f): return [p for sg in (-1, 1) for p in flatten(f(sg))]
def mirror(q, sg): return [p.tf(np.diag([sg, 1.0, 1.0])) if sg < 0 else p for p in flatten(q)]

SIGN = {"arrow": [(-0.10, -0.34), (0.10, -0.34), (0.10, 0.02), (0.29, 0.02), (0.0, 0.36), (-0.29, 0.02), (-0.10, 0.02)]}
def heart(n): return [(0.36 * S(a) ** 3, 0.02 + 0.0225 * (13 * C(a) - 5 * C(2 * a) - 2 * C(3 * a) - C(4 * a))) for a in (PI + 2 * PI * i / n for i in range(n))]
def star(n=5, r0=0.17, r1=0.36): return [((r1 if i % 2 == 0 else r0) * S(i * PI / n), (r1 if i % 2 == 0 else r0) * C(i * PI / n)) for i in range(2 * n)]

def pillow(w, h, d, r, k, prof, mats, ao0=0.72, under=None):
    """a body with round upright edges (radius r, k pieces per corner): prof = [(height, inset)], from below to the top. Stands on y = 0"""
    s = Part(46); s.loft([flat(rrect(w, d, r, k, i), y) for y, i in prof], mats if isinstance(mats, list) else [mats] * (len(prof) - 1), [ao0 + (1 - ao0) * sm(0, min(1.2, h * 0.7), y) for y, _ in prof], (under, mats[-1] if isinstance(mats, list) else mats)); return s.out()
