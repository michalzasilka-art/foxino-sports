"""Summer lake lane B: add a far LOD2 (<= 40 tris) to SM_Tree_Leafy.glb and SM_Tree_PineSummer.glb.
blender -b --factory-startup -P tree_lod2.py -- <in_dir> <out_dir>
The GLB is PATCHED, not re-exported: the original JSON entries and BIN bytes stay as they are; the LOD2
vertex data is appended to the BIN chunk and one bufferView/accessor set, one mesh and one root node
"<Name>_LOD2" are added. LOD2 uses the existing material 0 (no new material or texture): every LOD2
triangle gets a tiny UV triangle on a flat-coloured texel patch of the baked base colour map that matches
the average LOD0 colour of the region it stands for.
All geometry is built directly in glTF axes (+Y up), origin = trunk base centre, base at y 0."""
import bpy, sys, os, json, struct, math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

argv = sys.argv[sys.argv.index("--") + 1:]
IN, OUT = argv[0], argv[1]
TMP = argv[2] if len(argv) > 2 else OUT
os.makedirs(OUT, exist_ok=True)
TAU = 2 * math.pi
LOG = {}

# ------------------------------------------------------------------ GLB io
def read_glb(p):
    b = open(p, "rb").read()
    magic, ver, total = struct.unpack("<III", b[:12])
    jl, jt = struct.unpack("<II", b[12:20]); js = json.loads(b[20:20 + jl])
    o = 20 + jl; bl, bt = struct.unpack("<II", b[o:o + 8]); binc = b[o + 8:o + 8 + bl]
    return js, binc
CT = {5126: np.float32, 5123: np.uint16, 5125: np.uint32}
NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}
def acc(js, binc, i):
    a = js["accessors"][i]; bv = js["bufferViews"][a["bufferView"]]
    assert "byteStride" not in bv
    off = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    n = a["count"] * NC[a["type"]]
    return np.frombuffer(binc, CT[a["componentType"]], n, off).reshape(a["count"], NC[a["type"]]).squeeze()
def mesh_arrays(js, binc, mi):
    pr = js["meshes"][mi]["primitives"][0]
    return (acc(js, binc, pr["attributes"]["POSITION"]).astype(np.float64),
            acc(js, binc, pr["attributes"]["TEXCOORD_0"]).astype(np.float64),
            acc(js, binc, pr["indices"]).reshape(-1, 3).astype(np.int64))

def write_glb(p, js, binc):
    jb = json.dumps(js, separators=(",", ":")).encode()
    jb += b" " * (-len(jb) % 4)
    binc = binc + b"\0" * (-len(binc) % 4)
    total = 12 + 8 + len(jb) + 8 + len(binc)
    with open(p, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, total))
        f.write(struct.pack("<II", len(jb), 0x4E4F534A)); f.write(jb)
        f.write(struct.pack("<II", len(binc), 0x004E4942)); f.write(binc)

def base_colour_pixels(js, binc, name):
    ti = js["materials"][0]["pbrMetallicRoughness"]["baseColorTexture"]["index"]
    im = js["images"][js["textures"][ti]["source"]]; bv = js["bufferViews"][im["bufferView"]]
    jp = os.path.join(TMP, name + "_bc.jpg")
    open(jp, "wb").write(binc[bv.get("byteOffset", 0):bv.get("byteOffset", 0) + bv["byteLength"]])
    img = bpy.data.images.load(jp); W, H = img.size
    px = np.array(img.pixels[:], dtype=np.float32).reshape(H, W, 4)[:, :, :3]
    bpy.data.images.remove(img); os.remove(jp)
    return px[::-1].copy()  # row 0 = glTF v 0 (top of the image)

# ------------------------------------------------------------------ shape building (glTF axes, y up)
class Part:
    def __init__(s, name, kind, centre):
        s.name, s.kind, s.c = name, kind, np.array(centre, float)
        s.V, s.F, s.G = [], [], []
        s.g = 0  # smoothing group of the faces being added
        s.apex = set()
    def ring(s, y, r, n, phase, rz=None):
        rz = r if rz is None else rz
        ids = []
        for k in range(n):
            a = phase + TAU * k / n
            s.V.append([s.c[0] + r * math.cos(a), y, s.c[2] + rz * math.sin(a)]); ids.append(len(s.V) - 1)
        return (ids, phase, n)
    def point(s, y, dx=0.0, dz=0.0):
        s.V.append([s.c[0] + dx, y, s.c[2] + dz]); s.apex.add(len(s.V) - 1); return ([len(s.V) - 1], 0.0, 1)
    def band(s, A, B):
        (a, pa, na), (b, pb, nb) = A, B
        if na == 1:
            for k in range(nb): s.F.append([a[0], b[k], b[(k + 1) % nb]])
            return
        if nb == 1:
            for k in range(na): s.F.append([a[k], a[(k + 1) % na], b[0]])
            return
        # start B at the vertex angularly closest to A[0]
        off = min(range(nb), key=lambda k: abs(((pb + TAU * k / nb - pa + math.pi) % TAU) - math.pi))
        pb0 = pa + (((pb + TAU * off / nb - pa + math.pi) % TAU) - math.pi)
        ia = ib = 0
        while ia < na or ib < nb:
            angA = pa + TAU * (ia + 1) / na; angB = pb0 + TAU * (ib + 1) / nb
            a0, a1 = a[ia % na], a[(ia + 1) % na]; b0, b1 = b[(off + ib) % nb], b[(off + ib + 1) % nb]
            if ib >= nb or (ia < na and angA <= angB):
                s.F.append([a0, a1, b0]); ia += 1
            else:
                s.F.append([a0, b1, b0]); ib += 1
    def chain(s, rings, groups=None):
        for k, (A, B) in enumerate(zip(rings, rings[1:])):
            s.g = groups[k] if groups else 0
            n0 = len(s.F); s.band(A, B); s.G += [s.g] * (len(s.F) - n0)
    def inner(s, cen):
        """a point inside the part, used to orient faces outward"""
        if s.kind == "trunk": return np.array([s.c[0], cen[1], s.c[2]])
        return s.c

def orient_and_normals(parts):
    for P in parts:
        V = np.array(P.V)
        F = []
        for f in P.F:
            p = V[f]; n = np.cross(p[1] - p[0], p[2] - p[0])
            if np.dot(n, p.mean(0) - P.inner(p.mean(0))) < 0: f = [f[0], f[2], f[1]]
            F.append(f)
        P.F = F
        # smooth normals per smoothing group (a cone's rim stays a soft but real edge)
        P.N = []
        for f, g in zip(F, P.G):
            N = np.zeros_like(V)
            for f2, g2 in zip(F, P.G):
                if g2 != g: continue
                p = V[f2]; N[f2] += np.cross(p[1] - p[0], p[2] - p[0])  # area weighted
            n = N[f].copy()
            if P.kind == "trunk": n[:, 1] *= 0.3  # round trunk shading, not dark-topped
            if P.kind == "cone":  # apex corner: the face's own rim normals (no dark/light streaks)
                for k in range(3):
                    if f[k] in P.apex:
                        o = [j for j in range(3) if j != k]
                        n[k] = sum(N[f[j]] / np.linalg.norm(N[f[j]]) for j in o)
            P.N.append(n / np.linalg.norm(n, axis=1)[:, None])
        P.Va = V

def fit(parts, lo, hi, top):
    """scale the crown parts horizontally to the LOD0 bounds, crown top to the LOD0 top"""
    crown = [P for P in parts if P.kind != "trunk"]
    V = np.vstack([np.array(P.V) for P in crown])
    l, h = V.min(0), V.max(0)
    for P in crown:
        A = np.array(P.V)
        for ax in (0, 2):
            A[:, ax] = lo[ax] + (A[:, ax] - l[ax]) * (hi[ax] - lo[ax]) / (h[ax] - l[ax])
        A[:, 1] = l[1] + (A[:, 1] - l[1]) * (top - l[1]) / (h[1] - l[1])
        P.V = A.tolist(); P.c = np.array([lo[0] + (P.c[0] - l[0]) * (hi[0] - lo[0]) / (h[0] - l[0]),
                                         l[1] + (P.c[1] - l[1]) * (top - l[1]) / (h[1] - l[1]),
                                         lo[2] + (P.c[2] - l[2]) * (hi[2] - lo[2]) / (h[2] - l[2])])

def trunk(y0, y1, r0, r1, phase=0.3):
    T = Part("trunk", "trunk", (0, 0, 0))
    T.chain([T.ring(y0, r0, 3, phase), T.ring(y1, r1, 3, phase)])
    return T

def build_leafy():
    # one smooth crown shell with 3 lobes: the two lower rings bulge out at 3 lobe angles (cloverleaf from
    # above, a lumpy dome from the side), a ring of 5 rounds the top. 6+12+11+5 = 34 tris + trunk 6.
    M = Part("crown", "lobe", (0.0, 4.6, 0.0))
    def lobed(y, r_big, r_small, phase):
        R = M.ring(y, 1.0, 6, phase)
        for k, vi in enumerate(R[0]):
            r = r_big if k % 2 == 0 else r_small; a = phase + TAU * k / 6
            M.V[vi][0] = M.c[0] + r * math.cos(a); M.V[vi][2] = M.c[2] + r * math.sin(a)
        return R
    M.chain([M.point(2.45), lobed(3.05, 1.95, 1.6, 0.0), lobed(4.45, 2.6, 2.2, 0.0),
             M.ring(5.95, 1.8, 5, 0.3), M.point(7.0, 0.15, -0.1)])
    return [trunk(0.0, 3.4, 0.30, 0.15), M]

def build_pine():
    L = Part("cone_low", "cone", (0, 3.0, 0))
    L.chain([L.point(1.45), L.ring(0.75, 2.0, 8, 0.2), L.point(7.6)], groups=[0, 1])
    Up = Part("cone_up", "cone", (0, 6.0, 0))
    Up.chain([Up.point(4.95), Up.ring(4.2, 1.35, 7, 0.0), Up.point(9.0)], groups=[0, 1])
    return [trunk(0.0, 1.35, 0.22, 0.15), L, Up]

# ------------------------------------------------------------------ colour: target per LOD2 face, texel search
def bilinear(px, uv):
    H, W, _ = px.shape
    x = np.clip(uv[:, 0] * W - 0.5, 0, W - 1.001); y = np.clip(uv[:, 1] * H - 0.5, 0, H - 1.001)
    x0, y0 = x.astype(int), y.astype(int); fx, fy = (x - x0)[:, None], (y - y0)[:, None]
    return (px[y0, x0] * (1 - fx) * (1 - fy) + px[y0, x0 + 1] * fx * (1 - fy)
            + px[y0 + 1, x0] * (1 - fx) * fy + px[y0 + 1, x0 + 1] * fx * fy)

def uv_mask(H, W, uvs_tris):
    m = np.zeros((H, W), bool)
    gx, gy = np.meshgrid(np.arange(W) + 0.5, np.arange(H) + 0.5)
    for t in uvs_tris:
        p = t * [W, H]
        x0, x1 = int(max(0, p[:, 0].min())), int(min(W, p[:, 0].max() + 1))
        y0, y1 = int(max(0, p[:, 1].min())), int(min(H, p[:, 1].max() + 1))
        if x0 >= x1 or y0 >= y1: continue
        X, Y = gx[y0:y1, x0:x1], gy[y0:y1, x0:x1]
        d = [(p[(k + 1) % 3, 0] - p[k, 0]) * (Y - p[k, 1]) - (p[(k + 1) % 3, 1] - p[k, 1]) * (X - p[k, 0]) for k in range(3)]
        m[y0:y1, x0:x1] |= ((d[0] >= 0) & (d[1] >= 0) & (d[2] >= 0)) | ((d[0] <= 0) & (d[1] <= 0) & (d[2] <= 0))
    return m

def erode(m, r):
    o = m.copy()
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            o &= np.roll(np.roll(m, dy, 0), dx, 1)
    return o

def box(a, r):
    s = np.zeros_like(a)
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            s += np.roll(np.roll(a, dy, 0), dx, 1)
    return s / (2 * r + 1) ** 2

def make_lod2(name, build, contrast, gain):
    src = os.path.join(IN, name + ".glb")
    js, binc = read_glb(src)
    P0, UV0, I0 = mesh_arrays(js, binc, 0)
    _, UV1, I1 = mesh_arrays(js, binc, 1)
    px = base_colour_pixels(js, binc, name)
    H, W, _ = px.shape
    lo, hi = P0.min(0), P0.max(0)

    parts = build()
    fit(parts, lo, hi, hi[1])
    orient_and_normals(parts)

    # flat triangle list (per face corner vertices: own UV per face)
    faces = []  # (part index, 3 positions, 3 normals)
    for pi, Pt in enumerate(parts):
        for f, n in zip(Pt.F, Pt.N): faces.append((pi, Pt.Va[f], n))
    T = len(faces)

    # LOD0 colour samples: 4 points per tri, area weighted, assigned to the nearest LOD2 face
    tri0 = P0[I0]; uvt0 = UV0[I0]
    area = 0.5 * np.linalg.norm(np.cross(tri0[:, 1] - tri0[:, 0], tri0[:, 2] - tri0[:, 0]), axis=1)
    bary = np.array([[1/3, 1/3, 1/3], [2/3, 1/6, 1/6], [1/6, 2/3, 1/6], [1/6, 1/6, 2/3]])
    verts2 = [Vector(v) for _, p, _ in faces for v in p]
    bvh = BVHTree.FromPolygons(verts2, [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(T)], epsilon=0.0)
    acc_c = np.zeros((T, 3)); acc_w = np.zeros(T)
    for b in bary:
        pts = np.einsum("k,tkd->td", b, tri0); uvs = np.einsum("k,tkd->td", b, uvt0)
        col = bilinear(px, uvs)
        for i in range(len(pts)):
            hit = bvh.find_nearest(Vector(pts[i]))
            if hit[2] is None: continue
            acc_c[hit[2]] += col[i] * area[i]; acc_w[hit[2]] += area[i]
    # per part: colour = a + b * (face normal y), a weighted least-squares fit of the LOD0 colours it
    # stands for, so the shade runs smoothly from the sunlit top to the shaded underside (no patchwork)
    part_of = np.array([f[0] for f in faces])
    ny = np.array([np.array(ns).sum(0)[1] / np.linalg.norm(np.array(ns).sum(0)) for _, _, ns in faces])
    target = np.zeros((T, 3))
    for pi in range(len(parts)):
        m = np.where((part_of == pi) & (acc_w > 0))[0]
        w = acc_w[m]; fc = acc_c[m] / w[:, None]
        if parts[pi].kind == "trunk":  # bark: LOD0 tris close to the trunk axis below the trunk top
            cen = tri0.mean(1)
            ybot = min(np.array(P.V)[:, 1].min() for P in parts if P.kind != "trunk")  # crown bottom
            sel = (np.hypot(cen[:, 0], cen[:, 2]) < 0.6) & ((cen[:, 1] < ybot) | (tri0[:, :, 1].min(1) < 0.3))
            cols = np.vstack([bilinear(px, np.einsum("k,tkd->td", bb, uvt0[sel])) for bb in bary])
            wts = np.tile(area[sel], len(bary))
            brown = cols[:, 0] > cols[:, 1]  # bark texels (red over green); the rest is foliage overlap
            if brown.sum() > 3: cols, wts = cols[brown], wts[brown]
            pm = (cols * wts[:, None]).sum(0) / wts.sum()
        else:
            pm = (fc * w[:, None]).sum(0) / w.sum()
        if parts[pi].kind == "trunk" or len(m) < 3:
            coef = np.zeros(3)
        else:
            x = ny[m] - (ny[m] * w).sum() / w.sum()
            coef = ((x[:, None] * (fc - pm)) * w[:, None]).sum(0) / max((x * x * w).sum(), 1e-9)
        nym = (ny[m] * w).sum() / w.sum() if len(m) else 0
        for i in np.where(part_of == pi)[0]:
            target[i] = pm + contrast * coef * (ny[i] - nym)
    target = np.clip(target * gain, 0, 1)

    # candidate texels: inside the LOD0/LOD1 UV islands (eroded 4 px) on a flat 7x7 patch
    mask = uv_mask(H, W, np.vstack([UV0[I0], UV1[I1]]))
    mask = erode(mask, 2)
    mu = box(px, 3); var = box(px * px, 3) - mu * mu
    std = np.sqrt(np.maximum(var, 0).sum(2))
    cand = np.argwhere(mask & (std < 0.08))
    LOG[name + "_candidates"] = int(len(cand))
    used = np.zeros((H, W), bool)
    uvs2 = np.zeros((T, 3, 2)); got = np.zeros((T, 3))
    order = np.argsort(-acc_w)  # most important faces pick first
    for i in order:
        ok = cand
        c = mu[ok[:, 0], ok[:, 1]]
        j = int(np.argmin(((c - target[i]) ** 2).sum(1) + (0.5 * std[ok[:, 0], ok[:, 1]]) ** 2))
        y, x = ok[j]
        used[max(0, y - 2):y + 3, max(0, x - 2):x + 3] = True
        u, v = (x + 0.5) / W, (y + 0.5) / H
        d = 0.6 / W
        uvs2[i] = [[u - d / 2, v + d / 2], [u + d / 2, v + d / 2], [u, v - d / 2]]
        got[i] = mu[y, x]

    pos = np.array([p for _, ps, _ in faces for p in ps], np.float32)
    nor = np.array([n for _, _, ns in faces for n in ns], np.float32)
    uvf = uvs2.reshape(-1, 2).astype(np.float32)
    idx = np.arange(3 * T, dtype=np.uint16)
    # check winding: geometric normal agrees with the smooth normals
    bad = 0
    for i in range(T):
        p = pos[3 * i:3 * i + 3]; g = np.cross(p[1] - p[0], p[2] - p[0])
        if np.dot(g, nor[3 * i:3 * i + 3].sum(0)) <= 0: bad += 1

    # ---- patch
    n_acc, n_bv = len(js["accessors"]), len(js["bufferViews"])
    old_len = len(binc)
    base = old_len + (-old_len % 4)
    blob = bytearray(binc) + b"\0" * (base - old_len)
    views = []
    for arr, tgt in ((pos, 34962), (nor, 34962), (uvf, 34962), (idx, 34963)):
        while len(blob) % 4: blob += b"\0"
        views.append({"buffer": 0, "byteLength": arr.nbytes, "byteOffset": len(blob), "target": tgt})
        blob += arr.tobytes()
    while len(blob) % 4: blob += b"\0"
    js["bufferViews"] += views
    js["accessors"] += [
        {"bufferView": n_bv, "componentType": 5126, "count": len(pos), "type": "VEC3",
         "max": pos.max(0).tolist(), "min": pos.min(0).tolist()},
        {"bufferView": n_bv + 1, "componentType": 5126, "count": len(pos), "type": "VEC3"},
        {"bufferView": n_bv + 2, "componentType": 5126, "count": len(pos), "type": "VEC2"},
        {"bufferView": n_bv + 3, "componentType": 5123, "count": len(idx), "type": "SCALAR"}]
    js["meshes"].append({"name": name + "_LOD2", "primitives": [{"attributes": {
        "POSITION": n_acc, "NORMAL": n_acc + 1, "TEXCOORD_0": n_acc + 2}, "indices": n_acc + 3, "material": 0}]})
    js["nodes"].append({"mesh": len(js["meshes"]) - 1, "name": name + "_LOD2"})
    js["scenes"][0]["nodes"].append(len(js["nodes"]) - 1)
    js["buffers"][0]["byteLength"] = len(blob)
    write_glb(os.path.join(OUT, name + ".glb"), js, bytes(blob))
    LOG[name] = dict(tris=T, verts=len(pos), parts={P.name: len(P.F) for P in parts}, bad_winding=bad,
                     lod2_min=pos.min(0).round(3).tolist(), lod2_max=pos.max(0).round(3).tolist(),
                     lod0_min=lo.round(3).tolist(), lod0_max=hi.round(3).tolist(),
                     colour_err=float(np.abs(got - target).max().round(3)),
                     mean_target=target.mean(0).round(3).tolist())

make_lod2("SM_Tree_Leafy", build_leafy, contrast=float(os.environ.get("CONTRAST", "0.35")), gain=float(os.environ.get("LEAFY_GAIN", "0.98")))
make_lod2("SM_Tree_PineSummer", build_pine, contrast=float(os.environ.get("CONTRAST", "0.35")), gain=float(os.environ.get("PINE_GAIN", "1.09")))
print("LOD2LOG", json.dumps(LOG))
