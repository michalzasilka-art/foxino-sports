"""Rob: the parts, on their bones, at three levels of detail.   from rob_model import build, BONES"""
import math

import numpy as np

from rob_geo import Geo, rx, ry, rz, supel

GL = 1.18                                                         # how big his gloves are
# bone: (parent, place at rest)
BONES = {
    "Root": (None, (0, 0, 0)), "Hips": ("Root", (0, .675, 0)), "Spine": ("Hips", (0, .745, 0)), "Chest": ("Spine", (0, .805, 0)),
    "Neck": ("Chest", (0, 1.235, 0)), "Head": ("Neck", (0, 1.285, 0)), "Antenna1": ("Head", (0, 1.70, -.01)), "Antenna2": ("Antenna1", (0, 1.775, -.01)),
}
for s, q in (("L", 1), ("R", -1)):
    BONES.update({
        "Shoulder" + s: ("Chest", (.20 * q, 1.12, 0)), "Arm" + s: ("Shoulder" + s, (.372 * q, 1.12, 0)), "Fore" + s: ("Arm" + s, (.372 * q, .835, 0)),
        "Wrist" + s: ("Fore" + s, (.372 * q, .56, 0)), "Hand" + s: ("Wrist" + s, (.372 * q, .56, 0)), "Fingers" + s: ("Hand" + s, (.372 * q, .56 - .142 * GL, .004)), "Tips" + s: ("Fingers" + s, (.372 * q, .56 - .208 * GL, .004)),
        "Thumb" + s: ("Hand" + s, ((.372 + .078 * GL) * q, .56 - .055 * GL, .018 * GL)),
        "Thigh" + s: ("Hips", (.145 * q, .625, 0)), "Shin" + s: ("Thigh" + s, (.145 * q, .375, 0)), "Foot" + s: ("Shin" + s, (.145 * q, .125, -.012)),
    })
AT = {b: np.array(p, float) for b, (_, p) in BONES.items()}

HEAD = dict(c=(0, 1.475, 0), a=.262, b=.206, f=.238, back=.236, e=2.35)      # centre, half width, half height, depth in front, depth behind
SCR = dict(a=.166, b=.126, e=3.3)                                             # the screen's outline


def N(lod, *n):
    return n[lod]


def grp(G):
    G.ngrp += 1
    return G.ngrp


def hoop(G, y, r, h, t, lod, ramp="indigo", flat=True):
    """rows of a turned shape: a raised round ring of another colour"""
    k = dict(ramp=ramp, grp=grp(G), flat=0.5)
    if lod == 0 and flat:
        return [(y - h / 2, r, k), (y - h * .3, r + t, k), (y + h * .3, r + t, k), (y + h / 2, r)]
    if lod < 2:
        return [(y - h / 2, r, k), (y, r + t * 1.1, k), (y + h / 2, r)]
    return [(y - h / 2, r, k), (y + h / 2, r)]


def groove(G, y, r, w, d, lod, ramp="indigo"):
    """a panel line: a real groove, dark at the bottom"""
    if lod:
        return []
    k = dict(ramp=ramp, grp=grp(G), flat=0.35)
    return [(y - w, r, k), (y, r - d, k), (y + w, r)]


# ------------------------------------------------------------------ the head
def rays(n):
    """directions round the face, close together at the corners of the screen; the first one points to +x"""
    out = []
    for i in range(n):
        c, s = supel(2 * math.pi * i / n, 2.1)
        out.append(math.atan2(s * SCR["b"], c * SCR["a"]))
    return out


def reach(al, a, b, e):
    return (abs(math.cos(al) / a) ** e + abs(math.sin(al) / b) ** e) ** (-1 / e)


def head_pt(al, ph, lift=0.0):
    """a point of the head: al = direction seen from the front, ph = 0 the middle of the face .. pi the back"""
    H = HEAD
    r = reach(al, H["a"], H["b"], H["e"]) * math.sin(ph)
    d = H["f"] if ph < math.pi / 2 else H["back"]
    p = np.array([math.cos(al) * r, math.sin(al) * r, d * math.cos(ph)])
    n = np.array([p[0] / H["a"] ** 2, p[1] / H["b"] ** 2, p[2] / d ** 2])
    return p + n / np.linalg.norm(n) * lift + H["c"]


def edge_ph(al, k):
    """how far out on the head the screen's edge x k lies"""
    return math.asin(min(.999, reach(al, SCR["a"], SCR["b"], SCR["e"]) * k / reach(al, HEAD["a"], HEAD["b"], HEAD["e"])))


def screen_z(x, y, lift=0.0):
    r, al = math.hypot(x, y), math.atan2(y, x)
    ph = math.asin(min(1, r / reach(al, HEAD["a"], HEAD["b"], HEAD["e"])))
    return HEAD["f"] * math.cos(ph) - .006 + lift


def head(G, lod):
    n = N(lod, 28, 16, 10)
    A = rays(n)
    G.use(bone="Head", mat="M_ToyShiny", ramp="turq", y0=1.24, y1=1.70, ao=1)
    rim = dict(ramp="rim", grp=grp(G), y0=1.30, y1=1.62)
    er = lambda k, l: [head_pt(a, edge_ph(a, k), l) for a in A]
    if lod == 0:
        L = [(er(.985, -.014), rim), (er(1.03, .007), rim), (er(1.11, .009), rim), (er(1.17, .001), dict(ramp="indigo", grp=grp(G), flat=.4))]
    elif lod == 1:
        L = [(er(.985, -.012), rim), (er(1.06, .009), rim), (er(1.17, .001), {})]
    else:
        L = [(er(.985, -.008), rim), (er(1.16, .004), {})]
    ph1 = [edge_ph(a, 1.2) for a in A]
    out = lambda t, l=0.0: [head_pt(a, p + (math.pi / 2 - p) * t, l) for a, p in zip(A, ph1)]
    behind = lambda t: [head_pt(a, math.pi / 2 * (1 + t)) for a in A]
    if lod == 0:
        g = dict(ramp="indigo", grp=grp(G), flat=.4)
        L += [(out(.0, -.001), {}), (out(.40), {}), (out(.80), g), (out(.82, -.006), g), (out(.84), {}), (out(1.0), {}), (behind(.26), {}), (behind(.51), {}), (behind(.76), {})]
    elif lod == 1:
        L += [(out(.55), {}), (out(1), {}), (behind(.5), {})]
    else:
        L += [(out(.55), {}), (out(1), {}), (behind(.56), {})]
    L += [([head_pt(0, math.pi)], {})]
    G.rings(L)
    # the cap on top with the antenna's foot
    m = N(lod, 12, 8, 5)
    G.use(ramp="turq", y0=1.60, y1=1.72)
    G.place((0, 0, -.01))
    me = dict(ramp="metal", mat="M_ToyMetal", grp=grp(G), flat=.6)
    if lod == 0:
        G.lathe([(1.655, .098, dict(ramp="indigo", grp=grp(G), flat=.5)), (1.672, .092), (1.694, .068), (1.706, .022, me), (1.722, .018, me), (1.724, 0)], m)
    elif lod == 1:
        G.lathe([(1.655, .096), (1.692, .070), (1.712, 0)], m)
    else:
        G.lathe([(1.655, .095), (1.695, .06), (1.708, 0)], m)
    G.place()
    # the ears
    t0 = len(G.F)
    G.use(ramp="orange", y0=1.38, y1=1.57)
    G.place((.243, 1.475, 0), rz(-math.pi / 2))                   # (y of the turned shape = outwards)
    ink, lamp = dict(ramp="indigo", grp=grp(G), flat=.5), dict(ramp="rim", grp=grp(G), flat=.6)
    if lod == 0:
        G.lathe([(-.012, .079), (.022, .079), (.034, .068), (.037, .055, ink), (.048, .048, ink), (.050, .036, lamp), (.057, 0)], m)
    elif lod == 1:
        G.lathe([(-.010, .078), (.028, .076), (.040, .052, ink), (.052, 0)], m)
    else:
        G.lathe([(0, .076), (.036, .060), (.044, 0)], m)
    G.place()
    G.mirror(t0)


def screen(lod):
    G = Geo()
    A = rays(N(lod, 28, 16, 10))
    cy = HEAD["c"][1]
    G.use(bone="Head", mat="M_ToyGlow", ramp="ink", flat=.5)
    L = [([(0, cy, screen_z(0, 0))], {})]
    for k in N(lod, (.55, 1.0), (.6, 1.0), (1.0,)):
        q = [(math.cos(a) * reach(a, SCR["a"], SCR["b"], SCR["e"]) * k, math.sin(a) * reach(a, SCR["a"], SCR["b"], SCR["e"]) * k) for a in A]
        L.append(([(x, cy + y, screen_z(x, y)) for x, y in q], {}))
    G.rings(L)
    for i, p in enumerate(G.V):
        G.UV[i] = (p[0] / (2 * SCR["a"]) + .5, .5 - (p[1] - cy) / (2 * SCR["b"]))      # (glTF: v runs down)
    return G


# ------------------------------------------------------------------ the faces: flat light shapes just in front of the screen
def on_screen(G, q, lift=.004):
    return G.v((q[0], q[1] + HEAD["c"][1], screen_z(q[0], q[1], lift)))


def ribbon(G, pts, w):
    P = [np.array(p, float) for p in pts]
    n = len(P)
    T = [P[min(i + 1, n - 1)] - P[max(i - 1, 0)] for i in range(n)]
    T = [t / np.linalg.norm(t) for t in T]
    S = [np.array([-t[1], t[0]]) for t in T]                      # (left of the way)
    L, R = [on_screen(G, p + s * w) for p, s in zip(P, S)], [on_screen(G, p - s * w) for p, s in zip(P, S)]
    for i in range(n - 1):
        G.quad(R[i], R[i + 1], L[i + 1], L[i])
    cap = lambda i, a0: [on_screen(G, P[i] + (S[i] * math.cos(a0 + math.pi * q) - T[i] * math.sin(a0 + math.pi * q)) * w) for q in (.25, .5, .75)]
    a = [L[0], *cap(0, 0), R[0]]                                  # (round the start: from the left side over the back to the right)
    b = [R[-1], *cap(n - 1, math.pi), L[-1]]
    for c in (a, b):
        for j in range(1, len(c) - 1):
            G.tri(c[0], c[j], c[j + 1])


def blob(G, out):
    m, R = on_screen(G, np.mean(out, axis=0)), [on_screen(G, q) for q in out]
    for i in range(len(R)):
        G.tri(m, R[i], R[(i + 1) % len(R)])


def faces():
    X, F, n = .070, {}, 18

    def new():
        g = Geo()
        g.use(bone="Head", mat="M_ToyGlow", ramp="eye", y0=1.42, y1=1.53)
        return g

    def lid(sx, sy, cut, slope, dx, dy, e):                       # an upright oval whose top is cut by a slanted lid
        for s in (1, -1):
            o = []
            for i in range(n):
                c, d = supel(2 * math.pi * i / n, e)
                x, y = c * sx, d * sy
                o.append((s * (x + X + dx), min(y, cut + slope * x) + dy))
            blob(G, o if s > 0 else o[::-1])
    G = F["happy"] = new()
    for s in (1, -1):
        ribbon(G, [(s * X + .037 * math.cos(math.radians(172 - 164 * i / 8)), -.022 + .041 * math.sin(math.radians(172 - 164 * i / 8))) for i in range(9)], .0105)
    G = F["focus"] = new()                                        # (the lid falls towards the nose)
    lid(.034, .047, .026, .40, -.004, -.004, 2.4)
    G = F["sad"] = new()                                          # (the lid falls outwards, the eyes sit lower)
    lid(.036, .042, .006, -.62, 0, -.016, 2.2)
    G = F["surprise"] = new()
    for s in (1, -1):
        a, b = [[on_screen(G, (s * X + p * math.cos(2 * math.pi * i / n), .006 + q * math.sin(2 * math.pi * i / n))) for i in range(n)] for p, q in ((.024, .031), (.041, .049))]
        for i in range(n):
            G.quad(a[i], b[i], b[(i + 1) % n], a[(i + 1) % n])
    G = F["laugh"] = new()
    for s in (1, -1):
        ribbon(G, [(s * (X + .030), .032), (s * (X + .004), .014), (s * (X - .022), -.002), (s * (X + .004), -.018), (s * (X + .030), -.036)], .0100)
    G = F["blink"] = new()
    for s in (1, -1):
        ribbon(G, [(s * X - .032, -.008), (s * X - .016, -.011), (s * X, -.012), (s * X + .016, -.011), (s * X + .032, -.008)], .0085)
    return F


def heart(lod):
    G = Geo()
    n = N(lod, 16, 10, 8)
    G.use(bone="Antenna2", mat="M_ToyShiny", ramp="heart", y0=1.835, y1=1.95)
    c, H = np.array((0, 1.893, -.01)), []
    for i in range(n):
        t = 2 * math.pi * i / n + (math.pi / n if n == 8 else 0)
        H.append((16 * math.sin(t) ** 3 / 17 * .061, (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t) + 2.5) / 15 * .056))
    H = H[::-1]                                                   # (turning x -> y)
    d = .034
    R = lambda k, z: [c + (x * k, y * k, z) for x, y in H]
    f = N(lod, ((.62, .86), (.92, .48)), ((.80, .72),), ())
    G.rings([([c + (0, 0, d)], {})] + [(R(k, z * d), {}) for k, z in f] + [(R(1, 0), {})] + [(R(k, -z * d), {}) for k, z in f[::-1]] + [([c - (0, 0, d)], {})])
    return G


def antenna(G, lod):
    r = N(lod, .0085, .0095, .011)
    m = N(lod, 6, 5, 3)
    G.use(bone="Antenna1", mat="M_ToyMetal", ramp="metal", y0=1.68, y1=1.86)
    G.tube([(0, 1.712, -.01), (0, 1.782, -.01)], [r, r], m, 0, 0)
    if lod == 0:
        G.ball((0, 1.782, -.01), .0135, 6, 4)
    G.use(bone="Antenna2")
    G.tube([(0, 1.776, -.01), (0, 1.862, -.01)], [r, r * .9], m, 0, 0)


# ------------------------------------------------------------------ the body
TORSO = [(.785, .190), (.800, .226), (.850, .276), (.910, .311), (.985, .336), (1.050, .344), (1.110, .338), (1.160, .314), (1.200, .270), (1.232, .214)]
T_SZ, T_E = .83, 2.2


def torso_r(y):
    return float(np.interp(y, [q[0] for q in TORSO], [q[1] for q in TORSO]))


def torso_pt(x, y, lift=0.0, side=1):
    def z(x, y):
        r = torso_r(y)
        return r * T_SZ * max(0.0, 1 - (abs(x) / r) ** T_E) ** (1 / T_E)
    e = .02
    n = np.array([-(z(x + e, y) - z(x - e, y)) / (2 * e), -(z(x, y + e) - z(x, y - e)) / (2 * e), 1.0])
    p = np.array([x, y, z(x, y)]) + n / np.linalg.norm(n) * lift
    return p * (1, 1, side)


HATCH = dict(y=.957, a=.124, b=.086, e=4.2)


def outline(n, a, b, e, d=0.0):
    """round-cornered box, points close at the corners; d = grown by"""
    out = []
    for i in range(n):
        c, s = supel(2 * math.pi * i / n, 2.6)
        al = math.atan2(s * b, c * a)
        r = reach(al, a + d, b + d, e)
        out.append((r * math.cos(al), r * math.sin(al)))
    return out


def body(G, lod):
    n = N(lod, 22, 14, 9)

    def warp(p):                                                  # the big shell; the panel line climbs over the hatch
        f = max(0.0, p[2] / (math.hypot(p[0], p[2]) + 1e-9)) ** 1.3
        w = max(0.0, 1 - abs(p[1] - 1.062) / .11)
        return p + (0, .036 * f * w * w * (3 - 2 * w), 0)
    G.use(bone="Chest", mat="M_ToyShiny", ramp="turq", y0=.76, y1=1.25, ao=1)
    dk = dict(ramp="indigo", grp=grp(G), flat=.35)
    if lod == 0:
        P = [(.800, .150, dk), (.783, .190, dk), (.791, .216), (.845, .273), (.910, .311), (.985, .336)] + groove(G, 1.056, .3435, .0055, .008, lod) + [(1.110, .338), (1.160, .314), (1.200, .270), (1.232, .214)]
    elif lod == 1:
        P = [(.784, .160, dk), (.790, .216), (.860, .284), (.960, .331), (1.070, .344), (1.160, .314), (1.232, .214)]
    else:
        P = [(.784, .19), (.860, .285), (1.040, .344), (1.170, .305), (1.232, .214)]
    G.lathe(P, n, 1, T_SZ, T_E, warp)
    # collar and neck
    G.use(ramp="indigo", y0=1.18, y1=1.27)
    if lod == 0:
        P = [(1.214, .238), (1.240, .234), (1.251, .206), (1.232, .158, dict(ramp="dark", flat=.12)), (1.212, .095)]      # (the last ring lies under the neck: no slit when he bends)
    else:
        P = [(1.214, .238), (1.248, .220), (1.236, .160, dict(ramp="dark", flat=.12)), (1.214, .09)] if lod == 1 else [(1.216, .232), (1.246, .20), (1.236, .12)]
    G.lathe(P, N(lod, 18, 12, 8), 1, .86, 2.1)
    G.use(bone="Neck", mat="M_Toy", ramp="dark", y0=1.20, y1=1.30)
    G.lathe([(1.110, .130), (1.215, .152), (1.250, .156), (1.292, .144), (1.385, .116)] if lod == 0 else [(1.11, .135), (1.24, .154), (1.385, .118)] if lod == 1 else [(1.12, .150), (1.37, .128)], N(lod, 12, 8, 6), 1, .86)      # (reaches far into the head and the chest: no gap when he leans and looks up)
    # the hatch's frame
    k, H = N(lod, 18, 12, 8), HATCH
    G.use(bone="Chest", mat="M_ToyShiny", ramp="dark", y0=.80, y1=1.10)
    R = [(-.004, .003), (.004, .020), (.025, .021), (.033, .010), (.034, -.012)] if lod == 0 else [(-.003, .003), (.008, .021), (.032, -.010)] if lod == 1 else [(-.002, .012), (.034, -.02)]
    G.rings([([torso_pt(x, y + H["y"], l) for x, y in outline(k, H["a"], H["b"], H["e"], d)], {}) for d, l in R])
    # the pack on his back: a round-cornered plate with three slots
    G.use(bone="Chest", mat="M_ToyShiny", ramp="turqd", y0=.86, y1=1.16)
    back = lambda a, b, e, cy, d, l, nn: [torso_pt(-x, y + cy, l, -1) for x, y in outline(nn, a, b, e, d)]      # (-x: it turns the right way round seen from behind)
    if lod < 2:
        edge = dict(ramp="indigo", grp=grp(G), flat=.45)
        L = [(-.022, .035, {}), (0, .030, edge), (.017, .012, edge), (.018, -.02, {})] if lod == 0 else [(-.004, .032, edge), (.018, -.012, {})]
        G.rings([([torso_pt(0, 1.02, .036, -1)], {})] + [(back(.135, .105, 3.6, 1.02, d, l, N(lod, 16, 10)), q) for d, l, q in L])
        if lod == 0:
            for j in range(3):
                y, w = 1.060 - j * .040, .072 - j * .010
                G.use(mat="M_ToyGlow", ramp="glow", flat=.55)
                G.rings([([torso_pt(0, y, .042, -1)], {}), (back(w, .0085, 2.4, y, 0, .041, 8), dict(mat="M_ToyShiny", ramp="indigo", flat=.4)), (back(w, .0085, 2.4, y, .006, .032, 8), {})])
    # waist: soft dark rings
    G.use(bone="Spine", mat="M_Toy", ramp="dark", y0=.70, y1=.84, flat=None)
    G.lathe([(.716, .140), (.738, .174), (.760, .160), (.782, .174), (.806, .146)] if lod == 0 else [(.72, .150), (.765, .174), (.80, .150)] if lod == 1 else [(.72, .165), (.80, .165)], N(lod, 14, 10, 7), 1, .84)
    # hips
    G.use(bone="Hips", mat="M_ToyShiny", ramp="turq", y0=.54, y1=.76)
    if lod == 0:
        P = [(.550, 0), (.558, .085), (.600, .164), (.645, .206)] + hoop(G, .674, .216, .030, .009, lod) + [(.712, .212), (.729, .194, dict(ramp="indigo", grp=grp(G), flat=.35)), (.722, .140)]
    elif lod == 1:
        P = [(.552, 0), (.590, .152)] + hoop(G, .674, .214, .034, .009, lod) + [(.728, .190), (.722, .140)]
    else:
        P = [(.555, 0), (.60, .160), (.68, .218), (.728, .190)]
    G.lathe(P, N(lod, 16, 11, 7), 1, .82, 2.3)


def hatch(lod):
    """the glowing window: a warm room, a battery can, a flash"""
    G = Geo()
    H = HATCH
    k = N(lod, 18, 12, 8)
    pt = lambda x, y, l: torso_pt(x, y + H["y"], l)
    fade = lambda p: 1.0 - 1.15 * max(abs(p[0]) / H["a"], abs(p[1] - H["y"]) / H["b"])      # (yellow in the middle, deep orange at the edge)
    G.use(bone="Chest", mat="M_ToyGlow", ramp="glow", fade=fade)
    G.rings([([pt(0, 0, .006)], {})] + [([pt(x * f, y * f, .006) for x, y in outline(k, H["a"], H["b"], H["e"], -.002)], {}) for f in N(lod, (.55, 1.0), (1.0,), (1.0,))])
    if lod < 2:
        s = N(lod, 6, 4)
        G.use(ramp="can", y0=.885, y1=1.03, fade=None)
        rows, lidc = [], dict(ramp="can", grp=grp(G), flat=.2)   # (the lids never bright: bolt and two bars read like a letter)
        for y, w in ((-.066, .038), (-.056, .046), (.050, .046), (.061, .036)) if lod == 0 else ((-.064, .042), (.058, .042)):
            rows.append([G.v(pt(w * math.sin(-math.pi / 2 + math.pi * i / s), y, N(lod, .008, .003) + .020 * math.cos(-math.pi / 2 + math.pi * i / s) * (w / .044))) for i in range(s + 1)])
        for a, b in zip(rows, rows[1:]):
            for i in range(s):
                G.quad(a[i], a[i + 1], b[i + 1], b[i], **({} if a is rows[-3 if lod == 0 else 0] else lidc))
    B = [(.004, .046), (-.026, -.008), (-.003, -.008), (-.012, -.052), (.026, .010), (.004, .010), (.018, .046)]
    kk = 1.0 if lod < 2 else 1.25
    l0 = N(lod, .031, .0165, .010)
    G.use(ramp="bolt", y0=.90, y1=1.0, fade=None)
    top = [G.v(pt(x * kk, y * kk - .002, l0 + .004)) for x, y in B]
    for a, b, c in ((0, 1, 5), (1, 2, 5), (2, 4, 5), (2, 3, 4), (0, 5, 6)):
        G.tri(top[a], top[b], top[c])
    if lod == 0:
        G.use(ramp="oranged", flat=.5)
        low = [G.v(pt(x * 1.16, y * 1.10 - .002, l0 - .004)) for x, y in B]
        for i in range(len(B)):
            j = (i + 1) % len(B)
            G.quad(low[i], low[j], top[j], top[i])
    return G


# ------------------------------------------------------------------ arms, hands
def arm(G, lod):
    t0 = len(G.F)
    n = N(lod, 11, 7, 5)
    # the socket in the body's side
    G.use(bone="Chest", mat="M_ToyShiny", ramp="indigo", y0=1.0, y1=1.24)
    G.place((.272, 1.12, 0), rz(-math.pi / 2 + .10))
    G.lathe([(0, .122), (.044, .120), (.056, .106), (.050, .088)] if lod == 0 else [(.01, .122), (.054, .104)] if lod == 1 else [(0, .12), (.054, .10)], N(lod, 14, 10, 7))
    if lod == 0:
        G.place(AT["ShoulderL"])
        G.use(bone="ShoulderL", mat="M_ToyMetal", ramp="metal", y0=1.02, y1=1.22)
        G.tube([(.05, 0, 0), (.150, 0, 0)], [.060, .060], 8, 0, 0)
    # upper arm: a round shoulder that runs into a ringed barrel
    o = AT["ArmL"]
    G.place(o)
    G.use(bone="ArmL", mat="M_ToyShiny", ramp="turq", y0=o[1] - .24, y1=o[1] + .11)
    top = [(math.sin(a) * .108, math.cos(a) * .108 if a < 1.57 else 0) for a in (math.radians(q) for q in N(lod, (-10, 24, 56, 90), (0, 45, 90), (0, 50, 90)))]
    dk = dict(ramp="indigo", grp=grp(G), flat=.35)
    lo = [(-.200, 0, dk), (-.214, .066, dk), (-.208, .080), (-.170, .088)] if lod == 0 else [(-.205, 0, dk), (-.210, .076)] if lod == 1 else [(-.212, .076)]
    G.lathe(lo + hoop(G, -.105, .0925, .034, .008, lod, flat=False) + ([(-.050, .1015)] if lod == 0 else []) + top, n)
    # elbow: a soft sleeve and a hinge pin
    f = AT["ForeL"]
    G.use(mat="M_Toy", ramp="dark", y0=f[1] - .07, y1=f[1] + .10)
    G.lathe([(-.347, 0), (-.329, .044), (-.285, .062), (-.200, .053)] if lod == 0 else [(-.345, 0), (-.285, .062), (-.200, .053)], N(lod, 9, 6, 4))
    if lod < 2:
        G.place(f, rz(math.pi / 2))
        G.use(mat="M_ToyMetal", ramp="metal", y0=f[1] - .07, y1=f[1] + .07)
        G.lathe([(-.074, 0), (-.074, .030), (-.066, .040), (.066, .040), (.074, .030), (.074, 0)] if lod == 0 else [(-.072, 0), (-.070, .036), (.070, .036), (.072, 0)], N(lod, 9, 5))

    # forearm: broad and strong, open at the inner side of the elbow
    def cut(p):
        return p - (0, .034 * max(0.0, p[2] / .09) * max(0.0, 1 + (p[1] + .03) / .09), 0) if p[1] > -.12 else p
    G.place(f)
    G.use(bone="ForeL", mat="M_ToyShiny", ramp="turq", y0=f[1] - .26, y1=f[1] + .02)
    dk = dict(ramp="indigo", grp=grp(G), flat=.30)
    if lod == 0:
        P = [(-.224, 0, dk), (-.240, .064, dk), (-.240, .080)] + hoop(G, -.205, .0885, .032, .008, lod, flat=False) + [(-.150, .101), (-.095, .103), (-.050, .090), (-.030, .074, dk), (-.040, .056, dk), (-.062, 0)]
    elif lod == 1:
        P = [(-.230, 0, dk), (-.238, .080)] + hoop(G, -.205, .0885, .034, .008, lod) + [(-.110, .103), (-.030, .074, dk), (-.055, 0)]
    else:
        P = [(-.236, .082), (-.110, .103), (-.030, .074), (-.055, 0)]
    G.lathe(P, n, warp=cut)
    if lod == 0:                                                 # the elbow pad
        G.use(ramp="turqd", y0=f[1] - .06, y1=f[1] + .06)
        G.place(f + (0, -.004, -.026), rx(-math.pi / 2) @ np.diag([1, 1, 1.12]))
        G.lathe([(0, .064), (.034, .055), (.054, 0)], 9)
    # the rod inside the forearm: it shows when the hand shoots out
    h = AT["HandL"]
    G.place(h)
    G.use(bone="WristL", mat="M_ToyMetal", ramp="metal", y0=h[1] - .03, y1=h[1] + .22)
    G.tube([(0, -.012, 0), (0, N(lod, .225, .225, .12), 0)], [N(lod, .046, .046, .048)] * 2, N(lod, 10, 6, 4), 0, 0)
    if lod == 0:
        G.lathe([(-.034, 0), (-.022, .050), (.002, .060), (.026, .050)], 10)
    G.place()
    return t0


def glove(G, lod):
    """a goalkeeper's glove: broad cuff, thick palm with a soft inside, four round fingers and a thumb"""
    n, B = N(lod, 12, 8, 6), np.eye(3) * GL
    o = AT["HandL"]
    G.place(o, B)
    G.use(bone="HandL", mat="M_Toy", ramp="orange", y0=o[1] - .17, y1=o[1] + .03)
    c, od, dk = dict(ramp="indigo", grp=grp(G), flat=.5), dict(ramp="oranged", grp=grp(G), flat=.55), dict(ramp="indigo", grp=grp(G), flat=.2)
    if lod == 0:
        P = [(-.157, 0), (-.152, .070), (-.126, .096), (-.080, .096), (-.050, .079), (-.036, .067, c), (-.024, .077, c), (-.012, .069, od), (.022, .080, dk), (.020, .060, dk), (.012, 0)]
    elif lod == 1:
        P = [(-.156, 0), (-.146, .080), (-.100, .097), (-.036, .068, c), (-.012, .070, od), (.022, .080, dk), (.012, 0)]
    else:
        P = [(-.150, 0), (-.120, .096), (-.030, .070), (.020, .080), (.012, 0)]

    def sq(p):                                                    # flat palm, round cuff
        k = min(1.0, max(0.0, (p[1] + .06) / .05))
        return np.array([p[0] * (1 - .10 * k), p[1], p[2] * (.50 + .42 * k)])
    G.lathe(P, n, 1, 1, 2.5, warp=sq)
    if lod < 2:                                                  # the soft inside
        G.use(ramp="palm", y0=o[1] - .16, y1=o[1])
        k = N(lod, 10, 7)
        z = lambda x, y: .0475 * max(0.0, 1 - (abs(x) / .098) ** 2.5) ** .4 * (1 - max(0, -y - .125) * 6)
        pt = lambda x, y, l: (x, y - .088, z(x, y - .088) + l)
        G.rings([([pt(0, 0, .0075)], {})] + [([pt(a * q, b * q, l) for a, b in outline(k, .066, .052, 3)], {}) for q, l in ((.86, .0065), (1.0, -.004))])
    # fingers
    f, t = AT["FingersL"], AT["TipsL"]
    m = N(lod, 6, 4, 5)
    G.use(ramp="orange", y0=f[1] - .16, y1=f[1] + .06)
    if lod < 2:
        for i in range(4):
            x = -.0675 + i * .045
            sp, ln, r = x * 1.05, (.90, 1.0, 1.02, .88)[i], (.0255, .0272, .0272, .0245)[i]
            a, b, e = np.array((x, .014, 0)), np.array((x + sp * .066, -.068 * ln, 0)), np.array((x + sp * .132, -.118 * ln, 0))
            G.place(f, B)
            G.use(bone="FingersL")
            G.tube([a, b], [r, r * 1.02], m, 0, 1 - lod, (1, 1.05), phase=.5)
            G.use(bone="TipsL")
            G.tube([b + (0, .004, 0), e], [r * .98, r * .92], m, 0, 2 - lod, (1, 1.05), phase=.5)
    else:
        G.place(f, B)
        G.use(bone="FingersL")
        G.tube([(0, .01, 0), (0, -.066, 0)], [.088, .088], m, 0, 0, (1, .32))
        G.use(bone="TipsL")
        G.tube([(0, -.066, 0), (0, -.116, 0)], [.088, .074], m, 0, 1, (1, .32))
    h = AT["ThumbL"]
    G.place(h, B)
    G.use(bone="ThumbL", y0=h[1] - .09, y1=h[1] + .05)
    G.tube([(-.030, .024, -.008), (.010, -.014, .004), (.030, -.062, .012)], [.030, .0295, .0265], N(lod, 6, 4, 4), 0, N(lod, 2, 1, 1))
    G.place()


# the racket in his right hand (node RacketR: 0 = the grip, head along +y, strings facing +-z), in the frame of HandR
RK_AT = np.array([0, -.115, .064])
RK_R = np.array([[-.6, -.8, 0], [.8, -.6, 0], [0, 0, 1.0]])
SWEET = .367                                                      # from the grip to the middle of the strings (Blender G's racket.glb)


def robohand(G, lod):
    """his own hand (Tennis): a dark palm with a turquoise plate on its back, dark fingers with turquoise tips"""
    n = N(lod, 12, 8, 6)
    o = AT["HandL"]
    G.place(o)
    G.use(bone="HandL", mat="M_Toy", ramp="dark", y0=o[1] - .19, y1=o[1] + .03)
    c, st, dk = dict(ramp="indigo", grp=grp(G), flat=.4), dict(ramp="metal", mat="M_ToyMetal", grp=grp(G), flat=.5), dict(ramp="indigo", grp=grp(G), flat=.2)
    if lod == 0:
        P = [(-.178, 0), (-.174, .060), (-.152, .080), (-.092, .082), (-.054, .066), (-.040, .055, st), (-.030, .062, st), (-.014, .060, c), (-.008, .066, c), (.018, .066, dk), (.008, .048, dk), (-.012, 0)]
    elif lod == 1:
        P = [(-.177, 0), (-.160, .078), (-.090, .082), (-.040, .057, st), (-.012, .062, c), (.018, .066, dk), (.008, 0)]
    else:
        P = [(-.174, 0), (-.140, .080), (-.034, .058), (.016, .066), (.008, 0)]

    def sq(p):
        k = min(1.0, max(0.0, (p[1] + .062) / .04))
        return np.array([p[0], p[1], p[2] * (.48 + .46 * k)])
    G.lathe(P, n, 1, 1, 2.5, warp=sq)
    G.place(o, ry(math.pi))                                       # the plate on the back of the hand
    G.use(mat="M_ToyShiny", ramp="turq", y0=o[1] - .18, y1=o[1] - .02)
    k = N(lod, 12, 8, 6)
    z = lambda x: .0385 * max(0.0, 1 - (abs(x) / .082) ** 2.5) ** .4
    pt = lambda x, y, l: (x, y - .110, z(x) + l)
    G.rings([([pt(0, 0, .017)], {})] + [([pt(a * q, b * q, l) for a, b in outline(k, .064, .057, 3)], {}) for q, l in N(lod, ((.62, .016), (.92, .011), (1.0, -.010)), ((.80, .014), (1.0, -.006)), ((1.0, .004),))])
    f = AT["FingersL"]
    m = N(lod, 6, 4, 5)
    fin, tip = dict(bone="FingersL", mat="M_Toy", ramp="dark", y0=f[1] - .12, y1=f[1] + .06), dict(bone="TipsL", mat="M_ToyShiny", ramp="turq", y0=f[1] - .16, y1=f[1] - .04)
    G.place(f)
    if lod < 2:
        for i in range(4):
            x = -.0615 + i * .041
            sp, ln, r = x * .9, (.90, 1.0, 1.02, .86)[i], (.0190, .0200, .0200, .0185)[i]
            a, b, e = np.array((x, .016, 0)), np.array((x + sp * .08, -.078, 0)), np.array((x + sp * .16, -.078 - .050 * ln, 0))
            G.use(**fin)
            G.tube([a, b], [r, r], m, 0, 1 - lod, phase=.5)
            G.use(**tip)
            G.tube([b + (0, .010, 0), e], [r * 1.16, r * 1.04], m, 1 - lod, 2 - lod, phase=.5)
    else:
        G.use(**fin)
        G.tube([(0, .065, 0), (0, .0, 0), (0, -.080, 0)], [.060, .078, .080], m, 0, 0, (1, .26))
        G.use(**tip)
        G.tube([(0, -.046, 0), (0, -.072, 0), (0, -.126, 0)], [.070, .088, .076], m, 0, 1, (1, .29))
    h = AT["ThumbL"]
    G.place(h)
    G.use(bone="ThumbL", mat="M_Toy", ramp="dark", y0=h[1] - .09, y1=h[1] + .05)
    a, b, e = (-.048, .030, -.008), (-.004, -.012, .003), (.016, -.060, .012)
    s = N(lod, 6, 4, 4)
    G.tube([a, b], [.024, .0195], s, 0, 1 - lod if lod < 2 else 0)
    G.use(mat="M_ToyShiny", ramp="turq")
    G.tube([(b[0] * .8 + a[0] * .2, b[1] * .8 + a[1] * .2, b[2] * .8 + a[2] * .2), e], [.0258, .0225], s, 1 - lod if lod < 2 else 0, N(lod, 2, 1, 1))
    G.place()


def stand_in_racket():
    """only for my pictures: the game brings the real one"""
    G = Geo()
    G.use(bone="HandR", mat="M_ToyShiny", ramp="orange", y0=0, y1=1)
    A = AT["HandR"]
    G.place(A + RK_AT, RK_R)
    ring = [(math.sin(a) * .1165, .367 + math.cos(a) * .146, 0) for a in (2 * math.pi * i / 20 for i in range(21))]
    G.tube(ring, [.016] * 21, 5, 0, 0)
    for s in (-1, 1):
        G.tube([(s * .062, .243, 0), (s * .012, .11, 0)], [.012, .012], 5, 0, 0)
    G.use(mat="M_Toy", ramp="dark")
    G.tube([(0, -.092, 0), (0, .115, 0)], [.022, .022], 7, 1, 1)
    G.use(ramp="string")
    for i in range(-3, 4):
        x = i * .03
        h = .14 * math.sqrt(max(0, 1 - (x / .1165) ** 2))
        G.tube([(x, .367 - h, 0), (x, .367 + h, 0)], [.002, .002], 3, 0, 0)
        y = i * .037
        w = .11 * math.sqrt(max(0, 1 - (y / .146) ** 2))
        G.tube([(-w, .367 + y, 0), (w, .367 + y, 0)], [.002, .002], 3, 0, 0)
    G.place()
    return G


# ------------------------------------------------------------------ legs
def shoe(n, k, w=1.0, toe=1.0):
    """the outline of his boot seen from above, shrunk by k towards the ankle (turning x -> z)"""
    out = []
    for i in range(n):
        c, s = supel(2 * math.pi * i / n, 2.35)
        z = s * (.218 * toe if s > 0 else .118)
        wd = .089 + .010 * max(0.0, 1 - abs(z - .10) / .12) - .010 * max(0.0, -z / .11)
        out.append((c * wd * k * w, z * k))
    return out


def leg(G, lod):
    t0 = len(G.F)
    n = N(lod, 11, 7, 5)
    o = AT["ThighL"]
    G.place(o)
    G.use(bone="ThighL", mat="M_ToyShiny", ramp="turq", y0=o[1] - .20, y1=o[1] + .11)
    top = [(math.sin(a) * .110, math.cos(a) * .110 if a < 1.57 else 0) for a in (math.radians(q) for q in N(lod, (0, 32, 62, 90), (0, 45, 90), (0, 45, 90)))]
    dk = dict(ramp="indigo", grp=grp(G), flat=.35)
    lo = [(-.168, 0, dk), (-.183, .070, dk), (-.176, .086), (-.140, .097)] if lod == 0 else [(-.174, 0, dk), (-.180, .082)] if lod == 1 else [(-.182, .082)]
    G.lathe(lo + hoop(G, -.080, .1045, .036, .009, lod, flat=False) + top, n)
    # knee: a soft sleeve and a hinge pin
    G.use(mat="M_Toy", ramp="dark", y0=o[1] - .32, y1=o[1] - .15)
    G.lathe([(-.316, 0), (-.297, .047), (-.250, .066), (-.168, .057)] if lod == 0 else [(-.314, 0), (-.250, .066), (-.168, .057)], N(lod, 9, 6, 4))
    k = AT["ShinL"]
    if lod < 2:
        G.place(k, rz(math.pi / 2))
        G.use(mat="M_ToyMetal", ramp="metal", y0=k[1] - .06, y1=k[1] + .06)
        G.lathe([(-.080, 0), (-.080, .034), (-.072, .044), (.072, .044), (.080, .034), (.080, 0)] if lod == 0 else [(-.078, 0), (-.076, .040), (.076, .040), (.078, 0)], N(lod, 9, 5))

    # shin: a guard that grows wider to the boot, open behind the knee
    def cut(p):
        return p - (0, .036 * max(0.0, -p[2] / .09) * max(0.0, 1 + (p[1] + .035) / .06), 0) if p[1] > -.09 else p
    G.place(k)
    G.use(bone="ShinL", mat="M_ToyShiny", ramp="turq", y0=k[1] - .22, y1=k[1] + .02)
    dk = dict(ramp="indigo", grp=grp(G), flat=.35)
    if lod == 0:
        P = [(-.184, 0, dk), (-.200, .080, dk), (-.200, .094)] + hoop(G, -.168, .1005, .034, .009, lod, flat=False) + [(-.115, .1045), (-.070, .098), (-.034, .072, dk), (-.044, .054, dk), (-.064, 0)]
    elif lod == 1:
        P = [(-.190, 0, dk), (-.198, .092)] + hoop(G, -.166, .1005, .036, .009, lod) + [(-.095, .1035), (-.034, .072, dk), (-.060, 0)]
    else:
        P = [(-.198, .096), (-.095, .1035), (-.034, .070), (-.060, 0)]
    G.lathe(P, n, 1, 1.04, warp=cut)
    if lod < 2:                                                  # the knee pad
        G.use(ramp="turqd", y0=k[1] - .06, y1=k[1] + .06)
        G.place(k + (0, 0, .034), rx(math.pi / 2) @ np.diag([1, 1, 1.12]))
        G.lathe([(0, .074), (.030, .067), (.048, .042), (.055, 0)] if lod == 0 else [(0, .072), (.040, .056), (.055, 0)], N(lod, 10, 6))
    # ankle and boot
    a = AT["FootL"]
    G.place(a)
    G.use(bone="FootL", mat="M_Toy", ramp="dark", y0=a[1] - .06, y1=a[1] + .08)
    G.lathe([(-.01, .066), (.030, .064), (.070, .042)] if lod == 0 else [(0, .064), (.065, .050)], N(lod, 9, 6, 5))
    m, s0 = N(lod, 16, 10, 7), -a[1]
    ring = lambda k_, y, w=1.0, toe=1.0: [(x, s0 + y + .016 * max(0.0, (z - .10) / .118) ** 2 * max(0.0, 1 - y / .13), z) for x, z in shoe(m, k_, w, toe)]

    def lay(L):
        R = [(G.ring(p), q) for p, q in L]
        for (A, q), (B, _) in zip(R, R[1:]):
            G.bridge(A, B, **q)
    G.use(ramp="dark", y0=-.02, y1=.07)
    lay([([(0, s0, .05)], {}), (ring(.95, 0), {}), (ring(1.0, .012), {}), (ring(1.0, .040), {}), (ring(.95, .046), {})] if lod == 0 else [([(0, s0, .05)], {}), (ring(.96, 0), {}), (ring(1.0, .040), {})] if lod == 1 else [([(0, s0, .05)], {}), (ring(.98, 0), {}), (ring(1.0, .04), {})])
    G.use(mat="M_ToyShiny", ramp="turq", y0=.02, y1=.19)
    dk = dict(ramp="indigo", grp=grp(G), flat=.35)
    if lod == 0:
        lay([(ring(.945, .040), {}), (ring(.955, .068, 1, .99), {}), (ring(.90, .100, 1, .95), {}), (ring(.80, .126, 1.02, .82), {}), (ring(.75, .156, 1.04, .54), dk), (ring(.60, .156, 1.06, .54), dk), ([(0, s0 + .150, 0)], {})])
    elif lod == 1:
        lay([(ring(.99, .030), {}), (ring(.93, .084, 1, .98), {}), (ring(.80, .126, 1.02, .82), {}), (ring(.75, .156, 1.04, .54), dk), ([(0, s0 + .150, 0)], {})])
    else:
        lay([(ring(.98, .036), {}), (ring(.88, .102, 1, .92), {}), (ring(.74, .156, 1.04, .54), {}), ([(0, s0 + .150, 0)], {})])
    if lod == 0:                                                 # a lamp in the toe
        G.use(mat="M_ToyGlow", ramp="glow", flat=.8)
        G.place(a + (0, s0 + .037, .2145))
        G.plate([(-.022, -.008), (.022, -.008), (.022, .008), (-.022, .008)], .006, .003)
    G.place()
    return t0


def build(lod, hands="gloves"):
    """-> {name: Geo}: Body (one skin), and the parts that blink or change: Screen, Hatch, Heart, faces"""
    G = Geo()
    head(G, lod)
    antenna(G, lod)
    body(G, lod)
    t = arm(G, lod)
    glove(G, lod) if hands == "gloves" else robohand(G, lod)
    G.mirror(t)
    t = leg(G, lod)
    G.mirror(t)
    out = dict(Body=G, Screen=screen(lod), Hatch=hatch(lod), Heart=heart(lod))
    if lod == 0:
        out.update({"Face_" + k: g for k, g in faces().items()})
    return out


if __name__ == "__main__":
    for l in (0, 1, 2):
        P = build(l)
        print("LOD", l, {k: len(g.F) for k, g in P.items()}, "sum", sum(len(g.F) for k, g in P.items() if not k.startswith("Face")))
