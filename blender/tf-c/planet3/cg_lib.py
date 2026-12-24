"""THE PARCEL KIT (built for planet 3, but nothing in it knows a planet or a game): colours and small helpers.
Axes as in the kit: y up, metres, players look to +z, +x is on their LEFT. Pieces of a folding sheet start at their hinge: x = 0 is the axis.
Tints: "ground" (F_Matt) = the cardboard of the big sheets, one tint for all (makeKit({ ground })). "colour" (F_Colour) = the body of a parcel, every copy has its own (K.add(name, { color })). Everything with a number keeps the colour written here."""
import sys, os, math
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H, ".."), os.path.join(H, "..", "planet2")]
import kit_lib as L
from hc_lib import *

for n, f, h in (("card", "F_Matt-51", 0xe3ab72), ("card2", "F_Matt-52", 0xcb8f58), ("core", "F_Matt-53", 0x95602f), ("inside", "F_Matt-54", 0xb27a45), ("dune", "F_Matt-56", 0xefc890), ("dune2", "F_Matt-57", 0xd6a266), ("rubber", "F_Matt-65", 0x453c56),
                ("lemon", "F_Shell-58", 0xffd81c), ("lemon2", "F_Shell-59", 0xf7b210), ("pearl", "F_Shell-60", 0xcac7df), ("peach", "F_Shell-62", 0xffb596), ("peach2", "F_Shell-63", 0xff9478)):
    assert n not in L.MATS, "this name is taken: " + n
    L.MATS.append(n); L.FILE[n] = f; L.LOOK[n] = (lin(h), 0.5, 0.0)
PW, ROAD, TH, MOD = 14.0, 5.0, 0.50, 8.0              # one half of the sheet: how wide, how far the clear road goes, how thick the cardboard, how long one piece

def quad(P, m, ao=1.0, uv=None): s = Part(); s.face(s.add(P, ao), m, uv); return s
def look(s, v):
    """every face of an open sheet looks to the side v"""
    v = np.asarray(v, float); s.F = [(I, m, t) if np.dot(newell(np.array([s.V[i] for i in I])), v) >= 0 else (I[::-1], m, None if t is None else t[::-1]) for I, m, t in s.F]; return s
def lay(x0, x1, z0, z1, y, m, ao=1.0): return up(quad([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], m, ao))
def slab(w, h, d, m, low=0.72, under=False):
    """the simplest box: 5 or 6 sides, stands on y = 0"""
    s = Part(10); q = ((-1, -1), (1, -1), (1, 1), (-1, 1)); a = s.add([(x * w / 2, 0, z * d / 2) for x, z in q], low); b = s.add([(x * w / 2, h, z * d / 2) for x, z in q]); s.strip(a, b, m); s.cap(b, m)
    if under: s.cap(a[::-1], m)
    return s.outward()

SIGN = {"arrow": [(-0.10, -0.34), (0.10, -0.34), (0.10, 0.02), (0.29, 0.02), (0.0, 0.36), (-0.29, 0.02), (-0.10, 0.02)]}
def heart(n): return [(0.36 * S(a) ** 3, 0.02 + 0.0225 * (13 * C(a) - 5 * C(2 * a) - 2 * C(3 * a) - C(4 * a))) for a in (PI + 2 * PI * i / n for i in range(n))]
def star(n=5, r0=0.17, r1=0.36): return [((r1 if i % 2 == 0 else r0) * S(i * PI / n), (r1 if i % 2 == 0 else r0) * C(i * PI / n)) for i in range(2 * n)]

def pillow(w, h, d, r, k, prof, mats, ao0=0.72, under=None):
    """a body with round upright edges (radius r, k pieces per corner): prof = [(height, inset)], from below to the top. Stands on y = 0"""
    s = Part(46); s.loft([flat(rrect(w, d, r, k, i), y) for y, i in prof], mats if isinstance(mats, list) else [mats] * (len(prof) - 1), [ao0 + (1 - ao0) * sm(0, min(1.2, h * 0.7), y) for y, _ in prof], (under, mats[-1] if isinstance(mats, list) else mats)); return s.out()

def roll(r, l, a0, a1, n, m, ao=0.9, mitre=0.0):
    """a piece of a round bar along z, axis = x 0, y 0, from the angle a0 to a1 (0 = +x, -90 = down). It sits in the hinge of two sheets: open or folded, there is never a gap. mitre = 1: its ends are cut at 45 degrees like the walls, two of them close a corner"""
    s = Part(70); A = [rad(a0 + (a1 - a0) * i / n) for i in range(n + 1)]; I = [s.add([(r * C(a), r * S(a), e * (l / 2 + mitre * max(0.0, -r * S(a)))) for e in (-1, 1)], ao) for a in A]
    for p, q in zip(I, I[1:]): s.face([p[0], p[1], q[1], q[0]], m)
    f = s.F[0][0]; P = np.array([s.V[i] for i in f]); return s if np.dot(newell(P), P.mean(0) * [1, 1, 0]) > 0 else s.flip()

# ---------- THE GRIP of the two-hand things (Blender E, touch.glb): dark rubber 5 cm thick, a turquoise ring at both ends, two of them 34 cm apart. Here as a bar in front of a parcel, 16 cm from its face
GRIP = dict(at=0.17, out=0.16, r=0.025)
def grips(y, z, q=1, sg=-1):
    """the bar at the end sg (-1 = the side of the one who comes from -z) of a parcel whose face is at z"""
    g = GRIP; zz = sg * (z + g["out"]); n = 6 if q else 4; out = []
    if q:
        for s in (-1, 1):
            x = s * g["at"]; out += [tube([(x - 0.105, y, zz), (x + 0.105, y, zz)], g["r"], n, "rubber", soft=80)] + [tube([(x + e * 0.103, y, zz), (x + e * 0.120, y, zz)], 0.041, n, "use", ("use", "use"), soft=80) for e in (-1, 1)]
            out.append(tube([(s * 0.29, y, zz), (s * 0.36, y, zz - sg * 0.035), (s * 0.375, y, sg * (z - 0.02))], 0.042, n, "pearl", ("pearl", None), soft=80))
        out.append(tube([(-0.05, y, zz), (0.05, y, zz)], 0.042, n, "pearl", soft=80))
    else: out += [tube([(-0.375, y, sg * (z - 0.02)), (-0.33, y, zz), (0.33, y, zz), (0.375, y, sg * (z - 0.02))], 0.04, 4, ["pearl", "rubber", "pearl"][1], soft=80)]
    return out
