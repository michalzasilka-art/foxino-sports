"""THE FOLDING SHEET: big walls of cardboard that lie flat or stand up. Every wall is a piece of its own and starts at its hinge (x = 0, y = 0 = its upper side). A round hinge sits in every fold.
panel: x 0 (the fold) .. 14, z -4 .. 4, road 0 .. 5 clear. For the other half turn it by 180 degrees. panel-flap: the next wall, x 0 .. 14, z -8 .. 8"""
from cg_lib import *
RH = TH - 0.008                                       # the hinge is a little thinner than the cardboard: inside it nobody sees it

def panel(l=MOD):
    z = l / 2; G = "ground"; out = [lay(a, b, -z, z, 0.0, m, k) for a, b, m, k in ((0.0, 5.04, G, 1.0), (5.04, 5.36, "pearl", 1.0), (5.36, 12.7, G, 0.80), (12.7, 13.3, "lemon", 1.0), (13.3, PW, G, 0.80))]
    out.append(lay(5.16, 5.24, -z, z, 0.014, "glow"))                                               # the kerb and its line of light
    out.append(look(quad([(0, -TH, -z), (PW, -TH, -z), (PW, -TH, z), (0, -TH, z)], "lemon", 0.8), (0, -1, 0))); return out

def cut(w, n):
    """a cut edge of cardboard, x 0 .. w, looks to -z, its top at y = 0: two sheets and the wave between them; the dark inside lies 2 cm deeper"""
    out = [look(quad([(0, y0, -o), (w, y0, -o), (w, y1, -o), (0, y1, -o)], m, a), (0, 0, -1)) for y0, y1, m, o, a in ((-0.09, 0.0, "card", 0.0, 1), (-TH + 0.09, -0.09, "core", -0.02, 0.85), (-TH, -TH + 0.09, "card", 0.0, 0.9))]
    if n:
        s = Part(20); k = n * 4; X = np.linspace(0, w, k + 1); T = np.linspace(0, n, k + 1); y = lambda t: -TH / 2 + (TH / 2 - 0.137) * math.sin(t * PI)
        a = s.add([(x, y(t) + 0.045, 0.0) for x, t in zip(X, T)]); b = s.add([(x, y(t) - 0.045, 0.0) for x, t in zip(X, T)]); s.strip(a, b, "card", False); out.append(look(s, (0, 0, -1)))
    return out
def end(q=1, sg=1): return [p.tf(np.diag([1.0, 1.0, sg])) for p in cut(PW, 9 if q else 0)]          # panel-end-1 closes the end that looks to -z, panel-end-2 the one that looks to +z
def flap(q=1, l=16.0, c=0.9):
    """both ends are cut away a little, so two flaps never touch, only their hinges do"""
    z = l / 2; P = [(0.0, -z), (PW, -z + c), (PW, z - c), (0.0, z)]; out = [up(quad(flat(P, 0.0), "ground", 0.80)), look(quad(flat(P, -TH), "lemon", 0.85), (0, -1, 0)), lay(0.9, 1.5, -z + 1.0, z - 1.0, 0.014, "lemon"), look(quad([(PW, 0, -z + c), (PW, 0, z - c), (PW, -TH, z - c), (PW, -TH, -z + c)], "card"), (1, 0, 0))]
    e = cut(PW, 7 if q else 0)
    for p in e: p.warp(lambda v: (v[0], v[1], v[2] - z + c * v[0] / PW))
    return out + e + [p.copy().tf(np.diag([1.0, 1.0, -1.0])) for p in e]
def hinge(q=1, l=MOD): return [roll(RH, l, -180, 0, 8 if q else 5, "lemon", 0.82)]
def hinge_end(q=1):
    """closes a hinge at the open end of the sheet: a half disc, looks to -z; put it 3 cm inside"""
    n = 8 if q else 5; return [look(quad([(RH * C(a), RH * S(a), 0) for a in np.linspace(-PI, 0, n + 1)], "core", 0.9), (0, 0, -1))]

def tape(l=4.0):
    """half of a tape: its middle lies in the fold (x = 0), its outer edge glows: the way. Two of them, one on each side, are a V in the fold and a band when it is flat"""
    return [lay(0.0, 0.72, -l / 2, l / 2, 0.03, "lemon"), lay(0.72, 0.86, -l / 2, l / 2, 0.034, "way")]
def tape_line(l=4.0):
    """two lines of light 4.1 m apart: the way on a broad band"""
    return [lay(sg * 2.05 - 0.09, sg * 2.05 + 0.09, -l / 2, l / 2, 0.05, "way") for sg in (-1, 1)]
def prints(kind):
    """a flat picture, 2.9 m: the arrow points to +x"""
    P = {"arrow": SIGN["arrow"], "star": star(), "heart": heart(14)}[kind]; return [up(quad([(y * 4.0, 0.016, x * 4.0) for x, y in P], "colour"))]
def post(q=1):
    """a small lamp beside the road"""
    n = 8 if q else 5
    return [lathe([(0.24, 0), (0.22, 0.08), (0.105, 0.95)] if q else [(0.20, 0), (0.105, 0.95)], n, "pearl", [0.7, 0.9, 1] if q else [0.7, 1], 60), lathe([(0.105, 0.95), (0.17, 1.0), (0.17, 1.14)] if q else [(0.12, 0.95), (0.17, 1.14)], n, "glow", 1, 60), lathe([(0.19, 1.14), (0.15, 1.22), (0, 1.26)] if q else [(0.18, 1.14), (0, 1.26)], n, "pearl", 1, 60)]
def crater(r, q=1): return [lathe([(r * 1.25, 0.0), (r * 1.08, 0.20), (r * 0.95, 0.24), (r * 0.80, 0.12), (r * 0.66, 0.04), (0, 0.03)] if q else [(r * 1.25, 0.0), (r * 1.0, 0.24), (r * 0.66, 0.04), (0, 0.03)], 20 if q else 9, ["dune", "dune", "dune", "dune2", "dune2"] if q else ["dune", "dune", "dune2"], [0.9, 1, 1, 0.9, 0.85, 0.85] if q else [0.9, 1, 0.85, 0.85], 60)]

# ---------- THE CARTON: one box that folds. In the file it lies flat (all turns 0). carton (floor, 2 x 2 m) > carton-wall-1..4 (left, ahead, right, behind) > carton-lid-1..4
CW, CT = 2.0, 0.10
def wall(l, w, t, m, inn, q, tapes=0.0, mitre=True):
    """starts at its hinge, goes to +x (l long, w wide), its inner side is y = 0. Its two sides are cut at 45 degrees: standing up, two neighbours close the corner"""
    k = t - 0.003 if mitre else 0.0; T = [(0, -w / 2), (l, -w / 2), (l, w / 2), (0, w / 2)]; B = [(0, -w / 2 - k), (l, -w / 2 - k), (l, w / 2 + k), (0, w / 2 + k)]; s = Part(20); a, b = s.add(flat(T, 0.0)), s.add(flat(B, -t), 0.9); s.face(a, inn); s.face(b, m)
    for i in (0, 1, 2): s.face([a[i], a[(i + 1) % 4], b[(i + 1) % 4], b[i]], "card")
    s = s.outward(); out = [s]
    if tapes: out.append(look(quad([(l - tapes, -t - 0.012, -w / 2 + 0.02), (l - 0.004, -t - 0.012, -w / 2 + 0.02), (l - 0.004, -t - 0.012, w / 2 - 0.02), (l - tapes, -t - 0.012, w / 2 - 0.02)], "lemon"), (0, -1, 0)))
    return out
def carton(q=1):
    pre = "carton" if q else "carton-far"; h, t, w = CW, CT, CW; n = 3 if q else 1; g = t - 0.004; K = []
    fl = [lay(-w / 2, w / 2, -w / 2, w / 2, t, "inside", 0.92), look(quad([(-w / 2, 0, -w / 2), (w / 2, 0, -w / 2), (w / 2, 0, w / 2), (-w / 2, 0, w / 2)], "colour", 0.8), (0, -1, 0))]
    for i, yaw in enumerate((0, -90, 180, 90)):
        M = rot("y", yaw); outer = i in (0, 2); hh = h if outer else h - t - 0.006; at = M @ np.array([w / 2, 0, 0]) + [0, t, 0]
        fl.append(roll(g, w, -90, 0, n, "colour", mitre=1.0).tf(M, at)); W = wall(hh, w, t, "colour", "inside", q) + [roll(g, w, -90, 0, n, "colour", mitre=1.0).tf(t=(hh, 0, 0))]
        L_ = wall(w / 2 - 0.002, w + (2 * t - 0.010 if outer else -0.02), t, "colour", "inside", q, 0.17 if outer else 0.0, False); K.append(Node(f"{pre}-wall-{i + 1}", [p.tf(M) for p in W], at, [Node(f"{pre}-lid-{i + 1}", [p.tf(M) for p in L_], M @ np.array([hh, 0, 0]))]))
    return Node(pre, fl, O, K)
FOLD = [("z", 90), ("x", -90), ("z", -90), ("x", 90)]          # carton-wall-n and carton-lid-n: the axis and the turn that closes them
