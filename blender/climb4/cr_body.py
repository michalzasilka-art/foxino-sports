# cr_body.py - Summit Club's own climber (Michal's Summit-Club.html, drawClimber()), a bit bulkier, as one skinned low-poly body.
#   blender -b --factory-startup -P cr_body.py -- <out.glb> [out.blend]
# The rings, colours and bone lengths are the file's; bulk factors from crew/mk.cjs: body x1.17 wide, x1.14 deep, limbs x1.24, boots x1.16, head x1.05.
# New: a face under the brim, gloves with a thumb, the front of the pack's straps, crampons (own objects, the game shows them on ice).
# File space used below: x = HIS RIGHT, y up from the hip, z = behind him (he faces -z), metres in the game. The GLB is that / 1.69.
import bpy, bmesh, math, sys, os
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

A = sys.argv[sys.argv.index("--") + 1:]
RK, W, DP, LB, BT, HD = 1.69, 1.17, 1.14, 1.24, 1.16, 1.05
UP, LO = 0.397, 0.397                                   # thigh, shin
HIP = 0.096 + 0.992 * (UP + LO) + 0.022                 # the hip's height over the soles, legs almost straight
ACC, SKIN = "#ff7032", "#e3a67d"
ink, trim, pants, jacket, mist, shoe, glove, rim = "#212938", "#313c4c", "#485568", "#bfc9d3", "#e0e6ea", "#344051", "#576477", "#8895a4"
P = "mixamorig:"


def ring(n, pw=1.0):
    f = lambda v: math.copysign(abs(v) ** pw, v)
    return [(f(math.sin((i - .5) * 2 * math.pi / n)), f(math.cos((i - .5) * 2 * math.pi / n))) for i in range(n)]


cloth, shell, rnd, pack = ring(8, .73), ring(12), ring(7), ring(8, .48)
V, FC, WT = [], [], []                                  # verts, faces (index tuple, colour, piece), weights per vert
NP = 0


def piece():
    global NP
    NP += 1


def vert(p, w):
    V.append(Vector(p))
    WT.append(w if isinstance(w, dict) else {w: 1.0})
    return len(V) - 1


def face(ix, col):
    FC.append((tuple(ix), col, NP))


def frame(o, up, right=(1, 0, 0)):
    y = Vector(up).normalized()
    z = Vector(right).cross(y).normalized()
    x = y.cross(z)
    o = Vector(o)
    return lambda a, b, c: o + x * a + y * b + z * c


def loft(place, shape, prof, cols, w, bottom, top, mid=None):
    """closed loft; prof rows (y, rx, rz, z offset); cols per band (str or f(i)); w: weights or f(row y)"""
    piece()
    rows = []
    for row in prof:
        y, rx, rz = row[:3]
        off = row[3] if len(row) > 3 else 0.0
        yy = row[4] if len(row) > 4 else None           # f(x, z) -> height of that point
        rows.append([vert(place(rx * a, yy(a, b) if yy else y, off + rz * b), w(y) if callable(w) else w) for a, b in shape])
    n = len(shape)
    for j, band in enumerate(cols):
        for i in range(n):
            k = (i + 1) % n
            face((rows[j][i], rows[j][k], rows[j + 1][k], rows[j + 1][i]), band(i) if callable(band) else band)
    for r, col, m in ((rows[0], bottom, mid), (rows[-1], top, None)):
        if m:                                           # a fan to a point inside
            c = vert(place(*m), w(prof[0][0]) if callable(w) else w)
            for i in range(n):
                face((r[i], r[(i + 1) % n], c), col)
        else:
            for i in range(0, n // 2 - 1):              # quads across, no long fan
                a, b, c, d = r[i], r[i + 1], r[n - 2 - i], r[n - 1 - i]
                face((a, b, c, d) if b != c else (a, b, d), col)
    return rows


def ell(c, r, col, n, m, w, ax=None):
    piece()
    place = ax or (lambda a, b, d: Vector(c) + Vector((a, b, d)))
    lo, hi = vert(place(0, -r[1], 0), w), vert(place(0, r[1], 0), w)
    rows = []
    for j in range(1, m):
        t = math.pi * j / m
        rows.append([vert(place(r[0] * math.sin(t) * math.sin(2 * math.pi * i / n), -r[1] * math.cos(t), r[2] * math.sin(t) * math.cos(2 * math.pi * i / n)), w) for i in range(n)])
    for i in range(n):
        k = (i + 1) % n
        face((lo, rows[0][k], rows[0][i]), col)
        face((hi, rows[-1][i], rows[-1][k]), col)
        for j in range(m - 2):
            face((rows[j][i], rows[j][k], rows[j + 1][k], rows[j + 1][i]), col)


def ph(a, b):
    """the ball in a joint, its facets in line with the tube's"""
    d = b - a
    q = frame(a, d, d.cross(Vector((0, 0, 1))))
    c, s_ = math.cos(math.pi / 7), math.sin(math.pi / 7)
    return lambda x, y, z: q(x * c + z * s_, y, z * c - x * s_)


def strip(pts, nrm, width, sink, proud, col, w):
    """a flat strap along pts, lying on a surface with normals nrm"""
    piece()
    rows = []
    for i, (p, n) in enumerate(zip(pts, nrm)):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        s = t.cross(n).normalized() * width / 2
        rows.append([vert(q, w) for q in (p - s - n * sink, p + s - n * sink, p + s * .86 + n * proud, p - s * .86 + n * proud)])
    for j in range(len(rows) - 1):
        for i in range(4):
            k = (i + 1) % 4
            face((rows[j][i], rows[j][k], rows[j + 1][k], rows[j + 1][i]), col)
    face(rows[0], col)
    face(rows[-1], col)


def tree(since):
    fs = [f for f in FC if f[2] >= since]
    return BVHTree.FromPolygons(V, [f[0] for f in fs])


def on(bvh, a, b):
    """the surface point and normal hit from a towards b"""
    d = (Vector(b) - Vector(a))
    p, n, i, l = bvh.ray_cast(Vector(a), d.normalized())
    assert p is not None, (a, b)
    if n.dot(d) > 0:
        n = -n
    return p, n


# ---------------------------------------------------------------- joints (file space)
J = {"Hips": (0, 0, 0), "Spine": (0, .035, 0), "Spine1": (0, .078, 0), "Spine2": (0, .122, 0), "Neck": (0, .468, .004), "Head": (0, .53, .004), "HeadTop_End": (0, .86, .004)}
PAR = {"Hips": None, "Spine": "Hips", "Spine1": "Spine", "Spine2": "Spine1", "Neck": "Spine2", "Head": "Neck", "HeadTop_End": "Head"}
ARMD = Vector((.70, -.714, 0)).normalized()             # the rest: arms 45 degrees down
WR = 0.047                                              # the wrist sits this far before the middle of the glove (the file's hand point)
for S, s in (("Right", 1), ("Left", -1)):
    sh = Vector((.182 * W * s, .408, 0))
    d = Vector((ARMD.x * s, ARMD.y, 0))
    el = sh + d * .318 + Vector((0, 0, .010))
    gl = sh + d * .636
    fd = (gl - el).normalized()
    wr = gl - fd * WR
    kn = Vector((0, 0, -1))                             # the knuckles' row: index in front (thumb side), little finger behind
    pn = Vector((-s * -ARMD.y, -ARMD.x, 0)) * 1.0       # the palm, to the body
    mc = gl + fd * .012
    J.update({S + "Shoulder": (.055 * s, .425, .006), S + "Arm": sh, S + "ForeArm": el, S + "Hand": wr,
              S + "HandMiddle1": mc + kn * .012, S + "HandIndex1": mc + kn * .045, S + "HandPinky1": mc - kn * .045, S + "HandThumb1": wr + kn * .05 + fd * .01})
    PAR.update({S + "Shoulder": "Spine2", S + "Arm": S + "Shoulder", S + "ForeArm": S + "Arm", S + "Hand": S + "ForeArm",
                **{S + "Hand" + f: S + "Hand" for f in ("Middle1", "Index1", "Pinky1", "Thumb1")}})
    hj = Vector((.092 * W * s, -.022, 0))
    an = hj + Vector((.012 * s, -.992 * (UP + LO), .004))
    m, h = (hj + an) / 2, math.sqrt(UP * UP - ((an - hj).length / 2) ** 2)
    kj = m + Vector((0, 0, -h))
    J.update({S + "UpLeg": hj, S + "Leg": kj, S + "Foot": an, S + "ToeBase": an + Vector((.004 * s, -.066, -.105)), S + "Toe_End": an + Vector((.008 * s, -.066, -.185))})
    PAR.update({S + "UpLeg": "Hips", S + "Leg": S + "UpLeg", S + "Foot": S + "Leg", S + "ToeBase": S + "Foot", S + "Toe_End": S + "ToeBase"})
J = {k: Vector(v) for k, v in J.items()}

# ---------------------------------------------------------------- body
body = lambda a, b, c: Vector((a * W, b, c * DP))
KW = [(-.045, "Hips"), (.040, "Spine"), (.080, "Spine1"), (.128, "Spine2")]


def trunk(y):
    if y <= KW[0][0]:
        return "Hips"
    for (a, n), (b, m) in zip(KW, KW[1:]):
        if y <= b:
            k = (y - a) / (b - a)
            return {n: 1 - k, m: k}
    return "Spine2"


T0 = NP + 1
loft(body, cloth, [[-.105, .122, .11], [-.045, .173, .125], [.041, .16, .122], [.115, .16, .118], [.30, .207, .142], [.409, .21, .139], [.477, .123, .099]],
     [pants, pants, ink, jacket, jacket, mist], trunk, pants, jacket)
JACK = tree(T0)
loft(body, cloth, [[.030, .1665, .128], [.045, .1745, .1355], [.102, .1765, .1375], [.1155, .1655, .1255]], [trim, trim, rim], trunk, trim, rim)
# a collar round the neck
loft(body, cloth, [[.452, .118, .100], [.500, .112, .102], [.496, .098, .086]], [trim, trim], "Spine2", trim, trim)

for S, s in (("Right", 1), ("Left", -1)):
    def limb(a, k, b, one, two, w1, w2, c1, c2, cj, ends, soft=None):
        """one closed tube through the knee or elbow: the rows of each half stay with their own bone, the band between them bends"""
        d1, d2 = k - a, b - k
        pa, pb = frame(a, d1, d1.cross(Vector((0, 0, 1)))), frame(k, d2, d2.cross(Vector((0, 0, 1))))
        piece()
        wr_ = lambda j: {w1: soft[1][j], soft[0]: 1 - soft[1][j]} if soft and j < len(soft[1]) else w1      # soft: (bone, share of w1 per first row)
        rows = [[vert(pa(r_ * LB * x, u, r_ * LB * z), wr_(j)) for x, z in rnd] for j, (u, r_) in enumerate(one)] + [[vert(pb(r_ * LB * x, u, r_ * LB * z), w2) for x, z in rnd] for u, r_ in two]
        for band, (q0, q1) in zip(c1 + [cj] + c2, zip(rows, rows[1:])):
            for i in range(7):
                face((q0[i], q0[(i + 1) % 7], q1[(i + 1) % 7], q1[i]), band)
        for q, col in ((rows[0], ends[0]), (rows[-1], ends[1])):
            face((q[0], q[1], q[5], q[6]), col)
            face((q[1], q[2], q[4], q[5]), col)
            face((q[2], q[3], q[4]), col)
        return pb
    hj, kj, an = J[S + "UpLeg"], J[S + "Leg"], J[S + "Foot"]
    limb(hj, kj, an, [(-.115, .040), (-.078, .086), (.056, .112), (.151, .101), (.195, .098), (.345, .085)], [(.052, .0845), (.147, .083), (.314, .060), (.397, .050)],
         S + "UpLeg", S + "Leg", [pants, pants, pants, ink, pants], ["#596779", "#58677a", trim], "#515e72", (pants, trim))
    ell(kj, (.088 * LB, .088 * LB, .088 * LB), "#515e72", 7, 4, S + "Leg", ph(kj, an))
    b0 = frame(an, (0, 1, 0), (1, 0, 0))
    loft(lambda a, b, c: b0(a * BT, b, c * BT), cloth, [[-.096, .076, .132, -.03], [-.05, .081, .14, -.034], [-.015, .079, .13, -.032], [.052, .076, .082, .006], [.085, .071, .074, .006]],
         [ink, shoe, shoe, lambda i: "ACC" if i == 0 else rim], S + "Foot", ink, trim)
    sh, el, wr = J[S + "Arm"], J[S + "ForeArm"], J[S + "Hand"]
    gl = wr + (wr - el).normalized() * WR
    dome = [(-.118, .044), (-.078, .081), (-.012, .099), (.060, .098), (.172, .089), (.276, .0775)]          # (the padded shoulder is the sleeve's own round start; a bit low on top, clear of the chin when the arm goes up)
    limb(sh, el, gl, dome, [(.042, .0785), (.086, .079), (.219, .060), (.257, .062), (.300, .055)],
         S + "Arm", S + "ForeArm", [jacket, jacket, jacket, jacket, "#adb9c8"], [jacket, mist, trim, glove], "#a0afbe", (jacket, glove),
         soft=(S + "Shoulder", [0.35, 0.5, 0.72, 0.9]))      # the pad's top stays partly with the collarbone: a raised arm does not lift it into the jaw
    ell(el, (.0775 * LB, .0775 * LB, .0775 * LB), "#a0afbe", 7, 4, S + "ForeArm", ph(el, gl))
    # the glove: palm, fingers curled in, thumb. a: to the index side, b: along the hand, c: to the palm
    f = (wr - el).normalized()
    idx = (J[S + "HandIndex1"] - J[S + "HandPinky1"]).normalized()
    pal = idx.cross(f).normalized()
    if pal.x * s > 0:
        pal = -pal                                      # to the body
    hw = S + "Hand"
    G = lambda a, b, c: gl + idx * a + f * b + pal * c
    ov = ring(8, .62)
    loft(G, ov, [[-.062, .066, .056, 0], [-.022, .090, .070, .004], [.034, .096, .071, .006]], [glove, glove], hw, glove, glove)
    CURL = math.radians(38)

    def F(a, b, c):                                     # the fingers' block, bent to the palm at the knuckles
        return G(a, .030 + b * math.cos(CURL) - c * math.sin(CURL), .010 + b * math.sin(CURL) + c * math.cos(CURL))
    loft(F, ov, [[-.034, .080, .050, 0], [-.004, .091, .060, 0], [.052, .091, .058, 0], [.100, .072, .040, .008]], [trim, trim, glove], hw, glove, glove)
    t0 = G(.066, -.030, .020)
    td = (idx * .62 + f * .62 + pal * .48).normalized()
    tl = frame(t0, td, pal)
    loft(tl, ring(6), [[-.01, .036, .034], [.045, .037, .035], [.088, .021, .020]], [trim, trim], hw, trim, trim)

# ---------------------------------------------------------------- pack and straps
PK = "Spine2"
P0 = NP + 1
loft(body, pack, [[.119, .10, .055, .14], [.16, .139, .081, .146], [.328, .141, .082, .148], [.351, .145, .084, .15], [.415, .136, .075, .142], [.442, .101, .054, .14]],
     [ink, "#58677a", "ACC", trim, trim], PK, ink, trim)
loft(body, pack, [[.145, .080, .023, .215], [.17, .102, .033, .218], [.258, .102, .033, .218], [.275, .096, .027, .218]], [trim, "#8190a1", trim], PK, trim, trim)
strip([body(-.042, .206, .251), body(.042, .206, .251)], [Vector((0, 0, 1))] * 2, .028, .006, .006, mist, PK)
for s in (1, -1):
    pts, nn = [], []
    for a, b in (((.112, .40, .30), (.112, .40, 0)), ((.114, .62, .05), (.112, .40, .02)), ((.112, .60, -.10), (.110, .37, -.03)), ((.110, .43, -.4), (.110, .41, 0)),
                 ((.116, .33, -.4), (.114, .33, 0)), ((.128, .24, -.4), (.10, .24, 0)), ((.40, .195, -.13), (0, .195, -.03)), ((.40, .172, .03), (0, .172, .01)), ((.34, .170, .26), (.05, .170, .05))):
        p, n = on(JACK, body(a[0] * s, a[1], a[2]), body(b[0] * s, b[1], b[2]))
        pts.append(p)
        nn.append(n)
    nn = [(nn[max(i - 1, 0)] + nn[i] + nn[min(i + 1, len(nn) - 1)]).normalized() for i in range(len(nn))]
    strip(pts, nn, .058, .014, .013, trim, PK)
# chest strap with a buckle, and the jacket's zip in the climber's colour
q = [on(JACK, body(a, .335, -.5), body(a * .9, .335, 0)) for a in (-.112, -.045, .045, .112)]
strip([p for p, n in q], [n for p, n in q], .022, .010, .010, trim, PK)
q = [on(JACK, body(0, b, -.5), body(0, b, 0)) for b in (.135, .30, .409, .455)]
strip([p for p, n in q], [n for p, n in q], .026, .008, .0055, "ACC", PK)
p, n = on(JACK, body(0, .335, -.5), body(0, .335, 0))
strip([p + Vector((-.021, 0, 0)), p + Vector((.021, 0, 0))], [n, n], .036, .020, .016, rim, PK)

# ---------------------------------------------------------------- head: hood, face, helmet (y from the head's own middle)
HO = .644 + (HD - 1) * .2
head = lambda a, b, c: Vector((a * HD, HO + b * HD, .001 + c * HD))
H0 = NP + 1
hr = ring(12, .80)
sk = lambda i: SKIN if i in (5, 6, 7) else ink
loft(head, hr, [[-.212, .100, .090, 0], [-.166, .112, .112, -.018], [-.118, .147, .143, -.012], [-.060, .170, .160, -.006], [.000, .176, .170, 0], [.069, .176, .172, 0]],
     [trim, sk, sk, sk, sk], "Head", trim, trim)
HEAD = tree(H0)


def up(y):
    """the shell's front edge is lifted so that the face looks out; the back and the sides stay as in the file"""
    def g(a, b):
        t = min(1.0, max(0.0, (-b + .05) / .80))
        return y + .108 * t * t * (3 - 2 * t) * max(0.0, (.153 - y) / .229)
    return g


stripe = lambda i: "ACC" if i in (0, 6) else "#eef2f5"
vents = lambda i: trim if i in (2, 10, 4, 8) else stripe(i)
row = lambda y, rx, rz, o=0: [y, rx, rz, o, up(y)]
loft(head, shell, [row(-.076, .204, .204, -.004), row(-.045, .216, .215, -.004), row(-.010, .22, .215), row(.066, .208, .204), row(.099, .19, .186), row(.153, .139, .133), row(.184, .073, .073)],
     [ink, "#c7d1dc", stripe, vents, stripe, stripe], "Head", trim, "#edf2f6", mid=(0, .02, 0))


def blob(x, y, rx, ry, proud, col, n=8, turn=0.0, sink=.012):
    """a small closed plate on the face, following it"""
    piece()
    lo, hi = [], []
    for i in range(n):
        t = 2 * math.pi * (i + .5) / n
        a, b = rx * math.cos(t), ry * math.sin(t)
        a, b = a * math.cos(turn) - b * math.sin(turn), a * math.sin(turn) + b * math.cos(turn)
        p, nn = on(HEAD, head(x + a, y + b, -.6), head(x + a, y + b, 0))
        lo.append(vert(p + Vector((0, 0, sink)), "Head"))
        hi.append(vert(p + Vector((0, 0, -proud)), "Head"))
    m = lambda r: vert(sum((V[i] for i in r), Vector()) / n + (Vector((0, 0, -.001)) if r is hi else Vector((0, 0, .001))), "Head")
    a, b = m(lo), m(hi)
    for i in range(n):
        k = (i + 1) % n
        face((lo[i], lo[k], hi[k], hi[i]), col)
        face((lo[k], lo[i], a), col)
        face((hi[i], hi[k], b), col)


for s in (1, -1):
    blob(.066 * s, -.038, .0225, .030, .006, "#26303f")                       # eyes with a small light
    blob(.066 * s + .008, -.026, .0075, .0085, .0125, "#eef2f5", 5)
    blob(.069 * s, .012, .027, .0068, .007, "#5b4334", 6, turn=-.10 * s)       # brows
    blob(.098 * s, -.086, .017, .012, .0055, "#dd8f72", 6)                     # cheeks
# nose
piece()
p = lambda x, y, o: on(HEAD, head(x, y, -.6), head(x, y, 0))[0] + Vector((0, 0, -o))
n = [vert(q, "Head") for q in (p(-.017, -.079, -.010), p(.017, -.079, -.010), p(.009, -.038, -.010), p(-.009, -.038, -.010), p(0, -.072, .024))]
for ix in ((0, 1, 2, 3), (0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)):
    face([n[i] for i in ix], "#d69870")
# a small smile
xs = (-.045, -.027, 0, .027, .045)
q = [on(HEAD, head(x, -.124 + 9.5 * x * x, -.6), head(x, -.124 + 9.5 * x * x, 0)) for x in xs]
strip([a for a, b in q], [Vector((0, 0, -1))] * 5, .0125, .012, .0055, "#8d4a3c", "Head")
# the helmet's chin straps
for s in (1, -1):
    pts = [((.40, -.045, -.10), (0, -.045, -.045)), ((.36, -.10, -.22), (0, -.10, -.03)), ((.22, -.150, -.22), (.03, -.150, -.02)), ((.13, -.192, -.26), (.02, -.185, 0))]
    q = [on(HEAD, head(a[0] * s, a[1], a[2]), head(b[0] * s, b[1], b[2])) for a, b in pts]
    strip([a for a, b in q], [b for a, b in q], .017, .010, .0065, rim, "Head")

BODY = (list(V), list(FC), list(WT))

# ---------------------------------------------------------------- crampons (own objects under the feet)
CR = {}
for S, s in (("Right", 1), ("Left", -1)):
    V, FC, WT = [], [], []
    an = J[S + "Foot"]
    c0 = lambda a, b, c: an + Vector((a * BT, b, c * BT))
    steel, dark = "#9fb0c2", "#6f8196"
    loft(c0, cloth, [[-.112, .070, .124, -.03], [-.094, .080, .137, -.031]], [steel], S + "Foot", dark, steel)
    for a, c in ((-.052, .066), (.052, .066), (-.062, -.02), (.062, -.02), (-.054, -.105), (.054, -.105)):
        loft(c0, ring(4), [[-.106, .017, .017, c], [-.146, .003, .003, c]], [steel], S + "Foot", steel, steel)
        for v in V[-8:]:
            v.x += a * BT
    for a in (-.034, .034):                             # the two points in front
        pl = frame(c0(a, -.102, -.13), (0, -.42, -.9), (1, 0, 0))
        loft(pl, ring(4), [[-.02, .016, .013], [.066, .003, .003]], [steel], S + "Foot", steel, steel)
    CR["Crampon_" + ("R" if s == 1 else "L")] = (V, FC, S)

# ---------------------------------------------------------------- Blender: +Z up, he faces -Y, +X = HIS LEFT; divided by 1.69
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
B = lambda p: Vector((-p.x, p.z, p.y + HIP)) / RK


def lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c]


def material(name, col, rough):
    m = bpy.data.materials.new(name)
    m.use_backface_culling = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*lin(col), 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = 0
    if name not in ("Accent", "Skin"):
        n = m.node_tree.nodes.new("ShaderNodeVertexColor")
        n.layer_name = "Col"
        m.node_tree.links.new(n.outputs["Color"], b.inputs["Base Color"])
    return m


MB, MA, MS = material("Crew", "#ffffff", .8), material("Accent", ACC, .7), material("Skin", SKIN, .8)
SKINS = (SKIN, "#dd8f72", "#d69870")       # face, cheeks, nose: own material "Skin" (the game sets its colour), colour kept as a factor of it
kind = lambda c: "ACC" if c == "ACC" else "SKIN" if c in SKINS else ""


def build(name, V, FC, arm=None, WT=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([B(v) for v in V], [], [f[0] for f in FC])
    me.update()
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)   # (every piece is closed: out is out)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(MB)
    ix = {"": 0}
    for k, m in (("ACC", MA), ("SKIN", MS)):
        if any(kind(f[1]) == k for f in FC):
            ix[k] = len(me.materials)
            me.materials.append(m)
    ca = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
    me.color_attributes.active_color = ca
    for p, f in zip(me.polygons, FC):
        p.use_smooth = False
        k = kind(f[1])
        p.material_index = ix[k]
        c = (1, 1, 1, 1) if k == "ACC" else (*[a / b for a, b in zip(lin(f[1]), lin(SKIN))], 1) if k == "SKIN" else (*lin(f[1]), 1)
        for li in p.loop_indices:
            ca.data[li].color = c
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    if arm:
        for i, w in enumerate(WT):
            for k, x in w.items():
                if x > 0:
                    (ob.vertex_groups.get(P + k) or ob.vertex_groups.new(name=P + k)).add([i], x, "REPLACE")
        ob.parent = arm
        ob.modifiers.new("Armature", "ARMATURE").object = arm
    return ob


ad = bpy.data.armatures.new("Armature")
arm = bpy.data.objects.new("Armature", ad)
bpy.context.scene.collection.objects.link(arm)
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode="EDIT")
kid = {"Hips": "Spine", "Spine2": "Neck"}
for n, p in PAR.items():
    b = ad.edit_bones.new(P + n)
    b.head = B(J[n])
    ch = [c for c, q in PAR.items() if q == n]
    c = kid.get(n) or next((x for x in ch if "Middle1" in x), ch[0] if ch else None)
    if c:
        b.tail = B(J[c])
    else:
        d = (B(J[n]) - B(J[p])).normalized()
        b.tail = b.head + d * .03
    if p:
        b.parent = ad.edit_bones[P + p]
bpy.ops.object.mode_set(mode="OBJECT")
body_ob = build("CrewBody", BODY[0], BODY[1], arm, BODY[2])
for n, (v, f, S) in CR.items():
    o = build(n, v, f)
    pivot = B(J[S + "Foot"])
    o.data.transform(Matrix.Translation(-pivot))
    pb = arm.data.bones[P + S + "Foot"]
    o.parent, o.parent_type, o.parent_bone = arm, "BONE", pb.name
    bpy.context.view_layer.update()
    o.matrix_world = Matrix.Translation(pivot)
bpy.context.view_layer.update()
tri = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons)
print("@@BODY tris", {o.name: tri(o) for o in bpy.data.objects if o.type == "MESH"}, "size", [round(x * RK, 3) for x in body_ob.dimensions], "m, joints", len(ad.bones))
if len(A) > 1:
    bpy.ops.wm.save_as_mainfile(filepath=A[1])
bpy.ops.export_scene.gltf(filepath=A[0], export_format="GLB", export_yup=True, export_animations=False, export_vertex_color="ACTIVE", export_all_vertex_colors=False,
                          export_skins=True, export_def_bones=False, export_texcoords=False, export_extras=False, export_apply=False)
print("@@GLB", os.path.getsize(A[0]))
