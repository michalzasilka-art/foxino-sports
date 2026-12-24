"""The two heroes VOLT and PIX, the fine model: one body, two sets of marks (fins + discs, halo + rings), eyes to exchange. build(lod) -> [(node, joint, Mesh)], faces() -> {name: Mesh}
Everything is stiff and belongs to ONE joint of sports/models/rob2 (rob2-bind.json). Names of what it is made of: shell, dark, visor, paint (colour without light), line (glowing), jet (glowing), eyes. The lines are strips of the skin itself, so nothing flickers."""
import json
from hero_lib import *
HERE = os.path.dirname(os.path.abspath(__file__)); BIND = json.load(open(os.path.join(HERE, "rob2-bind.json"))); JOINT = {b["name"]: -A(*b["ibm"][12:15]) for b in BIND}
LOD = 0; HK, HC = 1.055, A(0, 1.150, 0)          # the head is this much bigger than on the first sheet, grown from its chin
v3 = lambda *v: v[min(LOD, len(v) - 1)]
way = lambda yaw, pit: np.stack([S(rad(yaw)) * C(rad(pit)), S(rad(pit)) * np.ones_like(yaw), C(rad(yaw)) * C(rad(pit))], -1)


class Skull:
    """a soft ball that gets narrower upwards"""
    def __init__(s, c, a, b, f, k, e, taper): s.c, s.a, s.b, s.f, s.k, s.e, s.t = A(*c), a, b, f, k, e, taper
    def at(s, d, lift=0.0):
        d = np.atleast_2d(d); r = np.full(len(d), .3)
        for _ in range(9): a = s.a * (1 - s.t * d[:, 1] * r / s.b); r = ((np.abs(d[:, 0]) / a) ** s.e + (np.abs(d[:, 1]) / s.b) ** s.e + (np.abs(d[:, 2]) / np.where(d[:, 2] > 0, s.f, s.k)) ** s.e) ** (-1 / s.e)
        return s.c + d * (r + lift)[:, None]
SK = Skull((0, 1.470, 0), .350, .330, .280, .325, 2.25, .18); POLE = way(180., 6.); GR = 1 / .0061          # GR: degrees for one metre on the head
edge = lambda a, g=0.0: (( 47 + g) * pw(C(a), .909), -5 + (38 + g) * pw(S(a), .909) - 5 * np.abs(C(a)) ** 1.818)          # the window: g degrees outside of its edge
def slerp(a, b, t): w = np.arccos(np.clip((a * b).sum(-1, keepdims=True), -1, 1)); return (S((1 - t) * w) * a + S(t * w) * b) / S(w)
grow = lambda m: Mesh((m.V - HC) * HK + HC, m.N, m.F, m.m)
away = lambda c: c - SK.c


def head():
    n = v3(34, 20, 10); a = -PI / 2 + np.arange(n) * 2 * PI / n; d1 = lambda Q: np.gradient(np.asarray(Q, float), axis=0)
    def pane(a, q): x, y = edge(a); return SK.at(way(x * q[0], -5 + (y + 5) * q[0]), .003 + .004 * (1 - q[0] ** 2))
    def lip(a, q): return SK.at(way(*edge(a, q[0] * GR)), q[1])
    def skull(a, q): return SK.at(slerp(way(*edge(a, .080 * GR)), POLE, min(q[0], 1 - 1e-7)))
    K = np.array(v3([[0], [.40], [.76], [1]], [[0], [.70], [1]], [[0], [1]]), float); l = v3([(0, .003), (.002, .025), (.011, .038), (.018, .037)], [(0, .003), (.006, .036), (.018, .037)], [(0, .003), (.018, .036)]); D = curve([(.018, .037), (.030, .050), (.046, .052), (.062, .042), (.074, .021), (.080, 0)]); i = pick([D], v3(5, 3, 1))[0]; m = v3(8, 5, 3); t = np.linspace(0, 1, m + 1)[:, None]
    H = right(join([sheet(pane, a, [("visor", K, np.ones_like(K))]), sheet(lip, a, [("line", np.array(l), d1(l)), ("shell", D[i], d1(D)[i])]), sheet(skull, a, [("shell", t, np.ones_like(t))])]), away)
    # the line down the back of the head lies on the corners of the skull, so it cannot sink in anywhere
    up, dn = [skull(np.array([s * PI / 2]), q)[0] for s, q in [(1, x) for x in t[m // 3:]]], [skull(np.array([-PI / 2]), x)[0] for x in t[m // 3:-1]][::-1]; P = np.array(up + dn); T = unit(np.gradient(P, axis=0)); N = np.cross(T, X3); N *= np.sign((N * (P - SK.c)).sum(1))[:, None]; w, h = .015, .011
    sec = v3([(-w, -.004), (-.5 * w, h), (.5 * w, h), (w, -.004)], [(-w, -.004), (0, h), (w, -.004)], [(-w, .006), (w, .006)]); e = np.ones(len(P)); e[[0, -1]] = 0 if LOD < 2 else 1; V = np.concatenate([P + X3 * x * (.45 + .55 * e[:, None]) + N * (y * e - .004 * (1 - e))[:, None] for x, y in sec]); q = len(P); F = [f for s in range(len(sec) - 1) for j in range(q - 1) for f in ((s * q + j, s * q + j + 1, (s + 1) * q + j + 1), (s * q + j, (s + 1) * q + j + 1, (s + 1) * q + j))]
    return [H, right(Mesh(V, np.tile(N, (len(sec), 1)), F, "line"), away)]


KEEL = [(-.090, -.06), (.120, -.06), (.112, -.018), (.060, .026), (-.020, .056), (-.110, .080), (-.180, .092), (-.212, .076), (-.196, .042), (-.140, .0)]          # a fin from the side: (z, y)
def fins(k=1.46, at=(.180, 1.706, -.140), splay=30, t=.060):
    D = curve(KEEL + KEEL[:1]); i = pick([D[24 * 2:24 * 8 + 1], D[24 * 8:], D[:24 * 2 + 1]], v3(12, 8, 5)); o = np.concatenate([24 * 2 + np.array(i[0][:-1]), 24 * 8 + np.array(i[1][:-1]), np.array(i[2][:-1])]); P = D[o] * k; line = (o >= 24 * 2.4) & (o < 24 * 8); c = P.mean(0) + A(.02, -.012) * k; n = len(P); out = []
    rows = v3([(-1, .74), (-.80, .945), (-.32, 1), (.32, 1), (.80, .945), (1, .74)], [(-1, .78), (-.36, 1), (.36, 1), (1, .78)], [(-.95, .78), (-.34, 1), (.34, 1), (.95, .78)]); mid = len(rows) // 2 - 1; V = np.concatenate([np.c_[np.full(n, x * t), c[1] + (P[:, 1] - c[1]) * s, c[0] + (P[:, 0] - c[0]) * s] for x, s in rows] + [A((-1.10 * t, c[1], c[0]), (1.10 * t, c[1], c[0]))]); F, M = [], []
    for r in range(len(rows) - 1):
        for j in range(n): q = (j + 1) % n; F += [(r * n + j, r * n + q, (r + 1) * n + q), (r * n + j, (r + 1) * n + q, (r + 1) * n + j)]; M += ["line" if r == mid and line[j] else "shell"] * 2
    for j in range(n): q = (j + 1) % n; b = (len(rows) - 1) * n; F += [(j, q, len(V) - 2), (b + j, b + q, len(V) - 1)]; M += ["shell"] * 2
    F = np.array(F); F[-2 * n::2] = F[-2 * n::2][:, ::-1]; m = Mesh(V, shade(V, F), F, M); g = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); mc = A(0, c[1], c[0])
    if (g * (V[F].mean(1) - mc)).sum() < 0: m = Mesh(V, -m.N, F[:, ::-1], m.m)
    for s in (1, -1): q = m if s > 0 else m.mirror(); out.append(q.move(rot(Z3, -splay * s), A(at[0] * s, *at[1:])))
    return out
def halo(c=(0, 1.752, -.158), Rr=.196, r=.043, lean=-44):
    n = v3(28, 18, 10); a = np.arange(n) * 2 * PI / n; R = rot(X3, lean); s = lambda *g: (rad(np.array(g, float))[:, None], np.ones((len(g), 1)))
    f = lambda a, q: np.stack([(Rr + r * C(q[0]) * (1 + .20 * max(0, C(q[0] * 2.6)) * (abs(q[0]) < .6))) * S(a), np.full(len(a), r * S(q[0])), (Rr + r * C(q[0]) * (1 + .20 * max(0, C(q[0] * 2.6)) * (abs(q[0]) < .6))) * C(a)], 1) @ R.T + A(*c)
    m = sheet(f, a, [("shell", *s(*v3((34, 96, 180, 264, 326), (34, 130, 230, 326), (40, 180, 320)))), ("line", *s(*v3((-34, 0, 34), (-34, 0, 34), (-40, 40))))]); m.V[:] = m.V; ax = lambda q: (lambda l: (q - A(*c)) - unit(l) * Rr)((q - A(*c)) - ((q - A(*c)) @ (R @ Y3))[:, None] * (R @ Y3)); return [right(m, ax)]


def lamp(h, at, R, k=1.0):
    """the light on chest and back: VOLT a full disc, PIX a ring, in a white collar"""
    n = v3(14, 10, 6); s = lambda m, K: (m, [(x * k, y * k) for x, y in K]); q = [s("shell", [(.049, -.004), (.048, .012), (.038, .017)])] + ([s("line", [(.038, .017), (.026, .025), (0, .027)])] if h == "V" else [s("line", [(.038, .017), (.029, .027), (.019, .017)]), s("shell", [(.019, .017), (0, .019)])])
    return [turned([(m, np.array(K), np.gradient(np.array(K), axis=0)) for m, K in (q if LOD < 2 else [(q[0][0], q[0][1][1:]), (q[1][0], q[1][1][::2] if h == "V" else q[1][1][::2])] + q[2:])], n, at, R=R)]
def flat_segs(L): return [(m, np.array(K, float), np.gradient(np.array(K, float), axis=0) if len(K) > 2 else np.array([np.array(K[1], float) - K[0]] * 2)) for m, K in L]


def body():
    """the parts both of them share: {joint: [Mesh]}"""
    B = {}; bl = v3(1, 1, 2); far = LOD == 2
    B["Head"] = [grow(m) for m in head()]; B["Neck"] = [turned(profile([(.150, 1.13), (.150, 1.27)], rows=1, mats="dark"), v3(14, 8, 6))]
    B["Chest"] = [turned(profile([("shell", [(0, .770), (.16, .769), (.232, .790), (.262, .838), (.273, .93), (.246, 1.04), (.198, 1.122), (.172, 1.150), (.158, 1.178)]), ("dark", [(.158, 1.178), (0, 1.165)])], v3([(.806, .022, .010), (.928, .020, .008), (1.156, .020, .013)], [(.806, .024, .010), (1.150, .026, .013)], [(.815, .036, .0)]), v3(8, 6, 4), bl), v3(22, 14, 8), k=(1, 1, .86))]
    B["Spine"] = [turned(profile([(.165, .70), (.181, .725), (.165, .75), (.181, .775), (.165, .80)] if LOD == 0 else [(.157, .69), (.157, .80)], rows=v3(4, 1), mats="dark"), v3(14, 12, 8), k=(1, 1, .86))]
    B["Hips"] = [turned(profile([("shell", [(0, .552), (.11, .556), (.190, .598), (.213, .655), (.196, .705), (.160, .722)])], rows=v3(5, 3, 2)), v3(18, 12, 8), k=(1, 1, .86))]
    for s, q in (("L", 1), ("R", -1)):
        x = .372 * q; fl = lambda p: p * A(q, 1, 1)
        if not far: B["Shoulder" + s] = [turned(profile([(.058, -.12), (.058, .11)], rows=1, mats="dark"), v3(10, 8), (.245 * q, 1.107, 0), R=rot(Z3, -84 * q))]
        T = rot(Z3, -32 * q); B["Arm" + s] = [turned(profile([("dark", [(0, -.080), (.062, -.084)]), ("shell", [(.062, -.084), (.100, -.070), (.116, -.028), (.111, .030), (.088, .074), (.058, .100)])], [(-.056, v3(.020, .024, .034), v3(.009, .009, 0))], v3(5, 4, 3), bl), v3(16, 10, 6), (x, 1.106, 0), R=T), turned(profile([(0, .776), (.043, .793), (.060, .835), (.062, 1.07)] if LOD == 0 else [(.050, .81), (.060, 1.07)], rows=v3(3, 1), mats="dark"), v3(10, 7, 5), (x, 0, 0))]
        B["Fore" + s] = [turned(profile([("dark", [(0, .604), (.070, .588)]), ("shell", [(.070, .588), (.106, .591), (.118, .624), (.109, .70), (.084, .790), (.060, .814)]), ("dark", [(.060, .814), (.064, .836), (.045, .880), (0, .897)])], [(.632, v3(.022, .026, .036), v3(.010, .010, 0))], v3(8, 6, 4), bl), v3(16, 10, 6), (x, 0, 0))]
        # the hand: a round palm, three fat fingers in two pieces, a thumb. Far away the fingers are one mitten
        f = .070; palm = [("dark", [(0, .580), (.050, .572), (.062, .557)][::-1])]; palm = [("shell", [(0, .384), (.070, .386), (.101, .418), (.104, .470), (.086, .524), (.064, .541)]), ("line", [(.064, .541), (.076, .549), (.064, .557)] if not far else [(.064, .541), (.064, .557)]), ("dark", [(.064, .557), (.048, .578), (0, .586)])]
        ps = profile(palm[:1], rows=v3(5, 3, 2)) + flat_segs([palm[1]]) + (profile(palm[2:], rows=2) if not far else [])
        B["Hand" + s] = [turned(ps, v3(16, 10, 6), (x, 0, .004), (1, 1, .64), 2.7)]
        if not far: B["Hand" + s] += [turned(profile([("paint", [(.044, 0), (.041, .012), (0, .022)])], rows=v3(3, 2)), v3(12, 8), (x, .466, -.0585), (1.28, 1, 1), 2.9, R=rot(X3, -90))]
        if far: B["Fingers" + s] = [turned(profile([(0, .232), (.090, .262), (.104, .33), (.098, .41)], rows=2), 6, (x, 0, .005), (1, 1, .40), 2.8)]
        else:
            B["Fingers" + s] = [turned(profile([(v3(.0315, .028), .300), (.0315, .425)], rows=1, mats="dark"), v3(8, 6), (x + d, 0, .005)) for d in (-f, 0, f)]
            B["Tips" + s] = [turned(profile([(0, .232), (.024, .239), (.0355, .266), (.0370, .318), (.0345, .336), (.015, .343)], rows=v3(5, 3)), v3(8, 6), (x + d * 1.03, 0, .006)) for d in (-f, 0, f)]
        a, b = A(x + q * .040, .524, .008), A(x + q * .136, .396, .034); z = unit(b - a); u = unit(np.cross(Z3, z) * -q); Rz = np.stack([np.cross(z, np.cross(u, z)), z, np.cross(np.cross(z, np.cross(u, z)), z)], 1); l = np.linalg.norm(b - a); Rz = Rz if np.linalg.det(Rz) > 0 else Rz @ np.diag([1, 1, -1.])
        B["Thumb" + s] = [turned(profile([(.034, 0), (.038, l * .55), (.036, l * .92), (.024, l * 1.13), (0, l * 1.19)], rows=v3(4, 3, 2)), v3(8, 6, 4), a, R=Rz)]
        x = .145 * q
        B["Thigh" + s] = [turned(profile([("dark", [(0, .309), (.047, .328), (.063, .375), (.062, .414)]), ("shell", [(.062, .414), (.087, .420), (.097, .475), (.093, .56), (.076, .600)]), ("dark", [(.076, .600), (.080, .628), (.056, .682), (0, .702)])] if not far else [("shell", [(.080, .40), (.094, .50), (.076, .62)])], rows=v3(8, 6, 2)), v3(12, 8, 6), (x, 0, 0))]
        B["Shin" + s] = [turned(profile([("dark", [(0, .150), (.060, .134)]), ("shell", [(.060, .134), (.108, .138), (.121, .176), (.112, .27), (.094, .350), (.064, .373)]), ("dark", [(.064, .373), (.067, .392), (.045, .430), (0, .443)])], [(.332, v3(.020, .024, .036), v3(.009, .009, 0))], v3(8, 6, 4), bl), v3(14, 9, 6), (x, 0, 0))]
        toe = lambda p: np.stack([p[:, 0], p[:, 1] * (1 + .10 * np.clip(p[:, 2] / .2, -1, 1)) + .75 * np.clip(p[:, 2] - .085, 0, 1) ** 2 + .45 * np.clip(-p[:, 2] - .11, 0, 1) ** 2, p[:, 2]], 1); W, Z = .134 / .15, .200 / .15
        side = [(.138, .0), (.148, .012), (.150, .030)] if LOD == 0 else [(.140, .0), (.150, .030)]; line = [(.150, .030), (.158, .041), (.150, .052)] if not far else [(.150, .026), (.150, .054)]; under = ([("jet", [(0, .020), (.066, .020)]), ("dark", [(.066, .020), (.073, .001)]), ("dark", [(.073, .001), (.138, .0)])] if LOD == 0 else [("jet", [(0, .003), (.066, .002)]), ("dark", [(.066, .002), (.140, .0)])] if LOD == 1 else [("dark", [(0, 0), (.140, .0)])])
        B["Foot" + s] = [turned(flat_segs(under + [("dark", side if not far else [(.140, 0), (.150, .026)]), ("line", line)]) + profile([(.150, line[-1][1]), (.1505, .086), (.143, .132), (.116, .180), (.066, .208), (0, .215)], rows=v3(5, 3, 2)), v3(20, 12, 8), (x, 0, .044), (W, 1, Z), 2.45, toe)]
    return B


def marks(h):
    """what is only his: VOLT fins and discs, PIX a halo and rings"""
    B = {"Head": [grow(m) for m in (fins() if h == "V" else halo())]}; B["Chest"] = lamp(h, (0, .928, .228), rot(X3, 90), 1.25) + lamp(h, (0, 1.000, -.214), rot(X3, -90 + 13), 1.5)
    for s, q in (("L", 1), ("R", -1)): B["Arm" + s] = [turned(flat_segs(([("line", [(.058, .100), (.049, .113), (0, .119)])] if LOD < 2 else [("line", [(.058, .100), (0, .118)])]) if h == "V" else [("line", [(.058, .100), (.047, .117), (.033, .109)] if LOD < 2 else [(.058, .100), (.033, .112)]), ("shell", [(.033, .109 if LOD < 2 else .112), (0, .115)])]), v3(16, 10, 6), (.372 * q, 1.106, 0), R=rot(Z3, -32 * q))]
    return B


def build(lod):
    """[(node, joint, Mesh)] with node = Body, Lines, Jets · Fins, FinsLines · Halo, HaloLines"""
    global LOD; LOD = lod; out = []
    for P, a, b in ((body(), "Body", "Lines"), (marks("V"), "Fins", "FinsLines"), (marks("P"), "Halo", "HaloLines")):
        for j, L in P.items():
            for m in L:
                for node, ok in ((a, ~np.isin(m.m, ("line", "jet"))), (b, m.m == "line"), ("Jets", m.m == "jet")):
                    if ok.any(): out.append((node, j, m.keep(ok).clean()))
    return out


# ---------- the eyes: light on the pane, m.C = how bright (0 = the warm rim, 1 = the middle)
def eye(rows, light, closed=True, mid=None):
    """rows of (yaw, pitch) from the outside in"""
    P = [SK.at(way(*np.asarray(r, float).T), .017 + .003 * l) for r, l in zip(rows, light)]; V, c, at, F = np.vstack(P), np.concatenate([np.full(len(p), l) for p, l in zip(P, light)]), np.cumsum([0] + [len(p) for p in P]), []; n = len(P[0])
    for i in range(len(P) - 1):
        for j in range(n if closed else n - 1): k = (j + 1) % n; F += [(at[i] + j, at[i] + k, at[i + 1] + k), (at[i] + j, at[i + 1] + k, at[i + 1] + j)]
    if mid is not None: V = np.vstack([V, SK.at(way(*[A(x) for x in mid]), .020)]); c = np.r_[c, 1]; F += [(at[-2] + j, at[-2] + (j + 1) % n, len(V) - 1) for j in range(n)]
    F = np.array(F); g = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); F = np.where(((g * (V[F].mean(1) - SK.c)).sum(1) < 0)[:, None], F[:, ::-1], F); m = Mesh(V, unit(V - SK.c), F, "eyes"); m.C = c; return m
def blob(c, f, n=16):
    """f(angle) = (x, y) in degrees round c"""
    a = np.arange(n) * 2 * PI / n; p = np.array([f(x) for x in a]); g = p.mean(0); q = lambda k: A(*c) + g + (p - g) * k; return eye([q(1), q(.72)], [0, 1], mid=tuple(A(*c) + g))
def stroke(P, w, ends=.55):
    p = np.array(P, float); t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); nn = np.stack([-t[:, 1], t[:, 0]], 1); W = np.full(len(p), w); W[[0, -1]] *= ends; return eye([p + nn * W[:, None], p, p - nn * W[:, None]], [0, 1, 0], closed=False)
def band(P, w, closed): p = np.array(P, float); t = (np.roll(p, -1, 0) - np.roll(p, 1, 0)) if closed else np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); n = np.stack([-t[:, 1], t[:, 0]], 1); return eye([p + n * w, p - n * w], [.6, .6], closed=closed)
def faces(X=17.5, Y=-6., k=1.16):
    se = lambda w, h, q: (lambda a: (w * k * pw(C(a), 2 / q), h * k * pw(S(a), 2 / q))); two = lambda f: join_c([f(s) for s in (-1, 1)]); arc = lambda c, u, w=9.5, h=8.5: [(c + w * k * t, Y + u * h * k * (.5 - t * t)) for t in np.linspace(-1, 1, 9)]
    lid = lambda s, tilt, top: (lambda a: (lambda x, y: (x, min(y, top * k + tilt * s * x)))(*se(9.2, 10.4, 2.2)(a)))          # an oval whose upper edge is cut by a lid; tilt > 0: the outer end hangs
    star = lambda c: join_c([eye([[(c + 11.5 * k * r * S(PI * i / 5), Y + 11.5 * k * r * C(PI * i / 5)) for i, r in zip(range(10), [z, .50 * z] * 5)] for z in (1, .62)], [.1, 1], mid=(c, Y))]); swirl = lambda c, s: band([(c + s * r * k * C(t), Y + r * k * S(t)) for t, r in zip(np.linspace(.4, .4 + 3.7 * PI, 24), np.linspace(1.2, 10.8, 24))], 1.55 * k, False)
    return {"calm": two(lambda s: blob((s * X, Y), se(8.8, 9.8, 2.1))), "calm_square": two(lambda s: blob((s * X, Y), se(9.6, 8.6, 4.0))), "happy": two(lambda s: stroke(arc(s * X, 1), 3.7 * k)), "surprised": two(lambda s: band([(s * X + x, Y + y) for x, y in (se(8.4, 10.2, 2)(a) for a in np.arange(18) * 2 * PI / 18)], 2.3 * k, True)),
            "sad": two(lambda s: blob((s * X, Y - 1.5), lid(s, -.42, 3.0))), "cross": two(lambda s: blob((s * X, Y - .5), lid(s, .30, 3.6))), "dizzy": two(lambda s: swirl(s * X, s)), "stars": two(lambda s: star(s * X)), "wink": join_c([blob((X, Y), se(8.8, 10.4, 2.2)), stroke([(-X + 9.5 * k * t, Y - 1.5 - 3.2 * k * (.5 - t * t) * 1.2) for t in np.linspace(-1, 1, 7)], 3.4 * k)]), "asleep": two(lambda s: stroke([(s * X + 9.5 * k * t, Y - 3 - 5.2 * k * (.5 - t * t)) for t in np.linspace(-1, 1, 7)], 2.6 * k))}
def join_c(L): m = join(L); m.C = np.concatenate([q.C for q in L]); return m


if __name__ == "__main__":
    for l in range(3):
        P = build(l); n = {}; J = {}
        for a, j, m in P: n[a] = n.get(a, 0) + len(m.F); J[j] = J.get(j, 0) + (len(m.F) if a in ("Body", "Lines", "Jets") else 0)
        c = n["Body"] + n["Lines"] + n.get("Jets", 0); print(l, n, "VOLT", c + n["Fins"] + n["FinsLines"], "PIX", c + n["Halo"] + n["HaloLines"], "\n   ", J)
    print({k: len(m.F) for k, m in faces().items()})
