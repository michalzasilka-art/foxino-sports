# Paddling prow polish (lane C): give a dragon boat's prow head a smooth, denser mesh, keeping everything else.
# Run: blender -b --factory-startup -P prow_polish.py -- <fox|robot|bear> <tmpdir> <outdir> <old glb>
#  - rebuilds the deformed Tripo shell with boat_build.py (same code as the delivered boats),
#  - makes a clean closed prow chunk (filled bow interior, junk/slivers clipped, bigger ears), voxel remesh + smooth,
#  - cuts the old LOD0 at Lc, frees a few hull tris, bridges the new prow on,
#  - UVs the new faces into free atlas space (old islands locked), bakes only the new faces and pastes them into
#    the old atlas (other pixels unchanged), and splices the new LOD0 + images into the old GLB
#    (LOD1, Drum, seats, nodes, material untouched).
import bpy, bmesh, sys, os, json, math, struct
import numpy as np
from mathutils import Vector, Matrix, Euler
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

argv = sys.argv[sys.argv.index("--") + 1:]
BOAT, TMP, OUT, OLD = argv[0], argv[1], argv[2], argv[3]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import boat_build as B   # parses the same argv: boat, tmp (raw glbs), out

NAME = B.P["name"]
BUDGET = 3490
VOX = 0.008

# per boat: Lc = cut station (glTF z) where the new prow starts; pocket_end = where the open bow pocket ends
# clip = (y, L1): remove raw junk above y for L < L1 (drum stand, posts, slivers); wedge = (L0, slope, L_from, L_to)
# ears: (x, L, y, rx, rL, ry, tilt deg) + cup; mats: extra flat bake colours
PB = {
    "bear": dict(Lc=4.2, pocket_end=4.83, filler_top=0.41, clip=(0.455, 4.78), wedge=(4.80, 3.2, 4.76, 4.97),
                 ears=[dict(c=(0.215, 5.12, 1.196), r=(0.105, 0.054, 0.088), tilt=-22,
                            cup=(0.222, 5.168, 1.208), cr=(0.062, 0.035, 0.052))],
                 ear_col=(0.52, 0.29, 0.13), cup_col=(0.86, 0.66, 0.46), head=(4.86, 0.72), mid_take=0,
                 smooth=40),
    # fox: the original trimmed the gold rail fence above 0.425 (cut_top_extra); its own ears are big already
    "fox": dict(Lc=4.2, pocket_end=4.56, filler_top=0.41, clip=(0.425, 4.52), wedge=None, ears=[],
                head=(4.62, 0.72), mid_take=0, smooth=20, head_gain=1.5),
    # robot: hard-surface head (visor eyes, horns, antenna): lighter smoothing
    "robot": dict(Lc=4.2, pocket_end=4.58, filler_top=0.41, clip=(0.46, 4.58), wedge=None, ears=[],
                  head=(4.62, 0.78), mid_take=0, smooth=10, head_gain=1.4),
}[BOAT]
LC = PB["Lc"]
GAP = 0.02


def log(*a):
    print("[PROW]", *a, flush=True)


def tris(ob):
    return sum(len(p.vertices) - 2 for p in ob.data.polygons)


def sel_only(ob):
    for o in bpy.context.scene.objects:
        o.select_set(o is ob)
    bpy.context.view_layer.objects.active = ob


def dup(o, name):
    c = o.copy(); c.data = o.data.copy(); c.name = name
    bpy.context.scene.collection.objects.link(c)
    return c


def apply_mods(ob):
    sel_only(ob)
    for m in list(ob.modifiers):
        bpy.ops.object.modifier_apply(modifier=m.name)


def ell(name, c, r, tilt):
    """ellipsoid at glTF-ish (x, L, y) -> Blender (x, -L, y), radii (rx, rL, ry), leaning around L."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=14, radius=1.0)
    M = Matrix.Translation(Vector((c[0], -c[1], c[2]))) @ Euler((0, math.radians(tilt), 0)).to_matrix().to_4x4() \
        @ Matrix.Diagonal((r[0], r[1], r[2], 1))
    bmesh.ops.transform(bm, matrix=M, verts=bm.verts)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    return o


def loft(name, Ls, sec_fn):
    """closed loft through stations Ls; sec_fn(L) -> list of (x, y) (same count each)."""
    verts, faces = [], []
    m = None
    for L in Ls:
        sec = sec_fn(L); m = len(sec)
        for (x, y) in sec:
            verts.append((x, -L, y))
    n = len(Ls)
    for i in range(n - 1):
        for j in range(m):
            a = i * m + j; b = i * m + (j + 1) % m
            faces.append((a, b, b + m, a + m))
    faces.append(tuple(range(m))[::-1]); faces.append(tuple((n - 1) * m + j for j in range(m)))
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    return o


# ---------------------------------------------------------------- 1. the prow chunk (bake source) and the new prow
def build_chunk():
    raw = B.import_raw()
    info = B.deform(raw)
    # close any small non-manifold spot the deform pass left (robot: 7 edges at the scarf): cut out the faces
    # within r of it and fill the hole, so the Manifold booleans accept the shell
    for r in (0.03, 0.05, 0.08, 0.12):
        bm = bmesh.new(); bm.from_mesh(raw.data)
        bad = [e for e in bm.edges if not e.is_manifold]
        if not bad:
            bm.free(); break
        vs = list({v for e in bad for v in e.verts})
        c = sum((v.co for v in vs), Vector()) / len(vs)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if any((v.co - c).length < r for v in f.verts)], context='FACES')
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
        rr = bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)
        bmesh.ops.triangulate(bm, faces=rr["faces"])
        n = sum(1 for e in bm.edges if not e.is_manifold)
        log("raw patch r", r, "non-manifold left", n)
        if n == 0:
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            bm.to_mesh(raw.data); bm.free(); break
        bm.free()
    m_src = B.mat_src(raw.data.materials[0])
    raw.data.materials.clear(); raw.data.materials.append(m_src)
    cutter, Lb, Ls = B.make_cutter(raw, info)
    cutter.data.materials.append(B.mat_interior())
    m_fill = B.mat_flat("M_fill", B.P["inner"])
    # filler: fills the raw bow interior (the Tripo drum and its stand) up to filler_top, inside the outer hull
    ys = [0.0, 0.1, 0.2, 0.3, 0.36, PB["filler_top"]]
    Lf = [LC - 0.3 + i * 0.02 for i in range(int((4.95 - (LC - 0.3)) / 0.02) + 1)]
    xo = B.x_out_profile(raw, Lf, ys)

    def fsec(L):
        sec = []
        for y in ys:
            w = min(xo[(L, yy)] for yy in ys if abs(yy - y) < 0.11) - 0.025
            sec.append((max(0.02, w if w < 2 else 0.02), y))
        return [(-w, y) for (w, y) in sec] + [(w, y) for (w, y) in reversed(sec)]
    filler = loft("filler", Lf, fsec); filler.data.materials.append(m_fill)
    chunk = dup(raw, "chunk")
    B.boolean(chunk, filler, 'UNION'); bpy.data.objects.remove(filler)
    # the open pocket, ending at pocket_end (the old cutter ran on into the neck and left a slot)
    c2 = dup(cutter, "cut2")
    bx = B.box("bx", -3, 3, -1, 3, -10, PB["pocket_end"]); B.boolean(c2, bx, 'INTERSECT'); bpy.data.objects.remove(bx)
    B.boolean(chunk, c2, 'DIFFERENCE'); bpy.data.objects.remove(c2)
    # clip the raw junk (drum stand posts, the thin sliver behind the drum) above the gunwale before the neck
    yclip, L1 = PB["clip"]
    bx = B.box("bx", -3, 3, yclip, 3, LC - 0.3, L1); bx.data.materials.append(m_fill)
    B.boolean(chunk, bx, 'DIFFERENCE'); bpy.data.objects.remove(bx)
    if PB["wedge"]:
        L0, k, La, Lz = PB["wedge"]
        wl = [La + (Lz - La) * i / 8 for i in range(9)]
        wedge = loft("wedge", wl, lambda L: [(-1.5, yclip + max(0, L - L0) * k), (1.5, yclip + max(0, L - L0) * k),
                                              (1.5, 3.0), (-1.5, 3.0)])
        wedge.data.materials.append(m_fill)
        B.boolean(chunk, wedge, 'DIFFERENCE'); bpy.data.objects.remove(wedge)
    bx = B.box("bx", -3, 3, -1, 3, LC - 0.15, 7); B.boolean(chunk, bx, 'INTERSECT'); bpy.data.objects.remove(bx)
    B.keep_largest(chunk)
    # bigger, readable ears with a soft inner cup
    for e in PB["ears"]:
        m_ear = B.mat_flat("M_ear", PB["ear_col"]); m_cup = B.mat_flat("M_cup", PB["cup_col"])
        for s in (1, -1):
            c = e["c"]; cc = e["cup"]
            eo = ell("ear", (s * c[0], c[1], c[2]), e["r"], s * e["tilt"]); eo.data.materials.append(m_ear)
            B.boolean(chunk, eo, 'UNION'); bpy.data.objects.remove(eo)
            co = ell("cup", (s * cc[0], cc[1], cc[2]), e["cr"], s * e["tilt"]); co.data.materials.append(m_cup)
            B.boolean(chunk, co, 'DIFFERENCE'); bpy.data.objects.remove(co)
    bpy.data.objects.remove(cutter); bpy.data.objects.remove(raw)
    chunk.modifiers.clear()   # boolean() leaves a refused Manifold modifier behind when it falls back to Exact
    log("chunk tris", tris(chunk))
    # smooth dense version: voxel remesh + smooth (normal-bake source and the shape of the new prow)
    rem = dup(chunk, "rem")
    md = rem.modifiers.new("rm", 'REMESH'); md.mode = 'VOXEL'; md.voxel_size = VOX; md.adaptivity = 0.0
    sm = rem.modifiers.new("sm", 'SMOOTH'); sm.iterations = PB["smooth"]; sm.factor = 0.8
    apply_mods(rem)
    rem.data.materials.clear()
    sel_only(rem); bpy.ops.object.shade_smooth()
    log("rem tris", tris(rem))
    return chunk, rem, info


def make_front(rem, target):
    fr = dup(rem, "front")
    bm = bmesh.new(); bm.from_mesh(fr.data)
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, -(LC + GAP), 0),
                           plane_no=(0, 1, 0), clear_outer=True)
    bm.to_mesh(fr.data); bm.free()
    # head verts weighted 0 (protected), the rest 1, so the collapse spends the triangles on the face and ears
    Lh, yh = PB["head"]
    vg = fr.vertex_groups.new(name="dec")
    for v in fr.data.vertices:
        L = -v.co.y
        w = 1.0 - 0.8 * B.smooth(Lh - 0.08, Lh + 0.08, L) * B.smooth(yh - 0.1, yh + 0.1, v.co.z)
        if abs(L - (LC + GAP)) < 0.004:
            w = min(w, 0.15)   # keep enough ring verts to meet the LOD0 section (about half its count)
        vg.add([v.index], w, 'REPLACE')
    for it in range(8):
        cur = tris(fr)
        if cur <= target:
            break
        md = fr.modifiers.new("dec", 'DECIMATE'); md.decimate_type = 'COLLAPSE'
        md.ratio = max(0.002, min(1.0, target / cur * (1.0 if it == 0 else 0.97)))
        md.use_collapse_triangulate = True
        md.vertex_group = "dec"; md.vertex_group_factor = 30.0   # ~70 % of the prow tris go to the head
        apply_mods(fr)
    # boundary back on the plane exactly
    for v in fr.data.vertices:
        if abs(-v.co.y - (LC + GAP)) < 0.004:
            v.co.y = -(LC + GAP)
    fr.vertex_groups.clear()
    head = sum(1 for p in fr.data.polygons if -p.center.y > Lh and p.center.z > yh)
    log("front", tris(fr), "head", head)
    return fr


# ---------------------------------------------------------------- 2. the old GLB
def import_old():
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=OLD)
    new = [o for o in bpy.data.objects if o not in before]
    return {o.name: o for o in new}


def weld(ob):
    bm = bmesh.new(); bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bm.to_mesh(ob.data); bm.free()
    sel_only(ob)
    if ob.data.has_custom_normals:
        bpy.ops.mesh.customdata_custom_splitnormals_clear()
    if "sharp_edge" in ob.data.attributes:
        ob.data.attributes.remove(ob.data.attributes["sharp_edge"])


ROWS_ALL = [2.3, 0.6, -1.1, 4.0]


def take_mid(low, n):
    """free n triangles in the hull mid-section (walls / hull sides, not the rim top, benches, legs or floor)."""
    if n <= 0:
        return
    vg = low.vertex_groups.new(name="dec")
    for v in low.data.vertices:
        L = -v.co.y; z = v.co.z; ax = abs(v.co.x)
        bench = any(abs(L - r) < 0.19 for r in ROWS_ALL) and z > 0.29 and ax < 0.64
        leg = ax < 0.09 and z > 0.02 and any(abs(L - r) < 0.12 for r in ROWS_ALL)
        free = (-3.4 < L < 3.25) and 0.045 < z < 0.385 and not bench and not leg
        vg.add([v.index], 1.0 if free else 0.0, 'REPLACE')
    t0 = tris(low)
    md = low.modifiers.new("dec", 'DECIMATE'); md.decimate_type = 'COLLAPSE'
    md.ratio = (t0 - n) / t0; md.use_collapse_triangulate = True
    md.vertex_group = "dec"; md.vertex_group_factor = 1.0
    apply_mods(low)
    low.vertex_groups.clear()
    log("take_mid", t0, "->", tris(low))


def cut_low(low):
    bm = bmesh.new(); bm.from_mesh(low.data)
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, -LC, 0),
                           plane_no=(0, 1, 0), clear_inner=True)
    bm.to_mesh(low.data); bm.free()
    log("cut LOD0 at", LC, "->", tris(low))


def ring_edges(bm, L):
    return [e for e in bm.edges if e.is_boundary and all(abs(-v.co.y - L) < 2e-4 for v in e.verts)]


def bridge(low, fr):
    """join the new prow into LOD0 and bridge the two section rings; returns the set of new face indices."""
    nl = len(low.data.polygons)
    fr.data.materials.clear()
    sel_only(low); fr.select_set(True)
    bpy.ops.object.join()
    bm = bmesh.new(); bm.from_mesh(low.data)
    bm.faces.ensure_lookup_table()
    lay = bm.faces.layers.int.new("newf")   # (bmesh ops clear the tag flag; a layer survives them)
    for f in bm.faces:
        f[lay] = 1 if f.index >= nl else 0
    ea = ring_edges(bm, LC); eb = ring_edges(bm, LC + GAP)
    log("rings", len(ea), len(eb))
    r = bmesh.ops.bridge_loops(bm, edges=ea + eb)
    bf = r["faces"]
    # winding like the neighbours
    vote = 0
    for f in bf:
        for e in f.edges:
            for g in e.link_faces:
                if g is f or g in bf:
                    continue
                l1 = [l for l in f.loops if l.edge is e][0]; l2 = [l for l in g.loops if l.edge is e][0]
                vote += 1 if l1.vert is not l2.vert else -1
    if vote < 0:
        bmesh.ops.reverse_faces(bm, faces=bf)
    log("bridge faces", len(bf), "vote", vote)
    for f in bf:
        f[lay] = 1
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    log("new-prow faces", sum(1 for f in bm.faces if f[lay]))
    bm.to_mesh(low.data); bm.free()
    low.data.update()


def restore_bounds(low, src, band=0.15):
    """keep the old LOD0 bounding box: where the smoothed prow falls short of an old extreme that lay in the
    prow (snout tip, ear / antenna top), stretch the prow verts near that extreme out to it; where it pokes
    past an old extreme, clamp it back."""
    nm = new_face_mask(low)
    newv = set(v for p in low.data.polygons if nm[p.index] for v in p.vertices)
    oc = np.array([v.co[:] for v in src.data.vertices])
    out = []
    for ax in range(3):
        for sgn in (1, -1):
            old_ext = (oc[:, ax] * sgn).max()
            nc = np.array([v.co[:] for v in low.data.vertices])
            new_ext = (nc[:, ax] * sgn).max()
            iv = [i for i in newv]
            prow_ext = max((low.data.vertices[i].co[ax] * sgn for i in iv), default=-9)
            if prow_ext > old_ext + 1e-5:                        # clamp
                for i in iv:
                    co = low.data.vertices[i].co
                    if co[ax] * sgn > old_ext:
                        co[ax] = old_ext * sgn
                out.append((ax, sgn, "clamp", round(prow_ext - old_ext, 4)))
            elif new_ext < old_ext - 1e-4 and abs(prow_ext - new_ext) < 1e-6:   # the prow holds the extreme
                d = old_ext - prow_ext
                for i in iv:
                    co = low.data.vertices[i].co
                    t = (co[ax] * sgn - (prow_ext - band)) / band
                    if t > 0:
                        co[ax] += sgn * d * t * t * (3 - 2 * t)
                out.append((ax, sgn, "stretch", round(d, 4)))
    low.data.update()
    log("restore_bounds", out)


# ---------------------------------------------------------------- 3. UVs
def new_face_mask(ob):
    a = ob.data.attributes["newf"].data
    return np.array([d.value for d in a], dtype=bool)


def uv_islands(me, faces):
    """islands of the given face indices, joined where two faces share an edge with equal UVs."""
    uvd = me.uv_layers[0].data
    edge_owner = {}
    parent = {f: f for f in faces}

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]; a = parent[a]
        return a
    for fi in faces:
        p = me.polygons[fi]
        li = list(p.loop_indices); vs = list(p.vertices)
        for k in range(len(li)):
            a, b = vs[k], vs[(k + 1) % len(li)]
            ua, ub = tuple(round(c, 6) for c in uvd[li[k]].uv), tuple(round(c, 6) for c in uvd[li[(k + 1) % len(li)]].uv)
            key = (min(a, b), max(a, b))
            uvk = (ua, ub) if a < b else (ub, ua)
            if key in edge_owner and edge_owner[key][1] == uvk:
                ra, rb = find(fi), find(edge_owner[key][0])
                if ra != rb:
                    parent[ra] = rb
            else:
                edge_owner[key] = (fi, uvk)
    isl = {}
    for f in faces:
        isl.setdefault(find(f), []).append(f)
    return list(isl.values())


def pack_free(low, nm, old_tris, size=1024, u_max=0.744, margin_px=5):
    """greedy bottom-left rectangle packing of the new islands into pixels no old island (or its margin) uses,
    at the largest common scale that fits."""
    me = low.data
    uvd = me.uv_layers[0].data
    occ = dilate(raster(old_tris, size), margin_px)
    occ[:, int(u_max * size):] = True
    faces = [i for i in range(len(me.polygons)) if nm[i]]
    isl = uv_islands(me, faces)
    boxes = []
    for fs in isl:
        li = [i for f in fs for i in me.polygons[f].loop_indices]
        uv = np.array([uvd[i].uv[:] for i in li])
        boxes.append((fs, li, uv.min(0), uv.max(0) - uv.min(0)))
    order = sorted(range(len(boxes)), key=lambda k: -(boxes[k][3][0] * boxes[k][3][1]))
    free_px = int((~occ).sum())
    need = sum(b[3][0] * b[3][1] for b in boxes)

    def try_pack(s):
        o = occ.copy()
        place = {}
        for k in order:
            w0, h0 = boxes[k][3] * s * size
            best = None
            for rot in (False, True):
                w, h = (h0, w0) if rot else (w0, h0)
                W = int(math.ceil(w)) + 2 * margin_px; H = int(math.ceil(h)) + 2 * margin_px
                if W >= size or H >= size:
                    continue
                I = np.zeros((size + 1, size + 1), dtype=np.int32)
                I[1:, 1:] = o.astype(np.int32).cumsum(0).cumsum(1)
                S = I[H:, W:] - I[:-H, W:] - I[H:, :-W] + I[:-H, :-W]
                ys, xs = np.nonzero(S == 0)
                if len(ys) == 0:
                    continue
                j = np.argmin(ys * size + xs)   # bottom-left first
                cand = (int(ys[j]), int(xs[j]), rot, W, H)
                if best is None or cand[0] * size + cand[1] < best[0] * size + best[1]:
                    best = cand
            if best is None:
                return None
            y, x, rot, W, H = best
            o[y:y + H, x:x + W] = True
            place[k] = (x + margin_px, y + margin_px, rot)
        return place
    lo, hi = 0.05, math.sqrt(free_px / size / size / max(1e-9, need)) * 1.2
    best = None
    for it in range(12):
        mid = (lo + hi) / 2
        pl = try_pack(mid)
        if pl is None:
            hi = mid
        else:
            lo = mid; best = (mid, pl)
    s, pl = best
    for k, (x, y, rot) in pl.items():
        fs, li, mn, ext = boxes[k]
        for i in li:
            u, v = (uvd[i].uv[0] - mn[0]) * s, (uvd[i].uv[1] - mn[1]) * s
            if rot:
                u, v = ext[1] * s - v, u
            uvd[i].uv = (x / size + u, y / size + v)
    log("pack_free islands", len(boxes), "scale", round(s, 4), "free px", free_px)


def uv_new(low, l1, drum):
    """smart-project the new faces, then pack them into free atlas space with every old island locked."""
    nm = new_face_mask(low)
    bpy.context.scene.tool_settings.use_uv_select_sync = True
    # (a) smart project the new faces alone
    sel_only(low)
    bpy.ops.object.mode_set(mode='EDIT')
    bm = bmesh.from_edit_mesh(low.data)
    bm.faces.ensure_lookup_table()
    for f in bm.faces:
        f.select_set(bool(nm[f.index]))
    bm.select_flush_mode(); bmesh.update_edit_mesh(low.data)
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.0, area_weight=0.0,
                             correct_aspect=True, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode='OBJECT')
    # (b) pack those islands into the free space of the old atlas (old islands, LOD1 strip, drum untouched)
    pack_free(low, nm, np.concatenate([uv_tris(low, ~nm), uv_tris(l1), uv_tris(drum)]))
    # texel density report (3D area per UV area) new vs old faces of LOD0
    uvd = low.data.uv_layers[0].data
    dens = {True: [0.0, 0.0], False: [0.0, 0.0]}
    for p in low.data.polygons:
        u = [uvd[i].uv for i in p.loop_indices]
        a = abs((u[1] - u[0]).cross(u[2] - u[0])) / 2 if len(u) == 3 else 0
        dens[bool(nm[p.index])][0] += p.area; dens[bool(nm[p.index])][1] += a
    tn = math.sqrt(dens[True][1] / max(1e-9, dens[True][0])) * 1024
    to = math.sqrt(dens[False][1] / max(1e-9, dens[False][0])) * 1024
    oob = sum(1 for p in low.data.polygons if nm[p.index] and any(not (0 <= uvd[i].uv.x <= 0.745 and 0 <= uvd[i].uv.y <= 1)
                                                                   for i in p.loop_indices))
    log("texel px/m new %.1f old %.1f  new faces outside the LOD0 area: %d" % (tn, to, oob))
    return tn, to


def soften(ob, deg):
    """on the new prow, keep edges smooth up to deg (the rest of LOD0 keeps the 55 degree rule)."""
    nm = new_face_mask(ob)
    me = ob.data
    if "sharp_edge" not in me.attributes:
        return
    bm = bmesh.new(); bm.from_mesh(me); bm.edges.ensure_lookup_table()
    sh = me.attributes["sharp_edge"].data
    n = 0
    for e in bm.edges:
        if len(e.link_faces) == 2 and all(nm[f.index] for f in e.link_faces) and sh[e.index].value:
            if e.calc_face_angle(0) < math.radians(deg):
                sh[e.index].value = False; n += 1
    bm.free()
    log("soften: unsharpened", n)


# ---------------------------------------------------------------- 4. bake new faces only, paste into the atlas
def raster(tri_uv, size):
    """bool mask of pixels whose centres fall in any UV triangle. tri_uv (n,3,2) in 0..1"""
    m = np.zeros((size, size), dtype=bool)
    P = tri_uv * size - 0.5
    for t in P:
        x0 = max(0, int(math.floor(t[:, 0].min()))); x1 = min(size - 1, int(math.ceil(t[:, 0].max())))
        y0 = max(0, int(math.floor(t[:, 1].min()))); y1 = min(size - 1, int(math.ceil(t[:, 1].max())))
        if x1 < x0 or y1 < y0:
            continue
        xs, ys = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
        (ax, ay), (bx, by), (cx, cy) = t
        d = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if abs(d) < 1e-12:
            continue
        w1 = ((by - cy) * (xs - cx) + (cx - bx) * (ys - cy)) / d
        w2 = ((cy - ay) * (xs - cx) + (ax - cx) * (ys - cy)) / d
        w3 = 1 - w1 - w2
        e = -1e-6
        m[y0:y1 + 1, x0:x1 + 1] |= (w1 >= e) & (w2 >= e) & (w3 >= e)
    return m


def dilate(m, n):
    for _ in range(n):
        o = m.copy()
        o[1:, :] |= m[:-1, :]; o[:-1, :] |= m[1:, :]; o[:, 1:] |= m[:, :-1]; o[:, :-1] |= m[:, 1:]
        m = o
    return m


def uv_tris(ob, mask=None):
    uvd = ob.data.uv_layers[0].data
    out = []
    for p in ob.data.polygons:
        if mask is not None and not mask[p.index]:
            continue
        li = list(p.loop_indices)
        for k in range(1, len(li) - 1):
            out.append([uvd[li[0]].uv[:], uvd[li[k]].uv[:], uvd[li[k + 1]].uv[:]])
    return np.array(out, dtype=np.float64).reshape(-1, 3, 2)


def img_px(img):
    a = np.empty(img.size[0] * img.size[1] * 4, dtype=np.float32)
    img.pixels.foreach_get(a)
    return a.reshape(img.size[1], img.size[0], 4)


def bake_new(low, chunk, rem, size_c, size_n):
    nm = new_face_mask(low)
    nb = dup(low, "newbake")
    bm = bmesh.new(); bm.from_mesh(nb.data)
    bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not nm[f.index]], context='FACES')
    bm.to_mesh(nb.data); bm.free()
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 4
    m, nt, bsdf = B.new_mat("M_newbake")
    tn = nt.nodes.new("ShaderNodeTexImage")
    nb.data.materials.clear(); nb.data.materials.append(m)
    bk = sc.render.bake
    bk.use_selected_to_active = True; bk.cage_extrusion = 0.035; bk.max_ray_distance = 0.12
    out = {}
    for typ, src, size, marg in (('EMIT', chunk, size_c, 4), ('NORMAL', rem, size_n, 2)):
        img = bpy.data.images.new("bk_" + typ, size, size, alpha=True, float_buffer=False)
        img.generated_color = (0, 0, 0, 0)
        if typ == 'NORMAL':
            img.colorspace_settings.is_data = True
        tn.image = img; nt.nodes.active = tn
        bk.margin = marg
        bk.normal_space = 'TANGENT'
        for o in sc.objects:
            o.select_set(o is src or o is nb)
        sc.view_layers[0].objects.active = nb
        src.hide_render = False
        bpy.ops.object.bake(type=typ)
        out[typ] = img_px(img)
        log("baked new", typ, "px written", int((out[typ][..., 3] > 0.5).sum()))
    bpy.data.objects.remove(nb)
    return out


def composite(old_img, new_px, keep_core, new_core, path, quality, is_data, marg):
    """pixels: retained-island cores stay; then new island cores; then retained margins; then new margins."""
    o = img_px(old_img)
    size = o.shape[0]
    written = dilate(new_core, marg)   # the new islands and their bake margin only
    keep_m = dilate(keep_core, 2)
    res = o.copy()
    put = written & ~keep_m          # new margins over free space only
    put |= new_core & ~keep_core     # new cores over old margins too
    res[put, :3] = new_px[put, :3]
    res[..., 3] = 1.0
    img = bpy.data.images.new(os.path.basename(path), size, size, alpha=False)
    if is_data:
        img.colorspace_settings.is_data = True
    img.pixels.foreach_set(res.ravel())
    img.filepath_raw = path; img.file_format = 'JPEG'
    img.save(filepath=path, quality=quality)
    changed = int((np.abs(res[..., :3] - o[..., :3]).max(-1) > 1e-6).sum())
    log("composite", os.path.basename(path), "pixels changed", changed, "of", size * size)
    return changed


# ---------------------------------------------------------------- 3b. re-layout of the LOD0 + Drum part of the atlas
def uv_area_density(ob, mask):
    uvd = ob.data.uv_layers[0].data
    a3 = a2 = 0.0
    for p in ob.data.polygons:
        if mask is not None and not mask[p.index]:
            continue
        u = [Vector(uvd[i].uv) for i in p.loop_indices]
        for k in range(1, len(u) - 1):
            a2 += abs((u[k] - u[0]).cross(u[k + 1] - u[0])) / 2
        a3 += p.area
    return math.sqrt(a2 / max(1e-12, a3))


def uv_repack(low, drum, head_gain):
    """the old LOD0 islands are too packed to take the prow at a good density: smart-project the new faces at
    head_gain x the old texel density, then repack all LOD0 + Drum islands (shapes kept) into the LOD0 part of
    the atlas (u 0..0.744). The LOD1 strip is not touched."""
    nm = new_face_mask(low)
    d_old = uv_area_density(low, ~nm)
    bpy.context.scene.tool_settings.use_uv_select_sync = True
    sel_only(low)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.context.tool_settings.mesh_select_mode = (False, False, True)
    bm = bmesh.from_edit_mesh(low.data); bm.faces.ensure_lookup_table()
    for f in bm.faces:
        f.select_set(False)
    for f in bm.faces:          # select after the deselect pass: a shared vertex must not drop a new face
        if nm[f.index]:
            f.select_set(True)
    bmesh.update_edit_mesh(low.data)
    assert sum(1 for f in bm.faces if f.select) == int(nm.sum())
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.0, area_weight=0.0,
                             correct_aspect=True, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode='OBJECT')
    d_new = uv_area_density(low, nm)
    k = head_gain * d_old / d_new
    uvd = low.data.uv_layers[0].data
    for p in low.data.polygons:
        if nm[p.index]:
            for i in p.loop_indices:
                uvd[i].uv = (uvd[i].uv[0] * k, uvd[i].uv[1] * k)
    # corner markers so the packing box (ORIGINAL_AABB) is exactly u 0..0.744, v 0..1
    me = bpy.data.meshes.new("corner")
    me.from_pydata([(0, 0, -9), (0.001, 0, -9), (0, 0.001, -9), (5, 0, -9), (5.001, 0, -9), (5, 0.001, -9)], [],
                   [(0, 1, 2), (3, 4, 5)])
    ul = me.uv_layers.new(name=low.data.uv_layers[0].name)
    for i, uv in enumerate([(0, 0), (0.0005, 0), (0, 0.0005), (0.7435, 0.9995), (0.744, 0.9995), (0.744, 1.0)]):
        ul.data[i].uv = uv
    cor = bpy.data.objects.new("corner", me); bpy.context.scene.collection.objects.link(cor)
    drum.data.uv_layers[0].name = low.data.uv_layers[0].name
    for o in bpy.context.scene.objects:
        o.select_set(o in (low, drum, cor))
    bpy.context.view_layer.objects.active = low
    bpy.ops.object.mode_set(mode='EDIT')
    for o in (low, drum, cor):
        bm = bmesh.from_edit_mesh(o.data)
        for f in bm.faces:
            f.select_set(True)
        bmesh.update_edit_mesh(o.data)
    bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.pack_islands(udim_source='ORIGINAL_AABB', rotate=True, rotate_method='AXIS_ALIGNED', scale=True,
                            margin=0.004, shape_method='CONCAVE')
    bpy.ops.object.mode_set(mode='OBJECT')
    bpy.data.objects.remove(cor)
    d_old2 = uv_area_density(low, ~nm); d_new2 = uv_area_density(low, nm)
    uvs = np.array([d.uv[:] for d in low.data.uv_layers[0].data] + [d.uv[:] for d in drum.data.uv_layers[0].data])
    log("repack: old texel %.1f -> %.1f px/m, new prow %.1f px/m, u max %.4f" % (
        d_old * 1024, d_old2 * 1024, d_new2 * 1024, uvs[:, 0].max()))
    return d_old * 1024, d_old2 * 1024, d_new2 * 1024


def xfer_material(src_mat):
    """emission = the old base colour (for EMIT), normal = the old normal map (for NORMAL), on the old meshes."""
    imgs = [n.image for n in src_mat.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image]
    ic = [i for i in imgs if "BaseColor" in i.name][0]; inn = [i for i in imgs if "Normal" in i.name][0]
    m, nt, bsdf = B.new_mat("M_xfer")
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = ic
    B.set_col(nt, bsdf, t.outputs[0])
    tn = nt.nodes.new("ShaderNodeTexImage"); tn.image = inn; inn.colorspace_settings.is_data = True
    nmap = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(tn.outputs[0], nmap.inputs["Color"]); nt.links.new(nmap.outputs[0], bsdf.inputs["Normal"])
    return m


def bake_to(target, sources, size, typ, cage, ray, marg):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 4
    m, nt, bsdf = B.new_mat("M_bk")
    tn = nt.nodes.new("ShaderNodeTexImage")
    target.data.materials.clear(); target.data.materials.append(m)
    for p in target.data.polygons:
        p.material_index = 0
    img = bpy.data.images.new("bk", size, size, alpha=False)
    if typ == 'NORMAL':
        img.colorspace_settings.is_data = True
    tn.image = img; nt.nodes.active = tn
    bk = sc.render.bake
    bk.use_selected_to_active = True; bk.cage_extrusion = cage; bk.max_ray_distance = ray; bk.margin = marg
    bk.normal_space = 'TANGENT'
    for o in sc.objects:
        o.select_set(o in sources or o is target)
        if o in sources:
            o.hide_render = False
    sc.view_layers[0].objects.active = target
    bpy.ops.object.bake(type=typ)
    px = img_px(img)
    bpy.data.images.remove(img)
    return px


def part(ob, mask, name):
    c = dup(ob, name)
    if mask is not None:
        bm = bmesh.new(); bm.from_mesh(c.data); bm.faces.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if not mask[f.index]], context='FACES')
        bm.to_mesh(c.data); bm.free()
    return c


def rebake_atlas(low, drum, l1, low_src, drum_src, chunk, rem, old_c, old_n):
    """retained LOD0 + Drum: transferred from the old meshes with the old maps (same surface, new layout);
    new prow: from the clean chunk (colour) and its smooth remesh (normal); LOD1 strip: old pixels kept."""
    nm = new_face_mask(low)
    xm = xfer_material(low_src.data.materials[0])
    for o in (low_src, drum_src):
        o.data.materials.clear(); o.data.materials.append(xm)
        for p in o.data.polygons:
            p.material_index = 0
    A = part(low, ~nm, "tgtA"); D = part(drum, None, "tgtD")
    sel_only(A); D.select_set(True); bpy.ops.object.join()
    N = part(low, nm, "tgtN")
    res = {}
    for typ, old, q, marg in (('EMIT', old_c, 78, 4), ('NORMAL', old_n, 80, 4)):
        size = old.shape[0]
        a = bake_to(A, [low_src, drum_src], size, typ, 0.006, 0.02, marg)
        n = bake_to(N, [chunk if typ == 'EMIT' else rem], size, typ, 0.035, 0.12, marg)
        coreA = raster(np.concatenate([uv_tris(low, ~nm), uv_tris(drum)]), size)
        coreN = raster(uv_tris(low, nm), size)
        out = old.copy()
        out[dilate(coreA, marg)] = a[dilate(coreA, marg)]
        mN = dilate(coreN, marg) & ~coreA
        out[mN] = n[mN]
        out[coreA] = a[coreA]
        x0 = int(math.floor(0.745 * size))
        out[:, x0:] = old[:, x0:]           # the LOD1 strip, byte for byte the old pixels
        out[..., 3] = 1.0
        res[typ] = out
    for o in (A, N):
        bpy.data.objects.remove(o)
    return res


def save_jpg(px, path, quality, is_data):
    size = px.shape[0]
    img = bpy.data.images.new(os.path.basename(path), size, size, alpha=False)
    if is_data:
        img.colorspace_settings.is_data = True
    img.pixels.foreach_set(px.ravel())
    img.filepath_raw = path; img.file_format = 'JPEG'
    img.save(filepath=path, quality=quality)
    bpy.data.images.remove(img)


# ---------------------------------------------------------------- 5. GLB splice
CT = {5120: 1, 5121: 1, 5122: 2, 5123: 2, 5125: 4, 5126: 4}
NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


def glb_read(p):
    b = open(p, "rb").read()
    n = struct.unpack("<I", b[12:16])[0]
    j = json.loads(b[20:20 + n].decode("utf-8"))
    off = 20 + n
    blen = struct.unpack("<I", b[off:off + 4])[0]
    return j, b[off + 8:off + 8 + blen]


def glb_write(p, j, binc):
    js = json.dumps(j, separators=(",", ":")).encode("utf-8")
    js += b" " * ((4 - len(js) % 4) % 4)
    binc += b"\0" * ((4 - len(binc) % 4) % 4)
    total = 12 + 8 + len(js) + 8 + len(binc)
    with open(p, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, total))
        f.write(struct.pack("<II", len(js), 0x4E4F534A)); f.write(js)
        f.write(struct.pack("<II", len(binc), 0x004E4942)); f.write(binc)


def splice(old_p, tmp_p, out_p, mesh_names, img_files):
    jo, bo = glb_read(old_p)
    jt, bt = glb_read(tmp_p)
    chunks = []          # new binary pieces
    bvs, accs = [], []

    def add_bv(data, src_bv):
        off = sum(len(c) for c in chunks)
        pad = (4 - off % 4) % 4
        if pad:
            chunks.append(b"\0" * pad); off += pad
        chunks.append(data)
        nb = {"buffer": 0, "byteOffset": off, "byteLength": len(data)}
        for k in ("byteStride", "target"):
            if src_bv is not None and k in src_bv:
                nb[k] = src_bv[k]
        bvs.append(nb)
        return len(bvs) - 1

    def bv_bytes(j, b, i):
        bv = j["bufferViews"][i]
        s = bv.get("byteOffset", 0)
        return b[s:s + bv["byteLength"]]

    def copy_acc(j, b, ai, cache):
        if (id(j), ai) in cache:
            return cache[(id(j), ai)]
        a = dict(j["accessors"][ai])
        a["bufferView"] = add_bv(bv_bytes(j, b, a["bufferView"]), j["bufferViews"][a["bufferView"]])
        accs.append(a)
        cache[(id(j), ai)] = len(accs) - 1
        return len(accs) - 1
    cache = {}
    tmp_by_name = {m["name"]: m for m in jt["meshes"]}
    for i, m in enumerate(jo["meshes"]):
        if m["name"] in mesh_names:
            prims = []
            mat = m["primitives"][0].get("material")
            for pr in tmp_by_name[m["name"]]["primitives"]:
                q = {"attributes": {k: copy_acc(jt, bt, v, cache) for k, v in pr["attributes"].items()},
                     "indices": copy_acc(jt, bt, pr["indices"], cache), "mode": pr.get("mode", 4)}
                if mat is not None:
                    q["material"] = mat
                prims.append(q)
            m["primitives"] = prims
        else:
            for pr in m["primitives"]:
                pr["attributes"] = {k: copy_acc(jo, bo, v, cache) for k, v in pr["attributes"].items()}
                if "indices" in pr:
                    pr["indices"] = copy_acc(jo, bo, pr["indices"], cache)
    for im in jo.get("images", []):
        if im.get("name") in img_files:
            data = open(img_files[im["name"]], "rb").read()
            im["bufferView"] = add_bv(data, None)
        else:
            im["bufferView"] = add_bv(bv_bytes(jo, bo, im["bufferView"]), None)
    jo["accessors"] = accs; jo["bufferViews"] = bvs
    binc = b"".join(chunks)
    jo["buffers"] = [{"byteLength": len(binc)}]
    glb_write(out_p, jo, binc)
    log("spliced", out_p, os.path.getsize(out_p))


# ---------------------------------------------------------------- main
def main():
    B.clear()
    chunk, rem, info = build_chunk()
    old = import_old()
    low, l1, drum = old[NAME], old[NAME + "_LOD1"], old["Drum"]
    low_src = dup(low, "low_src"); drum_src = dup(drum, "drum_src")   # untouched copies: texture transfer
    t_old = tris(low)
    head_old = sum(1 for p in low.data.polygons if -p.center.y > PB["head"][0] and p.center.z > PB["head"][1])
    prow_old = sum(1 for p in low.data.polygons if -p.center.y > LC)
    log("old LOD0", t_old, "prow(L>Lc)", prow_old, "head", head_old)
    weld(low)
    take_mid(low, PB["mid_take"])
    cut_low(low)
    bm = bmesh.new(); bm.from_mesh(low.data)
    na = len(ring_edges(bm, LC)); bm.free()
    base = tris(low)
    target = BUDGET - base - na - 50
    fr = None
    for it in range(4):
        if fr:
            bpy.data.objects.remove(fr)
        fr = make_front(rem, target)
        bm = bmesh.new(); bm.from_mesh(fr.data)
        nb = len(ring_edges(bm, LC + GAP)); bm.free()
        tot = base + tris(fr) + na + nb
        log("estimate", tot, "target", target)
        if tot <= BUDGET:
            break
        target -= (tot - BUDGET) + 10
    head_new = sum(1 for p in fr.data.polygons if -p.center.y > PB["head"][0] and p.center.z > PB["head"][1])
    prow_new = tris(fr)
    bridge(low, fr)
    def seam_open(ob):
        bm = bmesh.new(); bm.from_mesh(ob.data)
        n = sum(1 for e in bm.edges if e.is_boundary and all(abs(-v.co.y - LC) < 0.03 for v in e.verts)); bm.free()
        return n
    o0 = seam_open(low)
    B.cleanup_faces(low)    # the zip leaves folded / doubled faces in the section plane
    log("new LOD0", tris(low), "open edges at the seam before/after cleanup", o0, seam_open(low))
    if tris(low) > BUDGET:      # trim the new prow (selection decimate keeps the seam ring)
        nm = new_face_mask(low)
        sel_only(low)
        bpy.ops.object.mode_set(mode='EDIT')
        bpy.context.tool_settings.mesh_select_mode = (False, False, True)
        bm = bmesh.from_edit_mesh(low.data); bm.faces.ensure_lookup_table()
        for f in bm.faces:
            f.select_set(False)
        for f in bm.faces:
            if nm[f.index]:
                f.select_set(True)
        bmesh.update_edit_mesh(low.data)
        n_new = int(nm.sum())
        bpy.ops.mesh.decimate(ratio=(n_new - (tris(low) - BUDGET) - 6) / n_new)
        bpy.ops.object.mode_set(mode='OBJECT')
        log("trimmed new prow to fit:", tris(low))
    restore_bounds(low, low_src)
    # keep the crew space open (the mid collapse may have nudged a wall vertex)
    B.enforce_open(low)
    d_old, d_old2, d_new = uv_repack(low, drum, PB.get("head_gain", 2.0))
    sel_only(low); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(55), keep_sharp_edges=True)
    soften(low, 80)
    matl = low.data.materials[0]
    imgs = {n.image.name: n.image for n in matl.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image}
    ic = [i for k, i in imgs.items() if "BaseColor" in k][0]
    inn = [i for k, i in imgs.items() if "Normal" in k][0]
    old_c, old_n = img_px(ic), img_px(inn)
    baked = rebake_atlas(low, drum, l1, low_src, drum_src, chunk, rem, old_c, old_n)
    pc = os.path.join(TMP, NAME + "_BaseColor.jpg"); pn = os.path.join(TMP, NAME + "_Normal.jpg")
    save_jpg(baked['EMIT'], pc, 78, False); save_jpg(baked['NORMAL'], pn, 80, True)
    # export the new LOD0 alone (material with the new images), then splice it into the old GLB
    nic = bpy.data.images.load(pc); nin = bpy.data.images.load(pn); nin.colorspace_settings.is_data = True
    for n in matl.node_tree.nodes:
        if n.type == 'TEX_IMAGE' and n.image:
            n.image = nic if "BaseColor" in n.image.name else nin
    low.data.attributes.remove(low.data.attributes["newf"])
    drum.data.materials.clear(); drum.data.materials.append(matl)
    for o in list(bpy.context.scene.objects):
        o.select_set(o is low or o is drum)
    tmpg = os.path.join(TMP, NAME + "_lod0tmp.glb")
    bpy.ops.export_scene.gltf(filepath=tmpg, export_format='GLB', use_selection=True, export_yup=True,
                              export_apply=True, export_image_format='AUTO', export_tangents=False,
                              export_cameras=False, export_lights=False, export_animations=False,
                              export_draco_mesh_compression_enable=False, export_extras=False)
    os.makedirs(OUT, exist_ok=True)
    outp = os.path.join(OUT, NAME + ".glb")
    splice(OLD, tmpg, outp, (NAME, "Drum"), {NAME + "_BaseColor": pc, NAME + "_Normal": pn})
    os.remove(tmpg)
    rep = dict(boat=NAME, lod0_old=t_old, lod0_new=tris(low), prow_old=prow_old, prow_new=prow_new + na,
               head_old=head_old, head_new=head_new, texel_old=round(d_old, 1), texel_old_after_repack=round(d_old2, 1),
               texel_new_prow=round(d_new, 1), Lc=LC)
    json.dump(rep, open(os.path.join(TMP, "prow_%s.json" % BOAT), "w"), indent=1)
    log("REPORT", json.dumps(rep))
    # keep a small blend of the new prow sources for previews
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(TMP, "prow_%s.blend" % BOAT), compress=True)


if __name__ == "__main__":
    main()
