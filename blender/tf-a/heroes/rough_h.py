"""python rough_h.py <out.glb>   the two new heroes, VOLT (red lines) and PIX (blue lines): ROUGH, three designs of the pair for the first sheet
Every part is stiff and belongs to ONE joint of sports/models/rob2 (names and places at rest = blender/rob/rob_model.py BONES, 1.7 units to the top of the head, the game makes 1.6 m of it). y up, he looks to +z, L = his left = +x.
Nodes: 1V:Head = design 1, VOLT, joint Head · 1:face-happy = the eyes (both wear the same). The page puts them on the joints of the running Rob."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "planet5"))
from rough5 import *
for n, f, h in (("red", "F_Glow-81", 0xff2e22), ("azure", "F_Glow-82", 0x1f5cff), ("visor", "F_Shell-83", 0x94503f), ("amber", "F_Shell-89", 0xd18a58), ("look", "F_Glow-84", 0xfff1d2), ("redc", "F_Colour-85", 0xf0382c), ("azurec", "F_Colour-86", 0x2a62f0), ("joint", "F_Dark-87", 0x3a3f5c), ("jet", "F_Glow-88", 0xffd9a0)):
    L.MATS.append(n); L.FILE[n] = f; L.LOOK[n] = (lin(h), 0.4, 0.0)
L.LIT = L.LIT + ("red", "azure", "look", "jet")
J = {"Hips": (0, .675, 0), "Spine": (0, .745, 0), "Chest": (0, .805, 0), "Neck": (0, 1.235, 0), "Head": (0, 1.285, 0), "Antenna1": (0, 1.70, -.01)}
for s, q in (("L", 1), ("R", -1)): J.update({"Shoulder" + s: (.2 * q, 1.12, 0), "Arm" + s: (.372 * q, 1.12, 0), "Fore" + s: (.372 * q, .835, 0), "Hand" + s: (.372 * q, .56, 0), "Fingers" + s: (.372 * q, .392, .004), "Tips" + s: (.372 * q, .3146, .004), "Thumb" + s: (.464 * q, .495, .021), "Thigh" + s: (.145 * q, .625, 0), "Shin" + s: (.145 * q, .375, 0), "Foot" + s: (.145 * q, .125, -.012)})


# ---------- a head: a soft box whose skin one can ask for a point in every direction
class Skull:
    def __init__(s, c, a, b, f, k, e=2.5, taper=0.0): s.c, s.a, s.b, s.f, s.k, s.e, s.t = np.array(c, float), a, b, f, k, e, taper
    def at(s, yaw, pit, lift=0.0):
        d = np.array([S(rad(yaw)) * C(rad(pit)), S(rad(pit)), C(rad(yaw)) * C(rad(pit))]); r = 0.3
        for _ in range(4): a = s.a * (1 - s.t * d[1] * r / s.b); r = ((abs(d[0]) / a) ** s.e + (abs(d[1]) / s.b) ** s.e + (abs(d[2]) / (s.f if d[2] > 0 else s.k)) ** s.e) ** (-1 / s.e)
        return s.c + d * (r + lift)
    def skin(s, mat="shell", n=32, m=16):
        P = Part(70); R = [P.add([s.at(360 * i / n, -90 + 180 * j / m) for i in range(n)], 0.72 + 0.28 * sm(1, m * .45, j)) for j in range(1, m)]; lo, hi = P.add([s.at(0, -90)], .7)[0], P.add([s.at(0, 90)])[0]
        for j in range(len(R) - 1):
            for i in range(n): k = (i + 1) % n; P.face([R[j][i], R[j][k], R[j + 1][k], R[j + 1][i]], mat)
        for i in range(n): k = (i + 1) % n; P.face([R[0][i], lo, R[0][k]], mat); P.face([R[-1][i], R[-1][k], hi], mat)
        return P.outward()
    def pane(s, out, mat, lift=.006, rings=(1.0, .86, .55, .25), bulge=0.0):
        """a pane that lies on the skin; out = its outline [(yaw, pitch)]"""
        q = np.array(out, float); c = q.mean(0); P = Part(60); R = [P.add([s.at(*(c + (p - c) * k), lift + bulge * (1 - k * k)) for p in q]) for k in rings]; m = P.add([s.at(*c, lift + bulge)])[0]; n = len(q)
        for w, (a, b) in enumerate(zip(R, R[1:])):
            for i in range(n): k = (i + 1) % n; P.face([a[i], a[k], b[k], b[i]], "amber" if mat == "visor" and w == 0 else mat)
        for i in range(n): P.face([R[-1][i], R[-1][(i + 1) % n], m], mat)
        d = s.at(*c, 1) - s.at(*c); f = P.F[0][0]; return P if newell(np.array([P.V[i] for i in f])) @ d > 0 else P.flip()
    def seam(s, pts, r, mat, lift=.004, closed=True, ends=(None, None)): return tube([s.at(*p, lift) for p in pts], r, 6, mat, ends, closed=closed)
def oval(W, H, q=2.6, n=36, c=(0, 0), bend=0.0, pinch=0.0):
    o = []
    for i in range(n): a = 2 * PI * i / n; x, y = [math.copysign(abs(f(a)) ** (2 / q), f(a)) for f in (C, S)]; o.append((c[0] + W * x, c[1] + H * y * (1 - pinch * (1 - x * x)) + bend * x * x))
    return o
def mark(sk, pts, w, lift=.020):
    """a stroke of light on the pane, pts = [(yaw, pitch)], w = half its width in degrees"""
    p = np.array(pts, float); P = Part(20); A, B = [], []
    for i in range(len(p)): t = p[min(i + 1, len(p) - 1)] - p[max(i - 1, 0)]; t /= np.linalg.norm(t); n = np.array([-t[1], t[0]]) * w * (0.55 if i in (0, len(p) - 1) else 1); A.append(P.add([sk.at(*(p[i] + n), lift)])[0]); B.append(P.add([sk.at(*(p[i] - n), lift)])[0])
    for i in range(len(p) - 1): P.face([A[i], B[i], B[i + 1], A[i + 1]], "look")
    d = sk.at(*p[0], 1) - sk.at(*p[0]); return P if newell(np.array([P.V[i] for i in P.F[0][0]])) @ d > 0 else P.flip()
def spot(sk, W, H, c, q=2.0): return sk.pane(oval(W, H, q, 20, c), "look", .020, (1.0, .5))
def faces(sk, X_=17, y=0, k=1.0):
    arc = lambda c, up, w=9.5, h=8: [(c + w * k * t, y + up * h * k * (0.5 - t * t)) for t in np.linspace(-1, 1, 9)]; star = lambda c: [(c + 10.5 * k * (1 if i % 2 == 0 else .46) * S(PI * i / 5), y + 10.5 * k * (1 if i % 2 == 0 else .46) * C(PI * i / 5)) for i in range(10)]
    return {"soft": [spot(sk, 8.6 * k, 9.6 * k, (c, y), 2.1) for c in (-X_, X_)], "box": [spot(sk, 9.4 * k, 8.4 * k, (c, y), 4.2) for c in (-X_, X_)], "bold": [sk.pane([(s * X_ + 9 * k * px, y + max(10.5 * k * py, -3.4 * k) - 1.5 * k) for px, py in ((C(a), S(a)) for a in np.linspace(0, 2 * PI, 24, endpoint=False))], "look", .020, (1.0, .5)) for s in (-1, 1)], "happy": [mark(sk, arc(c, 1), 3.6 * k) for c in (-X_, X_)], "wink": [spot(sk, 8 * k, 10.5 * k, (X_, y), 2.2), mark(sk, [(-X_ - 9 * k, y + 1), (-X_, y - 2 * k), (-X_ + 9 * k, y + 1)], 3.4 * k)], "star": [sk.pane(star(c), "look", .020, (1.0, .5)) for c in (-X_, X_)], "wow": [sk.seam(oval(8.5 * k, 10.5 * k, 2, 22, (c, y)), .012, "look", .018) for c in (-X_, X_)]}
def slim(pts, t, side, edge):
    """a flat thing with a line of light round its edge: pts = its outline (z, y), it stands in x"""
    P = np.array(pts, float); c = P.mean(0); q = lambda k, x: np.stack([np.full(len(P), x), c[1] + (P[:, 1] - c[1]) * k, c[0] + (P[:, 0] - c[0]) * k], 1); s = Part(40); s.loft([q(.80, -t), q(.97, -t * .72), q(1.0, 0), q(.97, t * .72), q(.80, t)], [side, edge, edge, side], 1, (side, side)); return s.outward()
def turned(prof, n, mats, k=(1, 1, 1), e=2.0, at=O, ao=1.0, soft=55):
    """lathe with corners: e = 2 round, 3.2 = a soft box"""
    p = lathe(prof, n, mats, ao, soft)
    if e != 2.0:
        def w(p): r = math.hypot(p[0], p[2]); u, v = (abs(p[0]) / r, abs(p[2]) / r) if r > 1e-9 else (1, 0); g = (u ** e + v ** e) ** (-1 / e); return (p[0] * g, p[1], p[2] * g)
        p.warp(w)
    return p.tf(k=k, t=at)
def hoop(rx, rz, y, r, mat, e=2.0, n=28, at=O): return tube([(at[0] + rx * math.copysign(abs(C(a)) ** (2 / e), C(a)), at[1] + y, at[2] + rz * math.copysign(abs(S(a)) ** (2 / e), S(a))) for a in np.linspace(0, 2 * PI, n, endpoint=False)], r, 6, mat, closed=True)
def coloured(parts, hero):
    """'line' = his glowing colour, 'paint' = his colour without light"""
    a, b = ("red", "redc") if hero == "V" else ("azure", "azurec"); out = []
    for p in flatten(parts): q = p.copy(); q.F = [(i, a if m == "line" else b if m == "paint" else m, t) for i, m, t in q.F]; out.append(q)
    return out
L.LOOK.update(line=L.LOOK["red"], paint=L.LOOK["redc"])


# ---------- pieces all three share: hands, joints, soles with a jet
def hand(s, fat=1.08):
    x = .372 * s; p = [rbox(.185 * fat, .150, .115, .05, "shell").tf(t=(x, .468, .004)), hoop(.062, .056, .553, .016, "line", at=(x, 0, 0), n=16), rbox(.105 * fat, .085, .02, .009, "paint").tf(t=(x, .470, -.058)), ball(.052, 10, "joint", rows=5).tf(t=(x, .56, 0))]
    f = [tube([(x + d * fat, .415, .004), (x + d * fat * 1.06, .322, .006)], [.033 * fat, .036 * fat], 8, "joint", ("joint", "joint")) for d in (-.061, 0, .061)]; t = [[tube([(x + d * fat * 1.06, .330, .006), (x + d * fat * 1.08, .275, .006)], [.0385 * fat, .036 * fat], 8, "shell"), ball(.036 * fat, 8, "shell", rows=4).tf(t=(x + d * fat * 1.08, .275, .006))] for d in (-.061, 0, .061)]
    th = [tube([(x + s * .045, .520, .010), (x + s * .112, .462, .024), (x + s * .132, .405, .034)], [.032, .036, .035], 8, "shell"), ball(.035, 8, "shell", rows=4).tf(t=(x + s * .132, .405, .034))]; return p, f, t, th
def sole(s, w, d, z, e=2.6): x = .145 * s; return [turned([(.94, .040), (1.0, .030), (1.0, .010), (.90, .0), (.44, .0), (.40, .022), (0, .022)], 26, ["joint", "joint", "joint", "joint", "metal", "jet"], (w, 1, d), e, (x, 0, z)), hoop(w * 1.005, d * 1.005, .046, .013, "line", e, 26, (x, 0, z))]
def halo(c, R, r, lean, mats=("shell", "line")): return [ring(R, r, mats[0], 28, 8).tf(X(lean), c), ring(R + r * .92, r * .42, mats[1], 28, 5).tf(X(lean), c)]
KEEL = lambda k: [(z * k, y * k) for z, y in ((-.090, -.06), (.120, -.06), (.110, -.02), (.060, .024), (-.020, .054), (-.110, .078), (-.186, .088), (-.210, .072), (-.192, .040), (-.140, .000))]
def fins(k, at, splay, t=.044):
    q = [(0, y * 1.03, z * 1.03) for z, y in KEEL(k)[3:9]]; return [tf([slim(KEEL(k), t, "shell", "shell"), tube(q, .0135 * k, 6, "line", ("line", "line"))], Z(-splay * s), (at[0] * s, at[1], at[2])) for s in (-1, 1)]
def badge(h, at, tilt, k=1.0):
    """the lamp on the chest: VOLT a full disc, PIX a ring"""
    return tf([turned([(.044 * k, 0), (.044 * k, .010), (.036 * k, .014)], 20, "shell"), turned([(.034 * k, .010), (.026 * k, .020), (0, .023)], 18, "line") if h == "V" else ring(.026 * k, .0085 * k, "line", 18, 6).tf(t=(0, .016, 0))], X(90 - tilt), at)
def cap(h, q, at, r, k=1.0):
    """his mark on the shoulders: VOLT a disc, PIX a ring"""
    return [tf(turned([(.050 * k, 0), (.044 * k, .014), (0, .020)], 18, "line"), Z(-38 * q), (at[0] + r * .56 * q, at[1] + r * .74, at[2]))] if h == "V" else [tf(ring(r * .56, .013 * k, "line", 20, 6), Z(-38 * q), (at[0] + r * .56 * q, at[1] + r * .74, at[2]))]


# ==================================================================== 1 PEBBLE: everything round and smooth, a wide smiling pane
def pebble(h):
    B = {}; sk = Skull((0, 1.470, 0), .365, .325, .300, .310, 2.45, .08); W = oval(63, 27, 2.7, 40, (0, -3), 3.0, 0.0)
    B["Head"] = [sk.skin(), sk.pane(W, "visor", .004, bulge=.010), sk.seam(oval(66, 30, 2.7, 40, (0, -3), 3.0), .021, "line", .004), sk.seam([(180 + a, 8 - 10 * abs(a) / 62) for a in np.linspace(-62, 62, 14)], .010, "line", .002, False, ("line", "line"))]
    if h == "V": B["Head"] += fins(.98, (.165, 1.748, -.085), 26)
    else: B["Antenna1"] = [tf([ring(.092, .030, "shell", 26, 8), ring(.092, .0135, "line", 26, 5).tf(t=(0, .026, 0)), ring(.092, .0135, "line", 26, 5).tf(t=(0, -.026, 0))], X(82), (0, 1.915, -.055)), tube([(0, 1.77, -.03), (0, 1.80, -.036), (0, 1.832, -.042)], .030, 8, "joint")]
    B["Neck"] = [turned([(.150, 1.15), (.150, 1.27)], 16, "joint")]
    B["Chest"] = [turned([(.13, .765), (.215, .775), (.262, .835), (.272, .93), (.245, 1.04), (.195, 1.125), (.150, 1.170), (.135, 1.172)], 28, "shell", (1, 1, .86)), hoop(.245, .211, .800, .013, "line"), hoop(.168, .146, 1.165, .016, "line")]
    B["Chest"] += [hoop(.271, .233, .925, .011, "line"), badge(h, (0, .925, .226), 0, 1.25)]
    B["Spine"] = [turned([(.165, .70), (.180, .725), (.165, .75), (.180, .775), (.165, .80)], 20, "joint", (1, 1, .86))]; B["Hips"] = [turned([(0, .552), (.11, .556), (.190, .598), (.212, .655), (.195, .705), (.165, .722), (0, .722)], 24, "shell", (1, 1, .86))]
    for s, q in (("L", 1), ("R", -1)):
        x = .372 * q; B["Shoulder" + s] = [tube([(.13 * q, 1.095, 0), (.345 * q, 1.12, 0)], .058, 10, "joint")]
        B["Arm" + s] = [turned([(.060, 1.035), (.098, 1.045), (.112, 1.085), (.106, 1.140), (.076, 1.195), (0, 1.218)], 20, "shell", at=(x, 0, 0)), hoop(.102, .102, 1.050, .012, "line", at=(x, 0, 0), n=20), cap(h, q, (x, 1.115, 0), .104), tube([(x, 1.06, 0), (x, .86, 0)], [.066, .062], 10, "joint")]
        B["Fore" + s] = [ball(.062, 10, "joint", rows=6).tf(t=(x, .835, 0)), turned([(.058, .815), (.082, .795), (.106, .70), (.108, .635), (.094, .592), (.060, .585)], 18, "shell", at=(x, 0, 0)), hoop(.108, .108, .640, .012, "line", at=(x, 0, 0), n=20)]
        B["Hand" + s], B["Fingers" + s], B["Tips" + s], B["Thumb" + s] = hand(q); x = .145 * q
        B["Thigh" + s] = [ball(.080, 12, "joint", rows=6).tf(t=(x, .61, 0)), turned([(.070, .61), (.090, .585), (.094, .47), (.082, .418), (.050, .41)], 16, "shell", at=(x, 0, 0))]
        B["Shin" + s] = [ball(.066, 10, "joint", rows=6).tf(t=(x, .385, 0)), turned([(.060, .372), (.092, .355), (.108, .27), (.114, .17), (.100, .135), (.05, .13)], 18, "shell", at=(x, 0, 0)), hoop(.098, .098, .348, .012, "line", at=(x, 0, 0), n=20)]
        B["Foot" + s] = [turned([(.94, .038), (1.0, .062), (.95, .120), (.76, .170), (.42, .196), (0, .202)], 26, "shell", (.122, 1, .178), 2.4, (x, 0, .040)), sole(q, .124, .180, .040, 2.4)]
    return B, faces(sk, 21, -2, 1.15)

# ==================================================================== 2 PILOT: soft boxes, a pane that runs round the head like goggles, broad shoulders
def pilot(h):
    B = {}; sk = Skull((0, 1.462, -.005), .335, .322, .285, .290, 3.0, -.05); up = lambda a: 15 - 9.5 * sm(35, 118, abs(a)); dn = lambda a: -21 + 13 * sm(30, 118, abs(a)); A = np.linspace(-118, 118, 27); W = [(a, up(a)) for a in A] + [(a, dn(a)) for a in A[::-1]]
    def band(mat, lift):
        P = Part(60); T = (0, .12, .5, .88, 1); R = [P.add([sk.at(a, dn(a) + (up(a) - dn(a)) * t, lift + .008 * (1 - (2 * t - 1) ** 2)) for t in T]) for a in A]
        for a, b in zip(R, R[1:]):
            for i in range(len(T) - 1): P.face([a[i], b[i], b[i + 1], a[i + 1]], "amber" if i in (0, len(T) - 2) else mat)
        return P if newell(np.array([P.V[i] for i in P.F[60][0]])) @ (sk.at(0, 0, 1) - sk.at(0, 0)) > 0 else P.flip()
    B["Head"] = [sk.skin(), band("visor", .004), sk.seam(W, .019, "line", .004), sk.seam([(180 + a, 0) for a in np.linspace(-46, 46, 9)], .012, "line", .003, False, ("line", "line")), sk.seam([(0, p) for p in np.linspace(24, 78, 8)], .011, "line", .002, False, ("line", "line"))]
    if h == "V": B["Head"] += fins(1.12, (.262, 1.672, -.115), 46, .044)
    else: B["Antenna1"] = [halo((0, 1.752, -.050), .196, .038, -14)]
    B["Neck"] = [turned([(.155, 1.14), (.155, 1.27)], 16, "joint")]
    B["Chest"] = [turned([(.12, .785), (.185, .795), (.222, .845), (.255, .95), (.268, 1.05), (.245, 1.135), (.175, 1.172), (.14, 1.174)], 32, "shell", (1, 1, .80), 3.0), hoop(.196, .157, .806, .013, "line", 3.0), rbox(.300, .185, .05, .024, "paint").tf(X(-5), (0, 1.03, .196)), rbox(.262, .148, .05, .022, "shell").tf(X(-5), (0, 1.03, .206)), badge(h, (0, 1.03, .228), -5, 1.15), rbox(.30, .25, .10, .04, "shell").tf(t=(0, 1.0, -.225)), rbox(.07, .15, .02, .009, "line").tf(t=(-.07, 1.0, -.272)), rbox(.07, .15, .02, .009, "line").tf(t=(.07, 1.0, -.272))]
    B["Spine"] = [turned([(.150, .70), (.165, .725), (.150, .75), (.165, .775), (.150, .80)], 20, "joint", (1, 1, .84), 2.6)]; B["Hips"] = [turned([(0, .556), (.12, .560), (.185, .600), (.198, .665), (.182, .712), (0, .722)], 24, "shell", (1, 1, .82), 2.8)]
    for s, q in (("L", 1), ("R", -1)):
        x = .372 * q; B["Shoulder" + s] = [tube([(.13 * q, 1.10, 0), (.345 * q, 1.12, 0)], .058, 10, "joint")]
        B["Arm" + s] = [tf([turned([(.112, -.050), (.128, -.024), (.124, .030), (.086, .076), (0, .094)], 22, ["joint", "shell", "shell", "shell"], (1, 1, .96)), hoop(.128, .123, -.026, .013, "line", n=22)], Z(-18 * q), (x + .008 * q, 1.130, 0)), cap(h, q, (x + .006 * q, 1.125, 0), .112), ball(.072, 12, "joint", rows=6).tf(t=(x, 1.115, 0)), tube([(x, 1.10, 0), (x, .86, 0)], [.062, .056], 10, "joint")]
        B["Fore" + s] = [ball(.062, 10, "joint", rows=6).tf(t=(x, .835, 0)), turned([(.060, .815), (.078, .800), (.090, .70), (.118, .605), (.110, .582), (.060, .588)], 20, "shell", (1, 1, .95), 2.8, (x, 0, 0)), hoop(.119, .113, .606, .013, "line", 2.8, 22, (x, 0, 0)), rbox(.02, .12, .07, .009, "paint").tf(Z(8 * q), (x + .100 * q, .70, 0))]
        B["Hand" + s], B["Fingers" + s], B["Tips" + s], B["Thumb" + s] = hand(q, 1.12); x = .145 * q
        B["Thigh" + s] = [ball(.076, 12, "joint", rows=6).tf(t=(x, .61, 0)), turned([(.066, .61), (.086, .59), (.088, .46), (.074, .415), (.050, .41)], 16, "shell", e=2.8, at=(x, 0, 0))]
        B["Shin" + s] = [ball(.064, 10, "joint", rows=6).tf(t=(x, .385, 0)), turned([(.060, .368), (.082, .355), (.092, .28), (.128, .165), (.122, .135), (.05, .14)], 20, "shell", (1, 1, 1.02), 2.8, (x, 0, 0)), hoop(.129, .131, .166, .012, "line", 2.8, 22, (x, 0, 0)), rbox(.075, .075, .03, .013, "paint").tf(X(-6), (x, .315, .085))]
        B["Foot" + s] = [turned([(.94, .038), (1.0, .058), (.98, .105), (.80, .150), (.40, .165), (0, .166)], 26, "shell", (.118, 1, .180), 3.0, (x, 0, .038)), sole(q, .120, .182, .038, 3.0)]
    return B, faces(sk, 23, -3, 1.1)

# ==================================================================== 3 HOOD: a white hood round a deep pane, a short coat, sleeves and trousers like bells
def hood(h):
    B = {}; sk = Skull((0, 1.470, 0), .350, .330, .280, .325, 2.25, .18); W = oval(47, 38, 2.2, 40, (0, -5), -5.0, 0.0); lip = [sk.at(*p, .012) for p in oval(53, 45, 2.2, 40, (0, -4), -5.0)]
    B["Head"] = [sk.skin(), sk.pane(W, "visor", .003, bulge=.004), tube(lip, .040, 9, "shell", closed=True), tube([sk.at(*p, .030) for p in oval(46.5, 38.5, 2.2, 40, (0, -5), -5.0)], .016, 6, "line", closed=True), sk.seam([(180, p) for p in np.linspace(-38, 60, 12)], .012, "line", .003, False, ("line", "line"))]
    if h == "V": B["Head"] += fins(1.2, (.175, 1.700, -.150), 30, .054)
    else: B["Antenna1"] = [halo((0, 1.742, -.150), .172, .040, -44)]
    B["Neck"] = [turned([(.150, 1.13), (.150, 1.27)], 16, "joint")]
    B["Chest"] = [turned([(.17, .80), (.232, .815), (.246, .88), (.232, .98), (.205, 1.07), (.205, 1.12), (.225, 1.150), (.215, 1.178), (.150, 1.172)], 28, "shell", (1, 1, .88)), hoop(.224, .198, 1.152, .013, "line"), tube([(0, 1.115, .186), (0, 1.03, .196), (0, .93, .216), (0, .835, .212)], .011, 6, "line", ("line", "line")), badge(h, (.105, .985, .182), 4, .92)]
    B["Spine"] = [turned([(.19, .74), (.20, .77), (.19, .80), (.20, .83)], 20, "joint", (1, 1, .88))]; B["Hips"] = [turned([(.14, .775), (.205, .765), (.222, .725), (.236, .640), (.240, .600), (.226, .592), (.200, .640), (0, .64)], 30, ["shell", "shell", "shell", "shell", "joint", "joint", "joint"], (1, 1, .90)), hoop(.241, .217, .602, .013, "line")]
    for s, q in (("L", 1), ("R", -1)):
        x = .372 * q; B["Shoulder" + s] = [tube([(.13 * q, 1.095, 0), (.345 * q, 1.12, 0)], .062, 10, "shell")]
        B["Arm" + s] = [turned([(.05, .89), (.080, .885), (.094, .900), (.090, 1.0), (.092, 1.10), (.080, 1.165), (.045, 1.198), (0, 1.206)], 18, "shell", at=(x, 0, 0)), cap(h, q, (x, 1.110, 0), .096), hoop(.093, .093, .902, .011, "line", at=(x, 0, 0), n=20)]
        B["Fore" + s] = [ball(.066, 10, "joint", rows=6).tf(t=(x, .835, 0)), turned([(.062, .812), (.078, .795), (.094, .70), (.124, .602), (.116, .584), (.070, .610)], 20, ["shell", "shell", "shell", "shell", "joint"], at=(x, 0, 0)), hoop(.124, .124, .600, .013, "line", at=(x, 0, 0), n=22)]
        B["Hand" + s], B["Fingers" + s], B["Tips" + s], B["Thumb" + s] = hand(q); x = .145 * q
        B["Thigh" + s] = [ball(.078, 12, "joint", rows=6).tf(t=(x, .61, 0)), tube([(x, .60, 0), (x, .41, 0)], [.072, .066], 12, "joint")]
        B["Shin" + s] = [ball(.068, 10, "joint", rows=6).tf(t=(x, .385, 0)), turned([(.064, .368), (.080, .355), (.092, .27), (.134, .160), (.126, .138), (.05, .15)], 20, "shell", at=(x, 0, 0)), hoop(.134, .134, .160, .013, "line", at=(x, 0, 0), n=22)]
        B["Foot" + s] = [turned([(.94, .038), (1.0, .060), (.96, .110), (.74, .150), (.40, .168), (0, .172)], 26, "shell", (.114, 1, .170), 2.2, (x, 0, .040)), sole(q, .116, .172, .040, 2.2)]
    return B, faces(sk, 17, -6, 1.12)


N = []; COUNT = {}
for i, f in enumerate((pebble, pilot, hood), 1):
    for h in "VP":
        B, F = f(h)
        for j in B: assert j in J, j; N.append(Node("%d%s:%s" % (i, h, j), coloured(B[j], h))); COUNT["%d%s" % (i, h)] = COUNT.get("%d%s" % (i, h), 0) + N[-1].count()
    for k, p in F.items(): N.append(Node("%d:face-%s" % (i, k), flatten(p)))
if __name__ == "__main__": print(write_glb(sys.argv[1], N), "bytes", COUNT)
