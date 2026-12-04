"""Summer lake lane D: SM_Grandstand, a 12 m tiling module of 3 bleacher steps for a seated crowd (headless).
blender -b --factory-startup -P gs_build.py -- <outdir>
glTF frame used below: x across (module spans exactly -6..+6), y up, z depth. The steps rise toward +z,
so the crowd faces -z (toward the lake). Origin = front centre on the ground. Blender (x, y, z) = glTF (x, -z, y).
One material: a procedural trim sheet (bands tile along u) painted in numpy, 512 JPEG base colour + normal."""
import bpy, bmesh, sys, os, math, json, random
import numpy as np
from mathutils import Vector, Matrix
from mathutils.geometry import tessellate_polygon

OUT = sys.argv[sys.argv.index("--") + 1]
NAME = "SM_Grandstand"; HALF = 6.0; TEX = 512
log = {"name": NAME}
bpy.ops.wm.read_factory_settings(use_empty=True)

def G(x, y, z): return Vector((x, -z, y))   # glTF -> Blender

# ------------------------------------------------ trim-sheet bands (v ranges) and metres per u tile
PAD = 6 / TEX
BANDS = {  # name: (v_lo, v_hi, metres per u = 1)
    "seat":  (0.00, 0.16, 3.0),
    "deck":  (0.18, 0.40, 3.0),
    "riser": (0.42, 0.54, 3.0),
    "paint": (0.56, 0.66, 3.0),
    "awn":   (0.68, 0.84, 2.0),
    "base":  (0.86, 1.00, 3.0),
}
def V(band, t):
    lo, hi, _ = BANDS[band]; return lo + PAD + (hi - lo - 2 * PAD) * min(max(t, 0.0), 1.0)
def U(band, x): return x / BANDS[band][2]

bm = bmesh.new()
uvl = bm.loops.layers.uv.new("UVMap")
def face(vs, uvs):
    f = bm.faces.new(vs)
    for l, uv in zip(f.loops, uvs): l[uvl].uv = uv
    return f
def cap(vs, uv_fn):
    """end cap; ngons are split with scanfill (bmesh triangulate folds these long concave profiles)"""
    tri = [vs] if len(vs) <= 4 else [[vs[i] for i in t] for t in tessellate_polygon([[v.co.copy() for v in vs]])]
    for t in tri:
        f = bm.faces.new(t)
        for l in f.loops: l[uvl].uv = uv_fn(l.vert.co)

def fillet(P, tags, i, r, n):
    """replace 90-degree corner P[i] with an n-segment arc; returns points and edge tags"""
    p0, p1, p2 = Vector(P[i - 1]), Vector(P[i]), Vector(P[(i + 1) % len(P)])
    d1 = (p1 - p0).normalized(); d2 = (p2 - p1).normalized()
    c = p1 - d1 * r + d2 * r
    pts = [c + r * (math.cos(th) * (-d2) + math.sin(th) * d1) for th in (k * math.pi / 2 / n for k in range(n + 1))]
    return [tuple(p) for p in pts], [tags[i - 1]] * n + [tags[i]]
def build_profile(P, tags, radii, n=3):
    """P: closed (z, y) polygon; tags[i]: band of edge P[i]->P[i+1]; radii[i]: fillet radius at P[i] (0 = sharp)"""
    out, ot = [], []
    for i in range(len(P)):
        if radii[i] > 0:
            pts, tg = fillet(P, tags, i, radii[i], n); out += pts; ot += tg
        else:
            out.append(P[i]); ot.append(tags[i])
    return out, ot
def sweep_x(prof, tags, x0, x1, tvals=None, cap_band="base", skip=()):
    """sweep a closed (z, y) profile along x from x0 to x1, caps at both ends"""
    A = [bm.verts.new(G(x0, y, z)) for z, y in prof]; B = [bm.verts.new(G(x1, y, z)) for z, y in prof]
    n = len(prof)
    # per-edge v param: cumulative length inside runs of the same band (so planks/grooves read across a tread)
    for i in range(n):
        j = (i + 1) % n; band = tags[i]
        if i in skip: continue  # hidden face (e.g. the bottom resting on the ground)
        if tvals: t0, t1 = tvals[i]
        else: t0, t1 = 0.5, 0.5
        face((A[i], B[i], B[j], A[j]), [(U(band, x0), V(band, t0)), (U(band, x1), V(band, t0)), (U(band, x1), V(band, t1)), (U(band, x0), V(band, t1))])
    cu = lambda co: (U(cap_band, -co.y), V(cap_band, 0.5))
    cap(A[::-1], cu); cap(B, cu)
T0 = {"base": 0.42}
def run_t(prof, tags, band_len):
    """v params per edge: distance along the profile within each band run, divided by band_len[band]"""
    n = len(prof); tv = []; acc = 0.0
    for i in range(n):
        j = (i + 1) % n
        if i > 0 and tags[i] != tags[i - 1]: acc = 0.0
        L = (Vector(prof[j]) - Vector(prof[i])).length; bl = band_len.get(tags[i])
        o = T0.get(tags[i], 0.0)  # start offset inside the band (keeps grazing-angle mips off the neighbour band)
        if bl: tv.append((o + acc / bl, o + (acc + L) / bl)); acc += L
        else: tv.append((0.5, 0.5))
    return tv
def tube_x(zc, yc, r, x0, x1, seg, band="paint"):
    prof = [(zc + r * math.cos(2 * math.pi * k / seg), yc + r * math.sin(2 * math.pi * k / seg)) for k in range(seg)]
    tv = [(k / seg, (k + 1) / seg) for k in range(seg)]
    sweep_x(prof, [band] * seg, x0, x1, tv, cap_band=band)
def post(x, z, y0, y1, r, seg, band="paint", top_cap=True):
    A = [bm.verts.new(G(x + r * math.cos(2 * math.pi * k / seg), y0, z + r * math.sin(2 * math.pi * k / seg))) for k in range(seg)]
    B = [bm.verts.new(G(x + r * math.cos(2 * math.pi * k / seg), y1, z + r * math.sin(2 * math.pi * k / seg))) for k in range(seg)]
    for k in range(seg):
        j = (k + 1) % seg
        face((A[k], A[j], B[j], B[k]), [(k / seg * 0.3, V(band, 0.2)), ((k + 1) / seg * 0.3, V(band, 0.2)), ((k + 1) / seg * 0.3, V(band, 0.8)), (k / seg * 0.3, V(band, 0.8))])
    cu = lambda co: (0.1, V(band, 0.5))
    if top_cap:  # small dome
        tip = bm.verts.new(G(x, y1 + r * 0.6, z))
        for k in range(seg):
            j = (k + 1) % seg; face((B[k], B[j], tip), [(0.1, V(band, 0.5))] * 3)
    else:
        cap(B, cu)

# ------------------------------------------------ 1. step body with the seat planks built into the profile
# per step k: riser up to t-0.02, 3 cm seat lip forward, seat top (6 cm proud, 0.39 deep), down to the tread
STEP_H = [0.05, 0.45, 0.90, 1.35]; FRONT = [0.0, 0.6, 1.4, 2.2]; BACK = 3.0
P = [(0, 0), (0, 0.05)]; tags = ["base", "base"]; radii = [0, 0.02]
ROWS = []
for k in (1, 2, 3):
    f, t = FRONT[k], STEP_H[k]
    P += [(f, STEP_H[k - 1]), (f, t - 0.02), (f - 0.03, t - 0.02), (f - 0.03, t + 0.06), (f + 0.36, t + 0.06), (f + 0.36, t)]
    tags += ["riser", "seat", "seat", "seat", "seat", "deck"]
    radii += [0.03 if k > 1 else 0.03, 0, 0.01, 0.025, 0.025, 0.012]
    ROWS.append((0.0, round(t + 0.06, 3), round(f + 0.20, 3)))
P += [(BACK, 1.35), (BACK, 0)]; tags += ["base", "base"]; radii += [0.04, 0]
prof, ptags = build_profile(P, tags, radii)
bottom = [i for i, (a, b) in enumerate(zip(prof, prof[1:] + prof[:1])) if abs(a[1]) < 1e-6 and abs(b[1]) < 1e-6]
sweep_x(prof, ptags, -HALF, HALF, run_t(prof, ptags, {"deck": 0.8, "riser": 0.45, "seat": 0.55, "base": 40.0}), skip=bottom)

# ------------------------------------------------ 3. railings: front (on the walkway) and back (on step 3)
POSTS_X = [-5, -3, -1, 1, 3, 5]
for zc, yb, ytop, ymid in ((0.30, 0.05, 1.05, 0.58), (2.88, 1.35, 2.30, 1.85)):
    tube_x(zc, ytop, 0.035, -HALF, HALF, 12)
    tube_x(zc, ymid, 0.022, -HALF, HALF, 10)
    for x in POSTS_X: post(x, zc, yb - 0.01, ytop, 0.03, 10, top_cap=False)

# ------------------------------------------------ 4. awning: two posts, curved striped canopy, beams, scalloped valance
def canopy_pt(s):  # s 0 = back, 1 = front ; quadratic curve (z, y)
    p0, p1, p2 = Vector((3.30, 4.05)), Vector((1.80, 4.05)), Vector((0.30, 3.45))
    return (1 - s) ** 2 * p0 + 2 * (1 - s) * s * p1 + s * s * p2
NS = 10; TH = 0.05
top = [canopy_pt(i / NS) for i in range(NS + 1)]
bot = [Vector((p.x, p.y - TH)) for p in top]
cprof = [tuple(p) for p in top] + [tuple(p) for p in reversed(bot)]
ctags = ["awn"] * len(cprof)
sweep_x(cprof, ctags, -HALF, HALF, [((i % (NS + 1)) / NS, ((i % (NS + 1)) + 1) / NS) for i in range(len(cprof))], cap_band="awn")
# beams under the canopy at x = +-3 (rounded 8-gon section swept along the canopy curve)
def beam_along(x, pts, w, h):
    rings = []
    for i, p in enumerate(pts):
        q = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]; tng = Vector((q.x, q.y)).normalized()
        nrm = Vector((-tng.y, tng.x))
        if nrm.y > 0: nrm = -nrm   # points down, away from the canopy
        c = p + nrm * (h / 2 - 0.01)
        ring = []
        for k in range(8):
            a = 2 * math.pi * (k + 0.5) / 8
            ox, oy = (w / 2) * math.cos(a) / math.cos(math.pi / 8), (h / 2) * math.sin(a) / math.cos(math.pi / 8)
            zz, yy = c.x + nrm.x * oy, c.y + nrm.y * oy
            ring.append(bm.verts.new(G(x + ox, yy, zz)))
        rings.append(ring)
    for a_, b_ in zip(rings, rings[1:]):
        for k in range(8):
            j = (k + 1) % 8
            face((a_[k], a_[j], b_[j], b_[k]), [(k / 8 * 0.3, V("paint", 0.3)), ((k + 1) / 8 * 0.3, V("paint", 0.3)), ((k + 1) / 8 * 0.3, V("paint", 0.7)), (k / 8 * 0.3, V("paint", 0.7))])
    cu = lambda co: (0.1, V("paint", 0.5))
    cap(rings[0][::-1], cu); cap(rings[-1], cu)
PZ = 3.05
for x in (-3.0, 3.0):
    y_under = canopy_pt(0.0).y - TH
    post(x, PZ, 0.0, y_under - 0.02, 0.085, 16, top_cap=False)
    beam_along(x, [Vector((q.x, q.y - TH)) for q in (canopy_pt(0.015 + 0.885 * i / (NS - 1)) for i in range(NS))], 0.10, 0.12)
# scalloped valance hanging under the canopy front (1 m scallops = stripe width), 2 cm thick
ZV = 0.36; NSC = 12; SUB = 4
def under_y(z):
    lo, hi = 0.0, 1.0
    for _ in range(40):
        m = (lo + hi) / 2
        if canopy_pt(m).x > z: lo = m
        else: hi = m
    return canopy_pt(lo).y - TH
YT, YT2 = under_y(ZV), under_y(ZV + 0.02)
xs = [-HALF + (i / SUB) for i in range(NSC * SUB + 1)]
yb = [YT - 0.22 - 0.10 * math.sin(math.pi * ((i % SUB) / SUB)) if (i % SUB) else YT - 0.22 for i in range(len(xs))]
F_t = [bm.verts.new(G(x, YT, ZV)) for x in xs]; F_b = [bm.verts.new(G(x, y, ZV)) for x, y in zip(xs, yb)]
B_t = [bm.verts.new(G(x, YT2, ZV + 0.02)) for x in xs]; B_b = [bm.verts.new(G(x, y, ZV + 0.02)) for x, y in zip(xs, yb)]
for i in range(len(xs) - 1):
    ua, ub = U("awn", xs[i]), U("awn", xs[i + 1])
    face((F_t[i], F_t[i + 1], F_b[i + 1], F_b[i]), [(ua, V("awn", 0.9)), (ub, V("awn", 0.9)), (ub, V("awn", 1.0)), (ua, V("awn", 1.0))])
    face((B_t[i + 1], B_t[i], B_b[i], B_b[i + 1]), [(ub, V("awn", 0.9)), (ua, V("awn", 0.9)), (ua, V("awn", 1.0)), (ub, V("awn", 1.0))])
    face((F_b[i], F_b[i + 1], B_b[i + 1], B_b[i]), [(ua, V("awn", 1.0)), (ub, V("awn", 1.0)), (ub, V("awn", 1.0)), (ua, V("awn", 1.0))])
for e in (0, -1):
    face((F_t[e], F_b[e], B_b[e], B_t[e]), [(0.0, V("awn", 0.95))] * 4)

# ------------------------------------------------ mesh, normals, shading
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
bm.normal_update()
# ------------------------------------------------ zero-area UV faces (caps, ends): planar projection inside their band
def uv_area(f):
    uv = [l[uvl].uv for l in f.loops]; a = 0.0
    for i in range(1, len(uv) - 1):
        a += abs((uv[i] - uv[0]).cross(uv[i + 1] - uv[0])) / 2
    return a
nfix = 0
for f in bm.faces:
    if uv_area(f) > 1e-7: continue
    vm = sum(l[uvl].uv.y for l in f.loops) / len(f.loops)
    band = min(BANDS, key=lambda b: 0 if BANDS[b][0] <= vm <= BANDS[b][1] else min(abs(vm - BANDS[b][0]), abs(vm - BANDS[b][1])))
    n = f.normal if f.normal.length > 0.5 else Vector((0, 0, 1))
    ax = n.orthogonal().normalized(); ay = n.cross(ax)
    pa = [ax.dot(v.co) for v in f.verts]; pb = [ay.dot(v.co) for v in f.verts]
    bm_, ext = sum(pb) / len(pb), max(max(pb) - min(pb), 1e-3)
    for l in f.loops:
        l[uvl].uv = (U(band, ax.dot(l.vert.co)), V(band, 0.5 + 0.8 * (ay.dot(l.vert.co) - bm_) / (2 * ext)))
    nfix += 1
log["uv_fixed_faces"] = nfix

me = bpy.data.meshes.new(NAME); bm.to_mesh(me); bm.free()
ob = bpy.data.objects.new(NAME, me); bpy.context.scene.collection.objects.link(ob)
me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(40))
bpy.context.view_layer.objects.active = ob; ob.select_set(True)
wn = ob.modifiers.new("wn", "WEIGHTED_NORMAL"); wn.mode = "FACE_AREA"; wn.keep_sharp = True; wn.weight = 100
bpy.ops.object.modifier_apply(modifier="wn")
me.calc_loop_triangles(); log["tris"] = len(me.loop_triangles)

# ------------------------------------------------ trim sheet (numpy): base colour (sRGB) + tangent normal from a height field
rng = np.random.default_rng(4)
H = W = TEX
u = (np.arange(W) + 0.5) / W; v = (np.arange(H) + 0.5) / H
UU, VV = np.meshgrid(u, v)          # row 0 = v 0 (Blender image bottom)
col = np.zeros((H, W, 3)); hgt = np.zeros((H, W))
def per_noise(n_terms=6, kmax=24, amp=1.0, vscale=40.0, seed=0):
    """noise periodic in u (integer frequencies), free in v"""
    r = np.random.default_rng(seed); out = np.zeros((H, W))
    for _ in range(n_terms):
        k = r.integers(1, kmax); kv = r.uniform(0.5, vscale); ph = r.uniform(0, 6.28, 2)
        out += np.sin(2 * np.pi * k * UU + ph[0]) * np.sin(kv * VV * 6.28 + ph[1])
    return amp * out / n_terms
def band_rows(name, pad=True):
    lo, hi, _ = BANDS[name]
    a = int(round(lo * H)); b = int(round(hi * H)); return a, b
def lerp(c0, c1, t): return np.asarray(c0) + (np.asarray(c1) - np.asarray(c0)) * t[..., None]
def fill(name, rgb, h=None):
    a, b = band_rows(name); col[a:b] = rgb[a:b]
    if h is not None: hgt[a:b] = h[a:b]
def tparam(name):
    lo, hi, _ = BANDS[name]; return np.clip((VV - lo - PAD) / (hi - lo - 2 * PAD), 0, 1)
grain = per_noise(8, 40, 1.0, 60, 1)
# seat planks: honey wood, grain along u, rounded darker edges
t = tparam("seat"); g = 0.5 + 0.5 * grain
c = lerp((0.78, 0.53, 0.29), (0.88, 0.66, 0.38), g)
c *= (1 - 0.18 * (np.abs(t - 0.5) * 2) ** 6)[..., None]
fill("seat", c, 0.15 * grain)
# deck: 5 planks per 0.8 m tread (t 0..1 = one tread depth), tone per plank, butt joints along u
t = tparam("deck"); plank = np.floor(t * 5).astype(int); fr = t * 5 - plank
tone = rng.uniform(-0.06, 0.06, 6)[np.clip(plank, 0, 5)]
c = lerp((0.62, 0.43, 0.25), (0.74, 0.54, 0.33), 0.5 + 0.5 * grain) + tone[..., None]
gap = (fr < 0.06) | (fr > 0.94)
butt_u = rng.uniform(0, 1, 6)[np.clip(plank, 0, 5)]
butt = np.abs(((UU - butt_u + 0.5) % 1.0) - 0.5) < 0.0035
c[gap | butt] *= 0.45
h = 0.12 * grain; h[gap | butt] = -1.0
fill("deck", c, h)
# risers: friendly lake teal paint
n_ = per_noise(5, 12, 1.0, 8, 2)
fill("riser", lerp((0.22, 0.58, 0.68), (0.27, 0.65, 0.74), 0.5 + 0.5 * n_), 0.03 * n_)
# painted metal (rails, posts, beams): warm off-white
fill("paint", lerp((0.86, 0.85, 0.80), (0.92, 0.91, 0.86), 0.5 + 0.5 * per_noise(4, 8, 1.0, 6, 3)))
# awning: coral / cream stripes, 2 m per u (1 m stripes), soft edges, a faint weave
s = 0.5 + 0.5 * np.tanh(np.sin(2 * np.pi * UU) * 25)
weave = 0.03 * np.sin(2 * np.pi * 180 * UU) * np.sin(2 * np.pi * 220 * VV)
fill("awn", lerp((0.97, 0.91, 0.78), (0.93, 0.42, 0.32), s) + weave[..., None], 0.08 * weave / 0.03)
# base (walkway, back, ends): soft blue-grey boards, 15 boards per 3 m
bb = np.abs(((UU * 15) % 1.0) - 0.5) > 0.47
c = lerp((0.47, 0.56, 0.62), (0.52, 0.61, 0.67), 0.5 + 0.5 * per_noise(5, 15, 1.0, 10, 5)); c[bb] *= 0.75
h = np.zeros((H, W)); h[bb] = -0.6
fill("base", c, h)
# fill pad rows between bands with the nearest band row
filled = np.zeros(H, bool)
for nme in BANDS:
    a, b = band_rows(nme); filled[a:b] = True
for r_ in range(H):
    if not filled[r_]:
        near = min((abs(r_ - k), k) for k in range(H) if filled[k])[1]
        col[r_] = col[near]; hgt[r_] = hgt[near]
col = np.clip(col, 0.02, 0.98)
# normal map (OpenGL, +v up): wrap in u
dx = (np.roll(hgt, -1, 1) - np.roll(hgt, 1, 1)) * 0.5; dy = np.zeros_like(hgt); dy[1:-1] = (hgt[2:] - hgt[:-2]) * 0.5
S = 2.0
nrm = np.stack([-dx * S, -dy * S, np.ones_like(hgt)], -1); nrm /= np.linalg.norm(nrm, axis=-1, keepdims=True)
def mkimg(name, arr, data=False):
    im = bpy.data.images.new(name, W, H, alpha=False, is_data=data)
    px = np.concatenate([arr, np.ones((H, W, 1))], -1).astype(np.float32)
    im.pixels.foreach_set(px.ravel()); im.update(); im.pack(); return im
ibc = mkimg("T_%s_BC" % NAME, col); inr = mkimg("T_%s_N" % NAME, nrm * 0.5 + 0.5, True)

mat = bpy.data.materials.new("M_" + NAME); mat.use_nodes = True
nt = mat.node_tree; bsdf = nt.nodes["Principled BSDF"]
bsdf.inputs["Roughness"].default_value = 0.6; bsdf.inputs["Metallic"].default_value = 0.0
tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = ibc; nt.links.new(tx.outputs["Color"], bsdf.inputs["Base Color"])
tn = nt.nodes.new("ShaderNodeTexImage"); tn.image = inr
nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = 0.8
nt.links.new(tn.outputs["Color"], nm.inputs["Color"]); nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
me.materials.append(mat)

# ------------------------------------------------ Row empties (root level, seat line of each step, x 0)
rows = []
for i, (x, y, z) in enumerate(ROWS, 1):
    e = bpy.data.objects.new("Row_%d" % i, None); e.empty_display_size = 0.3; e.location = G(x, y, z)
    bpy.context.scene.collection.objects.link(e); rows.append(e)
log["rows_gltf"] = {"Row_%d" % i: r for i, r in enumerate(ROWS, 1)}
co = np.array([v.co[:] for v in me.vertices])
log["bounds_gltf"] = dict(x=[round(co[:, 0].min(), 4), round(co[:, 0].max(), 4)], y=[round(co[:, 2].min(), 4), round(co[:, 2].max(), 4)],
                          z=[round(-co[:, 1].max(), 4), round(-co[:, 1].min(), 4)])

os.makedirs(OUT, exist_ok=True)
p = os.path.join(OUT, NAME + ".glb")
for o in bpy.data.objects: o.select_set(True)
bpy.ops.export_scene.gltf(filepath=p, export_format="GLB", use_selection=True, export_apply=True, export_yup=True,
                          export_image_format="JPEG", export_jpeg_quality=85, export_draco_mesh_compression_enable=False,
                          export_cameras=False, export_lights=False, export_materials="EXPORT", export_texcoords=True,
                          export_normals=True, export_tangents=False)
log["bytes"] = os.path.getsize(p)
print("LOG", json.dumps(log))
