"""SM_Fence_Light: a light 1:1 swap for SM_Fence (night job, lane A).

Same footprint, height, origin and facing as SM_Fence: posts at x = +-2 with snow caps (bounds x +-2.105,
top z 1.35), two wooden rails, red/cream candy pickets on the +Y side (glTF -Z), a snow drift along the
base whose end profiles at x = +-2.0 are identical, so sections tile every 4 m along X.

Triangle saver: the 24 pickets are a texture on ONE thin closed slab (alpha MASK, cutoff 0.3 so the
pickets do not vanish in far mip levels); posts 8 sides, caps 8 segments, rails chamfered 8-sided tubes,
drift 7 rings x 6 segments (same end profile as SM_Fence), no hidden bottom faces.
One material M_FenceLight: base colour + alpha (PNG 512), ORM (JPEG 512), normal (JPEG 512, picket bevels).

Run headless:
  blender -b --factory-startup -P fence_light_build.py -- <furniture_dir>
"""
import json
import math
import os
import struct
import sys
import zlib

import bmesh
import bpy
import numpy as np
from mathutils import Vector

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.abspath(ARGS[0])
TEX = os.path.join(OUT, "source", "textures")
REPORT = os.path.join(OUT, "source", "fence_light_build_report.json")
QA_DIR = r"C:\Users\micha\.claude\skills\blender-asset-qa\scripts"
V = Vector
TAU = 2 * math.pi
NAME = "SM_Fence_Light"
N = 512                     # atlas size
CUTOFF = 0.3

# colours (sRGB) and roughness, same palette as SM_Fence (furn_build.py CELLS)
RED, R_RED = (0.74, 0.11, 0.11), 0.50
CREAM, R_CREAM = (0.93, 0.89, 0.80), 0.55
WOOD, R_WOOD = (0.60, 0.40, 0.23), 0.60
SNOW, R_SNOW = (0.90, 0.93, 0.97), 0.80

# picket geometry (from SM_Fence): 24 pickets over 4 m, width 0.075, body z 0.12..1.12, tip 1.18
NPK, PW, PZ0, PZ1, PTIP = 24, 0.075, 0.12, 1.12, 1.18
SLAB_Y0, SLAB_Y1, SLAB_Z0, SLAB_Z1 = 0.015, 0.037, 0.12, 1.20
SLAB_X = 1.99               # slab ends hide inside the posts (r 0.06); rails and drift end at exactly +-2.0
CELL = 4.0 / NPK            # 0.1667 m per picket
PK_PER_TILE = 4             # pickets across the 512 px strip -> u repeats 6x over the 4 m slab
# strip rows (pixel rows, v up): front 384..511, back 256..383; inner rows skip 3 px padding
FRONT0, BACK0, PAD, ROWS = 384, 256, 3, 128
INNER = ROWS - 2 * PAD      # 122 rows for z 0.12..1.20


# ----------------------------------------------------------------------------- textures
def periodic_noise(n, beta, seed):
    rng = np.random.default_rng(seed)
    f = np.fft.fft2(rng.standard_normal((n, n)))
    fx = np.fft.fftfreq(n)[None, :]
    fy = np.fft.fftfreq(n)[:, None]
    r = np.sqrt(fx * fx + fy * fy)
    r[0, 0] = 1.0
    f *= 1.0 / r ** beta
    f[0, 0] = 0
    a = np.real(np.fft.ifft2(f))
    a -= a.min()
    return a / a.max()


SIG = bytes([137, 80, 78, 71, 13, 10, 26, 10])


def write_png(path, arr):
    """Small PNG writer: per-row adaptive filters + zlib 9 (Blender's own PNG writer compresses lightly).
    arr: (h, w, c) floats 0..1, row 0 = bottom."""
    a8 = np.round(np.clip(arr, 0, 1) * 255).astype(np.int16)[::-1]
    h, w, c = a8.shape
    rows = a8.reshape(h, w * c)
    prev = np.zeros(w * c, np.int16)
    out = bytearray()
    for row in rows:
        left = np.concatenate([np.zeros(c, np.int16), row[:-c]])
        ul = np.concatenate([np.zeros(c, np.int16), prev[:-c]])
        p = left + prev - ul
        pa, pb, pc = np.abs(p - left), np.abs(p - prev), np.abs(p - ul)
        paeth = np.where((pa <= pb) & (pa <= pc), left, np.where(pb <= pc, prev, ul))
        cands = [row, row - left, row - prev, row - (left + prev) // 2, row - paeth]
        cands = [(x % 256).astype(np.uint8) for x in cands]
        k = min(range(5), key=lambda i: int(np.abs(cands[i].astype(np.int8).astype(np.int16)).sum()))
        out.append(k)
        out += cands[k].tobytes()
        prev = row

    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    ihdr = struct.pack(">IIBBBBB", w, h, 8, {3: 2, 4: 6}[c], 0, 0, 0)
    with open(path, "wb") as f:
        f.write(SIG + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(bytes(out), 9)) + chunk(b"IEND", b""))


def save_img(name, arr, path, fmt, q=85):
    """arr: (h, w, 3|4) floats, row 0 = bottom (Blender pixel order)."""
    h, w, c = arr.shape
    img = bpy.data.images.new(name, w, h, alpha=(c == 4))
    if c == 3:
        arr = np.concatenate([arr, np.ones((h, w, 1))], axis=2)
    img.pixels.foreach_set(np.clip(arr, 0, 1).astype(np.float32).ravel())
    img.filepath_raw = path
    img.file_format = fmt
    if fmt == "JPEG":
        img.save(filepath=path, quality=q)
    else:
        img.save(filepath=path)
    bpy.data.images.remove(img)


def picket_strip():
    """One strip (ROWS x N) of 4 pickets: rgb, alpha, normal(tangent), roughness. Row 0 = bottom."""
    ss = 4
    cols = (np.arange(N * ss) + 0.5) / ss                      # supersampled pixel coords
    rows = (np.arange(ROWS * ss) + 0.5) / ss
    px_m = CELL * PK_PER_TILE / N                               # metres per px along x
    pz_m = (SLAB_Z1 - SLAB_Z0) / INNER                          # metres per px along z
    xc = ((cols % (N / PK_PER_TILE)) * px_m - CELL / 2)[None, :]   # x from picket centre
    z = (SLAB_Z0 + (np.clip(rows, PAD, PAD + INNER) - PAD) * pz_m)[:, None]
    ax = np.abs(xc)
    d_side = PW / 2 - ax
    # slant from (PW/2, PZ1) to (0, PTIP); inside = below it
    nx, nz = (PTIP - PZ1), PW / 2
    ln = math.hypot(nx, nz)
    d_tip = ((PW / 2 - ax) * nx - (z - PZ1) * nz) / ln + 0 * ax
    d_tip = np.where(z <= PZ1, np.inf, d_tip)
    d = np.minimum(d_side + 0 * z, d_tip)
    inside = (d > 0).astype(float)
    alpha = inside.reshape(ROWS, ss, N, ss).mean(axis=(1, 3))
    # bevel height field (quarter round, radius R), on the pixel-centre grid
    R = 0.010
    dc = d.reshape(ROWS, ss, N, ss)[:, ss // 2, :, ss // 2]
    t = np.clip(dc / R, 0, 1)
    h = R * np.sqrt(1 - (1 - t) ** 2)
    gz, gx = np.gradient(h, pz_m, px_m)
    nrm = np.stack([-gx, -gz, np.ones_like(h)], axis=2)
    nrm /= np.linalg.norm(nrm, axis=2, keepdims=True)
    nrm = np.where(alpha[..., None] > 0, nrm, np.array([0, 0, 1.0]))
    # colours: even picket (cell 0, 2) red, odd cream; gaps take their own picket's colour
    cell = (np.arange(N) // (N // PK_PER_TILE)) % 2
    base = np.where(cell[None, :, None] == 0, np.array(RED), np.array(CREAM))
    base = np.broadcast_to(base, (ROWS, N, 3)).copy()
    rough = np.where(cell[None, :] == 0, R_RED, R_CREAM) + np.zeros((ROWS, N))
    L = periodic_noise(N, 2.0, 11)[:ROWS] - 0.5
    F = periodic_noise(N, 0.6, 12)[:ROWS] - 0.5
    zc = z.reshape(ROWS, ss)[:, ss // 2][:, None]
    shade = 1 + 0.05 * L
    shade *= 0.86 + 0.14 * np.clip((zc - 0.12) / 0.30, 0, 1)      # soft contact shade near the snow
    base *= shade[..., None]
    rough += 0.05 * L
    return base, alpha, nrm, rough


def make_textures():
    os.makedirs(TEX, exist_ok=True)
    col = np.zeros((N, N, 4))
    nrm = np.zeros((N, N, 3))
    nrm[..., 2] = 1
    rough = np.zeros((N, N))
    base, alpha, pn, pr = picket_strip()
    for r0 in (FRONT0, BACK0):
        col[r0:r0 + ROWS, :, :3] = base
        col[r0:r0 + ROWS, :, 3] = alpha
        nrm[r0:r0 + ROWS] = pn
        rough[r0:r0 + ROWS] = pr
    yy, xx = np.mgrid[0:N, 0:N].astype(float)
    low, mid, fine = periodic_noise(N, 2.0, 1), periodic_noise(N, 1.3, 2), periodic_noise(N, 0.6, 3)
    h = N // 2
    # wood cell: u 0..0.5, v 0..0.5; grain lines run along v
    sl = (slice(0, h), slice(0, h))
    L, M, F = low[sl] - 0.5, mid[sl] - 0.5, fine[sl] - 0.5
    phase = xx[sl] * 0.45 + 9.0 * M
    grain = np.sin(phase)
    col[sl][..., :3] = np.array(WOOD) * (1 + 0.06 * grain + 0.04 * L)[..., None]
    col[sl][..., 3] = 1
    rough[sl] = R_WOOD + 0.06 * M
    gx = 0.12 * np.cos(phase)                                   # faint grain relief
    wn = np.stack([-gx, np.zeros_like(gx), np.ones_like(gx)], 2)
    nrm[sl] = wn / np.linalg.norm(wn, axis=2, keepdims=True)
    # snow cell: u 0.5..1, v 0..0.5; soft lumps
    sl = (slice(0, h), slice(h, N))
    L, M, F = low[sl] - 0.5, mid[sl] - 0.5, fine[sl] - 0.5
    col[sl][..., :3] = np.array(SNOW) * (1 + 0.03 * L + 0.02 * F)[..., None]
    col[sl][..., 3] = 1
    rough[sl] = R_SNOW + 0.06 * M + 0.04 * F
    hs = 0.6 * low[sl] + 0.4 * mid[sl]                        # soft lumpy packed-snow relief
    gy, gx = np.gradient(hs)
    k = math.tan(math.radians(12)) / np.percentile(np.hypot(gx, gy), 95)   # 95% of tilts <= 12 deg
    sn = np.stack([-k * gx, -k * gy, np.ones_like(gx)], 2)
    nrm[sl] = sn / np.linalg.norm(sn, axis=2, keepdims=True)
    col[..., :3] = np.clip(col[..., :3], 0, 0.98)
    paths = {"BaseColor": os.path.join(TEX, "T_FenceLight_BaseColor.png"),
             "ORM": os.path.join(TEX, "T_FenceLight_ORM.jpg"),
             "Normal": os.path.join(TEX, "T_FenceLight_Normal.jpg")}
    write_png(paths["BaseColor"], col)
    save_img("fl_orm", np.stack([np.ones((N, N)), np.clip(rough, 0.05, 1), np.zeros((N, N))], 2), paths["ORM"], "JPEG")
    save_img("fl_nrm", nrm * 0.5 + 0.5, paths["Normal"], "JPEG")
    return paths


# ----------------------------------------------------------------------------- material
def material(paths):
    m = bpy.data.materials.new("M_FenceLight")
    m.use_nodes = True
    m.use_backface_culling = True
    nt = m.node_tree
    b = next(nd for nd in nt.nodes if nd.type == "BSDF_PRINCIPLED")

    def img(path, data, x, y):
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(path, check_existing=True)
        t.image.colorspace_settings.is_data = data
        t.location = (x, y)
        return t
    c = img(paths["BaseColor"], False, -900, 400)
    nt.links.new(c.outputs["Color"], b.inputs["Base Color"])
    lt = nt.nodes.new("ShaderNodeMath")
    lt.operation = "LESS_THAN"
    lt.inputs[1].default_value = CUTOFF
    lt.location = (-600, 150)
    sub = nt.nodes.new("ShaderNodeMath")
    sub.operation = "SUBTRACT"
    sub.inputs[0].default_value = 1.0
    sub.location = (-420, 150)
    nt.links.new(c.outputs["Alpha"], lt.inputs[0])
    nt.links.new(lt.outputs[0], sub.inputs[1])
    nt.links.new(sub.outputs[0], b.inputs["Alpha"])
    o = img(paths["ORM"], True, -900, 0)
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    sep.location = (-600, 0)
    nt.links.new(o.outputs["Color"], sep.inputs["Color"])
    nt.links.new(sep.outputs["Green"], b.inputs["Roughness"])
    nt.links.new(sep.outputs["Blue"], b.inputs["Metallic"])
    nm = img(paths["Normal"], True, -900, -350)
    nmap = nt.nodes.new("ShaderNodeNormalMap")
    nmap.location = (-600, -350)
    nt.links.new(nm.outputs["Color"], nmap.inputs["Color"])
    nt.links.new(nmap.outputs["Normal"], b.inputs["Normal"])
    try:
        m.surface_render_method = "DITHERED"
    except AttributeError:
        pass
    return m


# ----------------------------------------------------------------------------- mesh helpers
def add_face(bm, uvl, verts, uvs, hint):
    n = V((0, 0, 0))
    k = len(verts)
    for i in range(k):
        a, b = verts[i].co, verts[(i + 1) % k].co
        n.x += (a.y - b.y) * (a.z + b.z)
        n.y += (a.z - b.z) * (a.x + b.x)
        n.z += (a.x - b.x) * (a.y + b.y)
    if n.dot(hint) < 0:
        verts, uvs = verts[::-1], uvs[::-1]
    f = bm.faces.new(verts)
    for lp, uv in zip(f.loops, uvs):
        lp[uvl].uv = uv
    f.smooth = True
    return f


def grid(bm, uvl, P, UV, wrap, hint_fn):
    """P rows (along path) of n points; UV rows of n+1 (wrap) or n entries."""
    rows = [[bm.verts.new(p) for p in row] for row in P]
    n = len(P[0])
    for i in range(len(P) - 1):
        for j in range(n if wrap else n - 1):
            j1 = (j + 1) % n
            vs = [rows[i][j], rows[i][j1], rows[i + 1][j1], rows[i + 1][j]]
            us = [UV[i][j], UV[i][j + 1], UV[i + 1][j + 1], UV[i + 1][j]]
            c = sum((v.co for v in vs), V()) / 4
            add_face(bm, uvl, vs, us, hint_fn(c))
    return rows


def lerp(a, b, t):
    return a + (b - a) * t


def arclen_u(pts, u0, u1, closed):
    seq = list(pts) + ([pts[0]] if closed else [])
    d = [0.0]
    for a, b in zip(seq[:-1], seq[1:]):
        d.append(d[-1] + math.dist(a, b))
    return [lerp(u0, u1, s / d[-1]) for s in d]


# ----------------------------------------------------------------------------- model
def build(mat):
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    vlen = lambda t: lerp(0.01, 0.49, t)          # cell v range (wood/snow cells, v 0..0.5)

    # posts: 8 sides, z 0..1.25, r 0.065 -> 0.060, open ends (bottom in the drift, top inside the cap)
    for k, s in enumerate((-1, 1)):
        cx = 2.0 * s
        n = 8
        P, UV = [], []
        for z, r in ((0.0, 0.065), (1.25, 0.060)):
            P.append([V((cx + r * math.cos(TAU * (j + 0.5) / n), r * math.sin(TAU * (j + 0.5) / n), z)) for j in range(n)])
        u0 = 0.26 + 0.12 * k
        for z in (0.0, 1.25):
            UV.append([(lerp(u0, u0 + 0.10, j / n), vlen(z / 1.25)) for j in range(n + 1)])
        grid(bm, uvl, P, UV, True, lambda c, cx=cx: V((c.x - cx, c.y, 0)))

    # snow caps: 8 segments, base ring r 0.105 at z 1.23, one mid ring, apex 1.35, flat bottom
    for k, s in enumerate((-1, 1)):
        cx = 2.0 * s
        n, z0, R, H = 8, 1.23, 0.105, 0.12
        ph = 0.78
        r0 = [V((cx + R * math.cos(TAU * j / n), R * math.sin(TAU * j / n), z0)) for j in range(n)]
        r1 = [V((cx + R * math.cos(ph) * math.cos(TAU * j / n), R * math.cos(ph) * math.sin(TAU * j / n), z0 + H * math.sin(ph)))
              for j in range(n)]
        A = bm.verts.new(V((cx, 0, z0 + H)))
        v0 = [bm.verts.new(p) for p in r0]
        v1 = [bm.verts.new(p) for p in r1]
        ua = 0.82 + 0.09 * k
        tuv = lambda p, ua=ua, cx=cx, vb=0.20: (ua + 0.04 + 0.04 * (p.x - cx) / R, vb + 0.04 + 0.04 * p.y / R)
        hint = lambda c, cx=cx: V((c.x - cx, c.y, c.z - 1.20))
        for j in range(n):
            j1 = (j + 1) % n
            q = [v0[j], v0[j1], v1[j1], v1[j]]
            add_face(bm, uvl, q, [tuv(v.co) for v in q], hint(sum((v.co for v in q), V()) / 4))
            t = [v1[j], v1[j1], A]
            add_face(bm, uvl, t, [tuv(v.co) for v in t], hint(sum((v.co for v in t), V()) / 3))
        buv = lambda p, ua=ua, cx=cx: (ua + 0.04 + 0.04 * (p.x - cx) / R, 0.34 + 0.04 * p.y / R)
        add_face(bm, uvl, v0, [buv(v.co) for v in v0], V((0, 0, -1)))

    # rails: chamfered 8-sided tubes, y +-0.02, ends inside the posts at x = +-2.0
    c_ = 0.008
    for k, (z0, z1) in enumerate(((0.32, 0.38), (0.98, 1.04))):
        prof = [(0.02, z0 + c_), (0.02, z1 - c_), (0.02 - c_, z1), (-0.02 + c_, z1),
                (-0.02, z1 - c_), (-0.02, z0 + c_), (-0.02 + c_, z0), (0.02 - c_, z0)]
        us = arclen_u(prof, 0.01 + 0.12 * k, 0.11 + 0.12 * k, True)
        P = [[V((x, y, z)) for y, z in prof] for x in (-2.0, 2.0)]
        UV = [[(u, vlen((x + 2) / 4)) for u in us] for x in (-2.0, 2.0)]
        zc = (z0 + z1) / 2
        grid(bm, uvl, P, UV, True, lambda c, zc=zc: V((0, c.y, c.z - zc)))

    # picket slab: closed thin box carrying the picket texture (front +Y, back -Y)
    xs, ys, zs = (-SLAB_X, SLAB_X), (SLAB_Y0, SLAB_Y1), (SLAB_Z0, SLAB_Z1)
    vv = {(i, j, k): bm.verts.new(V((xs[i], ys[j], zs[k]))) for i in (0, 1) for j in (0, 1) for k in (0, 1)}
    uf = lambda x: (x + 2.0) * NPK / PK_PER_TILE / 4.0        # 0..6 (u repeats; strip spans full width)

    def vz(r0, z):
        return (r0 + PAD + (z - SLAB_Z0) / (SLAB_Z1 - SLAB_Z0) * INNER) / N
    q = lambda keys: [vv[kk] for kk in keys]
    for j, r0, hint in ((1, FRONT0, V((0, 1, 0))), (0, BACK0, V((0, -1, 0)))):
        keys = [(0, j, 0), (1, j, 0), (1, j, 1), (0, j, 1)]
        add_face(bm, uvl, q(keys), [(uf(xs[i]), vz(r0, zs[k])) for i, _, k in keys], hint)
    ty = lambda y, a, b: lerp(a, b, (y - SLAB_Y0) / (SLAB_Y1 - SLAB_Y0))
    keys = [(0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)]          # top: transparent padding rows
    add_face(bm, uvl, q(keys), [(uf(xs[i]), ty(ys[j], 509.5 / N, 511.0 / N)) for i, j, _ in keys], V((0, 0, 1)))
    keys = [(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0)]          # bottom: picket-bottom padding rows
    add_face(bm, uvl, q(keys), [(uf(xs[i]), ty(ys[j], 384.5 / N, 386.5 / N)) for i, j, _ in keys], V((0, 0, -1)))
    for i, hint in ((0, V((-1, 0, 0))), (1, V((1, 0, 0)))):     # ends: a gap column (transparent)
        keys = [(i, 0, 0), (i, 1, 0), (i, 1, 1), (i, 0, 1)]
        add_face(bm, uvl, q(keys), [(ty(ys[j], 0.002, 0.012), vz(FRONT0, zs[k])) for _, j, k in keys], hint)

    # snow drift: same profile and end shape as SM_Fence, 7 rings, no hidden bottom
    K, w, t = 6, 0.80, 0.24
    prof = [((w / 2) * math.copysign(abs(math.cos(math.pi * k / K)) ** (2 / 2.6), math.cos(math.pi * k / K)) + 0.02,
             t * abs(math.sin(math.pi * k / K)) ** (2 / 2.6)) for k in range(K + 1)]
    us = arclen_u(prof, 0.51, 0.80, False)
    P, UV = [], []
    for i in range(7):
        x = -2.0 + 4.0 * i / 6
        f = 1.0 + 0.10 * math.sin(math.pi * x) + 0.05 * math.sin(1.5 * math.pi * x)
        P.append([V((x, a, f * b)) for a, b in prof])
        UV.append([(u, vlen((x + 2) / 4)) for u in us])
    rows = grid(bm, uvl, P, UV, False, lambda c: V((0, c.y - 0.02, c.z + 0.05)))
    for k, (row, hint) in enumerate(((rows[0], V((-1, 0, 0))), (rows[-1], V((1, 0, 0))))):
        vb = 0.01 + 0.09 * k
        cu = [(0.82 + 0.17 * (v.co.y + 0.38) / 0.80, vb + 0.08 * v.co.z / 0.30) for v in row]
        add_face(bm, uvl, list(row), cu, hint)

    # n-gon caps -> triangles; sharp edges above 60 deg (bevel-like flat faces via weighted normals)
    ng = [f for f in bm.faces if len(f.verts) > 4]
    bmesh.ops.triangulate(bm, faces=ng, quad_method="BEAUTY", ngon_method="BEAUTY")
    bm.normal_update()
    lim = math.radians(60)
    for e in bm.edges:
        if len(e.link_faces) == 2 and e.calc_face_angle(0.0) > lim:
            e.smooth = False
    me = bpy.data.meshes.new(NAME)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    ob = bpy.data.objects.new(NAME, me)
    bpy.context.scene.collection.objects.link(ob)
    md = ob.modifiers.new("WeightedNormal", "WEIGHTED_NORMAL")
    md.mode = "FACE_AREA"
    md.weight = 50
    md.keep_sharp = True
    return ob


def main():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete()
    paths = make_textures()
    mat = material(paths)
    ob = build(mat)
    bpy.context.view_layer.update()
    sys.path.insert(0, QA_DIR)
    import qa_check
    qa = qa_check.run(objects=[ob.name], profile="game")
    tris = sum(len(p.vertices) - 2 for p in ob.data.polygons)
    lo = [min(v.co[i] for v in ob.data.vertices) for i in range(3)]
    hi = [max(v.co[i] for v in ob.data.vertices) for i in range(3)]
    rep = dict(tris=tris, qa_pass=qa["pass"], qa_errors=qa["errors"], qa_warnings=qa["warnings"],
               bounds_blender=[[round(a, 4) for a in lo], [round(b, 4) for b in hi]],
               qa_detail={k: qa.get(k) for k in ("zfighting", "floating", "enclosed", "back_to_back", "ground_z")},
               qa_object=qa["objects"].get(ob.name))
    print("MODEL", json.dumps(rep, default=str))
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.export_scene.gltf(
        filepath=os.path.join(OUT, NAME + ".glb"), export_format="GLB", use_selection=True,
        export_yup=True, export_apply=True, export_cameras=False, export_lights=False,
        export_image_format="AUTO", export_materials="EXPORT",
        export_draco_mesh_compression_enable=False, export_animations=False,
        export_extras=False, export_tangents=False)
    with open(REPORT, "w") as f:
        json.dump(rep, f, indent=1, default=str)
    print("BUILD_DONE", REPORT)


main()
