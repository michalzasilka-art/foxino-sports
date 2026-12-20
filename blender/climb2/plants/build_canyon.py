# build_canyon.py - Jungle Climb plant kit, v175 "Sunlit Canyon" (B2, 20 Dec 2026) -> climb2-plants.glb
#   blender -b --factory-startup --threads 4 -P build_canyon.py -- --out <dir>
# Writes <dir>/climb2-plants.glb (raw, before gltfpack), climb2-plants.blend and plants.json.
#
# Brief: Main Session/night/briefs/CLIMB-JUNGLE-PLAN.md, section "v175 SUNLIT CANYON REDO" (mood only from Michal's photo).
# Sparse canyon life + a few generic props, smooth-shaded, soft and stylised, muted colours. No alpha, no texture, no UVs.
# The 23 old SM_Plant_* names are kept (climb.js scatters them) and mapped onto canyon pieces; 3 new SM_Prop_* props:
#   Moss_1..4 -> round olive shrubs S..XL        Fern_1..3 -> dry grass tufts        Bromeliad_1 -> small agave
#   Monstera_1 -> yucca rosette (wall foot)       Leaf_1 -> low sage bush            Flower* -> shrubs with ochre / lilac blooms
#   Vine_1..3 -> hanging vines                    Liana_1 -> rope swag (3 m)         Palm_1 -> hardy tree clinging to the rock
#   Roots_1 -> roots down the rock                Butterfly_1 -> pale ochre moth     Card_1..4 -> foreground grass / vine / shrub
#   SM_Prop_Plank_1 wooden plank ledge, SM_Prop_RopeCoil_1 rope coil on a peg, SM_Prop_Banner_1 plain cloth banner on a pole
# Conventions (glTF): +Y up, +Z out of the wall, origin at the attach point, metres (Blender: +Z up, -Y out of the wall).
# Colours: COLOR_0 per vertex (linear), soft gradients (darker olive low, sage / straw high). Two opaque materials,
# roughness 0.9, no metal: M_Plant (single-sided, closed shapes) and M_Plant_Leaf (double-sided, blades, cloth, wings).
import bpy, bmesh, sys, os, math, random, json
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
arg = lambda k, d=None: argv[argv.index(k) + 1] if k in argv else d
OUT = arg('--out'); os.makedirs(OUT, exist_ok=True)


def lin(h):
    c = [int(h[i:i + 2], 16) / 255.0 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def mix(a, b, t):
    a, b = (lin(a) if isinstance(a, str) else a), (lin(b) if isinstance(b, str) else b); t = max(0.0, min(1.0, t))
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


# palette (brief v175 + lead): olive #7a8f3a, sage #9aab6a, dry grass #d9c27a; muted props
OLIVE, SAGE, DRY, OLIVE_D = '#7a8f3a', '#9aab6a', '#d9c27a', '#56682a'
OCHRE, OCHRE_D, LILAC, CREAM = '#e0b84a', '#b5762a', '#b9a3c9', '#efe3c4'
BARK, BARK_D, WOOD, WOOD_D, ROPE, CLOTH = '#8a6a4a', '#5e4632', '#a27347', '#7a5230', '#c9a46a', '#7fa59e'
OUTV, UP, RIGHT, DOWN = Vector((0, -1, 0)), Vector((0, 0, 1)), Vector((1, 0, 0)), Vector((0, 0, -1))
SOLID, FLAT = 0, 1                                                         # material slots: closed shapes / double-sided


class MB:
    def __init__(s):
        s.v, s.c, s.f, s.fm, s.fs, s.m = [], [], [], [], [], SOLID

    def vert(s, co, col):
        s.v.append(Vector(co)); s.c.append(lin(col) if isinstance(col, str) else col); return len(s.v) - 1

    def tri(s, a, b, c, smooth=True):
        s.f.append((a, b, c)); s.fm.append(s.m); s.fs.append(smooth)

    def tri_away(s, a, b, c, away, smooth=True):
        pa, pb, pc = s.v[a], s.v[b], s.v[c]
        if (pb - pa).cross(pc - pa).dot((pa + pb + pc) / 3 - away) < 0:
            b, c = c, b
        s.tri(a, b, c, smooth)

    def obj(s, name, mats):
        me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in s.v], [], s.f)
        assert len(me.polygons) == len(s.f), name
        ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
        for i, c in enumerate(s.c):
            ca.data[i].color = (c[0], c[1], c[2], 1.0)
        for p in me.polygons:
            p.use_smooth = s.fs[p.index]; p.material_index = s.fm[p.index]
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


def into_out(d, m=0.08):
    k = d.normalized().dot(OUTV)
    if k < m:
        d = d.normalized() + OUTV * (m - k)
    return d.normalized()


# ---------------------------------------------------------------------------------------------------------------------
# primitives
# ---------------------------------------------------------------------------------------------------------------------
def blade(mb, base, d, L, W, c0, c1, segs=2, droop=0.0, crease=0.2, hint=OUTV):
    """a soft folded blade (grass, leaf): colour c0 at the base -> c1 at the tip; segs 1 = 2 tris, 2 = 4, 3 = 8"""
    mb.m = FLAT
    d, side, n = frame(d, hint)
    sp = lambda t: base + d * (L * t) + DOWN * (droop * L * t * t)
    w = lambda t: W * math.sin(math.pi * min(t * 1.12, 1.0)) ** 0.7
    cl = lambda t: mix(c0, c1, t)
    if segs == 1:
        s0, s1 = mb.vert(sp(0), cl(0)), mb.vert(sp(1), cl(1)); p = sp(0.45) - n * (crease * W)
        l_, r_ = mb.vert(p - side * w(0.45), cl(0.45)), mb.vert(p + side * w(0.45), cl(0.45))
        mb.tri(s0, r_, s1); mb.tri(s0, s1, l_); return
    ts = [i / segs for i in range(segs + 1)]
    s = [mb.vert(sp(t) + (n * (crease * w(t)) if 0 < t < 1 else Vector()), cl(t)) for t in ts]
    lf = {i: mb.vert(sp(ts[i]) - side * w(ts[i]), cl(ts[i])) for i in range(1, segs)}
    rt = {i: mb.vert(sp(ts[i]) + side * w(ts[i]), cl(ts[i])) for i in range(1, segs)}
    mb.tri(s[0], rt[1], s[1]); mb.tri(s[0], s[1], lf[1])
    for i in range(1, segs - 1):
        mb.tri(s[i], rt[i], rt[i + 1]); mb.tri(s[i], rt[i + 1], s[i + 1])
        mb.tri(s[i], s[i + 1], lf[i + 1]); mb.tri(s[i], lf[i + 1], lf[i])
    k = segs
    mb.tri(s[k - 1], rt[k - 1], s[k]); mb.tri(s[k - 1], s[k], lf[k - 1])


def blob(mb, c, rad, sub, ramp, r, jit=0.06):
    """a smooth icosphere lump (sub 1 = 20 tris, 2 = 80); ramp(t) -> colour by height (t 0 bottom .. 1 top)"""
    mb.m = SOLID
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
    ix = {}
    for v in bm.verts:
        k = r.uniform(1 - jit, 1 + jit)
        ix[v.index] = mb.vert(c + Vector((v.co.x * rad[0] * k, v.co.y * rad[1] * k, v.co.z * rad[2] * k)), ramp(0.5 + 0.5 * v.co.z))
    for f in bm.faces:
        a, b, cc = (ix[v.index] for v in f.verts)
        mb.tri_away(a, b, cc, c)
    bm.free()


def dome(mb, c, rad, S, ramp, r, jit=0.05):
    """a soft rounded lump, 4*S tris: front pole out of the wall (-Y), rings at 50 and 90 degrees, a back pole behind;
    rounder outline and smoother shading than an icosphere of the same cost"""
    mb.m = SOLID
    def put(d):
        k = r.uniform(1 - jit, 1 + jit)
        return mb.vert(c + Vector((d.x * rad[0] * k, d.y * rad[1] * k, d.z * rad[2] * k)), ramp(0.5 + 0.5 * d.z))
    fp, bp = put(Vector((0, -1, 0))), put(Vector((0, 1, 0)))
    rings = []
    for j, th in enumerate((50, 90)):
        t = math.radians(th)
        rings.append([put(Vector((math.sin(t) * math.cos(2 * math.pi * (k + 0.5 * j) / S), -math.cos(t), math.sin(t) * math.sin(2 * math.pi * (k + 0.5 * j) / S)))) for k in range(S)])
    a, b = rings
    for k in range(S):
        k1 = (k + 1) % S
        mb.tri_away(fp, a[k], a[k1], c); mb.tri_away(a[k], b[k], a[k1], c); mb.tri_away(a[k1], b[k], b[k1], c); mb.tri_away(b[k], bp, b[k1], c)


def shrub_ramp(lo=OLIVE_D, mid=OLIVE, hi=SAGE):
    return lambda t: mix(lo, mid, t / 0.5) if t < 0.5 else mix(mid, hi, (t - 0.5) / 0.5)


def tube(mb, pts, radii, sides, col, smooth=True, cap0=True):
    """a tube through pts (radius 0 at an end = a point); col is a colour or a list per point"""
    mb.m = SOLID
    cols = col if isinstance(col, list) else [col] * len(pts)
    rings, u = [], None
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        if u is None:
            u, w = perp(t)
        else:                                                                  # parallel transport: no frame flips, no twisted segments
            u = (u - t * u.dot(t)).normalized(); w = t.cross(u).normalized()
        if radii[i] <= 1e-6:
            rings.append([mb.vert(p, cols[i])] * sides); continue
        rings.append([mb.vert(p + (u * math.cos(2 * math.pi * k / sides) + w * math.sin(2 * math.pi * k / sides)) * radii[i], cols[i]) for k in range(sides)])
    for i in range(len(pts) - 1):
        ax = (pts[i] + pts[i + 1]) / 2
        for k in range(sides):
            a, b, c, d = rings[i][k], rings[i][(k + 1) % sides], rings[i + 1][(k + 1) % sides], rings[i + 1][k]
            if a != b:
                mb.tri_away(a, b, c, ax, smooth)
            if c != d:
                mb.tri_away(a, c, d, ax, smooth)
    for end, nxt, ring in ((0, 1, rings[0]), (len(pts) - 1, len(pts) - 2, rings[-1])):
        if radii[end] > 1e-6 and (end or cap0):
            inside = pts[end] + (pts[nxt] - pts[end]).normalized() * 0.01
            for k in range(1, sides - 1):
                mb.tri_away(ring[0], ring[k], ring[k + 1], inside, False)


def box(mb, c, size, col, yaw=0.0):
    """a flat-shaded box (planks, beams), size (x, y, z), turned by yaw about Z"""
    mb.m = SOLID
    cy, sy = math.cos(yaw), math.sin(yaw); hx, hy, hz = (s / 2 for s in size)
    pt = lambda x, y, z: c + Vector((x * cy - y * sy, x * sy + y * cy, z))
    v = [mb.vert(pt(x, y, z), col) for z in (-hz, hz) for y in (-hy, hy) for x in (-hx, hx)]
    for q in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)):
        mb.tri_away(v[q[0]], v[q[1]], v[q[2]], c, False); mb.tri_away(v[q[0]], v[q[2]], v[q[3]], c, False)


def star(mb, c, nrm, r, petal, centre):
    """a small 5-petal bloom cupped along nrm (8 triangles)"""
    mb.m = FLAT
    u, w = perp(nrm); nrm = nrm.normalized()
    inner = [mb.vert(c + (u * math.cos(2 * math.pi * k / 5) + w * math.sin(2 * math.pi * k / 5)) * r * 0.36 + nrm * r * 0.06, centre) for k in range(5)]
    outer = [mb.vert(c + (u * math.cos(2 * math.pi * (k + 0.5) / 5) + w * math.sin(2 * math.pi * (k + 0.5) / 5)) * r + nrm * r * 0.28, petal) for k in range(5)]
    away = c - nrm
    for k in range(1, 4):
        mb.tri_away(inner[0], inner[k], inner[k + 1], away)
    for k in range(5):
        mb.tri_away(inner[k], outer[k], inner[(k + 1) % 5], away)


def rosette(axis, az, el):
    u, w = perp(axis)
    return into_out(axis * math.sin(el) + (u * math.cos(az) + w * math.sin(az)) * math.cos(el))


# ---------------------------------------------------------------------------------------------------------------------
# pieces
# ---------------------------------------------------------------------------------------------------------------------
def p_grass(n, L, W, a0, a1, out, droop, seed):
    """a dry grass tuft: thin blades fanning up, olive at the base -> straw at the tips"""
    mb = MB(); r = random.Random(seed)
    dome(mb, OUTV * 0.03, (0.07, 0.05, 0.05), 4, lambda t: mix(OLIVE_D, OLIVE, t), r)          # base clump: every blade starts inside it
    for i in range(n):
        a = math.radians(a0 + (a1 - a0) * (i + 0.5) / n + r.uniform(-3, 3))
        pl = RIGHT * math.cos(a) + UP * math.sin(a)
        o = out * (0.7, 1.0, 1.3)[i % 3]; d = into_out(pl * (1 - o) + OUTV * o)       # neighbours tilt differently: no coplanar overlaps
        blade(mb, pl * 0.02 + OUTV * (0.02 + 0.002 * i), d, L * r.uniform(0.7, 1.1), W, OLIVE, (DRY, SAGE)[i % 4 == 0], segs=2, droop=droop * r.uniform(0.6, 1.3), crease=0.15)
    return mb


def p_agave(n, L, W, el0, el1, segs, seed):
    mb = MB(); r = random.Random(seed); ax = (UP * 0.7 + OUTV * 0.7).normalized()
    dome(mb, ax * 0.05, (0.08 + 0.1 * L, 0.08 + 0.1 * L, 0.07 + 0.08 * L), 5, lambda t: mix(OLIVE_D, OLIVE, t), r)   # core: the leaves start inside it
    for k in range(n):
        d = rosette(ax, 2 * math.pi * k / n + r.uniform(-0.2, 0.2), math.radians(r.uniform(el0, el1)))
        blade(mb, ax * (0.02 + 0.004 * k) + d * 0.02, d, L * r.uniform(0.85, 1.05), W, OLIVE_D, SAGE, segs=segs, droop=0.12, crease=0.3, hint=ax)
    return mb


SHRUB = {   # (w, h, depth) and lumps (cx, cz, rx, rz) in half-size units; sub-1 lumps, smooth-shaded
    1: ((0.38, 0.32, 0.18), [(-0.15, 0.05, 0.75, 0.85), (0.40, -0.25, 0.55, 0.60)]),
    2: ((0.68, 0.50, 0.26), [(0, 0.15, 0.60, 0.80), (-0.50, -0.15, 0.50, 0.65), (0.50, -0.10, 0.50, 0.70)]),
    3: ((1.05, 0.70, 0.34), [(-0.20, 0.20, 0.50, 0.70), (0.30, 0.25, 0.45, 0.65), (-0.62, -0.20, 0.40, 0.55), (0.65, -0.15, 0.38, 0.55), (0.0, 0.62, 0.32, 0.38)]),
    4: ((1.55, 0.90, 0.42), [(-0.40, 0.20, 0.45, 0.70), (0.15, 0.30, 0.48, 0.72), (0.62, 0.05, 0.38, 0.62), (-0.75, -0.20, 0.30, 0.52),
                             (-0.15, -0.30, 0.48, 0.58), (0.40, -0.35, 0.40, 0.50)]),
}


def p_shrub(k, seed, ramp=None):
    (w, h, dep), lumps = SHRUB[k]; mb = MB(); r = random.Random(seed); ramp = ramp or shrub_ramp()
    for (cx, cz, rx, rz) in lumps:
        dome(mb, Vector((cx * w / 2, -dep * 0.35, cz * h / 2)), (rx * w / 2, dep * r.uniform(0.85, 1.0), rz * h / 2), 8, ramp, r)
    return mb


def p_vine(L, nleaf, seed):
    mb = MB(); r = random.Random(seed); nseg = max(3, int(L / 0.45))
    pts = [Vector((0.05 * math.sin(2.6 * i / nseg * L), -0.035 if i else 0.005, -L * i / nseg)) for i in range(nseg + 1)]

    def pt(t):
        f = t * nseg; i = min(int(f), nseg - 1); return pts[i].lerp(pts[i + 1], f - i)
    tube(mb, pts, [0.022] * nseg + [0.01], 4, [mix(OLIVE_D, OLIVE, i / nseg) for i in range(nseg + 1)])
    for k in range(nleaf):
        t = (k + 0.6) / (nleaf + 0.2); sd = 1 if k % 2 else -1
        d = (RIGHT * sd * 0.75 + DOWN * 0.45 + OUTV * 0.35).normalized()
        blade(mb, pt(t) + OUTV * 0.008, d, 0.2 * r.uniform(0.9, 1.1), 0.08, OLIVE, SAGE, segs=1, crease=0.3)
    return mb


def p_rope_swag():
    """Liana_1 -> a rope hung in a swag 3 m to +X (the far end 0.25 m higher), sagging 0.85 m, on two pegs"""
    mb = MB(); n = 13
    pts = [Vector((3.0 * i / (n - 1), -0.06 - 0.04 * math.sin(math.pi * i / (n - 1)), 0.25 * i / (n - 1) - 0.85 * math.sin(math.pi * i / (n - 1)))) for i in range(n)]
    tube(mb, pts, [0.03] * n, 4, ROPE, cap0=True)
    for p in (pts[0], pts[-1]):
        tube(mb, [Vector((p.x, 0.02, p.z + 0.03)), Vector((p.x, -0.10, p.z + 0.03))], [0.025, 0.025], 5, WOOD_D)
    return mb


def p_flowers(petal, centre, seed):
    mb = MB(); r = random.Random(seed)
    ramp = shrub_ramp()
    for c, rad in ((Vector((0, -0.16, 0.16)), (0.28, 0.20, 0.24)), (Vector((-0.24, -0.12, 0.02)), (0.18, 0.15, 0.15)), (Vector((0.24, -0.13, 0.03)), (0.19, 0.15, 0.16))):
        dome(mb, c, rad, 8, ramp, r)
    c0, r0 = Vector((0, -0.16, 0.16)), (0.28, 0.20, 0.24)
    for (az, el) in ((-50, 35), (-15, 55), (20, 40), (55, 25), (0, 15), (-30, 5)):
        dr = (RIGHT * math.sin(math.radians(az)) * math.cos(math.radians(el)) + OUTV * math.cos(math.radians(az)) * math.cos(math.radians(el)) + UP * math.sin(math.radians(el)))
        p = c0 + Vector((dr.x * r0[0], dr.y * r0[1], dr.z * r0[2])) * 0.84
        star(mb, p, dr, 0.11 * r.uniform(0.9, 1.1), petal, centre)
    return mb


def p_tree(seed=5):
    """Palm_1 -> a small hardy tree clinging to the rock: twisted trunk out of a crack, a side branch, flat olive pads"""
    mb = MB(); r = random.Random(seed)
    trunk = [Vector(p) for p in ((0, 0.02, 0), (0.06, -0.18, 0.22), (0.02, -0.34, 0.52), (0.14, -0.44, 0.84), (0.26, -0.48, 1.02))]
    tube(mb, trunk, [0.075, 0.065, 0.055, 0.045, 0.03], 6, [mix(BARK_D, BARK, i / 4) for i in range(5)])
    br = [trunk[2], trunk[2] + Vector((-0.16, -0.06, 0.18)), trunk[2] + Vector((-0.36, -0.08, 0.30))]
    tube(mb, br, [0.04, 0.03, 0.02], 5, BARK)
    ramp = shrub_ramp(OLIVE_D, OLIVE, SAGE)
    for c, rad in (((0.32, -0.50, 1.06), (0.34, 0.22, 0.17)), ((0.04, -0.46, 1.16), (0.25, 0.18, 0.15)),
                   ((-0.38, -0.12, 0.84), (0.25, 0.18, 0.14)), ((-0.18, -0.16, 0.93), (0.19, 0.14, 0.12))):
        dome(mb, Vector(c), rad, 8, ramp, r)
    return mb


def p_roots(seed=3):
    mb = MB()
    main = [Vector((0.06 * math.sin(3.1 * t), 0.02 - 0.07 * math.sin(math.pi * t), -1.9 * t)) for t in [i / 6 for i in range(7)]]
    tube(mb, main, [0.09, 0.08, 0.07, 0.06, 0.045, 0.03, 0.0], 5, [mix(BARK, BARK_D, i / 6) for i in range(7)])
    for t0, sd, L in ((0.33, -1, 0.65), (0.6, 1, 0.5)):
        f = t0 * 6; i = int(f); p = main[i].lerp(main[i + 1], f - i)
        pts = [p + Vector((sd * 0.30 * L * s, -0.03 * s, -0.95 * L * s)) for s in (0, 0.35, 0.7, 1.0)]
        tube(mb, pts, [0.045, 0.035, 0.02, 0.0], 4, BARK)
    return mb


def p_moth():
    """Butterfly_1: same hinge on x = 0 (+Z head); flap by rotating the x != 0 verts about Z (glTF: about Y)"""
    mb = MB(); mb.m = FLAT; W, H = 0.09, 0.14
    a, m, b = mb.vert((0, 0, -H / 2), OCHRE_D), mb.vert((0, 0, 0), OCHRE_D), mb.vert((0, 0, H / 2), OCHRE_D)
    for sd in (-1, 1):
        f, n, h = mb.vert((sd * W * 1.05, -0.025, H * 0.62), CREAM), mb.vert((sd * W * 0.55, -0.025, -0.01), OCHRE), mb.vert((sd * W * 0.78, -0.025, -H * 0.55), OCHRE)
        for tri in ((m, b, f), (m, f, n), (a, m, n), (a, n, h)):
            mb.tri_away(*tri, Vector((0, 1, 0)))
    return mb


def p_card(kind, seed=1):
    """1 x 1 m foreground pieces facing +Z (glTF), origin at the anchor corner (bottom-left; Card_2 top-left)"""
    mb = MB(); r = random.Random(seed)
    if kind in ('grass', 'fan'):
        n = 7 if kind == 'grass' else 9
        dome(mb, Vector((0.03, -0.05, 0.03)), (0.09, 0.07, 0.08), 4, lambda t: mix(OLIVE_D, OLIVE, t), r)
        for i in range(n):
            a = math.radians(10 + 75 * i / (n - 1) + r.uniform(-4, 4)); L = r.uniform(0.6, 0.92)
            d = Vector((math.cos(a), 0, math.sin(a)))
            blade(mb, Vector((0.02 * i / n, -0.02 - 0.009 * i, 0.02)), d, L, 0.045 if kind == 'grass' else 0.032, OLIVE, DRY, segs=3, droop=0.08, crease=0.1)
    elif kind == 'vine':
        tube(mb, [Vector((0.08, -0.01, 0.0)), Vector((0.14, -0.03, -0.45)), Vector((0.10, -0.03, -0.9))], [0.02, 0.018, 0.012], 4, OLIVE_D)
        for k in range(6):
            z = -0.12 - 0.13 * k; sd = 1 if k % 2 else -1
            blade(mb, Vector((0.12, -0.035, z)), (RIGHT * sd * 0.8 + DOWN * 0.5).normalized(), 0.24, 0.09, OLIVE, SAGE, segs=1, crease=0.25)
    elif kind == 'shrub':
        for c, rad in (((0.22, -0.12, 0.16), (0.24, 0.10, 0.20)), ((0.48, -0.10, 0.12), (0.20, 0.09, 0.16)), ((0.30, -0.10, 0.40), (0.18, 0.08, 0.15))):
            dome(mb, Vector(c), rad, 8, shrub_ramp(), r)
    return mb


def p_plank():
    """SM_Prop_Plank_1: a wooden plank ledge, origin at the back edge centre on the wall, TOP surface at the origin height;
    three planks 1.2 m along the wall, 0.52 m deep, on two beams with diagonal braces into the rock"""
    mb = MB(); r = random.Random(7)
    for i in range(3):
        box(mb, Vector((r.uniform(-0.03, 0.03), -0.09 - 0.17 * i, -0.02)), (r.uniform(1.14, 1.24), 0.155, 0.04), (WOOD, WOOD_D, WOOD)[i], yaw=math.radians(r.uniform(-1.5, 1.5)))
    for x in (-0.42, 0.42):
        box(mb, Vector((x, -0.26, -0.055)), (0.06, 0.54, 0.05), WOOD_D)                        # beam: its top sits 1 cm inside the planks
        a, b = Vector((x, 0.02, -0.42)), Vector((x, -0.40, -0.07))
        tube(mb, [a, b], [0.025, 0.025], 4, WOOD_D, smooth=False)                           # brace into the rock
    return mb


def p_rope_coil():
    """SM_Prop_RopeCoil_1: a coil of rope hanging on a wooden peg; origin at the peg in the wall, the coil hangs below"""
    mb = MB()
    tube(mb, [Vector((0, 0.03, 0)), Vector((0, -0.16, 0.01))], [0.022, 0.02], 5, WOOD_D)
    pts = []
    turns, per = 2.0, 8
    for i in range(int(turns * per) + 1):
        a = 2 * math.pi * i / per; R = 0.19 + 0.012 * math.sin(3.1 * i)
        pts.append(Vector((R * math.sin(a), -0.05 - 0.062 * i / per, -0.2 + R * math.cos(a) - 0.01)))
    end = pts[-1]
    pts += [end + Vector((0.03, -0.01, -0.12)), end + Vector((0.05, -0.02, -0.26)), end + Vector((0.04, -0.02, -0.38))]
    tube(mb, pts, [0.028] * (len(pts) - 1) + [0.018], 4, [mix(ROPE, '#b08a52', (i % per) / per) for i in range(len(pts))])
    return mb


def p_banner():
    """SM_Prop_Banner_1: a plain cloth banner on a pole (no text, no pattern); origin at the pole foot on the ledge, against the wall"""
    mb = MB()
    tube(mb, [Vector((0, -0.15, 0)), Vector((0, -0.15, 1.9))], [0.03, 0.026], 6, WOOD_D)
    blob(mb, Vector((0, -0.15, 1.93)), (0.045, 0.045, 0.045), 1, lambda t: WOOD, random.Random(2), jit=0.0)
    tube(mb, [Vector((-0.04, -0.17, 1.80)), Vector((0.64, -0.17, 1.80))], [0.018, 0.018], 5, WOOD_D)
    mb.m = FLAT; cols, rows = 4, 5; ids = {}
    for j in range(rows + 1):
        for i in range(cols + 1):
            x = 0.04 + 0.56 * i / cols; v = j / rows
            z = 1.79 - v * (0.95 - 0.16 * abs(x - 0.32) / 0.28)                              # a shallow V at the bottom edge
            y = -0.17 - 0.035 * math.sin(2.4 * x * math.pi + 1.3 * v) * v
            ids[i, j] = mb.vert((x, y, z), mix(CLOTH, '#628a84', v * 0.6))
    for j in range(rows):
        for i in range(cols):
            a, b, c, d = ids[i, j], ids[i + 1, j], ids[i + 1, j + 1], ids[i, j + 1]
            mb.tri_away(a, b, c, Vector((0.3, 1.0, 1.3))); mb.tri_away(a, c, d, Vector((0.3, 1.0, 1.3)))
    return mb


bpy.ops.wm.read_factory_settings(use_empty=True)


def mat(name, two):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes.get('Principled BSDF')
    va = nt.nodes.new('ShaderNodeVertexColor'); va.layer_name = 'Col'; nt.links.new(va.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.9; b.inputs['Metallic'].default_value = 0.0
    m.use_backface_culling = not two; m['lowpoly'] = True; m['canyon'] = True    # lowpoly: climb.js (C3) lights kit materials by this flag
    return m


M_OP, M_LEAF = mat('M_Plant', False), mat('M_Plant_Leaf', True)
MATS = [M_OP, M_LEAF]
PIECES = [
    ('SM_Plant_Fern_1', lambda: p_grass(12, 0.55, 0.03, 35, 145, 0.35, 0.25, 7), 'dry grass tuft, full (was Boston fern)'),
    ('SM_Plant_Fern_2', lambda: p_grass(10, 0.75, 0.032, 55, 125, 0.30, 0.15, 2), 'dry grass tuft, tall (was bird\'s-nest fern)'),
    ('SM_Plant_Fern_3', lambda: p_grass(7, 0.38, 0.028, 30, 150, 0.40, 0.3, 3), 'dry grass tuft, small (was maidenhair fern)'),
    ('SM_Plant_Bromeliad_1', lambda: p_agave(10, 0.36, 0.05, 25, 60, 2, 4), 'small agave in a crack (was bromeliad)'),
    ('SM_Plant_Moss_1', lambda: p_shrub(1, 1), 'round olive shrub S, 0.38 m (was moss S)'),
    ('SM_Plant_Moss_2', lambda: p_shrub(2, 2), 'round olive shrub M, 0.68 m (was moss M)'),
    ('SM_Plant_Moss_3', lambda: p_shrub(3, 3), 'round olive shrub L, 1.05 m (was moss L)'),
    ('SM_Plant_Moss_4', lambda: p_shrub(4, 4), 'round olive shrub XL, 1.55 m (was moss XL)'),
    ('SM_Plant_Vine_1', lambda: p_vine(1.0, 4, 1), 'hanging vine 1 m, down from the attach point'),
    ('SM_Plant_Vine_2', lambda: p_vine(2.0, 7, 2), 'hanging vine 2 m'),
    ('SM_Plant_Vine_3', lambda: p_vine(3.5, 10, 3), 'hanging vine 3.5 m'),
    ('SM_Plant_Liana_1', p_rope_swag, 'rope swag 3 m to +X on two pegs (was liana)'),
    ('SM_Plant_FlowerOrange_1', lambda: p_flowers(OCHRE, OCHRE_D, 1), 'shrub with ochre-yellow blooms'),
    ('SM_Plant_FlowerBlue_1', lambda: p_flowers(LILAC, CREAM, 2), 'shrub with pale lilac blooms'),
    ('SM_Plant_Leaf_1', lambda: p_shrub(2, 9, shrub_ramp(OLIVE, SAGE, '#b9c48e')), 'low sage bush (was elephant ears)'),
    ('SM_Plant_Monstera_1', lambda: p_agave(12, 0.70, 0.045, 30, 75, 3, 2), 'yucca rosette, wall foot (was monstera)'),
    ('SM_Plant_Palm_1', p_tree, 'small hardy tree clinging to the rock, about 1.2 m (was palm)'),
    ('SM_Plant_Roots_1', p_roots, 'roots down the rock, 1.9 m'),
    ('SM_Plant_Butterfly_1', p_moth, 'pale ochre moth, wings hinged on x = 0'),
    ('SM_Plant_Card_1', lambda: p_card('grass', 1), 'foreground dry grass from the bottom-left corner (origin bottom-left)'),
    ('SM_Plant_Card_2', lambda: p_card('vine', 2), 'foreground vine hanging from the top-left corner (origin top-left)'),
    ('SM_Plant_Card_3', lambda: p_card('fan', 3), 'foreground fan of thin grass from the bottom-left'),
    ('SM_Plant_Card_4', lambda: p_card('shrub', 4), 'foreground shrub lumps in the bottom-left corner'),
    ('SM_Prop_Plank_1', p_plank, 'NEW: wooden plank ledge 1.2 x 0.52 m, top surface at the origin height'),
    ('SM_Prop_RopeCoil_1', p_rope_coil, 'NEW: rope coil on a peg, hangs about 0.43 m below the origin'),
    ('SM_Prop_Banner_1', p_banner, 'NEW: plain dusty-teal cloth banner on a 1.9 m pole 0.15 m out from the wall, origin at the pole foot'),
]

report = {}
for name, fn, about in PIECES:
    o = fn().obj(name, MATS)
    me = o.data; tris = len(me.polygons)
    used = sorted({p.material_index for p in me.polygons})
    if used == [1]:                                                            # one material per piece where possible (one primitive)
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
json.dump({'about': 'Jungle Climb plant kit, v175 Sunlit Canyon: glTF +Y up, +Z out of the wall, origin at the attach point, metres. '
                    'Smooth-shaded, colours in COLOR_0, no texture, no alpha; materials carry extras lowpoly=true (climb.js lit path) and canyon=true. Bounds in glTF axes.',
           'total_tris': sum(v['tris'] for v in report.values()), 'pieces': report}, open(os.path.join(OUT, 'plants.json'), 'w'), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'climb2-plants.blend'), compress=True)
print('PLANTS_DONE')
