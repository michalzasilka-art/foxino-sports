# build_lowpoly.py - Jungle Climb plant kit, v173 bright LOW-POLY redo (B2, 19 Dec 2026) -> climb2-plants.glb
#   blender -b --factory-startup --threads 4 -P build_lowpoly.py -- --out <dir>
# Writes <dir>/climb2-plants.glb (raw, before gltfpack), climb2-plants.blend and plants.json.
#
# Brief: Main Session/night/briefs/CLIMB-JUNGLE-PLAN.md, section "v173 LOW-POLY REDO".
# Same 23 object names as the earlier kits (climb.js keeps loading them). Solid geometry only: flat leaf blades and fans,
# low-poly icosphere clusters, cones and prisms. Flat-shaded (one normal per face), solid colours per face in COLOR_0
# (face-corner colours, linear), no texture, no UVs, no painted light: the game lights them (sun + sky + shadows).
# Conventions (glTF): +Y up, +Z out of the wall, origin at the attach point, metres. In Blender: +Z up, -Y out of the wall,
# so every piece is built against the plane y = 0 and grows toward -Y.
# Two materials, both opaque, roughness 0.9, no metal, extras {"lowpoly": true} (three.js: material.userData.lowpoly):
#   M_Plant       single-sided: closed shapes (moss and bush clusters, trunks, roots, stems)
#   M_Plant_Leaf  double-sided: flat blades, leaves, petals, butterfly wings
import bpy, bmesh, sys, os, math, random, json
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
arg = lambda k, d=None: argv[argv.index(k) + 1] if k in argv else d
OUT = arg('--out'); os.makedirs(OUT, exist_ok=True)


def lin(h):
    c = [int(h[i:i + 2], 16) / 255.0 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


# palette (brief v173): leaves #3fae5a / #6cc644, moss and grass tops lime #8fd14f; flowers orange / pink / yellow
LEAF1, LEAF2, LIME, LEAFD = '#3fae5a', '#6cc644', '#8fd14f', '#2f9a4e'
ORANGE, PINK, YELLOW, RED, AMBER = '#ff8a1f', '#ff6fa8', '#ffd23a', '#ff4a3a', '#ffb020'
BARK, TRUNK, BLUE, BLUE2 = '#a8794a', '#8a5a35', '#2d8cff', '#1f5fd8'
OUTV, UP, RIGHT, DOWN = Vector((0, -1, 0)), Vector((0, 0, 1)), Vector((1, 0, 0)), Vector((0, 0, -1))
SOLID, FLAT = 0, 1                                                         # material slots


class MB:
    def __init__(s):
        s.v, s.f, s.fc, s.fm, s.m = [], [], [], [], SOLID

    def vert(s, co):
        s.v.append(Vector(co)); return len(s.v) - 1

    def tri(s, a, b, c, col):
        s.f.append((a, b, c)); s.fc.append(col); s.fm.append(s.m)

    def tri_away(s, a, b, c, col, away):
        """a triangle whose normal points away from the point `away`"""
        pa, pb, pc = s.v[a], s.v[b], s.v[c]
        if (pb - pa).cross(pc - pa).dot((pa + pb + pc) / 3 - away) < 0:
            b, c = c, b
        s.tri(a, b, c, col)

    def obj(s, name, mats):
        me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in s.v], [], s.f)
        assert len(me.polygons) == len(s.f), name
        ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER')
        for p in me.polygons:
            c = lin(s.fc[p.index])
            for li in p.loop_indices:
                ca.data[li].color = (c[0], c[1], c[2], 1.0)
            p.use_smooth = False; p.material_index = s.fm[p.index]
        me.color_attributes.active_color = ca; me.color_attributes.render_color_index = 0
        for m in mats:
            me.materials.append(m)
        o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
        return o


def frame(d, hint):
    d = d.normalized(); side = d.cross(hint)
    if side.length < 1e-4:
        side = d.cross(UP if abs(d.z) < 0.9 else RIGHT)
    side.normalize(); return d, side, side.cross(d).normalized()


def perp(t):
    a = UP if abs(t.normalized().z) < 0.9 else RIGHT
    u = t.cross(a).normalized(); return u, t.normalized().cross(u).normalized()


# ---------------------------------------------------------------------------------------------------------------------
# primitives
# ---------------------------------------------------------------------------------------------------------------------
def blade(mb, base, d, L, W, col, segs=2, droop=0.0, crease=0.25, hint=OUTV):
    """a flat, folded leaf blade: spine from base along d (sagging by droop*L at the tip), half width W at its widest.
    segs 1 = a 2-triangle diamond, 2 = 4 triangles, 3 = 8 triangles. The spine is lifted along the face normal (a fold)."""
    mb.m = FLAT
    d, side, n = frame(d, hint)
    sp = lambda t: base + d * (L * t) + DOWN * (droop * L * t * t)
    w = lambda t: W * math.sin(math.pi * min(t * 1.12, 1.0)) ** 0.7
    if segs == 1:
        s0, s1 = mb.vert(sp(0)), mb.vert(sp(1)); p = sp(0.45) - n * (crease * W)
        l_, r_ = mb.vert(p - side * w(0.45)), mb.vert(p + side * w(0.45))
        mb.tri(s0, r_, s1, col); mb.tri(s0, s1, l_, col); return
    ts = [i / segs for i in range(segs + 1)]
    s = [mb.vert(sp(t) + (n * (crease * w(t)) if 0 < t < 1 else Vector())) for t in ts]
    lf = {i: mb.vert(sp(ts[i]) - side * w(ts[i])) for i in range(1, segs)}
    rt = {i: mb.vert(sp(ts[i]) + side * w(ts[i])) for i in range(1, segs)}
    mb.tri(s[0], rt[1], s[1], col); mb.tri(s[0], s[1], lf[1], col)
    for i in range(1, segs - 1):
        mb.tri(s[i], rt[i], rt[i + 1], col); mb.tri(s[i], rt[i + 1], s[i + 1], col)
        mb.tri(s[i], s[i + 1], lf[i + 1], col); mb.tri(s[i], lf[i + 1], lf[i], col)
    k = segs
    mb.tri(s[k - 1], rt[k - 1], s[k], col); mb.tri(s[k - 1], s[k], lf[k - 1], col)


def ico(mb, c, rad, sub, colfn, r, jit=0.08):
    """a low-poly icosphere (sub 1 = 20 faces, 2 = 80), scaled by rad (x, y, z), radius jittered; colfn(normal) -> hex"""
    mb.m = SOLID
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
    ix = {}
    for v in bm.verts:
        k = r.uniform(1 - jit, 1 + jit)
        ix[v.index] = mb.vert(c + Vector((v.co.x * rad[0] * k, v.co.y * rad[1] * k, v.co.z * rad[2] * k)))
    for f in bm.faces:
        a, b, cc = (ix[v.index] for v in f.verts)
        pa, pb, pc = mb.v[a], mb.v[b], mb.v[cc]; nrm = (pb - pa).cross(pc - pa)
        if nrm.dot((pa + pb + pc) / 3 - c) < 0:
            b, cc = cc, b; nrm = -nrm
        mb.tri(a, b, cc, colfn(nrm.normalized()))
    bm.free()


def tube(mb, pts, radii, sides, col, cap0=True):
    """a prism tube through pts; a radius of 0 at an end makes a point (a cone tip); the start is capped flat"""
    mb.m = SOLID
    rings = []
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized(); u, w = perp(t)
        if radii[i] <= 1e-6:
            rings.append([mb.vert(p)] * sides); continue
        rings.append([mb.vert(p + (u * math.cos(2 * math.pi * k / sides) + w * math.sin(2 * math.pi * k / sides)) * radii[i]) for k in range(sides)])
    for i in range(len(pts) - 1):
        ax = (pts[i] + pts[i + 1]) / 2
        for k in range(sides):
            a, b, c, d = rings[i][k], rings[i][(k + 1) % sides], rings[i + 1][(k + 1) % sides], rings[i + 1][k]
            if a != b:
                mb.tri_away(a, b, c, col, ax)
            if c != d:
                mb.tri_away(a, c, d, col, ax)
    if cap0 and radii[0] > 1e-6:
        inside = pts[0] + (pts[1] - pts[0]).normalized() * 0.01
        for k in range(1, sides - 1):
            mb.tri_away(rings[0][0], rings[0][k], rings[0][k + 1], col, inside)
    if radii[-1] > 1e-6:
        inside = pts[-1] + (pts[-2] - pts[-1]).normalized() * 0.01
        for k in range(1, sides - 1):
            mb.tri_away(rings[-1][0], rings[-1][k], rings[-1][k + 1], col, inside)


def star(mb, c, nrm, r, petal, centre):
    """a 5-petal flower: a flat star cupped along nrm, a yellow pentagon centre (8 triangles)"""
    mb.m = FLAT
    u, w = perp(nrm); nrm = nrm.normalized()
    inner = [mb.vert(c + (u * math.cos(2 * math.pi * k / 5) + w * math.sin(2 * math.pi * k / 5)) * r * 0.36 + nrm * r * 0.06) for k in range(5)]
    outer = [mb.vert(c + (u * math.cos(2 * math.pi * (k + 0.5) / 5) + w * math.sin(2 * math.pi * (k + 0.5) / 5)) * r + nrm * r * 0.28) for k in range(5)]
    away = c - nrm
    for k in range(1, 4):
        mb.tri_away(inner[0], inner[k], inner[k + 1], centre, away)
    for k in range(5):
        mb.tri_away(inner[k], outer[k], inner[(k + 1) % 5], petal, away)


HEART = [(1.0, 0.0), (0.72, 0.40), (0.32, 0.52), (-0.08, 0.44), (-0.26, 0.16), (-0.06, 0.0)]


def heart(mb, o, d, size, col, slits=False, hint=OUTV, lift=0.10):
    """a big low-poly heart leaf around o (the stalk point), tip along d; slits = monstera V cuts between the lobes"""
    mb.m = FLAT
    d, side, n = frame(d, hint)
    half = list(HEART)
    if slits:                                                                  # V cuts from the edge toward the midrib
        half = [HEART[0], (0.86, 0.22), (0.56, 0.18), HEART[1], (0.52, 0.47), (0.36, 0.22), HEART[2], (0.12, 0.49), (0.06, 0.24), HEART[3], HEART[4], HEART[5]]
    outline = half + [(u, -v) for (u, v) in reversed(half[1:-1])]
    apex = mb.vert(o + d * (0.36 * size) + n * (lift * size))
    ids = [mb.vert(o + d * (u * size) + side * (v * size) - n * (0.06 * size * max(0.0, u - 0.6))) for (u, v) in outline]
    for k in range(len(ids)):
        mb.tri_away(apex, ids[k], ids[(k + 1) % len(ids)], col, o - n * 3.0)                  # faces point along n


def moss_col(n):
    return LIME if n.z > 0.35 else (LEAF1 if n.z < -0.55 else LEAF2)


def bush_col(n):
    return LEAF2 if n.z > 0.35 else (LEAFD if n.z < -0.55 else LEAF1)


def into_out(d, m=0.08):
    """keep a direction out of the rock: at least m along OUTV"""
    k = d.normalized().dot(OUTV)
    if k < m:
        d = d.normalized() + OUTV * (m - k)
    return d.normalized()


# ---------------------------------------------------------------------------------------------------------------------
# pieces
# ---------------------------------------------------------------------------------------------------------------------
def p_fan(n, L, a0, a1, out, droop, W, segs, cols, seed, base_r=0.04):
    mb = MB(); r = random.Random(seed)
    for i in range(n):
        a = math.radians(a0 + (a1 - a0) * (i + 0.5) / n + r.uniform(-5, 5))
        pl = RIGHT * math.cos(a) + UP * math.sin(a)
        d = into_out(pl * (1 - out) + OUTV * out)
        base = pl * base_r + OUTV * (0.008 * i)                               # own base and depth per blade: no coplanar overlaps
        blade(mb, base, d, L * r.uniform(0.85, 1.08), W * L, cols[i % len(cols)], segs=segs, droop=droop * r.uniform(0.8, 1.2))
    return mb


def rosette(axis, az, el):
    u, w = perp(axis)
    return into_out(axis * math.sin(el) + (u * math.cos(az) + w * math.sin(az)) * math.cos(el))


def p_bromeliad(seed=4):
    mb = MB(); r = random.Random(seed); ax = (UP * 0.65 + OUTV * 0.76).normalized()
    for k in range(8):                                                         # green outer leaves
        d = rosette(ax, 2 * math.pi * k / 8 + r.uniform(-0.15, 0.15), math.radians(r.uniform(18, 30)))
        blade(mb, ax * (0.02 + 0.004 * k) + d * 0.02, d, 0.58 * r.uniform(0.9, 1.05), 0.075, (LEAF1, LEAF2)[k % 2], segs=2, droop=0.35, hint=ax)
    for k in range(5):                                                         # the red-orange heart
        d = rosette(ax, 2 * math.pi * (k + 0.5) / 5, math.radians(r.uniform(52, 64)))
        blade(mb, ax * (0.07 + 0.005 * k), d, 0.44 * r.uniform(0.9, 1.05), 0.06, (RED, AMBER)[k % 2], segs=2, droop=0.1, hint=ax)
    return mb


MOSS_SPEC = {   # (w, h, depth): lumps (cx, cz, rx, rz, sub) in half-size units, drips x positions
    1: ((0.38, 0.30, 0.15), [(0, 0.05, 0.95, 0.95, 1), (0.45, -0.30, 0.55, 0.55, 1)], [-0.2]),
    2: ((0.68, 0.48, 0.24), [(0, 0.10, 0.72, 0.90, 1), (-0.45, -0.20, 0.55, 0.60, 1), (0.50, -0.15, 0.50, 0.65, 1)], [-0.35, 0.3]),
    3: ((1.08, 0.70, 0.33), [(0, 0.05, 0.70, 0.85, 2), (-0.55, -0.15, 0.45, 0.60, 1), (0.55, -0.10, 0.45, 0.65, 1), (0.10, 0.50, 0.40, 0.45, 1)], [-0.5, 0.0, 0.45]),
    4: ((1.60, 0.95, 0.42), [(-0.30, 0.05, 0.55, 0.85, 2), (0.35, 0.0, 0.50, 0.80, 2), (-0.75, -0.20, 0.30, 0.50, 1), (0.75, -0.15, 0.30, 0.55, 1), (0.0, 0.55, 0.35, 0.40, 1)], [-0.6, -0.2, 0.25, 0.6]),
}


def p_moss(k, seed):
    (w, h, dep), lumps, drips = MOSS_SPEC[k]; mb = MB(); r = random.Random(seed)
    for (cx, cz, rx, rz, sub) in lumps:
        ico(mb, Vector((cx * w / 2, -dep * 0.30, cz * h / 2)), (rx * w / 2, dep, rz * h / 2), sub, moss_col, r)
    for x in drips:                                                            # round lumps hanging off the lower edge
        rr = 0.05 + 0.05 * w
        ico(mb, Vector((x * w / 2, -dep * 0.70, -h * 0.30 - rr * 0.6)), (rr, rr * 0.9, rr * 1.25), 1, moss_col, r)
    return mb


def p_vine(L, nleaf, seed):
    mb = MB(); r = random.Random(seed); nseg = max(3, int(L / 0.45))
    pts = [Vector((0.05 * math.sin(2.6 * i / nseg * L), -0.035 if i else 0.005, -L * i / nseg)) for i in range(nseg + 1)]
    def pt(t):
        f = t * nseg; i = min(int(f), nseg - 1); return pts[i].lerp(pts[i + 1], f - i)
    tube(mb, pts, [0.03] * nseg + [0.012], 3, LEAF1)
    for k in range(nleaf):
        t = (k + 0.6) / (nleaf + 0.2); sd = 1 if k % 2 else -1
        d = (RIGHT * sd * 0.75 + DOWN * 0.45 + OUTV * 0.35).normalized()
        blade(mb, pt(t) + OUTV * 0.008, d, 0.27 * r.uniform(0.9, 1.1), 0.11, (LEAF2, LIME)[k % 2], segs=1, crease=0.35)
    return mb


def p_liana(seed=6):
    mb = MB(); r = random.Random(seed); n = 9
    pts = [Vector((3.0 * i / (n - 1), -0.03 - 0.12 * math.sin(math.pi * i / (n - 1)), 0.25 * i / (n - 1) - 0.85 * math.sin(math.pi * i / (n - 1)))) for i in range(n)]
    tube(mb, pts, [0.045] * n, 4, BARK)
    for k in range(8):
        t = (k + 0.5) / 8; f = t * (n - 1); i = min(int(f), n - 2); p = pts[i].lerp(pts[i + 1], f - i)
        d = (UP * (0.5 if k % 2 else -0.6) + OUTV * 0.5 + RIGHT * r.uniform(-0.4, 0.4)).normalized()
        blade(mb, p + OUTV * 0.03, d, 0.30, 0.12, (LEAF1, LEAF2, LIME)[k % 3], segs=1, crease=0.35)
    return mb


def p_flowers(petal, seed):
    mb = MB(); r = random.Random(seed)
    c0, r0 = Vector((0, -0.18, 0.18)), (0.32, 0.22, 0.27)
    ico(mb, c0, r0, 1, bush_col, r); ico(mb, Vector((0.24, -0.14, 0.02)), (0.20, 0.16, 0.16), 1, bush_col, r)
    for k, (az, el) in enumerate(((-50, 35), (-15, 55), (20, 40), (55, 25), (0, 15), (-30, 5))):
        dr = (RIGHT * math.sin(math.radians(az)) * math.cos(math.radians(el)) + OUTV * math.cos(math.radians(az)) * math.cos(math.radians(el)) + UP * math.sin(math.radians(el)))
        p = c0 + Vector((dr.x * r0[0], dr.y * r0[1], dr.z * r0[2])) * 0.92
        star(mb, p, dr, 0.16 * r.uniform(0.9, 1.08), petal, YELLOW)
    for sd in (-1, 1):
        blade(mb, Vector((sd * 0.2, -0.12, 0.05)), (RIGHT * sd + OUTV * 0.5 + UP * 0.25).normalized(), 0.36, 0.08, LEAF1, segs=2, droop=0.25)
    return mb


def p_bigleaf(size, col, slits, seed):
    mb = MB(); r = random.Random(seed)
    for i, (x0, sx, h) in enumerate(((-0.10, -1, 0.42), (0.05, 0.2, 0.62), (0.14, 1, 0.38))):
        top = Vector((x0 + sx * 0.22, -0.30 - 0.06 * i, h))
        base = Vector((x0 * 0.4, 0.01, -0.02)); mid = base.lerp(top, 0.5) + OUTV * 0.08
        tube(mb, [base, mid, top + DOWN * 0.02], [0.022, 0.018, 0.012], 3, LEAF1 if col != LEAF1 else LEAFD)
        d = (RIGHT * sx * 0.35 + UP * 0.78 + OUTV * 0.42).normalized()
        heart(mb, top, d, size * r.uniform(0.85, 1.05), col, slits=slits, hint=(OUTV + UP * 0.25).normalized())
    return mb


def p_palm(seed=5):
    mb = MB(); r = random.Random(seed)
    pts = [Vector((0.16 * t, 0.01 - 0.30 * t - 0.12 * t * t, 1.30 * t)) for t in (0, 0.25, 0.5, 0.75, 1.0)]
    tube(mb, pts, [0.075, 0.068, 0.06, 0.055, 0.05], 5, TRUNK)
    top = pts[-1]; ax = (UP * 0.55 + OUTV * 0.35).normalized()
    ico(mb, top + UP * 0.02, (0.085, 0.085, 0.07), 1, lambda n: TRUNK, r)
    for k in range(7):
        d = rosette(ax, 2 * math.pi * k / 7 + r.uniform(-0.2, 0.2), math.radians(r.uniform(5, 25)))
        blade(mb, top + d * 0.03 + UP * 0.03, d, 0.85 * r.uniform(0.9, 1.08), 0.13, (LEAF1, LEAF2)[k % 2], segs=3, droop=0.45, hint=ax)
    return mb


def p_roots(seed=3):
    mb = MB(); r = random.Random(seed)
    main = [Vector((0.06 * math.sin(3.1 * t), 0.02 - 0.07 * math.sin(math.pi * t), -1.9 * t)) for t in [i / 6 for i in range(7)]]
    tube(mb, main, [0.09, 0.08, 0.07, 0.06, 0.045, 0.03, 0.0], 5, BARK)
    for t0, sd, L in ((0.33, -1, 0.65), (0.6, 1, 0.5)):
        f = t0 * 6; i = int(f); p = main[i].lerp(main[i + 1], f - i)
        pts = [p + Vector((sd * 0.30 * L * s, -0.03 * s, -0.95 * L * s)) for s in (0, 0.35, 0.7, 1.0)]
        tube(mb, pts, [0.045, 0.035, 0.02, 0.0], 4, BARK)
    return mb


def p_butterfly():
    """wings hinged on the body line x = 0 (+Z = head); flap by rotating the x != 0 verts about Z (glTF: about Y)"""
    mb = MB(); mb.m = FLAT; W, H = 0.09, 0.14
    a, m, b = mb.vert((0, 0, -H / 2)), mb.vert((0, 0, 0)), mb.vert((0, 0, H / 2))
    for sd in (-1, 1):
        f, n, h = mb.vert((sd * W * 1.05, -0.025, H * 0.62)), mb.vert((sd * W * 0.55, -0.025, -0.01)), mb.vert((sd * W * 0.78, -0.025, -H * 0.55))
        mb.tri_away(m, b, f, BLUE, Vector((0, 1, 0))); mb.tri_away(m, f, n, BLUE, Vector((0, 1, 0)))
        mb.tri_away(a, m, n, BLUE2, Vector((0, 1, 0))); mb.tri_away(a, n, h, BLUE2, Vector((0, 1, 0)))
    return mb


def p_card(kind, blades=(), seed=1):
    """1 x 1 m foreground leaves, solid geometry facing +Z (glTF), origin at the anchor corner (bottom-left; Card_2 top-left)"""
    mb = MB(); r = random.Random(seed)
    for i, (b, tip, wr, col) in enumerate(blades):
        b3, t3 = Vector((b[0], -0.012 * i, b[1])), Vector((tip[0], -0.012 * i, tip[1]))
        L = (t3 - b3).length
        blade(mb, b3, t3 - b3, L, wr * L, col, segs=3, crease=0.12)
    if kind == 'heart':
        tube(mb, [Vector((0.02, -0.005, 0.02)), Vector((0.2, -0.02, 0.2))], [0.025, 0.02], 3, LEAFD)
        heart(mb, Vector((0.2, -0.02, 0.2)), Vector((1, 0, 1)), 0.82, LEAF1, slits=True, lift=0.06)
    return mb


bpy.ops.wm.read_factory_settings(use_empty=True)


def mat(name, two):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes.get('Principled BSDF')
    va = nt.nodes.new('ShaderNodeVertexColor'); va.layer_name = 'Col'; nt.links.new(va.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.9; b.inputs['Metallic'].default_value = 0.0
    m.use_backface_culling = not two; m['lowpoly'] = True
    return m


M_OP, M_LEAF = mat('M_Plant', False), mat('M_Plant_Leaf', True)
MATS = [M_OP, M_LEAF]
FERN = [LEAF1, LEAF2]
PIECES = [
    ('SM_Plant_Fern_1', lambda: p_fan(9, 0.78, -20, 200, 0.35, 0.45, 0.13, 3, FERN, 7), 'fern: 9 arching blades all round'),
    ('SM_Plant_Fern_2', lambda: p_fan(7, 0.80, 25, 155, 0.45, 0.15, 0.20, 3, [LEAF2, LIME], 2), "bird's-nest fern: 7 wide blades, an upright fan"),
    ('SM_Plant_Fern_3', lambda: p_fan(6, 0.55, 20, 160, 0.40, 0.25, 0.17, 2, [LIME, LEAF1], 3), 'small fern: 6 short blades'),
    ('SM_Plant_Bromeliad_1', p_bromeliad, 'bromeliad: green rosette, red-orange heart, faces out and up'),
    ('SM_Plant_Moss_1', lambda: p_moss(1, 1), 'moss cushion S (0.38 m)'),
    ('SM_Plant_Moss_2', lambda: p_moss(2, 2), 'moss cushion M (0.68 m)'),
    ('SM_Plant_Moss_3', lambda: p_moss(3, 3), 'moss cushion L (1.08 m)'),
    ('SM_Plant_Moss_4', lambda: p_moss(4, 4), 'moss cushion XL (1.6 m)'),
    ('SM_Plant_Vine_1', lambda: p_vine(1.0, 4, 1), 'hanging vine 1 m, down from the attach point'),
    ('SM_Plant_Vine_2', lambda: p_vine(2.0, 7, 2), 'hanging vine 2 m'),
    ('SM_Plant_Vine_3', lambda: p_vine(3.5, 11, 3), 'hanging vine 3.5 m'),
    ('SM_Plant_Liana_1', p_liana, 'woody liana swag 3 m to +X (far end 0.25 m higher), sagging 0.85 m, leaves'),
    ('SM_Plant_FlowerOrange_1', lambda: p_flowers(ORANGE, 1), 'bush of 6 orange flowers'),
    ('SM_Plant_FlowerBlue_1', lambda: p_flowers(PINK, 2), 'bush of 6 PINK flowers (name kept for climb.js)'),
    ('SM_Plant_Leaf_1', lambda: p_bigleaf(0.55, LEAF2, False, 1), 'elephant ears: 3 big heart leaves on stalks'),
    ('SM_Plant_Monstera_1', lambda: p_bigleaf(0.72, LEAF1, True, 2), 'monstera: 3 big split leaves on stalks'),
    ('SM_Plant_Palm_1', p_palm, 'small palm out of a crack, about 1.4 m, 7 fronds'),
    ('SM_Plant_Roots_1', p_roots, 'tree roots down the rock, 1.9 m, two branches'),
    ('SM_Plant_Butterfly_1', p_butterfly, 'butterfly: two wing quads hinged on x = 0 (+Y head in glTF)'),
    ('SM_Plant_Card_1', lambda: p_card('blades', [((0.0, 0.0), (0.48, 0.86), 0.30, LEAF1), ((0.0, 0.0), (0.84, 0.58), 0.30, LEAF2), ((0.0, 0.0), (0.84, 0.16), 0.24, LEAFD)]),
     'foreground leaves from the bottom-left corner (origin bottom-left)'),
    ('SM_Plant_Card_2', lambda: p_card('blades', [((0.02, 0.0), (0.40, -0.84), 0.28, LEAF1), ((0.02, 0.0), (0.84, -0.64), 0.30, LEAF2), ((0.26, 0.0), (0.86, -0.26), 0.22, LEAFD)]),
     'foreground leaves hanging from the top-left corner (origin top-left)'),
    ('SM_Plant_Card_3', lambda: p_card('blades', [((0.0, 0.0), ((0.86 - 0.1 * abs(k - 2.5) / 2.5) * math.cos(math.radians(8 + 15 * k)), (0.86 - 0.1 * abs(k - 2.5) / 2.5) * math.sin(math.radians(8 + 15 * k))), 0.10, (LEAF1, LEAF2, LIME)[k % 3]) for k in range(6)]),
     'foreground fan of 6 long blades from the bottom-left'),
    ('SM_Plant_Card_4', lambda: p_card('heart'), 'one big foreground split leaf, bottom-left to top-right'),
]

report = {}
for name, fn, about in PIECES:
    o = fn().obj(name, MATS)
    me = o.data; tris = len(me.polygons)
    used = sorted({p.material_index for p in me.polygons})
    if used == [1]:                                                            # only blades: keep one material (one primitive)
        me.materials.pop(index=0)
        for p in me.polygons:
            p.material_index = 0
    elif used == [0]:
        me.materials.pop(index=1)
    bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
    lo = [min(v[k] for v in bb) for k in range(3)]; hi = [max(v[k] for v in bb) for k in range(3)]
    report[name] = {'tris': tris, 'materials': [m.name for m in me.materials], 'about': about,
                    'gltf_min': [round(lo[0], 3), round(lo[2], 3), round(-hi[1], 3)], 'gltf_max': [round(hi[0], 3), round(hi[2], 3), round(-lo[1], 3)]}
print('PLANTS_REPORT ' + json.dumps({k: v['tris'] for k, v in report.items()}), 'TOTAL', sum(v['tris'] for v in report.values()))

for o in bpy.context.scene.objects:
    o.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'climb2-plants.glb'), export_format='GLB', use_selection=True, export_yup=True, export_apply=True,
                          export_texcoords=False, export_normals=True, export_materials='EXPORT', export_vertex_color='ACTIVE',
                          export_extras=True, export_animations=False)
for i, o in enumerate(sorted(bpy.context.scene.objects, key=lambda o: o.name)):
    o.location = ((i % 6) * 2.2, 0, -(i // 6) * 2.4)
json.dump({'about': 'Jungle Climb plant kit, v173 low-poly: glTF +Y up, +Z out of the wall, origin at the attach point, metres. '
                    'Flat-shaded, colours in COLOR_0, no texture; materials carry extras lowpoly=true. Bounds in glTF axes.',
           'total_tris': sum(v['tris'] for v in report.values()), 'pieces': report}, open(os.path.join(OUT, 'plants.json'), 'w'), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'climb2-plants.blend'), compress=True)
print('PLANTS_DONE')
