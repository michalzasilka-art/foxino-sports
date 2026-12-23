"""CARGO MOON: the folding box itself. All pieces lie flat; fold.js turns the two sides as a whole. Pieces of a side: x 0 (the fold) .. 14 (the hinge of the flap), z -4 .. 4"""
from cg_lib import *

# what lies on a side, from the fold outwards: (x0, x1, material). The road is pale and empty, a kerb with a line of light closes it, behind it the cardboard is darker: there the parcels stand
STRIPES = [(0.0, 5.06, "card"), (5.06, 5.34, "milk"), (5.34, 12.7, "card2"), (12.7, 13.3, "lemon"), (13.3, PW, "card2")]

def side(l=MOD):
    z = l / 2; out = [lay(a, b, -z, z, 0.0, m) for a, b, m in STRIPES]; k = lay(5.165, 5.235, -z, z, 0.014, "glow"); out.append(k)
    out.append(look(quad([(0, -TH, -z), (PW, -TH, -z), (PW, -TH, z), (0, -TH, z)], "lemon", 0.8), (0, -1, 0))); out.append(look(quad([(PW, 0, -z), (PW, 0, z), (PW, -TH, z), (PW, -TH, -z)], "box", 0.9), (1, 0, 0))); return out

def cut(w, n):
    """a cut edge of cardboard, x 0 .. w, looks to -z, its top at y = 0: two sheets and the wave between them"""
    out = [look(quad([(0, y0, -o), (w, y0, -o), (w, y1, -o), (0, y1, -o)], m, a), (0, 0, -1)) for y0, y1, m, o, a in ((-0.09, 0.0, "box", 0.02, 1), (-TH + 0.09, -0.09, "kraft2", 0.0, 0.75), (-TH, -TH + 0.09, "box", 0.02, 0.9))]
    if n:
        s = Part(20); k = n * 4; X = np.linspace(0, w, k + 1); T = np.linspace(0, n, k + 1); y = lambda t: -TH / 2 + (TH / 2 - 0.12) * math.sin(t * PI)
        a = s.add([(x, y(t) + 0.045, -0.02) for x, t in zip(X, T)]); b = s.add([(x, y(t) - 0.045, -0.02) for x, t in zip(X, T)]); s.strip(a, b, "box", False); out.append(look(s, (0, 0, -1)))
    return out
def edge(q=1): return cut(PW, 9 if q else 0)          # the start of the left side; turned by 180 degrees it is the END of the right side. edge_r = the other two
def edge_r(q=1): return [p.tf(np.diag([1.0, 1.0, -1.0])) for p in edge(q)]

def flap(q=1, l=16.0, c=1.1):
    """the outer part that shuts the box at the end. Its hinge is x = 0; both ends are cut away a little"""
    z = l / 2; P = [(0.0, -z), (PW, -z + c), (PW, z - c), (0.0, z)]; out = [up(quad(flat(P, 0.0), "card2")), look(quad(flat(P, -TH), "lemon", 0.85), (0, -1, 0)), lay(0.9, 1.5, -z + 1.0, z - 1.0, 0.014, "lemon"), look(quad([(PW, 0, -z + c), (PW, 0, z - c), (PW, -TH, z - c), (PW, -TH, -z + c)], "box"), (1, 0, 0))]
    e = cut(PW, 7 if q else 0)
    for p in e: p.warp(lambda v: (v[0], v[1], v[2] - z + c * v[0] / PW))
    return out + e + [p.copy().tf(np.diag([1.0, 1.0, -1.0])) for p in e]

def tape(l=4.0):
    """half of the tape: its middle lies in the fold (x = 0), its outer edge glows: the way. Two of them, one on each side, lie in the fold like a V and flat like a band"""
    return [lay(0.0, 0.72, -l / 2, l / 2, 0.03, "lemon"), lay(0.72, 0.86, -l / 2, l / 2, 0.034, "way")]

def wall(q=1):
    """the end of the box: a square of 14 m on its point, stands at z = 0 and looks to -z. The folded box ends here"""
    h = PW / math.sqrt(2); D = [(0, 0), (h, h), (0, 2 * h), (-h, h)]; f = lambda k, z: [(x * k, h + (y - h) * k, z) for x, y in D]; out = [look(quad(f(1, 0.0), "card2"), (0, 0, -1)), look(quad(f(1, TH), "lemon", 0.85), (0, 0, 1))]
    s = Part(); A, B = s.add(f(0.90, -0.014)), s.add(f(0.865, -0.014)); s.strip(A, B, "lemon"); out.append(look(s, (0, 0, -1)))
    if q: out.append(look(quad([(x * 8.5, h + 0.4 + y * 8.5, -0.014) for x, y in heart(22)], "red"), (0, 0, -1)))
    return out

def prints(kind):
    """flat pictures on the cardboard: the arrow points to +x (away from the fold = up, when the side stands)"""
    P = {"arrow": SIGN["arrow"], "star": star(), "heart": heart(14)}[kind]; return [up(quad([(y * 4.0, 0.016, x * 4.0) for x, y in P], "kraft" if kind == "arrow" else "lemon2"))]

def post(q=1):
    """a small lamp beside the road"""
    n = 10 if q else 5
    return [lathe([(0.24, 0), (0.24, 0.06), (0.13, 0.13), (0.105, 0.95)] if q else [(0.20, 0), (0.105, 0.95)], n, "milk", [0.7, 0.8, 0.9, 1] if q else [0.7, 1], 60), lathe([(0.105, 0.95), (0.17, 1.0), (0.17, 1.14)] if q else [(0.12, 0.95), (0.17, 1.14)], n, "glow", 1, 60), lathe([(0.19, 1.14), (0.17, 1.22), (0, 1.27)] if q else [(0.18, 1.14), (0, 1.26)], n, "milk", 1, 60)]
