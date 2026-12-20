"""Jungle Climb (canyon) OLD RUINS kit (B1, 20 Dec 2026): weathered carved stone pieces for the canyon wall, in the lit
low-poly look of the canyon holds and the question slab. Run headless:
  blender -b --factory-startup -P ru_build.py -- --outdir <dir> [--blend <file.blend>] [--only arch,pillar,...]
writes <dir>/climb2-ruin-{arch,pillar,blocks,steps,face}.glb.

Frame (glTF): x across, +y up, +z out of the wall. Every piece's back is flat on the plane z 0 (wall contact); the
origin is on the wall at the piece's bottom centre (y 0 = the ledge or foot). Stone is a cool grey-sand (#d8d2c4 on faces
toward the player, lighter tops, darker sides), carved grooves are darker by vertex colour, moss sits on some tops.
Blocks are bevelled boxes with a little random weathering (chipped, uneven) that overlap their neighbours by 1 cm (no
coplanar contact faces). One material M_Climb2_Ruin, extras {"canyon": true} (climb.js draws canyon kits lit, smooth with
the GLB's hard edges). No text, no symbols.
"""
import bpy, bmesh, math, sys, os, json, random
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def arg(k, d=None):
    return argv[argv.index(k) + 1] if k in argv else d
OUTDIR, BLEND = arg("--outdir"), arg("--blend")
ONLY = arg("--only", "arch,pillar,blocks,steps,face").split(",")
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)


def lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def B(x, y, z):
    return Vector((x, -z, y))


def G(v):
    """Blender -> glTF (x, y up, z out)"""
    return Vector((v.x, v.z, -v.y))


PAL = {k: lin(v) for k, v in {
    "front": "#c4bfb3", "top": "#d3cfc4", "side": "#a39d91", "bevel": "#b4aea2", "under": "#938c80", "flute": "#aca69a",
    "groove": "#7b7367", "deep": "#665e54", "door": "#6d6358", "moss": "#6f9e4c", "moss2": "#86b35c"}.items()}

MAT = bpy.data.materials.new("M_Climb2_Ruin")
_bs = next(n for n in MAT.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
_ca = MAT.node_tree.nodes.new("ShaderNodeVertexColor"); _ca.layer_name = "Col"
MAT.node_tree.links.new(_ca.outputs["Color"], _bs.inputs["Base Color"])
_bs.inputs["Roughness"].default_value = 0.92; _bs.inputs["Metallic"].default_value = 0.0
MAT["canyon"] = True


def h01(*a):
    """a stable hash in [0, 1)"""
    x = math.sin(sum((i + 1) * 12.9898 * v for i, v in enumerate(a)) + 78.233) * 43758.5453
    return x - math.floor(x)


class Piece:
    """collects faces with colours (a bmesh int face layer keeps the colour through every op)"""
    def __init__(self, seed):
        self.bm = bmesh.new()
        self.lay = self.bm.faces.layers.int.new("_cid")
        self.pal = []
        self.rnd = random.Random(seed)

    def cid(self, c):
        if c not in self.pal:
            self.pal.append(c)
        return self.pal.index(c)

    def add(self, src, colour, moss=0.0):
        """copy a temp bmesh in; colour(face_normal_gltf, centre_gltf, face) -> colour or None for the stone default"""
        vm = {v: self.bm.verts.new(v.co) for v in src.verts}
        lay = src.faces.layers.int.get("_tag")
        top_y = max(G(v.co).y for v in src.verts)
        for f in src.faces:
            nf = self.bm.faces.new([vm[v] for v in f.verts])
            n, c = G(f.normal), G(f.calc_center_median())
            tag = f[lay] if lay else 0
            col = colour(n, c, tag) if colour else None
            if col is None:
                col = stone(n, c, tag, top_y, moss)
            nf[self.lay] = self.cid(col)

    def finish(self, name, sharp=32):
        bm = self.bm
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3], quad_method="BEAUTY", ngon_method="BEAUTY")
        for f in bm.faces:
            f.smooth = True
        for e in bm.edges:
            if len(e.link_faces) == 2:
                f1, f2 = e.link_faces
                if f1[self.lay] != f2[self.lay] or e.calc_face_angle(0) > math.radians(sharp):
                    e.smooth = False
        bm.normal_update()
        uvl = bm.loops.layers.uv.verify()
        for f in bm.faces:
            ax = max(range(3), key=lambda k: abs(f.normal[k]))
            for l in f.loops:
                co = l.vert.co
                uv = (co.y, co.z) if ax == 0 else ((co.x, co.z) if ax == 1 else (co.x, co.y))
                l[uvl].uv = (uv[0] * 0.5 + 0.5, uv[1] * 0.5 + 0.5)
        cid = [f[self.lay] for f in bm.faces]
        me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
        attr = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
        for p in me.polygons:
            c = self.pal[cid[p.index]]
            for li in p.loop_indices:
                attr.data[li].color = (*c, 1.0)
        me.materials.append(MAT)
        return bpy.data.objects.new(name, me)


def stone(n, c, tag, top_y, moss):
    """the default stone colour by the face direction; moss on some tops and just under top edges"""
    if tag == 1:
        return PAL["groove"]
    if tag == 2:
        return PAL["deep"]
    if tag == 3:
        return PAL["door"]
    if tag == 4 and abs(n.y) < 0.5:
        return PAL["flute"]
    if n.y > 0.65:
        if moss and h01(c.x, c.y, c.z) < moss:
            return PAL["moss"]
        return PAL["top"]
    if n.y < -0.6:
        return PAL["under"]
    if n.z > 0.75:
        if moss and c.y > top_y - 0.07 and h01(c.x * 3.1, c.y, c.z) < moss * 0.8:
            return PAL["moss2"]
        return PAL["front"]
    if n.y > 0.3 and moss and h01(c.x * 1.7, c.y, c.z * 2.3) < moss:
        return PAL["moss2"]                              # moss creeping over the top chamfers
    if n.z > 0.3 or abs(n.y) > 0.3:
        return PAL["bevel"]
    return PAL["side"]


def block(P, outline, y0, y1, bev=0.035, jit=0.012, z0=0.0, depth=None, m=None, colour=None, moss=0.0, carve=None):
    """a bevelled, weathered block.
    outline: [(x, z)...] footprint (glTF x, z: z >= 0 against the wall) extruded y0 -> y1, or, with depth set, an
    outline [(x, y)...] in the wall plane extruded z0 -> z0 + depth. m: an extra glTF matrix. carve(bm, tag_layer):
    optional extra carving on the temp bmesh before it is copied."""
    bm = bmesh.new()
    tag = bm.faces.layers.int.new("_tag")
    if depth is None:
        a = [bm.verts.new(B(x, y0, z)) for x, z in outline]
        b = [bm.verts.new(B(x, y1, z)) for x, z in outline]
    else:
        a = [bm.verts.new(B(x, y, z0)) for x, y in outline]
        b = [bm.verts.new(B(x, y, z0 + depth)) for x, y in outline]
    n = len(outline)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([a[i], a[j], b[j], b[i]])
    bm.faces.new(b); bm.faces.new(a[::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bev > 0:
        bmesh.ops.bevel(bm, geom=list(bm.verts) + list(bm.edges), offset=bev, segments=1, affect="EDGES", profile=0.5,
                        clamp_overlap=True)
    if carve:
        carve(bm, tag)
    for v in bm.verts:                                   # weathering: small random dents, the back stays on z 0
        g = G(v.co)
        if g.z < 1e-4:
            dz = 0.0
        else:
            dz = P.rnd.uniform(-jit, jit * 0.4)
        v.co += B(P.rnd.uniform(-jit, jit) * 0.6, P.rnd.uniform(-jit, jit) * 0.6, dz)
    if m is not None:
        for v in bm.verts:
            g = m @ G(v.co)
            v.co = B(g.x, g.y, g.z)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.normal_update()
    P.add(bm, colour, moss)
    bm.free()


def rect(x0, x1, z0, z1):
    return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


def groove_panel(inset=0.06, depth=0.025, inner=0.05, faces_fn=None):
    """carve: on the block's front faces (normal +z), inset a border, then cut a groove ring (dark) around a raised panel"""
    def carve(bm, tag):
        bm.normal_update()
        fronts = [f for f in bm.faces if G(f.normal).z > 0.9 and f.calc_area() > 0.02]
        if faces_fn:
            fronts = faces_fn(fronts)
        for f in fronts:
            r = bmesh.ops.inset_region(bm, faces=[f], thickness=inset, depth=0.0)
            r2 = bmesh.ops.inset_region(bm, faces=[f], thickness=0.025, depth=-depth)
            for fa in r2["faces"]:
                fa[tag] = 1
            r3 = bmesh.ops.inset_region(bm, faces=[f], thickness=0.0, depth=depth * 0.8)
            for fa in r3["faces"]:
                fa[tag] = 1
    return carve


def bands(n=2, depth=0.025, w=0.05):
    """carve: n horizontal groove lines across each front face (cut by loop cuts, then pushed in)"""
    def carve(bm, tag):
        bm.normal_update()
        fronts = [f for f in bm.faces if G(f.normal).z > 0.9 and f.calc_area() > 0.02]
        for f in fronts:
            ys = [G(v.co).y for v in f.verts]
            lo, hi = min(ys), max(ys)
            cuts = []
            for k in range(n):
                yc = lo + (hi - lo) * (k + 1) / (n + 1)
                cuts += [yc - w / 2, yc + w / 2]
            geom = [f] + list(f.edges) + list(f.verts)
            for yc in cuts:
                res = bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-5, plane_co=B(0, yc, 0), plane_no=B(0, 1, 0))
                geom = [g for g in res["geom"] if isinstance(g, (bmesh.types.BMFace, bmesh.types.BMEdge, bmesh.types.BMVert))]
            bm.normal_update()
            for k in range(n):
                yc = lo + (hi - lo) * (k + 1) / (n + 1)
                strip = [g for g in geom if isinstance(g, bmesh.types.BMFace) and g.is_valid and G(g.normal).z > 0.9
                         and abs(G(g.calc_center_median()).y - yc) < w / 2 - 1e-4]
                if strip:
                    r = bmesh.ops.inset_region(bm, faces=strip, thickness=0.0, depth=-depth)
                    for fa in strip + r["faces"]:
                        fa[tag] = 2
    return carve


# ------------------------------------------------------------------ arch: a broken temple doorway, ~3 m
def arch():
    P = Piece(3)
    D = 0.5
    # plinths
    block(P, rect(-1.33, -0.74, 0, D + 0.06), 0.0, 0.30, bev=0.04, moss=0.35)
    block(P, rect(0.74, 1.33, 0, D + 0.06), 0.0, 0.30, bev=0.04, moss=0.35)
    # jambs: stacked blocks (overlap 1 cm), a little offset for wear
    hs = [0.29, 0.70, 1.10, 1.50, 1.86]
    for side in (-1, 1):
        for k in range(len(hs) - 1):
            if side == 1 and k == 3:
                continue                                   # the right jamb's top block has fallen
            off = (P.rnd.uniform(-0.02, 0.02))
            x0, x1 = (-1.26 + off, -0.80 + off) if side < 0 else (0.80 + off, 1.26 + off)
            block(P, rect(x0, x1, 0, D), hs[k], hs[k + 1] + 0.01, moss=0.25 if k == 3 else 0.0,
                  carve=bands(1) if k == 1 else None)
    # arch ring: voussoirs on a half-circle (inner r 0.9, outer r 1.38) centred at y 2.18; two missing on the right
    cy, ri, ro, N = 1.85, 0.80, 1.24, 7
    for k in range(N):
        if k in (0, 1):                                  # k counts from the right: the broken side
            continue
        a0, a1 = math.pi * k / N, math.pi * (k + 1) / N
        a0 -= 0.004; a1 += 0.004
        pts = [(ri * math.cos(a0), cy + ri * math.sin(a0)), (ro * math.cos(a0), cy + ro * math.sin(a0)),
               (ro * math.cos(a1), cy + ro * math.sin(a1)), (ri * math.cos(a1), cy + ri * math.sin(a1))]
        block(P, pts, 0, 0, depth=D, bev=0.03, moss=0.5 if k >= 4 else 0.2,
              carve=None)
    # keystone stub broken off: a chunk sitting on the right jamb
    block(P, [(0.84, 1.49), (1.22, 1.49), (1.18, 1.72), (0.90, 1.78)], 0, 0, depth=D - 0.04, bev=0.03, moss=0.6)
    # the doorway's dark recess, set into the wall: a thin round-topped slab at the back, under the arch
    door = [(-0.82, 0.30), (0.82, 0.30)] + [(0.82 * math.cos(math.pi * k / 10), cy + 0.82 * math.sin(math.pi * k / 10)) for k in range(11)]
    block(P, door, 0, 0, depth=0.03, bev=0.0, jit=0.0, colour=lambda n, c, t: PAL["door"])
    # fallen voussoir at the foot, tipped
    mt = Matrix.Translation((0.55, 0.06, 0.48)) @ Matrix.Rotation(math.radians(18), 4, "Z")   # leans on the plinth
    block(P, [(-0.24, 0.0), (0.24, 0.0), (0.18, 0.30), (-0.18, 0.30)], 0, 0, depth=0.36, bev=0.03, m=mt, moss=0.5)
    return [P.finish("SM_RuinArch")]


# ------------------------------------------------------------------ pillar ~2.5 m (3/4 round against the wall) + stump
def drum(P, x, y0, y1, r, zc, broken=False, seed=0, flutes=16, moss=0.0, zcut=0.0):
    rnd = random.Random(seed)
    bm = bmesh.new()
    tag = bm.faces.layers.int.new("_tag")
    def ring(y, rr, jy=0.0):
        out = []
        for i in range(flutes):
            a = 2 * math.pi * i / flutes
            k = rr * (1.0 if i % 2 == 0 else 0.90)      # flutes: alternate radius
            out.append(bm.verts.new(B(x + k * math.cos(a), y + rnd.uniform(-jy, jy), zc + k * math.sin(a))))
        return out
    lo = ring(y0, r * 1.02)
    mid = ring(y0 + 0.06, r)
    hi = ring(y1, r * 0.985, jy=0.13 if broken else 0.0)
    rings = [lo, mid, hi]
    for a, b in zip(rings, rings[1:]):
        for i in range(flutes):
            j = (i + 1) % flutes
            if a[i] is b[i]:
                continue
            fa = bm.faces.new([a[i], a[j], b[j], b[i]])
            if i % 2:
                fa[tag] = 4
    bm.faces.new(lo[::-1])
    if broken:
        c = bm.verts.new(B(x, y1 - 0.05, zc))
        for i in range(flutes):
            j = (i + 1) % flutes
            bm.faces.new([hi[i], hi[j], c])
    else:
        bm.faces.new(rings[-1])
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    # cut the back off flat on z 0
    geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
    res = bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-5, plane_co=B(0, 0, zcut), plane_no=B(0, 0, 1), clear_inner=True)
    edges = [e for e in res["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
    if edges:
        bmesh.ops.holes_fill(bm, edges=edges)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.normal_update()
    P.add(bm, None, moss)
    bm.free()


def pillar():
    P = Piece(5)
    R, ZC = 0.27, 0.16
    block(P, rect(-0.42, 0.42, 0, 0.62), 0.0, 0.26, bev=0.04, moss=0.3)               # plinth
    block(P, rect(-0.36, 0.36, 0, 0.55), 0.25, 0.38, bev=0.03)                          # base moulding
    drum(P, 0, 0.37, 1.10, R, ZC, seed=1)
    drum(P, 0, 1.09, 1.82, R, ZC, seed=2, zcut=0.004)   # (4 mm off the wall: its back cap must not overlap its neighbours')
    drum(P, 0, 1.81, 2.48, R * 0.99, ZC, broken=True, seed=3, moss=0.45)
    a = P.finish("SM_RuinPillar")
    S = Piece(6)
    block(S, rect(-0.40, 0.40, 0, 0.60), 0.0, 0.24, bev=0.04, moss=0.3)
    drum(S, 0, 0.23, 0.62, R, ZC, broken=True, seed=7, moss=0.6)
    s = S.finish("SM_RuinStump")
    s.location = B(1.15, 0, 0)                           # the stump beside the pillar (its own node, move it freely)
    return [a, s]


# ------------------------------------------------------------------ blocks: a fallen carved lintel + carved blocks
def blocks():
    P = Piece(8)
    # the lintel lies along the ledge, its back to the wall: carved border + a row of raised square bosses
    block(P, rect(-1.10, 1.10, 0, 0.46), 0.0, 0.48, bev=0.04, moss=0.35, carve=groove_panel(inset=0.07, depth=0.03))
    for k in range(5):                                   # bosses on the lintel's panel
        x = -0.72 + 0.36 * k
        block(P, [(x - 0.07, 0.17), (x + 0.07, 0.17), (x + 0.07, 0.31), (x - 0.07, 0.31)], 0, 0, depth=0.035, z0=0.445,
              bev=0.012, jit=0.002)
    # two carved blocks stacked at the right end, one tipped block at the left
    block(P, rect(1.18, 1.68, 0, 0.50), 0.0, 0.50, bev=0.035, carve=bands(2), moss=0.2)
    block(P, rect(1.22, 1.62, 0, 0.42), 0.49, 0.86, bev=0.035, moss=0.7)
    mt = Matrix.Translation((-1.30, 0.05, 0.30)) @ Matrix.Rotation(math.radians(-12), 4, "Z")   # leans on the lintel
    block(P, rect(-0.26, 0.26, -0.25, 0.25), 0.0, 0.44, bev=0.035, m=mt, carve=groove_panel(inset=0.05, depth=0.025), moss=0.5)
    return [P.finish("SM_RuinBlocks")]


# ------------------------------------------------------------------ steps cut into a ledge, ~2 m
def steps():
    P = Piece(11)
    n, W, H, Dp = 5, 2.0, 1.25, 0.62
    for k in range(n):
        x0 = -W / 2 + k * W / n - (0.01 if k else 0)
        y1 = H * (k + 1) / n
        block(P, rect(x0, -W / 2 + (k + 1) * W / n, 0, Dp - 0.02 * (k % 2)), 0.0, y1, bev=0.035, moss=0.45,
              jit=0.015)
    # a cheek stone on the high side and a broken tread chunk on the floor
    block(P, rect(W / 2 - 0.02, W / 2 + 0.26, 0, Dp + 0.04), 0.0, H + 0.18, bev=0.04, moss=0.5, carve=bands(2))
    mt = Matrix.Translation((-1.08, 0.0, 0.42)) @ Matrix.Rotation(math.radians(25), 4, "Y")   # against the first step
    block(P, rect(-0.16, 0.16, -0.12, 0.12), 0.0, 0.16, bev=0.03, m=mt, moss=0.4)
    return [P.finish("SM_RuinSteps")]


# ------------------------------------------------------------------ face: a calm guardian relief, ~2 m
def face():
    P = Piece(13)
    # backing slab with a carved border
    block(P, rect(-0.95, 0.95, 0, 0.22), 0.0, 2.0, bev=0.05, carve=groove_panel(inset=0.08, depth=0.03), moss=0.4)
    # the face: a flattened ellipsoid bulging out of the slab
    cx, cy, rx, ry, rz, zc = 0.0, 1.0, 0.62, 0.78, 0.30, 0.17
    bm = bmesh.new(); bm.faces.layers.int.new("_tag")
    bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=12, radius=1.0)
    for v in bm.verts:
        v.co = B(cx + v.co.x * rx, cy + v.co.z * ry, zc + (-v.co.y) * rz)
    res = bmesh.ops.bisect_plane(bm, geom=list(bm.verts) + list(bm.edges) + list(bm.faces), dist=1e-5,
                                 plane_co=B(0, 0, 0.12), plane_no=B(0, 0, 1), clear_inner=True)
    edges = [e for e in res["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
    bmesh.ops.holes_fill(bm, edges=edges)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.normal_update()
    P.add(bm, lambda n, c, t: PAL["front"] if n.z > 0.55 else (PAL["top"] if n.y > 0.5 else (PAL["bevel"] if n.z > 0.15 else PAL["side"])))
    bm.free()

    def zs(x, y, lift=0.0):
        t = 1 - ((x - cx) / rx) ** 2 - ((y - cy) / ry) ** 2
        return zc + rz * math.sqrt(max(t, 0.0)) + lift
    def feature(pts, y_or_none, depth, colour, lift, bev=0.015):
        # a flat carved shape following the face surface: extrude a wall-plane outline from just under to just over it
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
        zmid = zs(sum(xs) / len(xs), sum(ys) / len(ys))
        block(P, pts, 0, 0, depth=depth, z0=zmid - depth + lift, bev=bev, jit=0.0, colour=colour)
    def arc(x0, x1, y, sag, th, n=6):
        top = [(x0 + (x1 - x0) * i / n, y - sag * math.sin(math.pi * i / n)) for i in range(n + 1)]
        bot = [(x, yy - th) for x, yy in top[::-1]]
        return top + bot
    dark = lambda n, c, t: PAL["groove"] if n.z > 0.5 else PAL["deep"]
    # calm closed eyes (gentle downward arcs) and brows
    for s in (-1, 1):
        feature(arc(s * 0.36 if s < 0 else 0.12, -0.12 if s < 0 else 0.36, 1.12, 0.05, 0.035), None, 0.05, dark, 0.012)
        feature([(s * 0.40, 1.30), (s * 0.10, 1.33), (s * 0.10, 1.38), (s * 0.40, 1.36)][:: (1 if s > 0 else -1)], None, 0.09, None, 0.03)
        # round cheeks
        bmc = bmesh.new(); bmc.faces.layers.int.new("_tag")
        bmesh.ops.create_uvsphere(bmc, u_segments=8, v_segments=6, radius=1.0)
        for v in bmc.verts:
            v.co = B(s * 0.36 + v.co.x * 0.15, 0.86 + v.co.z * 0.12, zs(s * 0.36, 0.86) - 0.05 + (-v.co.y) * 0.08)
        bmc.normal_update(); P.add(bmc, None); bmc.free()
        # ears: rounded slabs at the sides
        block(P, [(s * 0.58, 0.92), (s * 0.74, 0.95), (s * 0.76, 1.22), (s * 0.60, 1.26)][:: (1 if s > 0 else -1)], 0, 0,
              depth=0.24, z0=0.10, bev=0.03, jit=0.004)
    # a broad nose: a small wedge
    feature([(-0.09, 0.86), (0.09, 0.86), (0.05, 1.10), (-0.05, 1.10)], None, 0.12, None, 0.06, bev=0.02)
    # a gentle smile
    feature(arc(-0.24, 0.24, 0.72, 0.07, 0.04, n=8), None, 0.05, dark, 0.010)
    # headband: a row of blocks across the brow top
    for k in range(5):
        x = -0.48 + 0.24 * k
        yb = 1.55 + 0.08 * math.cos((x / 0.6) * math.pi / 2)
        block(P, [(x - 0.11, yb - 0.10), (x + 0.11, yb - 0.10), (x + 0.11, yb + 0.12), (x - 0.11, yb + 0.12)], 0, 0,
              depth=0.16, z0=zs(x, yb) - 0.10, bev=0.025, jit=0.004, moss=0.5 if k in (0, 3) else 0.0)
    return [P.finish("SM_RuinFace", sharp=40)]


report = {}
for key, fn in [("arch", arch), ("pillar", pillar), ("blocks", blocks), ("steps", steps), ("face", face)]:
    if key not in ONLY:
        continue
    fname = "climb2-ruin-" + key
    objs = fn()
    c = bpy.data.collections.new(fname); bpy.context.scene.collection.children.link(c)
    for o in objs:
        c.objects.link(o)
    bpy.context.view_layer.update()
    report[fname] = {"tris": {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in objs if o.type == "MESH"},
                     "size": {o.name: [round(o.dimensions.x, 2), round(o.dimensions.z, 2), round(o.dimensions.y, 2)] for o in objs}}
    if OUTDIR:
        for x in bpy.data.objects:
            x.select_set(False)
        for o in objs:
            o.select_set(True)
        path = os.path.join(OUTDIR, fname + ".glb")
        bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_yup=True, export_apply=True,
                                  export_animations=False, export_extras=True, export_cameras=False, export_lights=False,
                                  export_vertex_color="ACTIVE")
        report[fname]["bytes"] = os.path.getsize(path)
    for o in objs:
        o["glb_name"] = o.name
        o.name = o.name + "__" + key
if BLEND:
    bpy.ops.wm.save_as_mainfile(filepath=BLEND)
print("@@JSON@@" + json.dumps(report))
