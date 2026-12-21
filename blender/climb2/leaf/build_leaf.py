# build_leaf.py - Jungle Climb greenery (B2, 20 Dec 2026): world 1 nature hill -> climb2-leaf-<group>.glb, world 2 desert subset -> climb2-leaf-desert.glb
#   blender -b --factory-startup --threads 4 -P build_leaf.py -- --out <dir>   (build_snow.py imports this file for world 3)
# Writes <dir>/climb2-leaf-{vines,moss,creepers,bushes,trees,litter,grass,desert}.glb (raw, before gltfpack), climb2-leaf.blend and leaf.json.
#
# Lead brief (20 Dec): a lush leafy layer for the light peach canyon wall, same lit look as the canyon plant kit (build_canyon.py, dc133a0):
# long hanging vines and leaf curtains (2-4 m) that drape over ledge lips, big fern clumps and broad-leaf bushes for the ledges, hanging moss
# tufts, flowering creepers with small bright flowers, leafy tree tops leaning out of cracks, a fallen-leaf scatter for ledge tops.
# 3 greens + one flower accent (pink); smooth-shaded; colours in COLOR_0; no texture, no UVs, no alpha. Each piece <= 600 tris (curtains <= 900).
# Instancing-friendly: every piece is ONE mesh with ONE material (M_Leaf, double-sided, opaque), an identity node transform and its pivot at:
#   hanging pieces - the top attach point, back on the wall plane (glTF z = 0; the piece hangs toward -Y, in front of the wall, +Z);
#   drapes        - the ledge lip's front-top edge: the strands lie back over the lip top (glTF -Z, y > 0) and hang down its front face;
#   ground pieces - the base, on the ground (glTF y = 0); trees: the crack on the wall plane, leaning out (+Z) and up.
# Conventions (glTF): +Y up, +Z out of the wall, metres (Blender: +Z up, -Y out of the wall). Material extras lowpoly + canyon (climb.js lit path).
import bpy, bmesh, sys, os, math, random, json
from mathutils import Vector
from mathutils.bvhtree import BVHTree

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
arg = lambda k, d=None: argv[argv.index(k) + 1] if k in argv else d
OUT = arg('--out'); os.makedirs(OUT, exist_ok=True)


def lin(h):
    c = [int(h[i:i + 2], 16) / 255.0 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def mix(a, b, t):
    a, b = (lin(a) if isinstance(a, str) else a), (lin(b) if isinstance(b, str) else b); t = max(0.0, min(1.0, t))
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


# palette: three greens + one flower accent (pink, a lighter pink centre); bark only on the two tree trunks
G1, G2, G3 = '#2f6e3c', '#4f9a3f', '#8ccb4a'
FL, FC, BARK, BARK_D = '#ff5a8c', '#ff9ab8', '#7d5a3a', '#5a4030'
OUTV, UP, RIGHT, DOWN = Vector((0, -1, 0)), Vector((0, 0, 1)), Vector((1, 0, 0)), Vector((0, 0, -1))


class MB:
    def __init__(s):
        s.v, s.c, s.f = [], [], []

    def vert(s, co, col):
        s.v.append(Vector(co)); s.c.append(lin(col) if isinstance(col, str) else col); return len(s.v) - 1

    def tri(s, a, b, c):
        s.f.append((a, b, c))

    def tri_away(s, a, b, c, away):
        pa, pb, pc = s.v[a], s.v[b], s.v[c]
        if (pb - pa).cross(pc - pa).dot((pa + pb + pc) / 3 - away) < 0:
            b, c = c, b
        s.tri(a, b, c)

    def unfight(s, eps=0.0015, push=0.0016, rounds=24):
        """crossing leaves can meet nearly parallel (blender-asset-qa: |n1.n2| >= 0.999 within 1 mm = z-fighting): move one of each pair 1.6 mm off"""
        moved = 0
        for _ in range(rounds):
            bvh = BVHTree.FromPolygons(s.v, s.f); N = [(s.v[b] - s.v[a]).cross(s.v[c] - s.v[a]) for a, b, c in s.f]; hit = {}
            for i, t in enumerate(s.f):
                if N[i].length < 1e-9:
                    continue
                ni = N[i].normalized(); cen = (s.v[t[0]] + s.v[t[1]] + s.v[t[2]]) / 3
                for p in (cen, cen.lerp(s.v[t[0]], .6), cen.lerp(s.v[t[1]], .6), cen.lerp(s.v[t[2]], .6)):
                    for _, _, j, _ in bvh.find_nearest_range(p, eps):
                        if j is None or j == i or set(s.f[j]) & set(t) or N[j].length < 1e-9 or j in hit or i in hit:
                            continue
                        nj = N[j].normalized()
                        if abs(ni.dot(nj)) >= 0.998:
                            cj = (s.v[s.f[j][0]] + s.v[s.f[j][1]] + s.v[s.f[j][2]]) / 3; hit[j] = nj if (cj - cen).dot(nj) >= 0 else -nj
            if not hit:
                break
            done = set()
            for j, d in hit.items():
                for k in s.f[j]:
                    if k not in done:
                        s.v[k] = s.v[k] + d * push; done.add(k)
            moved += len(hit)
        return moved

    def obj(s, name, mat):
        s.moved = s.unfight()
        me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in s.v], [], s.f)
        assert len(me.polygons) == len(s.f), name
        ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
        for i, c in enumerate(s.c):
            ca.data[i].color = (c[0], c[1], c[2], 1.0)
        for p in me.polygons:
            p.use_smooth = True
        me.color_attributes.active_color = ca; me.color_attributes.render_color_index = 0
        me.materials.append(mat)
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
# primitives (from build_canyon.py)
# ---------------------------------------------------------------------------------------------------------------------
def blade(mb, base, d, L, W, c0, c1, segs=2, droop=0.0, crease=0.2, hint=OUTV):
    """a soft folded leaf: colour c0 at the base -> c1 at the tip; segs 1 = 2 tris, 2 = 4, 3 = 8"""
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


def dome(mb, c, rad, S, ramp, r, jit=0.05):
    """a soft rounded lump, 4*S tris: front pole out of the wall (-Y), rings at 50 and 90 degrees, a back pole behind"""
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


def ramp3(lo=G1, mid=G2, hi=G3):
    return lambda t: mix(lo, mid, t / 0.5) if t < 0.5 else mix(mid, hi, (t - 0.5) / 0.5)


def tube(mb, pts, radii, sides, col, cap0=True):
    """a tube through pts with parallel-transport rings (radius 0 at an end = a point); col: one colour or one per point"""
    cols = col if isinstance(col, list) else [col] * len(pts)
    rings, u = [], None
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        if u is None:
            u, w = perp(t)
        else:
            u = (u - t * u.dot(t)).normalized(); w = t.cross(u).normalized()
        if radii[i] <= 1e-6:
            rings.append([mb.vert(p, cols[i])] * sides); continue
        rings.append([mb.vert(p + (u * math.cos(2 * math.pi * k / sides) + w * math.sin(2 * math.pi * k / sides)) * radii[i], cols[i]) for k in range(sides)])
    for i in range(len(pts) - 1):
        ax = (pts[i] + pts[i + 1]) / 2
        for k in range(sides):
            a, b, c, d = rings[i][k], rings[i][(k + 1) % sides], rings[i + 1][(k + 1) % sides], rings[i + 1][k]
            if a != b:
                mb.tri_away(a, b, c, ax)
            if c != d:
                mb.tri_away(a, c, d, ax)
    for end, nxt, ring in ((0, 1, rings[0]), (len(pts) - 1, len(pts) - 2, rings[-1])):
        if radii[end] > 1e-6 and (end or cap0):
            inside = pts[end] + (pts[nxt] - pts[end]).normalized() * 0.01
            for k in range(1, sides - 1):
                mb.tri_away(ring[0], ring[k], ring[k + 1], inside)


def star(mb, c, nrm, r, petal, centre):
    """a small 5-petal bloom cupped along nrm (8 triangles)"""
    u, w = perp(nrm); nrm = nrm.normalized()
    inner = [mb.vert(c + (u * math.cos(2 * math.pi * k / 5) + w * math.sin(2 * math.pi * k / 5)) * r * 0.36 + nrm * r * 0.06, centre) for k in range(5)]
    outer = [mb.vert(c + (u * math.cos(2 * math.pi * (k + 0.5) / 5) + w * math.sin(2 * math.pi * (k + 0.5) / 5)) * r + nrm * r * 0.28, petal) for k in range(5)]
    away = c - nrm
    for k in range(1, 4):
        mb.tri_away(inner[0], inner[k], inner[k + 1], away)
    for k in range(5):
        mb.tri_away(inner[k], outer[k], inner[(k + 1) % 5], away)


def frond(mb, base, d, L, pairs, c0, c1, droop=0.35, hint=UP, lmax=0.13):
    """a fern frond: a thin stalk ribbon (2 tris a pair) and leaflet pairs tilted up off it (4 tris a pair)"""
    d, side, n = frame(d, hint)
    sp = lambda t: base + d * (L * t) + DOWN * (droop * L * t * t)
    tg = lambda t: (sp(min(1, t + 0.01)) - sp(max(0, t - 0.01))).normalized()
    ts = [i / pairs for i in range(pairs + 1)]
    rw = lambda t: 0.012 * (1 - 0.7 * t)
    L_, R_ = [], []
    for t in ts:
        sd = tg(t).cross(n).normalized()
        L_.append(mb.vert(sp(t) - sd * rw(t), mix(c0, c1, t))); R_.append(mb.vert(sp(t) + sd * rw(t), mix(c0, c1, t)))
    for i in range(pairs):
        mb.tri(L_[i], R_[i], R_[i + 1]); mb.tri(L_[i], R_[i + 1], L_[i + 1])
    for i in range(pairs):
        t = (i + 0.6) / pairs; b0 = sp(t); dt = tg(t); sd = dt.cross(n).normalized()
        ll = lmax * L / 0.7 * (0.45 + 0.55 * math.sin(math.pi * (0.2 + 0.75 * (1 - t))))
        for s in (-1, 1):
            a = (sd * s * 0.85 + dt * 0.55 + n * 0.3).normalized(); lat = a.cross(n).normalized()
            p0, p2 = mb.vert(b0, mix(c0, c1, t)), mb.vert(b0 + a * ll + DOWN * 0.15 * ll, mix(c0, c1, min(1, t + 0.2)))
            m1, m2 = mb.vert(b0 + a * ll * 0.45 + lat * ll * 0.2, mix(c0, c1, t + 0.1)), mb.vert(b0 + a * ll * 0.45 - lat * ll * 0.2 + n * 0.01, mix(c0, c1, t + 0.1))
            mb.tri(p0, m1, p2); mb.tri(p0, p2, m2)


# ---------------------------------------------------------------------------------------------------------------------
# pieces (Blender axes: the wall is the plane y = 0, out of it is -Y)
# ---------------------------------------------------------------------------------------------------------------------
def hang_leaf(mb, p, k, L, W, r, front=True):
    """an ivy-like leaf hanging from a stem node: faces out of the wall, points down and to a side; front leaves light, back ones dark"""
    sd = 1 if k % 2 else -1
    d = (RIGHT * sd * r.uniform(0.35, 0.75) + DOWN * r.uniform(0.7, 1.0) + OUTV * r.uniform(0.04, 0.36)).normalized()
    c0, c1 = (G2, G3) if front else (G1, G2)
    blade(mb, p, d, L, W, c0, c1, segs=1, crease=r.uniform(0.15, 0.3))   # (from the stem's axis: inside its 3-sided tube)


def hang_strand(mb, pts, r, leaf_every, leafL, leafW, k0=0, rad=0.012, lip=0):
    """a hanging stem through pts (top first) dressed in leaves every leaf_every metres; lip: the first points lie on a ledge top (leaves point out there)"""
    tube(mb, pts, [rad] * (len(pts) - 1) + [rad * 0.6], 3, G1)
    seg = [(pts[i].copy(), pts[i + 1].copy()) for i in range(len(pts) - 1)]
    tot = sum((b - a).length for a, b in seg); n = max(3, int(tot / leaf_every)); k = k0
    for i in range(n):
        s = (i + 0.5) / n * tot; acc = 0.0
        for j, (a, b) in enumerate(seg):
            if acc + (b - a).length >= s:
                p = a.lerp(b, (s - acc) / max((b - a).length, 1e-6)); break
            acc += (b - a).length
        k += 1; t = s / tot; sz = 0.75 + 0.35 * math.sin(math.pi * min(1.0, 0.15 + t))
        if j < lip:                                                          # on the lip: leaves fan out over the edge, toward the camera
            d = (OUTV * 0.8 + RIGHT * (0.6 if k % 2 else -0.6) + UP * 0.25).normalized()
            blade(mb, p, d, leafL * sz, leafW * sz, G2, G3, segs=1, crease=0.22, hint=UP)
        else:
            hang_leaf(mb, p, k, leafL * sz * r.uniform(0.85, 1.12), leafW * sz, r, front=(k % 3 != 0))
    tip = pts[-1]
    for sd in (-0.45, 0.45):
        blade(mb, tip + OUTV * 0.004, (RIGHT * sd + DOWN + OUTV * 0.15).normalized(), leafL * 0.85, leafW * 0.85, G2, G3, segs=1, crease=0.22)


def strand_pts(top, L, sway, seed, step=0.45):
    n = max(3, round(L / step))
    return [top + Vector((sway * math.sin(2.1 * i / n * L + seed), -0.012 * math.sin(1.7 * i / n * L + seed) - 0.01 * i / n, -L * i / n)) for i in range(n + 1)]


def p_vine(L, seed):
    mb = MB(); r = random.Random(seed)
    pts = [Vector((0, 0.0, 0.02))] + strand_pts(Vector((0, -0.03, 0)), L, 0.07, seed)
    hang_strand(mb, pts, r, 0.06, 0.3, 0.068, rad=0.016)
    return mb


def top_branch(mb, W, y, z, r, every=0.11):
    """the curtain's top: a short branch along the wall, leaves fanning up and out of it to hide where the strands hang from"""
    pts = [Vector((-W / 2 - 0.05 + (W + 0.1) * i / 4, y, z + 0.02 * math.sin(i * 1.7))) for i in range(5)]
    tube(mb, pts, [0.018] * 5, 3, G1)
    for i in range(int((W + 0.1) / every)):
        p = Vector((-W / 2 + (W + 0.1) * (i + 0.5) / int((W + 0.1) / every) - 0.05, y - 0.005, z)); sd = 1 if i % 2 else -1
        d = (UP * r.uniform(0.3, 0.7) + RIGHT * sd * r.uniform(0.4, 0.8) + OUTV * 0.35).normalized()
        blade(mb, p, d, 0.27 * r.uniform(0.85, 1.1), 0.065, G2, G3, segs=1, crease=0.22)
    return pts


def p_curtain(W, L, nstr, seed, every):
    mb = MB(); r = random.Random(seed)
    top_branch(mb, W, -0.035, -0.04, r)
    for i in range(nstr):
        x = -W / 2 + W * (i + 0.5) / nstr + r.uniform(-0.03, 0.03); Ls = L * (r.uniform(0.6, 1.0) if i % 3 else r.uniform(0.85, 1.0))
        pts = [Vector((x, -0.035, -0.04))] + strand_pts(Vector((x, -0.06 - 0.03 * (i % 2), -0.1)), Ls, 0.05, seed + i)
        hang_strand(mb, pts, r, every, 0.27, 0.062, k0=i)
    return mb


def p_drape(W, L, nstr, seed, every, back=0.34):
    """over a ledge lip: pivot at the lip's front-top edge; strands come over the lip top (+Y in Blender, leaves fanning out there) and hang down its face"""
    mb = MB(); r = random.Random(seed)
    for i in range(nstr):
        x = -W / 2 + W * (i + 0.5) / nstr + r.uniform(-0.03, 0.03); Ls = L * (r.uniform(0.55, 1.0) if i % 3 else r.uniform(0.85, 1.0)); y = -0.05 - 0.03 * (i % 2)
        lip = [Vector((x, back * r.uniform(0.75, 1.0), 0.015)), Vector((x, back * 0.4, 0.02)), Vector((x, 0.0, 0.02)), Vector((x, y + 0.02, -0.05))]
        hang_strand(mb, lip + strand_pts(Vector((x, y, -0.14)), Ls, 0.05, seed + i), r, every, 0.27, 0.062, k0=i, lip=3)
    return mb


def p_moss(n_dome, n_str, size, seed):
    """hanging moss tuft: round soft lumps on the wall (pivot at the top attach point), beards of soft strands hanging over their fronts"""
    mb = MB(); r = random.Random(seed); domes = []
    for i in range(n_dome):
        x = (i - (n_dome - 1) / 2) * 0.17 * size + r.uniform(-0.02, 0.02); z = -0.1 * size - (0.07 * size if i % 2 else 0)
        rad = (0.12 * size, 0.09 * size, 0.11 * size); c = Vector((x, -0.06 * size, z)); domes.append((c, rad))
        dome(mb, c, rad, 8, ramp3(G1, G2, G3), r)
    for k in range(n_str):
        c, rad = domes[k % n_dome]; u = r.uniform(-0.75, 0.75); v = r.uniform(-0.7, 0.45)
        base = c + Vector((rad[0] * u * 0.6, -rad[1] * 0.5, rad[2] * v * 0.6)); L = r.uniform(0.25, 0.55) * size * (1.15 if v < 0 else 0.9)
        d = (DOWN + OUTV * r.uniform(0.12, 0.3) + RIGHT * r.uniform(-0.2, 0.2)).normalized()
        blade(mb, base, d, L, 0.04 * size, G2 if k % 4 else G1, G3, segs=3, droop=0.0, crease=0.35, hint=OUTV)
    return mb


def p_creeper(L, span, branches, seed, nflow):
    """a flowering creeper: a thin stem meandering down and across the wall, side shoots, small leaves and pink blooms"""
    mb = MB(); r = random.Random(seed); stems = []
    n = max(5, round(L / 0.2)); sgn = 1 if seed % 2 else -1
    main = [Vector((sgn * span * math.sin(math.pi * 0.85 * i / n) + 0.04 * math.sin(7.0 * i / n + seed), -0.025, -L * i / n)) for i in range(n + 1)]
    main[0] = Vector((0, -0.01, 0)); stems.append(main)
    tube(mb, main, [0.014] * n + [0.007], 3, G1)
    for b, (t0, Lb) in enumerate(branches):
        p = main[int(t0 * n)]; m = max(3, round(Lb / 0.2)); s2 = -sgn if b % 2 == 0 else sgn
        pts = [p + Vector((s2 * Lb * 0.75 * j / m, -0.005 * j, -Lb * 0.65 * j / m + 0.06 * math.sin(3.0 * j / m))) for j in range(m + 1)]
        tube(mb, pts, [0.011] * m + [0.006], 3, G1); stems.append(pts)
    k = 0
    for st in stems:
        for i in range(1, len(st)):
            for f in (0.2, 0.55, 0.9):
                p = st[i - 1].lerp(st[i], f); k += 1
                d = ((st[i] - st[i - 1]).normalized() * 0.3 + RIGHT * (0.8 if k % 2 else -0.8) + OUTV * 0.3).normalized()
                blade(mb, p + OUTV * 0.003, d, 0.17 * r.uniform(0.85, 1.15), 0.042, G2 if k % 3 else G1, G3, segs=1, crease=0.3)
    spots = [(si, i) for si, st in enumerate(stems) for i in range(1, len(st))]
    r.shuffle(spots)
    for si, i in spots[:nflow]:
        p = stems[si][i]; nrm = (OUTV + UP * 0.3 + RIGHT * r.uniform(-0.3, 0.3)).normalized()
        star(mb, p, nrm, 0.09 * r.uniform(0.9, 1.15), FL, FC)
    return mb


def p_fern(nfr, L, pairs, seed):
    """a big fern clump on a ledge (pivot at its base): arched fronds fanning out and up, the back ones up the wall"""
    mb = MB(); r = random.Random(seed)
    dome(mb, Vector((0, -0.07, 0.03)), (0.11, 0.09, 0.07), 5, ramp3(G1, G1, G2), r)
    for i in range(nfr):
        az = math.radians(-115 + 230 * (i + 0.5) / nfr + r.uniform(-7, 7)); el = math.radians(r.uniform(28, 62) if abs(az) < 1.6 else r.uniform(55, 72))
        d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
        base = Vector((0, -0.07, 0.04)) + d * 0.03
        frond(mb, base, d, L * r.uniform(0.8, 1.1), pairs, (G1, G2)[i % 2], (G2, G3)[i % 2], droop=0.4 if el < 1.0 else 0.25)
    return mb


def p_bush(lumps, nleaf, size, seed):
    """a broad-leaf bush (pivot at its base): soft leafy lumps with broad leaves fanning out of them"""
    mb = MB(); r = random.Random(seed); L0 = []
    for (cx, cz, rx, rz) in lumps:
        c = Vector((cx * size, -0.22 * size, cz * size)); rad = (rx * size, 0.22 * size, rz * size); L0.append((c, rad))
        dome(mb, c, rad, 8, ramp3(G1, G2, G2), r)
    cen = sum((c for c, _ in L0), Vector()) / len(L0)
    for k in range(nleaf):
        c, rad = L0[k % len(L0)]
        az = r.uniform(-math.pi * 0.62, math.pi * 0.62); el = r.uniform(-0.15, 1.0)
        dr = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
        base = c + Vector((dr.x * rad[0], dr.y * rad[1], dr.z * rad[2])) * 0.55
        d = ((base - cen).normalized() * 0.6 + dr * 0.4 + UP * 0.25).normalized()
        blade(mb, base, d, 0.3 * size * r.uniform(0.85, 1.15), 0.12 * size, (G2, G1, G2)[k % 3], (G3, G2, G3)[k % 3], segs=3, droop=0.3, crease=0.28, hint=UP)
    return mb


def p_tree(seed, big):
    """a leafy tree top leaning out of a crack (pivot: the crack, on the wall plane): a short stout trunk out and up, a full crown of round leafy lumps, leaves round its rim"""
    mb = MB(); r = random.Random(seed); s = 1.25 if big else 1.0
    tr = [Vector(p) * s for p in ((0, 0.04, 0), (0.03, -0.18, 0.1), (0.08, -0.38, 0.3), (0.12, -0.48, 0.55))]
    tube(mb, tr, [0.085 * s, 0.075 * s, 0.06 * s, 0.045 * s], 6, [mix(BARK_D, BARK, i / 3) for i in range(4)])
    crowns = [(tr[-1] + Vector((0.0, -0.06, 0.22)) * s, 1.0, 6)]
    if big:
        br = [tr[1], tr[1] + Vector((-0.2, -0.1, 0.18)), tr[1] + Vector((-0.42, -0.18, 0.3))]
        tube(mb, br, [0.05, 0.04, 0.03], 5, BARK); crowns.append((br[-1] + Vector((0, -0.04, 0.12)), 0.7, 4))
    LUMPS = ((0, 0, 0, 0.34, 0.3, 0.27), (-0.3, 0.08, -0.07, 0.26, 0.24, 0.21), (0.31, 0.06, -0.06, 0.26, 0.24, 0.22),
             (-0.12, -0.04, 0.22, 0.25, 0.22, 0.19), (0.16, -0.02, 0.2, 0.24, 0.22, 0.19), (0.0, -0.2, -0.1, 0.23, 0.2, 0.18))
    for cc, k, nlump in crowns:
        ds = []
        for (dx, dy, dz, rx, ry, rz) in LUMPS[:nlump]:
            c, rad = cc + Vector((dx, dy, dz)) * s * k, (rx * s * k, ry * s * k, rz * s * k); ds.append((c, rad))
            dome(mb, c, rad, 8, ramp3(G1, G2, G3), r)
        nl = 34 if k == 1.0 else 20
        for i in range(nl):                                                    # leaves round the rim: each starts inside one of the crown's lumps, growing away from the crown
            dc, dr = ds[i % len(ds)]; az = 2 * math.pi * i / nl + r.uniform(-0.2, 0.2)
            dv = ((dc - cc) * 2.0 + Vector((math.cos(az) * 0.3, -0.12, math.sin(az) * 0.2)) * s * k).normalized()
            base = dc + Vector((dv.x * dr[0], dv.y * dr[1], dv.z * dr[2])) * 0.72; d = (dv + DOWN * 0.3 + OUTV * 0.15).normalized()
            blade(mb, base, d, 0.28 * s * k, 0.07 * s * k, (G1, G2)[i % 2], (G2, G3)[i % 2], segs=1, droop=0.2, crease=0.25, hint=UP)
    return mb


def p_grass(n, L, spread, seed, tip=None, wide=0.0):
    """a grass tuft on a ledge (pivot at its base): thin blades fanning up out of a small clump"""
    mb = MB(); r = random.Random(seed); tip = tip or G3
    dome(mb, Vector((0, -0.05, 0.02)), (0.07 + wide, 0.05, 0.045), 5, ramp3(G1, G1, G2), r)
    for i in range(n):
        a = math.radians(-spread / 2 + spread * (i + 0.5) / n + r.uniform(-6, 6)); x = (r.uniform(-1, 1) * wide * 0.7)
        d = Vector((math.sin(a), -r.uniform(0.15, 0.5), math.cos(a))).normalized()
        blade(mb, Vector((x, -0.05 + r.uniform(-0.015, 0.015), 0.03)), d, L * r.uniform(0.65, 1.1), 0.022, G1 if i % 3 else G2, tip, segs=2,
              droop=r.uniform(0.1, 0.35), crease=0.2, hint=OUTV)
    return mb


def p_grass_strip(W, n, seed):
    """grass along a ledge lip (pivot: the lip's front-top edge, centre): a root runner just behind the edge, blades standing up and spilling over it"""
    mb = MB(); r = random.Random(seed)
    root = [Vector((-W / 2 + W * i / 6, 0.04 + 0.015 * math.sin(i * 1.3), 0.012)) for i in range(7)]
    tube(mb, root, [0.02] * 7, 3, G1)
    for i in range(n):
        x = -W / 2 + W * (i + 0.5) / n + r.uniform(-0.02, 0.02); p = Vector((x, 0.04 + 0.015 * math.sin((x + W / 2) / W * 6 * 1.3), 0.012))
        if i % 2:   # over the edge, drooping down the face
            d = (OUTV * 0.75 + UP * r.uniform(0.2, 0.5) + RIGHT * r.uniform(-0.35, 0.35)).normalized(); dr = r.uniform(0.5, 0.9)
        else:
            d = (UP + OUTV * r.uniform(0.15, 0.45) + RIGHT * r.uniform(-0.4, 0.4)).normalized(); dr = r.uniform(0.1, 0.3)
        blade(mb, p, d, r.uniform(0.22, 0.4), 0.022, G1 if i % 3 else G2, G3, segs=2, droop=dr, crease=0.2, hint=OUTV)
    return mb


def p_flowers(n_stem, n_grass, seed):
    """a flower clump on a ledge (pivot at its base): a low grass tuft and stems with pink blooms facing out and up"""
    mb = MB(); r = random.Random(seed)
    dome(mb, Vector((0, -0.06, 0.02)), (0.1, 0.06, 0.05), 5, ramp3(G1, G1, G2), r)
    for i in range(n_grass):
        a = math.radians(-60 + 120 * (i + 0.5) / n_grass + r.uniform(-8, 8)); d = Vector((math.sin(a), -0.35, math.cos(a))).normalized()
        blade(mb, Vector((r.uniform(-0.05, 0.05), -0.06, 0.03)), d, r.uniform(0.16, 0.26), 0.022, G1, G3, segs=2, droop=0.3, crease=0.2, hint=OUTV)
    for i in range(n_stem):
        a = math.radians(-50 + 100 * (i + 0.5) / n_stem + r.uniform(-8, 8)); Ls = r.uniform(0.26, 0.45)
        b0 = Vector((r.uniform(-0.05, 0.05), -0.06, 0.03)); d = Vector((math.sin(a) * 0.5, -0.3, 1.0)).normalized()
        top = b0 + d * Ls; pts = [b0, b0 + d * Ls * 0.5 + Vector((0.02 * math.sin(i), 0, 0)), top]
        tube(mb, pts, [0.008, 0.007, 0.006], 3, G1)
        blade(mb, pts[1], (d + RIGHT * (0.8 if i % 2 else -0.8)).normalized(), 0.1, 0.03, G2, G3, segs=1, crease=0.25)
        nb = (OUTV + UP * 0.8).normalized(); star(mb, top - nb * 0.008, nb, 0.06 * r.uniform(0.9, 1.15), FL, FC)   # (sunk onto the stem tip: they touch)
    return mb


def p_litter(seed):
    """fallen leaves for a ledge top, 1.3 x 0.6 m (pivot: the patch centre on the ground): clusters of overlapping leaves at different tilts, a few pink petals"""
    mb = MB(); r = random.Random(seed)
    spots = [(-0.52, 0.12), (-0.3, -0.14), (-0.08, 0.16), (0.12, -0.1), (0.34, 0.14), (0.55, -0.06), (-0.2, 0.0), (0.24, 0.02), (0.0, -0.22)]
    for ci, (x, y) in enumerate(spots):
        c = Vector((x + r.uniform(-0.03, 0.03), y + r.uniform(-0.03, 0.03), 0.006)); n = 3 + (ci % 3); a0 = r.uniform(0, 2 * math.pi)
        for k in range(n):
            az = a0 + 2 * math.pi * k / n + r.uniform(-0.3, 0.3); tilt = 0.08 + 0.07 * k
            d = Vector((math.cos(az), math.sin(az), tilt)).normalized(); col = ((G1, G2), (G2, G3), (G2, G2), (G1, G1), (G3, G3))[(ci + k) % 5]
            blade(mb, c, d, r.uniform(0.13, 0.19), 0.06, col[0], col[1], segs=2, droop=0.06, crease=0.22, hint=UP)
        if ci % 2 == 0:                                                              # a fallen pink petal on the cluster
            p = c; u = Vector((math.cos(a0 + 0.9), math.sin(a0 + 0.9), 0.45)).normalized(); v = u.cross(UP).normalized()   # (from the cluster's base point: it touches the leaves)
            i0, i1, i2 = mb.vert(p, FL), mb.vert(p + u * 0.05 + v * 0.02, FL), mb.vert(p + u * 0.05 - v * 0.02 + UP * 0.012, FC)
            mb.tri_away(i0, i1, i2, p + DOWN)
    return mb


def make_mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes.get('Principled BSDF')
    va = nt.nodes.new('ShaderNodeVertexColor'); va.layer_name = 'Col'; nt.links.new(va.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.9; b.inputs['Metallic'].default_value = 0.0
    m.use_backface_culling = False; m['lowpoly'] = True; m['canyon'] = True; m['leaf'] = True   # lowpoly: climb.js (C3) lights kit materials by this flag
    return m


def build_groups(groups, mat, prefix, palette=None):
    """build every piece (palette: temporary colour overrides for this set), one GLB per group: <prefix>-<group>.glb"""
    keep = {k: globals()[k] for k in (palette or {})}; globals().update(palette or {}); report = {}
    try:
        for gname, pieces in groups.items():
            for name, fn, about, pivot in pieces:
                mb = fn(); o = mb.obj(name, mat); o['group'] = prefix + '-' + gname
                bb = [Vector(c) for c in o.bound_box]
                lo = [min(v[k] for v in bb) for k in range(3)]; hi = [max(v[k] for v in bb) for k in range(3)]
                report[name] = {'file': f'{prefix}-{gname}.glb', 'tris': len(o.data.polygons), 'unfight_moved': mb.moved, 'about': about, 'pivot': pivot,
                                'gltf_min': [round(lo[0], 3), round(lo[2], 3), round(-hi[1], 3)], 'gltf_max': [round(hi[0], 3), round(hi[2], 3), round(-lo[1], 3)]}
    finally:
        globals().update(keep)
    for gname in groups:
        for o in bpy.context.scene.objects:
            o.select_set(o.get('group') == prefix + '-' + gname)
        bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, f'{prefix}-{gname}.glb'), export_format='GLB', use_selection=True, export_yup=True, export_apply=True,
                                  export_texcoords=False, export_normals=True, export_materials='EXPORT', export_vertex_color='ACTIVE',
                                  export_extras=True, export_animations=False)
    return report


def finish(report, about, jname, blend):
    print('LEAF_REPORT ' + json.dumps({k: v['tris'] for k, v in report.items()}), 'TOTAL', sum(v['tris'] for v in report.values()))
    over = [k for k, v in report.items() if v['tris'] > (900 if ('Curtain' in k or 'Drape' in k) else 600)]
    print('LEAF_OVER_BUDGET', over)
    json.dump({'about': about, 'total_tris': sum(v['tris'] for v in report.values()), 'pieces': report}, open(os.path.join(OUT, jname), 'w'), indent=1)
    for i, o in enumerate(sorted(bpy.context.scene.objects, key=lambda o: o.name)):
        o.location = ((i % 6) * 2.4, 0, -(i // 6) * 4.5)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, blend), compress=True)
    print('LEAF_DONE')


HANG, DRAPE, GROUND, CRACK = 'hanging: top attach point on the wall plane', 'drape: the lip front-top edge', 'ground: the base', 'crack on the wall plane'
# world 2 (desert canyon): dry-ish greens, ochre blooms (the canyon kit's palette)
DRY = {'G1': '#56682a', 'G2': '#7a8f3a', 'G3': '#9aab6a', 'FL': '#e0b84a', 'FC': '#f3d58a'}
STRAW = '#d9c27a'


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    M = make_mat('M_Leaf')
    GROUPS = {
        'vines': [
            ('SM_Leaf_Vine_2m', lambda: p_vine(2.0, 1), 'hanging vine 2 m', HANG),
            ('SM_Leaf_Vine_3m', lambda: p_vine(3.0, 2), 'hanging vine 3 m', HANG),
            ('SM_Leaf_Vine_4m', lambda: p_vine(4.0, 3), 'hanging vine 4 m', HANG),
            ('SM_Leaf_Curtain_1', lambda: p_curtain(1.2, 2.5, 7, 4, 0.085), 'leaf curtain 1.2 m wide, strands to 2.5 m', HANG),
            ('SM_Leaf_Curtain_2', lambda: p_curtain(1.8, 3.6, 8, 5, 0.125), 'leaf curtain 1.8 m wide, strands to 3.6 m', HANG),
            ('SM_Leaf_Drape_1', lambda: p_drape(1.0, 2.0, 6, 6, 0.085), 'drape over a ledge lip, 1 m wide, to 2 m below the lip', DRAPE),
            ('SM_Leaf_Drape_2', lambda: p_drape(1.6, 3.2, 7, 7, 0.108), 'drape over a ledge lip, 1.6 m wide, to 3.2 m below the lip', DRAPE),
        ],
        'moss': [
            ('SM_Leaf_MossTuft_1', lambda: p_moss(2, 14, 0.8, 1), 'hanging moss tuft S, about 0.35 m wide', HANG),
            ('SM_Leaf_MossTuft_2', lambda: p_moss(3, 26, 1.0, 2), 'hanging moss tuft M, about 0.6 m wide', HANG),
            ('SM_Leaf_MossTuft_3', lambda: p_moss(4, 40, 1.25, 3), 'hanging moss tuft L, about 0.9 m wide', HANG),
        ],
        'creepers': [
            ('SM_Leaf_Creeper_1', lambda: p_creeper(1.6, 0.45, [(0.35, 0.5), (0.65, 0.45)], 1, 12), 'flowering creeper 1.6 m down, pink blooms', HANG),
            ('SM_Leaf_Creeper_2', lambda: p_creeper(2.4, 0.7, [(0.25, 0.6), (0.5, 0.55), (0.75, 0.5)], 2, 18), 'flowering creeper 2.4 m down, pink blooms', HANG),
        ],
        'bushes': [
            ('SM_Leaf_Fern_1', lambda: p_fern(11, 0.8, 8, 1), 'big fern clump, about 1.4 m across', GROUND),
            ('SM_Leaf_Fern_2', lambda: p_fern(9, 0.6, 6, 2), 'fern clump, about 1 m across', GROUND),
            ('SM_Leaf_Bush_1', lambda: p_bush([(0, 0.22, 0.26, 0.22), (-0.24, 0.14, 0.2, 0.16), (0.24, 0.15, 0.2, 0.17)], 28, 1.0, 3), 'broad-leaf bush, about 0.9 m', GROUND),
            ('SM_Leaf_Bush_2', lambda: p_bush([(0, 0.3, 0.3, 0.28), (-0.34, 0.18, 0.24, 0.2), (0.34, 0.2, 0.24, 0.21), (0.05, 0.52, 0.22, 0.18)], 44, 1.15, 4), 'broad-leaf bush, about 1.3 m', GROUND),
        ],
        'trees': [
            ('SM_Leaf_TreeTop_1', lambda: p_tree(1, False), 'leafy tree top leaning out of a crack, about 1.0 m up, 0.8 m out', CRACK),
            ('SM_Leaf_TreeTop_2', lambda: p_tree(2, True), 'bigger leafy tree top with a side branch crown, about 1.3 m up, 1.0 m out', CRACK),
        ],
        'litter': [
            ('SM_Leaf_Litter_1', lambda: p_litter(1), 'fallen-leaf scatter for a ledge top, 1.3 x 0.6 m, a few pink petals', GROUND),
        ],
    }

    GROUPS['grass'] = [
        ('SM_Leaf_Grass_1', lambda: p_grass(18, 0.42, 110, 1), 'grass tuft for a ledge top, about 0.5 m', GROUND),
        ('SM_Leaf_Grass_2', lambda: p_grass(30, 0.5, 140, 2, wide=0.12), 'wide grass tuft, about 0.9 m', GROUND),
        ('SM_Leaf_GrassStrip_1', lambda: p_grass_strip(1.6, 64, 3), 'grass along a ledge lip, 1.6 m, spilling over the edge', DRAPE),
        ('SM_Leaf_Flowers_1', lambda: p_flowers(5, 10, 4), 'pink flower clump, about 0.45 m', GROUND),
        ('SM_Leaf_Flowers_2', lambda: p_flowers(9, 14, 6), 'bigger pink flower clump, about 0.6 m', GROUND),
    ]
    rep = build_groups(GROUPS, M, 'climb2-leaf')
    DESERT = {'desert': [
        ('SM_LeafDry_Vine_3m', lambda: p_vine(3.0, 12), 'dry-green hanging vine 3 m', HANG),
        ('SM_LeafDry_Curtain_1', lambda: p_curtain(1.2, 2.5, 6, 14, 0.1), 'dry-green leaf curtain 1.2 m wide, to 2.5 m', HANG),
        ('SM_LeafDry_Drape_1', lambda: p_drape(1.0, 2.0, 5, 16, 0.1), 'dry-green drape over a ledge lip, 1 m wide, to 2 m', DRAPE),
        ('SM_LeafDry_MossTuft_2', lambda: p_moss(3, 22, 1.0, 12), 'dry-green hanging tuft, about 0.6 m', HANG),
        ('SM_LeafDry_Creeper_1', lambda: p_creeper(1.6, 0.45, [(0.35, 0.5), (0.65, 0.45)], 11, 10), 'dry-green creeper 1.6 m, ochre blooms', HANG),
        ('SM_LeafDry_Bush_1', lambda: p_bush([(0, 0.22, 0.26, 0.22), (-0.24, 0.14, 0.2, 0.16), (0.24, 0.15, 0.2, 0.17)], 24, 1.0, 13), 'dry-green broad-leaf bush, about 0.9 m', GROUND),
        ('SM_LeafDry_Fern_2', lambda: p_fern(9, 0.6, 6, 12), 'dry-green fern clump, about 1 m', GROUND),
        ('SM_LeafDry_Grass_1', lambda: p_grass(18, 0.42, 110, 11, tip=STRAW), 'dry grass tuft, straw tips, about 0.5 m', GROUND),
    ]}
    rep.update(build_groups(DESERT, M, 'climb2-leaf', palette=DRY))
    finish(rep, 'Jungle Climb v177 greenery: world 1 nature hill (climb2-leaf-{vines,moss,creepers,bushes,trees,litter,grass}.glb) and world 2 desert '
                '(climb2-leaf-desert.glb, SM_LeafDry_*). glTF +Y up, +Z out of the wall, metres; one mesh + one material (M_Leaf) per piece, identity '
                'transforms; smooth-shaded, colours in COLOR_0, no texture, no alpha; material extras lowpoly/canyon/leaf = true. Bounds in glTF axes.',
           'leaf.json', 'climb2-leaf.blend')


if __name__ == '__main__':
    main()
