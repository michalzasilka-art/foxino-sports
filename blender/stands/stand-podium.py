# FoxSports MTB: podium grandstand (stand-podium.glb, full + low "-m").
# Faceted low-poly wood stand, per-face vertex colours (COLOR_0) with baked soft AO, one material "Main".
# Contract (game coords, +Y up, front +Z): 5.4 m wide stepped body, tier k top y=0.5(k+1) over
# z +0.425-0.85k .. -0.425-0.85k, clear 1.8 m above every tier top over x -2.6..2.6, origin at ground under the front centre.
# Usage:
#   live:     exec(open(path).read()); obj = build(low=False, coll=some_collection)
#   headless: blender -b --factory-startup -P stand_podium.py -- export <full.glb> <low.glb>
#             blender -b --factory-startup -P stand_podium.py -- preview <out.png> <tmpdir>
import math, random, sys
import bpy, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

WOOD = [0xb07a48, 0x9b6a3e, 0xc08a55]
WD = 0x7a5230              # dark wood: shadows, undersides, frames
TEAM = [0xff4d6d, 0xffc23a, 0x36d6e0, 0x7b3fd1, 0x2fbf6a]
CREAM = 0xf3e2c0
LEAF = [0x4f9a3a, 0x66b246, 0x3d8433]
GLOW = 0xffdf8a
SOIL = 0x5e4129


def s2l(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hexrgb(h, k=1.0):
    return [min(1.0, ((h >> s) & 255) / 255.0 * k) for s in (16, 8, 0)]


# ------------------------------------------------------------------ mesh builder (game coords)
class Part:
    def __init__(self, mb):
        self.mb, self.vi = mb, {}

    def v(self, x, y, z):
        key = (round(x, 5), round(y, 5), round(z, 5))
        i = self.vi.get(key)
        if i is None:
            i = len(self.mb.V)
            self.mb.V.append(Vector((x, y, z)))
            self.vi[key] = i
        return i

    def f(self, idx, col, hint=None):
        if len(set(idx)) < 3:
            return
        P = [self.mb.V[i] for i in idx]
        n = Vector((0, 0, 0))
        for a, b in zip(P, P[1:] + P[:1]):
            n += a.cross(b)
        if n.length < 1e-9:
            return
        if hint is not None and n.dot(Vector(hint)) < 0:
            idx = list(reversed(idx))
        self.mb.F.append((list(idx), col))


class MB:
    def __init__(self):
        self.V, self.F = [], []

    def part(self):
        return Part(self)


def earclip(pts):
    """Triangulate a simple polygon (2D, either winding); returns index triples."""
    n = len(pts)
    area = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n)) / 2
    sgn = 1 if area > 0 else -1
    idx = list(range(n))
    out = []

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    guard = 0
    while len(idx) > 3 and guard < 1000:
        guard += 1
        found = False
        for k in range(len(idx)):
            i0, i1, i2 = idx[k - 1], idx[k], idx[(k + 1) % len(idx)]
            a, b, c = pts[i0], pts[i1], pts[i2]
            if cross(a, b, c) * sgn <= 1e-9:
                continue
            ok = True
            for j in idx:
                if j in (i0, i1, i2):
                    continue
                p = pts[j]
                if cross(a, b, p) * sgn >= -1e-9 and cross(b, c, p) * sgn >= -1e-9 and cross(c, a, p) * sgn >= -1e-9:
                    ok = False
                    break
            if ok:
                out.append((i0, i1, i2))
                idx.pop(k)
                found = True
                break
        if not found:
            break
    if len(idx) == 3:
        out.append(tuple(idx))
    return out


AX = {  # 2D (a, b) + extrusion t -> game (x, y, z); and the axis vector
    'x': (lambda a, b, t: (t, b, a), (1, 0, 0), lambda a, b: (0, b, a)),
    'z': (lambda a, b, t: (a, b, t), (0, 0, 1), lambda a, b: (a, b, 0)),
    'y': (lambda a, b, t: (a, t, b), (0, 1, 0), lambda a, b: (a, 0, b)),
}


def prism(mb, prof, axis, t0, t1, col, caps=True, skip=(), capcol=None, part=None):
    """prof: closed 2D polygon. col: colour or fn(edge_index)->colour. part: weld into an existing part."""
    P, axv, n3 = AX[axis]
    p = part or mb.part()
    n = len(prof)
    area = sum(prof[i][0] * prof[(i + 1) % n][1] - prof[(i + 1) % n][0] * prof[i][1] for i in range(n))
    ccw = area > 0
    lo = [p.v(*P(a, b, t0)) for a, b in prof]
    hi = [p.v(*P(a, b, t1)) for a, b in prof]
    for i in range(n):
        if i in skip:
            continue
        j = (i + 1) % n
        da, db = prof[j][0] - prof[i][0], prof[j][1] - prof[i][1]
        oa, ob = (db, -da) if ccw else (-db, da)
        c = col(i) if callable(col) else col
        p.f([lo[i], lo[j], hi[j], hi[i]], c, n3(oa, ob))
    if caps:
        cc = capcol if capcol is not None else (col(0) if callable(col) else col)
        for tri in earclip(prof):
            if caps in (True, 'lo'):
                p.f([lo[k] for k in tri], cc, tuple(-x for x in axv))
            if caps in (True, 'hi'):
                p.f([hi[k] for k in tri], cc, axv)
    return p


def box(mb, x0, x1, y0, y1, z0, z1, col, top=None, bot=None, skip=()):
    p = mb.part()
    v = {}
    for i, x in enumerate((x0, x1)):
        for j, y in enumerate((y0, y1)):
            for k, z in enumerate((z0, z1)):
                v[i, j, k] = p.v(x, y, z)
    sides = {
        'nx': ([v[0, 0, 0], v[0, 0, 1], v[0, 1, 1], v[0, 1, 0]], (-1, 0, 0)),
        'px': ([v[1, 0, 0], v[1, 1, 0], v[1, 1, 1], v[1, 0, 1]], (1, 0, 0)),
        'ny': ([v[0, 0, 0], v[1, 0, 0], v[1, 0, 1], v[0, 0, 1]], (0, -1, 0)),
        'py': ([v[0, 1, 0], v[0, 1, 1], v[1, 1, 1], v[1, 1, 0]], (0, 1, 0)),
        'nz': ([v[0, 0, 0], v[0, 1, 0], v[1, 1, 0], v[1, 0, 0]], (0, 0, -1)),
        'pz': ([v[0, 0, 1], v[1, 0, 1], v[1, 1, 1], v[0, 1, 1]], (0, 0, 1)),
    }
    for s, (q, h) in sides.items():
        if s in skip:
            continue
        c = top if (s == 'py' and top is not None) else bot if (s == 'ny' and bot is not None) else col
        if callable(c):
            c = c(s)
        p.f(q, c, h)
    return p


def obox(mb, a, b, w, h, col, up=(0, 1, 0)):
    """Box from point a to point b (centre line), cross-section w x h."""
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    u = d.cross(Vector(up))
    if u.length < 1e-6:
        u = d.cross(Vector((1, 0, 0)))
    u.normalize()
    vv = u.cross(d).normalized()
    p = mb.part()
    cs = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    A = [p.v(*(a + u * (sx * w / 2) + vv * (sy * h / 2))) for sx, sy in cs]
    B = [p.v(*(b + u * (sx * w / 2) + vv * (sy * h / 2))) for sx, sy in cs]
    for i in range(4):
        j = (i + 1) % 4
        mid = (u * (cs[i][0] + cs[j][0]) + vv * (cs[i][1] + cs[j][1]))
        p.f([A[i], A[j], B[j], B[i]], col, tuple(mid))
    p.f(A, col, tuple(-d))
    p.f(B, col, tuple(d))
    return p


def blob(mb, c, r, col, rng, sq=(1, 1, 1), yaw_r=math.pi):
    """Octahedron leaf/flower blob, randomly turned."""
    p = mb.part()
    yaw, tilt = rng.uniform(-yaw_r, yaw_r), rng.uniform(-0.4, 0.4)
    axes = []
    for d in ((1, 0, 0), (0, 1, 0), (0, 0, 1)):
        v = Vector(d)
        v.rotate(__import__('mathutils').Euler((tilt, yaw, 0)))
        axes.append(v)
    C = Vector(c)
    pts = {}
    for k, ax in enumerate(axes):
        for s in (1, -1):
            pts[k, s] = p.v(*(C + ax * (s * r * sq[k])))
    for sx in (1, -1):
        for sy in (1, -1):
            for sz in (1, -1):
                q = [pts[0, sx], pts[1, sy], pts[2, sz]]
                hint = axes[0] * sx + axes[1] * sy + axes[2] * sz
                p.f(q, col, tuple(hint))
    return p


# ------------------------------------------------------------------ the stand
def make_geo(low=False):
    rng = random.Random(7)
    mb = MB()
    W = 2.7                                   # half width of the tiered body (5.4 m)
    # --- body: one stepped prism per x segment; kick-board panels in the team colours between little posts
    posts_w = 0.12
    n_pan = 5
    pan_w = (2 * W - (n_pan + 1) * posts_w) / n_pan
    segs, x = [], -W
    for i in range(n_pan):
        segs.append((x, x + posts_w, 'post', i)); x += posts_w
        segs.append((x, x + pan_w, 'panel', i)); x += pan_w
    segs.append((x, W, 'post', n_pan))
    if low:
        tops = {0: [0.425, -0.425], 1: [-0.425, -1.275], 2: [-1.275, -2.125]}
    else:
        tops = {k: [0.425 - 0.85 * k - 0.85 * j / 3 for j in range(4)] for k in range(3)}
    prof, tag = [(-2.26, -0.3), (0.46, -0.3), (0.46, 0.06), (0.50, 0.06), (0.50, 0.72), (0.425, 0.72)], \
        ['bottom', 'toe', 'toetop', 'kick', 'kicktop', 'kickback']
    for k in range(3):
        y = 0.5 * (k + 1)
        zs = tops[k]
        if k == 0:
            prof.append((zs[0], y)); tag[-1] = 'kickback'
        else:
            mid = (y - 0.25)
            prof.append((zs[0], mid)); tag.append('riserlo%d' % k)
            prof.append((zs[0], y)); tag.append('riserhi%d' % k)
        for j in range(1, len(zs)):
            prof.append((zs[j], y)); tag.append('plank%d_%d' % (k, j - 1))
    # after the last plank: a small ledge behind tier 2 that the back fence sits in
    tag.append('ledgeback')
    prof.append((-2.125, 1.40)); tag.append('ledge')
    prof.append((-2.26, 1.40)); tag.append('back')
    # tag[i] names edge prof[i] -> prof[i+1]
    tag = tag[:len(prof)]

    body = mb.part()
    for si, (x0, x1, kind, idx) in enumerate(segs):
        def colfn(i, kind=kind, idx=idx, si=si):
            t = tag[i]
            if t == 'bottom':
                return WD
            if t == 'back':
                return WOOD[1]
            if t in ('toe', 'toetop', 'ledge', 'ledgeback'):
                return WD
            if t == 'kick':
                return TEAM[idx % 5] if kind == 'panel' else WOOD[1]
            if t in ('kicktop', 'kickback'):
                return WOOD[2]
            if t.startswith('riserlo'):
                return WOOD[1] if (si // 2) % 2 else WOOD[0]
            if t.startswith('riserhi'):
                return WOOD[2] if (si // 2) % 2 else WOOD[1]
            if t.startswith('plank'):
                k, j = int(t[5]), int(t[7])
                board = (si + 1) // 4 + j          # staggered board ends every ~2 panels
                return WOOD[(j + k + board) % 3]
            return WOOD[0]
        skip = {tag.index("bottom")}   # the bottom (under ground) stays open
        prism(mb, prof, 'x', x0, x1, colfn, caps=False, skip=skip, part=body)

    # kick-board posts (chamfered tops) proud of the board
    for i in range(n_pan + 1):
        cx = -W + posts_w / 2 + i * (posts_w + pan_w)
        prism(mb, [(0.49, -0.29), (0.535, -0.29), (0.535, 0.755), (0.515, 0.78), (0.49, 0.78)], 'x',
              cx - 0.07, cx + 0.07, WOOD[2] if i % 2 else WOOD[0], caps=True, capcol=WOOD[1])

    # kick-board frame rails (top and bottom) so each painted panel reads as a framed board
    box(mb, -2.72, 2.72, 0.655, 0.735, 0.495, 0.525, WOOD[2], top=WOOD[2], bot=WD)
    if not low:
        box(mb, -2.72, 2.72, 0.075, 0.135, 0.495, 0.522, WOOD[1], top=WOOD[2], bot=WD)

    # --- side walls (stepped stringers) with cap boards and battens
    wall = [(-2.45, -0.3), (0.56, -0.3), (0.56, 0.86), (-0.40, 0.86), (-0.40, 1.36), (-1.25, 1.36), (-1.25, 1.86), (-2.45, 1.86)]
    for sx in (-1, 1):
        xa, xb = sorted((sx * 2.69, sx * 2.97))
        prism(mb, wall, 'x', xa, xb, lambda i: WD if i == 0 else (WOOD[1] if i % 2 else WOOD[0]), caps=True,
              capcol=WOOD[0])
        ca, cb = sorted((sx * 2.66, sx * 3.00))
        for (z0, z1, y) in ((-0.39, 0.585, 0.86), (-1.24, -0.385, 1.36), (-2.47, -1.235, 1.86)):
            box(mb, ca, cb, y - 0.01, y + 0.045, z0, z1, WOOD[2], top=WOOD[2], bot=WD)
        if not low:
            for zc, top in ((0.45, 0.86), (-0.30, 0.86), (-0.85, 1.36), (-1.45, 1.86), (-2.30, 1.86)):
                bx0, bx1 = sorted((sx * 2.965, sx * 2.995))
                box(mb, bx0, bx1, -0.3, top - 0.005, zc - 0.035, zc + 0.035, WOOD[2], skip=('ny',))
                bx0, bx1 = sorted((sx * 2.665, sx * 2.695))
                if top > 0.5 + (0 if zc > -0.425 else 0.5 if zc > -1.275 else 1.0) + 0.02:
                    ytop = 0.5 + (0 if zc > -0.425 else 0.5 if zc > -1.275 else 1.0)
                    box(mb, bx0, bx1, ytop - 0.01, top - 0.005, zc - 0.035, zc + 0.035, WOOD[2], bot=WD)

    # --- back picket fence + rails
    n_pl = 10 if low else 18
    pitch = 5.36 / n_pl
    for i in range(n_pl):
        x0 = -2.68 + i * pitch + 0.008
        x1 = x0 + pitch - 0.016
        h = 2.28 if i % 2 else 2.36
        tipr = 0.09 if not low else 0.08
        pr = [(x0, -0.3), (x1, -0.3), (x1, h), ((x0 + x1) / 2, h + tipr), (x0, h)]
        prism(mb, pr, 'z', -2.38, -2.24, lambda e, i=i: WD if e == 0 else WOOD[i % 3], caps=True,
              capcol=WOOD[(i + 1) % 3])
    for y0, y1 in ((1.55, 1.66), (2.02, 2.12)):
        box(mb, -2.85, 2.85, y0, y1, -2.43, -2.36, WOOD[1], top=WOOD[2], bot=WD)

    # --- canopy: posts, beams, braces, striped awning, pennant valance, lanterns
    def roof_top(z):
        pts = [(0.60, 3.92), (-0.45, 4.22), (-1.45, 4.42), (-2.50, 4.57)]
        if z >= pts[0][0]:
            return pts[0][1]
        for (za, ya), (zb, yb) in zip(pts, pts[1:]):
            if zb <= z <= za:
                return ya + (yb - ya) * (za - z) / (za - zb)
        return pts[-1][1]
    TH = 0.05
    under = lambda z: roof_top(z) - TH
    fz, bz = 0.45, -2.34                      # post rows
    fbeam_top = under(fz + 0.06) + 0.012
    bbeam_top = under(bz + 0.06) + 0.012
    nseg = 8 if low else 12
    for sx in (-1, 1):
        px = sx * 2.83
        for z, ybot, ytop in ((fz, 0.86, fbeam_top - 0.02), (bz, 1.86, bbeam_top - 0.02)):
            oct_n = 4 if low else 8
            r = 0.075
            pr = [(px + r * math.cos(2 * math.pi * (k + 0.5) / oct_n), z + r * math.sin(2 * math.pi * (k + 0.5) / oct_n))
                  for k in range(oct_n)]
            prism(mb, pr, 'y', ybot - 0.03, ytop, lambda e: WOOD[0] if e % 2 else WOOD[2], caps=True, capcol=WOOD[1])
        # side beam (front to back, under the roof edge)
        a = (px, fbeam_top - 0.07, fz)
        b = (px, bbeam_top - 0.07, bz)
        obox(mb, a, b, 0.10, 0.12, WOOD[1])
        if not low:
            # knee braces: post -> front beam, post -> side beam
            obox(mb, (px, fbeam_top - 0.62, fz), (px - sx * 0.48, fbeam_top - 0.10, fz), 0.07, 0.07, WOOD[0])
            yb = fbeam_top - 0.07 + (bbeam_top - fbeam_top) * (0.48 / (fz - bz))
            obox(mb, (px, fbeam_top - 0.62, fz), (px, yb - 0.03, fz - 0.48), 0.07, 0.07, WOOD[0], up=(1, 0, 0))
            obox(mb, (px, bbeam_top - 0.62, bz), (px - sx * 0.48, bbeam_top - 0.10, bz), 0.07, 0.07, WOOD[0])
    box(mb, -3.06, 3.06, fbeam_top - 0.14, fbeam_top, fz - 0.06, fz + 0.06, WOOD[2], top=WOOD[2], bot=WD)
    box(mb, -3.06, 3.06, bbeam_top - 0.14, bbeam_top, bz - 0.06, bz + 0.06, WOOD[2], top=WOOD[2], bot=WD)
    # awning: stripes along x
    rz = [0.60, -0.45, -1.45, -2.50]
    rprof = [(z, roof_top(z)) for z in rz] + [(z, roof_top(z) - TH) for z in reversed(rz)]
    sw = 6.2 / nseg
    roof = mb.part()
    for i in range(nseg):
        x0 = -3.1 + i * sw
        c = CREAM if i % 2 == 0 else TEAM[0]
        prism(mb, rprof, 'x', x0, x0 + sw, lambda e, c=c: c if e < 3 else (0xc23a55 if c == TEAM[0] else 0xd8c49d),
              caps='lo' if i == 0 else 'hi' if i == nseg - 1 else False, capcol=c, part=roof)
    # front valance: one pennant per stripe, the team colours in turn
    tooth = 0.24
    for i in range(nseg):
        x0 = -3.1 + i * sw
        ytop = roof_top(0.60) - TH + 0.025
        pr = [(x0 + 0.01, ytop), (x0 + sw - 0.01, ytop), (x0 + sw / 2, ytop - tooth)]
        prism(mb, pr, 'z', 0.555, 0.575, TEAM[(i + 1) % 5], caps=True)
    # side valances
    nst = 3 if low else 6
    for sx in (-1, 1):
        xa, xb = sorted((sx * 3.065, sx * 3.085))
        zs = [0.58 - k * (3.08 / nst) for k in range(nst + 1)]
        for k in range(nst):
            za, zb = zs[k] - 0.01, zs[k + 1] + 0.01
            ya, yb = roof_top(za) - TH + 0.025, roof_top(zb) - TH + 0.025
            zm = (za + zb) / 2
            pr = [(za, ya), (zm, (ya + yb) / 2 - tooth * 0.85), (zb, yb)]
            prism(mb, pr, 'x', xa, xb, TEAM[(k + (2 if sx > 0 else 4)) % 5], caps=True)
    # lanterns under the front beam, near the posts
    for sx in (-1, 1):
        lx, lz = sx * 2.42, fz
        yb_ = fbeam_top - 0.14
        nh = 4 if low else 6
        hexr = lambda r, rot=0.0: [(lx + r * math.cos(2 * math.pi * k / nh + rot), lz + r * math.sin(2 * math.pi * k / nh + rot)) for k in range(nh)]
        box(mb, lx - 0.012, lx + 0.012, yb_ - 0.17, yb_ + 0.01, lz - 0.012, lz + 0.012, WD)
        prism(mb, hexr(0.10), 'y', yb_ - 0.21, yb_ - 0.16, WD, caps=True)              # roof cap
        prism(mb, hexr(0.075), 'y', yb_ - 0.43, yb_ - 0.20, GLOW, caps=True, capcol=GLOW)  # glowing body
        prism(mb, hexr(0.09), 'y', yb_ - 0.46, yb_ - 0.42, WD, caps=True)               # base
    # --- flower boxes on the front wall steps
    for sx in (-1, 1):
        xa, xb = sorted((sx * 2.71, sx * 2.95))
        box(mb, xa, xb, 0.885, 1.06, -0.30, 0.33, WOOD[0], top=SOIL, bot=WD)
        cx = sx * 2.83
        nl = 4 if low else 7
        for k in range(nl):
            z = 0.28 - k * (0.56 / (nl - 1))
            blob(mb, (cx + rng.uniform(-0.03, 0.03), 1.07 + rng.uniform(0, 0.03), z), 0.085, LEAF[k % 3], rng, (1, 0.8, 1))
        nf = 3 if low else 5
        for k in range(nf):
            z = 0.22 - k * (0.44 / max(1, nf - 1))
            blob(mb, (cx + rng.uniform(-0.04, 0.04), 1.095 + rng.uniform(0, 0.02), z), 0.055,
                 TEAM[(k + (0 if sx < 0 else 2)) % 5], rng)
    # --- leaf garland in three swags along the fence, with flower clusters at the knots
    knots = [-2.6, -0.87, 0.87, 2.6]
    step = 0.29 if low else 0.125
    for a, b in zip(knots, knots[1:]):
        n = max(2, int(round((b - a) / step)))
        for k in range(1, n):
            t = k / n
            x = a + (b - a) * t
            y = 2.16 - 0.22 * math.sin(math.pi * t)
            blob(mb, (x, y + (0.025 if k % 2 else -0.02), -2.20), 0.12 if low else 0.10, LEAF[k % 3], rng,
                 (1, 0.75, 0.45), yaw_r=0.25)
    for i, kx in enumerate(knots):
        for j in range(1 if low else 3):
            off = [(0, 0.03), (-0.06, -0.03), (0.06, -0.03)][j]
            blob(mb, (kx + off[0], 2.17 + off[1], -2.20), 0.075, TEAM[(i + j * 2) % 5], rng, (1, 1, 0.65), yaw_r=0.25)
    return mb


# ------------------------------------------------------------------ AO bake into per-corner colours
def bake_colours(mb, rays=40, dist=0.9, strength=0.72):
    tris, owner = [], []
    for fi, (idx, col) in enumerate(mb.F):
        for k in range(1, len(idx) - 1):
            tris.append((idx[0], idx[k], idx[k + 1]))
    verts = list(mb.V)
    g = len(verts)
    verts += [Vector((-30, 0, -30)), Vector((30, 0, -30)), Vector((30, 0, 30)), Vector((-30, 0, 30))]
    tris += [(g, g + 3, g + 2), (g, g + 2, g + 1)]
    bvh = BVHTree.FromPolygons(verts, tris, epsilon=0.0)
    rng = random.Random(3)
    dirs = []
    for i in range(rays):                     # cosine-weighted hemisphere around +Z, rotated per normal later
        u1, u2 = (i + 0.5) / rays, (i * 0.618034) % 1.0
        r, th = math.sqrt(u1), 2 * math.pi * u2
        dirs.append(Vector((r * math.cos(th), r * math.sin(th), math.sqrt(max(0.0, 1 - u1)))))
    cache = {}
    out = []
    for idx, col in mb.F:
        P = [mb.V[i] for i in idx]
        n = Vector((0, 0, 0))
        for a, b in zip(P, P[1:] + P[:1]):
            n += a.cross(b)
        n.normalize()
        cen = sum(P, Vector()) / len(P)
        t = n.orthogonal().normalized()
        bt = n.cross(t)
        cols = []
        for vi, p in zip(idx, P):
            key = (vi, round(n.x, 2), round(n.y, 2), round(n.z, 2))
            if key not in cache:
                o = p + n * 0.004 + (cen - p).normalized() * min(0.012, (cen - p).length * 0.3)
                occ, inside = 0.0, 0
                for d in dirs:
                    w = t * d.x + bt * d.y + n * d.z
                    loc, nrm, ti, dd = bvh.ray_cast(o, w, dist)
                    if loc is not None:
                        if nrm.dot(w) > 0 and ti < len(tris) - 2:
                            inside += 1
                        occ += (1 - dd / dist) ** 0.7
                if inside > rays * 0.35:
                    sh = 0.55
                else:
                    sh = 1.0 - strength * occ / rays
                sh *= 0.90 + 0.10 * max(0.0, n.y) - 0.06 * max(0.0, -n.y)
                cache[key] = max(0.42, min(1.0, sh))
            cols.append(cache[key])
        out.append(cols)
    return out


# ------------------------------------------------------------------ Blender object
def get_main_material():
    m = bpy.data.materials.get("Main")
    if m is None:
        m = bpy.data.materials.new("Main")
    m.use_nodes = True
    nt = m.node_tree
    for nd in list(nt.nodes):
        nt.nodes.remove(nd)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    ca = nt.nodes.new("ShaderNodeVertexColor")
    ca.layer_name = "Col"
    nt.links.new(ca.outputs[0], bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 0.8
    bs.inputs["Metallic"].default_value = 0.0
    nt.links.new(bs.outputs[0], out.inputs[0])
    return m


def build(low=False, coll=None, name="SM_MTB_StandPodium", rays=40):
    mb = make_geo(low)
    shade = bake_colours(mb, rays=rays)
    me = bpy.data.meshes.new(name)
    bverts = [(v.x, -v.z, v.y) for v in mb.V]       # game (x, y up, z front) -> Blender (x, -z, y)
    me.from_pydata(bverts, [], [f[0] for f in mb.F])
    me.validate()
    me.update()
    # vertex colours per corner (linear floats; COLOR_0)
    ca = me.color_attributes.new("Col", 'FLOAT_COLOR', 'CORNER')
    vals = []
    vrng = random.Random(11)
    for (idx, col), sh in zip(mb.F, shade):
        base = hexrgb(col)
        jit = 1.0 + vrng.uniform(-0.035, 0.035) if col in WOOD + [WD] else 1.0
        for s in sh:
            vals.extend([s2l(min(1.0, c * jit)) * s for c in base] + [1.0])   # AO multiplied in linear: soft
    ca.data.foreach_set("color", vals)
    me.color_attributes.active_color = ca
    me.color_attributes.render_color_index = 0
    # UVs: every face gets its own cell (no overlap, no zero area)
    uv = me.uv_layers.new(name="UVMap")
    nf = len(me.polygons)
    gridn = math.ceil(math.sqrt(nf))
    cell = 1.0 / gridn
    for pi, poly in enumerate(me.polygons):
        P = [Vector(bverts[i]) for i in poly.vertices]
        n = poly.normal
        t = (P[1] - P[0]).normalized()
        bt = n.cross(t).normalized()
        q = [((p - P[0]).dot(t), (p - P[0]).dot(bt)) for p in P]
        mnx, mny = min(a for a, _ in q), min(b for _, b in q)
        ext = max(max(a for a, _ in q) - mnx, max(b for _, b in q) - mny, 1e-6)
        cx, cy = (pi % gridn) * cell, (pi // gridn) * cell
        for li, (a, b) in zip(poly.loop_indices, q):
            uv.data[li].uv = (cx + cell * (0.05 + 0.9 * (a - mnx) / ext), cy + cell * (0.05 + 0.9 * (b - mny) / ext))
    for poly in me.polygons:
        poly.use_smooth = False
    me.materials.append(get_main_material())
    ob = bpy.data.objects.new(name, me)
    (coll or bpy.context.scene.collection).objects.link(ob)
    return ob


def tri_count(ob):
    return sum(len(p.vertices) - 2 for p in ob.data.polygons)


# ------------------------------------------------------------------ headless entry points
def _clean_scene():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)


def export(path_full, path_low):
    res = {}
    for low, path in ((False, path_full), (True, path_low)):
        _clean_scene()
        ob = build(low=low)
        bpy.ops.object.select_all(action='DESELECT')
        ob.select_set(True)
        bpy.context.view_layer.objects.active = ob
        bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_apply=True,
                                  export_yup=True, export_normals=True, export_texcoords=True,
                                  export_vertex_color='ACTIVE', export_all_vertex_colors=False,
                                  export_materials='EXPORT', export_draco_mesh_compression_enable=False,
                                  export_meshopt_compression_enable=False, export_animations=False,
                                  export_cameras=False, export_lights=False)
        res[path] = tri_count(ob)
    print("EXPORTED", res)


def preview(out_png, tmpdir, low_too=True):
    import os
    _clean_scene()
    sc = bpy.context.scene
    full = build(low=False)
    objs = [full]
    # second copy (linked data) mirrored placement as in the game
    G = lambda x, y, z: (x, -z, y)
    full.location = G(-7.4, 0, 0.4)
    full.rotation_euler = (0, 0, 0.75)
    cp = bpy.data.objects.new("SM_copy", full.data)
    sc.collection.objects.link(cp)
    cp.location = G(7.4, 0, 0.4)
    cp.rotation_euler = (0, 0, -0.75)
    simple = bpy.data.materials.new("prev")
    simple.use_nodes = True
    sb = simple.node_tree.nodes["Principled BSDF"]
    sb.inputs["Roughness"].default_value = 0.85
    vc = simple.node_tree.nodes.new("ShaderNodeVertexColor"); vc.layer_name = "Col"
    simple.node_tree.links.new(vc.outputs[0], sb.inputs["Base Color"])

    def cube(name, loc_g, size_g, rgb, parent=None, rot=0.0):
        me = bpy.data.meshes.new(name)
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bm.to_mesh(me); bm.free()
        c = me.color_attributes.new("Col", 'FLOAT_COLOR', 'CORNER')
        c.data.foreach_set("color", [s2l(v) for _ in range(len(me.loops)) for v in rgb + [1.0]])
        me.materials.append(simple)
        o = bpy.data.objects.new(name, me)
        sc.collection.objects.link(o)
        o.location = G(*loc_g)
        o.scale = (size_g[0], size_g[2], size_g[1])
        if parent:
            o.parent = parent
        return o
    # placeholder fans (preview only)
    FAN = [0xff4d6d, 0xffc23a, 0x36d6e0, 0x7b3fd1, 0x2fbf6a, 0xff8a3d, 0x4d8dff, 0xf06fd0]
    SKIN = [0xf2c9a0, 0xd9a273, 0x8a5a3c, 0xf7dcc0, 0xb9793f]
    r = random.Random(5)
    for si, st in enumerate((full, cp)):
        for i in range(21):
            k, c = i // 7, i % 7
            fx, fy, fz = (c - 3) * 0.74 + r.uniform(-0.1, 0.1), 0.5 + k * 0.5, -k * 0.85
            b = r.uniform(0, 0.12)
            cc = hexrgb(FAN[(i * 5 + si * 3) % 8])
            cube("fb", (fx, fy + 0.29 + b, fz), (0.42, 0.58, 0.26), cc, st)
            cube("fh", (fx, fy + 0.76 + b, fz), (0.3, 0.3, 0.3), hexrgb(SKIN[(i * 3) % 5]), st)
            up = r.uniform(0, 0.5)
            cube("fa", (fx, fy + 0.62 + b + up, fz), (0.66, 0.11, 0.11), cc, st)
    # 3-step podium + ground
    for x, h in ((0, 1.0), (-1.8, 0.7), (1.8, 0.45)):
        cube("pod", (x, h / 2, 0), (1.84, h, 1.5), hexrgb(0xa8743f))
    gr = cube("ground", (0, -0.05, -5), (80, 0.1, 80), hexrgb(0x86b85a))
    # light + world
    sun_d = bpy.data.lights.new("sun", 'SUN'); sun_d.energy = 3.6; sun_d.color = (1.0, 0.86, 0.68); sun_d.angle = 0.06
    sun = bpy.data.objects.new("sun", sun_d); sc.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(58), 0, math.radians(-35))
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0.55, 0.68, 0.9, 1); bg.inputs[1].default_value = 0.85
    sc.render.engine = 'BLENDER_EEVEE'
    try:
        sc.eevee.use_shadows = True
    except Exception:
        pass
    sc.view_settings.view_transform = 'Standard'
    sc.view_settings.look = 'None'
    sc.render.resolution_x, sc.render.resolution_y = 800, 533
    sc.render.film_transparent = False
    cam_d = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cam_d); sc.collection.objects.link(cam); sc.camera = cam
    shots = []

    def look(eye_g, at_g, lens, ortho=None):
        cam.location = Vector(G(*eye_g))
        d = Vector(G(*at_g)) - cam.location
        cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
        cam_d.lens = lens
    # 1: the podium camera (both stands)
    views = [
        ("podium", lambda: (look((0, 2.2, 9), (0, 1.2, 0), 17), [full, cp])),
        ("front", lambda: (look((-7.4 + 6.0 * math.sin(0.75) * 1.0, 1.9, 0.4 + 6.0 * math.cos(0.75)), (-7.4, 1.6, 0.4 - 0.7), 26), None)),
        ("threeq", lambda: (look((-7.4 + 7.5 * math.sin(0.75 + 0.8), 3.4, 0.4 + 7.5 * math.cos(0.75 + 0.8)), (-7.4, 1.7, 0.4 - 0.9), 28), None)),
        ("back", lambda: (look((-7.4 + 7.0 * math.sin(0.75 + math.pi - 0.5), 3.0, 0.4 + 7.0 * math.cos(0.75 + math.pi - 0.5)), (-7.4, 1.9, 0.4 - 1.0), 28), None)),
    ]
    paths = []
    for nm, fn in views:
        fn()
        p = os.path.join(tmpdir, "pv_%s.png" % nm)
        sc.render.filepath = p
        bpy.ops.render.render(write_still=True)
        paths.append(p)
    # 2x2 sheet
    import numpy as np
    W_, H_ = 800, 533
    sheet = np.zeros((H_ * 2, W_ * 2, 4), dtype=np.float32)
    for k, p in enumerate(paths):
        im = bpy.data.images.load(p)
        a = np.array(im.pixels[:], dtype=np.float32).reshape(H_, W_, 4)
        row, colk = k // 2, k % 2
        sheet[(1 - row) * H_:(2 - row) * H_, colk * W_:(colk + 1) * W_] = a
    out = bpy.data.images.new("sheet", W_ * 2, H_ * 2, alpha=False)
    out.pixels[:] = sheet.ravel()
    out.filepath_raw = out_png
    out.file_format = 'PNG'
    out.save()
    print("PREVIEW", out_png)


if __name__ == "__main__" and "--" in sys.argv:
    args = sys.argv[sys.argv.index("--") + 1:]
    if args[0] == "export":
        export(args[1], args[2])
    elif args[0] == "preview":
        preview(args[1], args[2])
