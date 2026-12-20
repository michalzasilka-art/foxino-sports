"""Toon texture bake for the Jungle Climb props (ledges, summit, podium), without Cycles.

Each mesh's UV triangles are rasterised into the atlas in numpy. Every texel gets its 3D point, its smooth normal and
how the point moves per texel. A colour function of (point, normal) paints it: flat tone steps, ink cracks and moss
caps with drips. The function is sampled at 4 points per texel and averaged, so the edges are anti-aliased (they read
as drawn curves, not pixel steps). Colour is a function of the 3D point, so it meets itself across UV seams.
Uncovered texels are filled from their neighbours (a gutter for mipmaps).
"""
import math
import os
import bpy
import numpy as np

INK = np.array((0.165, 0.137, 0.125))                     # #2a2320
MOSS_LT, MOSS_DK, MOSS_RIM = np.array((0.61, 0.80, 0.24)), np.array((0.31, 0.54, 0.16)), np.array((0.13, 0.24, 0.08))
GRASS_LT, GRASS_DK, GRASS_RIM = np.array((0.62, 0.83, 0.28)), np.array((0.33, 0.58, 0.17)), np.array((0.15, 0.28, 0.09))
WET = np.array((0.37, 0.83, 0.90))
TOON = {   # lit, mid, shadow (sRGB); the walls' zone colours (climb2_wall.TOON: keep the two in step)
    1: ((0.80, 0.52, 0.31), (0.64, 0.38, 0.22), (0.44, 0.25, 0.15)),
    2: ((0.72, 0.73, 0.78), (0.55, 0.56, 0.62), (0.37, 0.38, 0.46)),
    3: ((0.79, 0.75, 0.50), (0.65, 0.61, 0.39), (0.46, 0.43, 0.27)),
    4: ((0.37, 0.43, 0.58), (0.30, 0.35, 0.49), (0.22, 0.26, 0.38)),
    5: ((0.95, 0.87, 0.66), (0.86, 0.74, 0.53), (0.70, 0.57, 0.39)),
    "tan": ((0.88, 0.76, 0.57), (0.76, 0.63, 0.45), (0.58, 0.46, 0.31)),    # the podium blocks and summit stones (toon2)
}


# ---------------------------------------------------------------- vectorised noise
def _hash(*ints, seed=0):
    n = np.uint64(seed * 1442695041 + 97)
    for k, a in zip((374761393, 668265263, 2246822519), ints):
        n = n + a.astype(np.int64).astype(np.uint64) * np.uint64(k)
    n = (n ^ (n >> np.uint64(13))) * np.uint64(1274126177)
    n = n ^ (n >> np.uint64(16))
    return (n & np.uint64(0xFFFFFF)).astype(np.float64) / float(0xFFFFFF)


def vnoise(P, seed=0):
    """3D value noise, smooth, 0..1; P (M, 3) in lattice units"""
    f = np.floor(P)
    i = f.astype(np.int64)
    t = P - f
    w = t * t * (3 - 2 * t)
    out = 0.0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                h = _hash(i[:, 0] + dx, i[:, 1] + dy, i[:, 2] + dz, seed=seed)
                out = out + h * (w[:, 0] if dx else 1 - w[:, 0]) * (w[:, 1] if dy else 1 - w[:, 1]) * (w[:, 2] if dz else 1 - w[:, 2])
    return out


def fbm(P, seed=0, octaves=2):
    a, s, tot = 1.0, 1.0, 0.0
    out = 0.0
    for o in range(octaves):
        out = out + a * vnoise(P * s, seed + 31 * o)
        tot += a
        a *= 0.5
        s *= 2.03
    return out / tot


def vor2(X, Y, seed=0):
    """2D Voronoi on a jittered unit grid: F1 and F2 (distances to the nearest two points)"""
    ix, iy = np.floor(X).astype(np.int64), np.floor(Y).astype(np.int64)
    f1 = np.full(X.shape, 9.0)
    f2 = np.full(X.shape, 9.0)
    for ox in (-1, 0, 1):
        for oy in (-1, 0, 1):
            gx, gy = ix + ox, iy + oy
            jx = 0.1 + 0.8 * _hash(gx, gy, seed=seed)
            jy = 0.1 + 0.8 * _hash(gx, gy, seed=seed + 7)
            d = np.hypot(X - gx - jx, Y - gy - jy)
            f2 = np.where(d < f1, f1, np.minimum(f2, d))
            f1 = np.minimum(f1, d)
    return f1, f2


def cracks(P, N, cell, width, keep, seed):
    """ink cracks: Voronoi edges on the face's main plane (top: x, y; front/back: x, z; ends: y, z), only where a slow
    noise passes `keep` (so a few cracks, not a full net)"""
    ax = np.abs(N)
    top = (ax[:, 2] >= ax[:, 0]) & (ax[:, 2] >= ax[:, 1])
    side = ~top & (ax[:, 0] > ax[:, 1])
    U = np.where(top | ~side, P[:, 0], P[:, 1]) / cell
    V = np.where(top, P[:, 1], P[:, 2]) / cell
    f1, f2 = vor2(U, V, seed)
    k = fbm(P * (1.1 / cell) + seed, seed) > keep
    return (f2 - f1 < width / cell) & k


def lobes(seed, x0, x1, gap, r, L, tri=False):
    """a drip edge: rounded (or pointed) tongues along x; returns a function x -> how far the drip hangs"""
    rng = np.random.default_rng(seed)
    xs, x = [], x0
    while x < x1:
        xs.append((x, rng.uniform(*r), rng.uniform(*L)))
        x += rng.uniform(*gap)
    A = np.array(xs)

    def f(X):
        out = np.zeros_like(X)
        for (c, rr, ll) in A:
            q = np.abs(X - c) / rr
            sh = np.clip(1 - q, 0, 1) if tri else np.sqrt(np.clip(1 - q * q, 0, 1))
            out = np.maximum(out, ll * sh)
        return out
    return f


def tones(lv, pal, hi, lo):
    lit, mid, sh = (np.array(c) for c in pal)
    return np.where((lv > hi)[:, None], lit, np.where((lv < lo)[:, None], sh, mid))


def moss_paint(C, inside, depth, top, greens=(MOSS_LT, MOSS_DK, MOSS_RIM), band=0.035, rim=0.008):
    """moss over C where `inside`; `depth` = metres above the moss's lower edge (a dark band near it, a rim at it);
    `top` = up-facing (always the light green)"""
    lt, dk, rm = greens
    g = np.where(((depth > band) | top)[:, None], lt, dk)
    g = np.where(((depth < rim) & ~top)[:, None], rm, g)
    return np.where(inside[:, None], g, C)


# ---------------------------------------------------------------- raster + bake
def raster(ob, W):
    me = ob.data
    me.calc_loop_triangles()
    nt = len(me.loop_triangles)
    tv = np.empty(nt * 3, np.int64)
    me.loop_triangles.foreach_get("vertices", tv)
    tl = np.empty(nt * 3, np.int64)
    me.loop_triangles.foreach_get("loops", tl)
    tv, tl = tv.reshape(-1, 3), tl.reshape(-1, 3)
    co = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    uv = np.empty(len(me.loops) * 2)
    me.uv_layers.active.data.foreach_get("uv", uv)
    uv = uv.reshape(-1, 2) * W - 0.5                     # texel i's centre at i
    cn = np.empty(len(me.loops) * 3)
    me.corner_normals.foreach_get("vector", cn)
    cn = cn.reshape(-1, 3)
    I, Ps, Ns, Jxs, Jys = [], [], [], [], []
    for t in range(nt):
        P3, U3, N3 = co[tv[t]], uv[tl[t]], cn[tl[t]]
        e1, e2 = U3[1] - U3[0], U3[2] - U3[0]
        det = e1[0] * e2[1] - e1[1] * e2[0]
        if abs(det) < 1e-12:
            continue
        x0, x1 = max(0, int(math.ceil(U3[:, 0].min() - 1e-6))), min(W - 1, int(math.floor(U3[:, 0].max() + 1e-6)))
        y0, y1 = max(0, int(math.ceil(U3[:, 1].min() - 1e-6))), min(W - 1, int(math.floor(U3[:, 1].max() + 1e-6)))
        if x1 < x0 or y1 < y0:
            continue
        X, Y = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
        X, Y = X.ravel(), Y.ravel()
        dx, dy = X - U3[0, 0], Y - U3[0, 1]
        b1 = (dx * e2[1] - dy * e2[0]) / det
        b2 = (e1[0] * dy - e1[1] * dx) / det
        b0 = 1 - b1 - b2
        ins = (b0 >= -1e-4) & (b1 >= -1e-4) & (b2 >= -1e-4)
        if not ins.any():
            continue
        b0, b1, b2 = b0[ins], b1[ins], b2[ins]
        I.append(Y[ins] * W + X[ins])
        Ps.append(P3[0] * b0[:, None] + P3[1] * b1[:, None] + P3[2] * b2[:, None])
        n = N3[0] * b0[:, None] + N3[1] * b1[:, None] + N3[2] * b2[:, None]
        Ns.append(n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9))
        jx = (P3[1] - P3[0]) * (e2[1] / det) + (P3[2] - P3[0]) * (-e1[1] / det)
        jy = (P3[1] - P3[0]) * (-e2[0] / det) + (P3[2] - P3[0]) * (e1[0] / det)
        Jxs.append(np.repeat(jx[None], len(b0), 0))
        Jys.append(np.repeat(jy[None], len(b0), 0))
    return (np.concatenate(I), np.concatenate(Ps), np.concatenate(Ns), np.concatenate(Jxs), np.concatenate(Jys))


def bake(parts, W, name, texdir, max_kb):
    """parts: [(object, colour function)] sharing one W x W atlas (their UVs already packed together)"""
    img = np.zeros((W * W, 3))
    cov = np.zeros(W * W, bool)
    for ob, fn in parts:
        I, P, N, Jx, Jy = raster(ob, W)
        C = np.zeros((len(I), 3))
        CH = 400000
        for a in range(0, len(I), CH):
            sl = slice(a, a + CH)
            acc = 0.0
            for ox, oy in ((-0.25, -0.25), (0.25, -0.25), (-0.25, 0.25), (0.25, 0.25)):
                acc = acc + fn(P[sl] + Jx[sl] * ox + Jy[sl] * oy, N[sl])
            C[sl] = acc / 4.0
        img[I] = C
        cov[I] = True
    img, cov = img.reshape(W, W, 3), cov.reshape(W, W)
    for it in range(12):                                   # the gutter: uncovered texels take a covered neighbour
        if cov.all():
            break
        for (a, ax) in ((1, 0), (-1, 0), (1, 1), (-1, 1)):
            src_c, src = np.roll(cov, a, ax), np.roll(img, a, ax)
            take = ~cov & src_c
            img[take] = src[take]
            cov = cov | take
    A = np.concatenate([np.clip(img, 0, 1), np.ones((W, W, 1))], 2).astype(np.float32)
    im = bpy.data.images.new(name + "_gen", W, W, alpha=False)
    im.colorspace_settings.name = "Non-Color"             # (the numbers are sRGB already)
    im.pixels.foreach_set(A.ravel())
    path = os.path.join(texdir, name + ".webp")
    im.filepath_raw = path
    im.file_format = 'WEBP'
    for q in (90, 85, 80, 75, 70, 60):
        im.save(filepath=path, quality=q)
        if os.path.getsize(path) <= max_kb * 1024:
            break
    bpy.data.images.remove(im)
    ld = bpy.data.images.load(path)
    ld.name = name
    ld.colorspace_settings.name = "sRGB"
    ld.pack()
    return ld, {"bytes": os.path.getsize(path), "q": q, "covered": round(float(cov.mean()), 3)}


def smart_uv(objs, margin=0.003, angle=60):
    """one UV layout for all of objs together (islands scaled by their real size)"""
    bpy.ops.object.mode_set(mode='OBJECT') if bpy.context.object and bpy.context.object.mode != 'OBJECT' else None
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(angle), island_margin=margin, area_weight=0.0,
                             correct_aspect=True, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode='OBJECT')


def toon_material(name, image, double=False):
    """the atlas x the vertex colour (white); extras: toon 1 (draw unlit: the light is painted in)"""
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(b.outputs[0], out.inputs[0])
    ca = nt.nodes.new("ShaderNodeVertexColor")
    ca.layer_name = "Col"
    if image is not None:
        tg = nt.nodes.new("ShaderNodeTexImage")
        tg.image = image
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = 'RGBA'
        mix.blend_type = 'MULTIPLY'
        mix.inputs["Factor"].default_value = 1.0
        nt.links.new(tg.outputs["Color"], mix.inputs[6])
        nt.links.new(ca.outputs["Color"], mix.inputs[7])
        nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    else:
        nt.links.new(ca.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 1.0
    b.inputs["Metallic"].default_value = 0.0
    if "Specular IOR Level" in b.inputs:
        b.inputs["Specular IOR Level"].default_value = 0.0
    m.use_backface_culling = not double
    m["toon"] = 1
    m["grainMean"] = 1.0
    return m


def whiten(ob):
    ca = ob.data.color_attributes.get("Col")
    if ca:
        ca.data.foreach_set("color", np.ones(len(ca.data) * 4, np.float32))
