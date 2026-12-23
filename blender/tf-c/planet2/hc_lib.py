"""planet 2, HOT & COLD: colours and shapes. Every shape is written ONCE with roles (top, r1, r2 ...) and comes out twice, hot and cold, with the same outline: the words of this planet are opposites.
Axes as in the kit: y up, metres, players look to +z, +x is on their LEFT = the hot side."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import kit_lib as L
from kit_lib import *

def lin(h): return tuple(((c / 12.92) if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4) for c in ((h >> 16 & 255) / 255, (h >> 8 & 255) / 255, (h & 255) / 255))
# names that fit() of future.js reads: F_kind-number = this kind of material, keeps its own colour
for n, f, h in (("sand", "F_Matt-11", 0xf6c49c), ("stone", "F_Matt-12", 0xea7f55), ("stone2", "F_Matt-13", 0xd05a42), ("crust", "F_Matt-14", 0x7c2f3a), ("lava", "F_Glow-15", 0xff5a1c), ("lava2", "F_Glow-16", 0xff8f3a), ("copper", "F_Shell-17", 0xe8622e), ("copper2", "F_Shell-18", 0xc94a2c),
                ("snow", "F_Matt-21", 0xf4f8ff), ("ice", "F_Shell-22", 0x9ccbff), ("ice2", "F_Shell-23", 0x5f9cf2), ("ice3", "F_Shell-24", 0x3f6fd8), ("lake", "F_Shell-25", 0x86bdfb), ("frost", "F_Shell-26", 0xd3e9ff), ("cool", "F_Shell-27", 0x6fa8f4), ("cool2", "F_Shell-28", 0x4a7ee0),
                ("bow-1", "F_Glow-31", 0xff4a3a), ("bow-2", "F_Glow-32", 0xff9a30), ("bow-3", "F_Glow-33", 0xffe04a), ("bow-4", "F_Glow-34", 0x4fd06a), ("bow-5", "F_Glow-35", 0x3aa8ff), ("bow-6", "F_Glow-36", 0x7a62f0), ("ink", "F_Matt-41", 0x2a2347), ("cheek", "F_Matt-42", 0xff8f8a)):
    if n not in L.MATS: L.MATS.append(n); L.FILE[n] = f; L.LOOK[n] = (lin(h), 0.5, 0.0)
L.LIT = tuple(L.LIT) + ("lava", "lava2") + tuple(f"bow-{i}" for i in range(1, 7))
O, S, C, PI = (0, 0, 0), math.sin, math.cos, math.pi
def sm(a, b, x): t = min(1.0, max(0.0, (x - a) / (b - a))); return t * t * (3 - 2 * t)


class Side:
    """the roles: top = what lies on top, r1 light rock, r2 darker rock, deep = in the holes, liq / liq2 = lava or ice, band = the light line in the rock, skin / skin2 = painted machine parts, soft = how round the light runs over the edges"""
    def __init__(s, hot):
        s.hot, s.sg, s.name = hot, 1 if hot else -1, "hot" if hot else "cold"; s.soft = 52 if hot else 21
        s.top, s.r1, s.r2, s.deep, s.liq, s.liq2, s.band, s.skin, s.skin2, s.rim, s.tip = ("sand", "stone", "stone2", "crust", "lava", "lava2", "lava", "copper", "copper2", "crust", "lava2") if hot else ("snow", "ice", "ice2", "ice3", "lake", "frost", "frost", "cool", "cool2", "snow", "frost")
HOT, COLD = Side(True), Side(False)


def flatten(q): return [p for x in q for p in flatten(x)] if isinstance(q, (list, tuple)) else [q]
def blob(rx, rz, n=16, seed=0, amp=0.10):
    a = np.linspace(0, 2 * PI, n, endpoint=False); q = seed * 1.7; r = 1 + amp * (0.6 * np.sin(2 * a + q) + 0.5 * np.sin(3 * a + 2.3 * q) + 0.35 * np.sin(5 * a + 3.1 * q)); return np.stack([rx * r * np.cos(a), rz * r * np.sin(a)], 1)
def inset(P, d): R = np.linalg.norm(P, axis=1).mean(); return P * (1 - d / R)
def stack(P, rows, soft=50, lid=True, dark=1.4):
    """outline P, rows = [(height, inset, material of the strip above it)]; the last row is closed with its material"""
    y0 = rows[0][0]; s = Part(soft); s.loft([flat(inset(P, d), y) for y, d, _ in rows], [m for _, _, m in rows[:-1]], [0.66 + 0.34 * sm(y0, y0 + dark, y) for y, _, _ in rows], (None, rows[-1][2] if lid else None)); return s.out()
def up(s):
    """an open sheet: every face looks up"""
    s.F = [(I, m, t) if newell(np.array([s.V[i] for i in I]))[1] >= 0 else (I[::-1], m, None if t is None else t[::-1]) for I, m, t in s.F]; return s
def sky(s):
    """a sheet in one piece: as a whole it looks up, its faces stay in order"""
    return s.flip() if sum(newell(np.array([s.V[i] for i in I]))[1] for I, _, _ in s.F) < 0 else s
def recolour(s, f): s.F = [(I, f(m, np.mean([s.V[i] for i in I], 0)), t) for I, m, t in s.F]; return s
def lit_uv(s):
    """light without a line of its own still needs a place in uv"""
    s.F = [(I, m, t or ([(0, 0.5)] * len(I) if m in L.LIT else None)) for I, m, t in s.F]; return s
