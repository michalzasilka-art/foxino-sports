"""FoxSports winter podium: shared style (colours, PBR materials, bevel sizes, part builders).

Used by build_podium_duo.py (lane D) and by the SOLO podium build, so both models look the same.
Import from a headless Blender run:
    import sys; sys.path.insert(0, r"<...>/blender/podium/source"); import podium_style as PS
Blender axes: X right, Y back, Z up (glTF: +Y up, the front faces +Z = Blender -Y).

Contract (BRIEF-podium-winter.md):
  * block = metal top plate (full block width x 0.9 deep, its top at the block height) on a navy body
    that is inset by BODY_INSET on the open sides (flush where two blocks touch)
  * "Stand_N" empty at the top centre of the plate; "Face_N" quad + material on the recessed front panel,
    UVs 0-1 seen from the front; "Medal_N" coin with the embossed place number; all bulbs in one mesh "glow".
  * material names must not contain glow/window/lit/bulb/lamp except the bulbs ("glow"): winter.js swaps
    those to unlit.
"""
import math

import bmesh
import bpy
from mathutils import Matrix, Vector

# ---------------------------------------------------------------- colours (sRGB hex)
NAVY = "#13207a"          # glossy deep navy body
GOLD = "#f2b632"          # 1st place plate + coin (metal)
SILVER = "#d4d9e2"        # 2nd place plate + coin (metal)
BRONZE = "#d0814a"        # (spare: 3rd place)
SNOW = "#eef3fc"          # cool blue-white snow
BULB = "#ffc24a"          # warm bulb glow
GOLD_DEEP = "#c58716"     # recessed coin field (the embossed digit stays bright Gold)
SILVER_DEEP = "#98a1b3"
WIRE = GOLD               # the light string wire + bulb sockets use the Gold material

# ---------------------------------------------------------------- PBR values
ROUGH_NAVY = 0.24
ROUGH_METAL = 0.26
ROUGH_SNOW = 0.8
GLOW_STRENGTH = 2.0

# ---------------------------------------------------------------- sizes (metres)
DEPTH = 0.90              # plate depth (front to back)
PLATE_T = 0.11            # top plate thickness
PLATE_R = 0.05            # plate edge radius
PLATE_SEGS = 4
BODY_INSET = 0.03         # body inset under the plate overhang (open sides, front, back)
BODY_SINK = 0.01          # body top goes this far up into the plate (no gap, no coplanar faces)
BODY_R = 0.05             # body corner radius
BODY_SEGS = 4
PANEL_FRAME = 0.035       # front panel frame width
PANEL_DEPTH = 0.006       # front panel recess
FACE_GAP = 0.0015         # Face quad in front of the recessed panel (QA: >1 mm z-fight eps, <2 mm contact tol)
FACE_BOTTOM = 0.095       # Face quad bottom (above the snow drift)
FACE_TOP_GAP = 0.025      # gap between the coin and the Face quad
FACE_SIDE = 0.045         # Face quad side margin inside the body front
SEAM_GAP = 0.004          # gap between two touching bodies (no hidden back-to-back faces, > 1 mm QA eps)

WIRE_R = 0.0035           # light string wire radius
WIRE_END_DROP = 0.012     # wire ends below the plate underside
WIRE_SAG = 0.04          # wire sag at the middle
WIRE_END_IN = 0.07        # wire ends in from the body edges
BULB_R = 0.026             # bulb radius (scaled 1.2 tall)
BULBS_PER_BLOCK = 3
SOCKET_R = 0.009
SOCKET_H = 0.012

COIN_R = {1: 0.095, 2: 0.088, 3: 0.085}
COIN_T = 0.022            # coin thickness (rim)
COIN_SINK = 0.004         # coin back sunk into the panel
COIN_GAP = 0.004          # gap below the middle bulb
DIGIT_SIZE = 1.6         # font size relative to the coin radius
DIGIT_EXTRUDE = 0.004

SNOW_RES = 0.011          # metaball resolution before decimation
SNOW_TOP_REACH = 0.17     # snow on the plate stays this close to the plate's side ends (middle stays clear)


# ---------------------------------------------------------------- helpers
def srgb(hexstr, a=1.0):
    h = hexstr.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return (*lin, a)


def _principled(name):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    return m, nt, bsdf


def material(name, hexcol, rough, metal=0.0, emit=0.0):
    m, nt, b = _principled(name)
    b.inputs["Base Color"].default_value = srgb(hexcol)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = srgb(hexcol)
        b.inputs["Emission Strength"].default_value = emit
    m.diffuse_color = srgb(hexcol)
    return m


def placeholder_image(name="FacePlaceholder", hexcol=NAVY, path=None):
    """8x8 navy JPEG so gltfpack keeps the Face quads' UVs (it drops UVs of untextured meshes)."""
    img = bpy.data.images.get(name)
    if img:
        return img
    img = bpy.data.images.new(name, 8, 8, alpha=False)
    img.pixels[:] = list(srgb_display(hexcol)) * 64
    if path:
        img.filepath_raw = path
        img.file_format = "JPEG"
        img.save()
        img.source = "FILE"
        img.reload()
    img.pack()
    return img


def srgb_display(hexstr):
    h = hexstr.lstrip("#")
    # image pixels of a byte image are stored as sRGB display values
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)) + (1.0,)


def face_material(name, img):
    m, nt, b = _principled(name)
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.interpolation = "Linear"
    tex.location = (-400, 300)
    nt.links.new(tex.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = ROUGH_NAVY
    m.diffuse_color = srgb(NAVY)
    return m


def materials(tmp_dir=None):
    """All shared materials by key. Face materials are made per model with face_material()."""
    return {
        "navy": material("Navy", NAVY, ROUGH_NAVY),
        "gold": material("Gold", GOLD, ROUGH_METAL, metal=1.0),
        "silver": material("Silver", SILVER, ROUGH_METAL, metal=1.0),
        "snow": material("Snow", SNOW, ROUGH_SNOW),
        "glow": material("glow", BULB, 0.4, emit=GLOW_STRENGTH),
        "gold_deep": material("GoldDeep", GOLD_DEEP, 0.4, metal=1.0),
        "silver_deep": material("SilverDeep", SILVER_DEEP, 0.4, metal=1.0),
    }


def link(ob, parent=None, coll=None):
    (coll or bpy.context.scene.collection).objects.link(ob)
    if parent:
        ob.parent = parent
    return ob


def mesh_object(name, bm, mat_list, smooth_angle=None, parent=None):
    me = bpy.data.meshes.new(name)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    for m in mat_list:
        me.materials.append(m)
    me.shade_smooth()
    if smooth_angle is not None:
        me.set_sharp_from_angle(angle=math.radians(smooth_angle))
    ob = bpy.data.objects.new(name, me)
    return link(ob, parent)


def box_uv(me, scale=1.0):
    """Box projection by dominant face normal (no zero-area UV faces)."""
    uv = me.uv_layers.get("UVMap") or me.uv_layers.new(name="UVMap")
    for p in me.polygons:
        n = p.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        for li in p.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            if ax == 0:
                u, v = co.y * (1 if n.x < 0 else -1), co.z
            elif ax == 1:
                u, v = co.x * (1 if n.y < 0 else -1), co.z
            else:
                u, v = co.x, co.y * (1 if n.z > 0 else -1)
            uv.data[li].uv = (u * scale + 0.5, v * scale + 0.5)


def smart_uv(obs, margin=0.01):
    """Non-overlapping UVs (Smart UV Project) for untextured parts; run headless after the build."""
    vl = bpy.context.view_layer
    for ob in obs:
        for o in vl.objects:
            o.select_set(False)
        vl.objects.active = ob
        ob.select_set(True)
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=margin, scale_to_bounds=False)
        bpy.ops.object.mode_set(mode="OBJECT")
        ob.select_set(False)


def weighted_normals(ob):
    md = ob.modifiers.new("WeightedNormal", "WEIGHTED_NORMAL")
    md.mode = "FACE_AREA"
    md.weight = 50
    md.keep_sharp = True
    return md


# ---------------------------------------------------------------- part builders
def rounded_box(lo, hi, r, segs):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    lo, hi = Vector(lo), Vector(hi)
    for v in bm.verts:
        v.co = Vector(lo[i] + (v.co[i] + 0.5) * (hi[i] - lo[i]) for i in range(3))
    bmesh.ops.bevel(bm, geom=list(bm.edges) + list(bm.verts), offset=r, offset_type="OFFSET",
                    segments=segs, profile=0.5, affect="EDGES", clamp_overlap=True)
    return bm


def body(name, x0, x1, top, mat, parent=None):
    """Navy body with a softly recessed front panel. Front = -Y."""
    y0 = -DEPTH / 2 + BODY_INSET
    bm = rounded_box((x0, y0, 0.0), (x1, -y0, top), BODY_R, BODY_SEGS)
    front = max((f for f in bm.faces if f.normal.y < -0.999), key=lambda f: f.calc_area())
    bmesh.ops.inset_individual(bm, faces=[front], thickness=PANEL_FRAME, depth=-PANEL_DEPTH,
                               use_even_offset=True)
    ob = mesh_object(name, bm, [mat], smooth_angle=40, parent=parent)
    weighted_normals(ob)
    box_uv(ob.data)
    return ob


def body_panel(x0, x1, top):
    """(panel x0, x1, z0, z1, y) of the recessed front panel of body()."""
    y = -DEPTH / 2 + BODY_INSET + PANEL_DEPTH
    m = BODY_R + PANEL_FRAME
    return x0 + m, x1 - m, m, top - m, y


def plate(name, x0, x1, h, mat, parent=None):
    bm = rounded_box((x0, -DEPTH / 2, h - PLATE_T), (x1, DEPTH / 2, h), PLATE_R, PLATE_SEGS)
    ob = mesh_object(name, bm, [mat], smooth_angle=40, parent=parent)
    weighted_normals(ob)
    box_uv(ob.data)
    return ob


def face_quad(name, x0, x1, z0, z1, y, mat, parent=None):
    """Upright quad facing -Y (glTF +Z), UV (0,0) bottom-left .. (1,1) top-right as seen from the front."""
    bm = bmesh.new()
    vs = [bm.verts.new(c) for c in ((x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1))]
    f = bm.faces.new(vs)
    uvl = bm.loops.layers.uv.new("UVMap")
    for l, uv in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        l[uvl].uv = uv
    ob = mesh_object(name, bm, [mat], parent=parent)
    ob.data.shade_flat()
    return ob


def _spin_profile(profile, steps):
    """Revolve [(radius, y)] about the Y axis; returns a welded bmesh."""
    bm = bmesh.new()
    vs = [bm.verts.new((r, y, 0.0)) for r, y in profile]
    es = [bm.edges.new((vs[i], vs[i + 1])) for i in range(len(vs) - 1)]
    bmesh.ops.spin(bm, geom=vs + es, cent=(0, 0, 0), axis=(0, 1, 0), angle=2 * math.pi,
                   steps=steps, use_merge=True, use_duplicate=False)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-6)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges[:], dist=1e-7)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return bm


def coin_profile(r):
    """Coin with a rounded raised rim and a flat field; back at y=0, front toward -Y."""
    return [(0.0, -0.016), (r - 0.017, -0.016), (r - 0.0135, -0.0195), (r - 0.0095, -COIN_T),
            (r - 0.004, -0.0212), (r - 0.0005, -0.0175), (r, -0.013), (r, -0.004),
            (r - 0.003, -0.0003), (r - 0.006, 0.0), (0.0, 0.0)]


def digit_mesh(ch, size, extrude):
    """Embossable digit mesh centred on the origin, facing -Y, upright (+Z).
    "1" is drawn as an outline (flag + foot, like the approved art); other digits use Blender's font."""
    if ch == "1":
        cu = bpy.data.curves.new("digit_1", "CURVE")
        cu.dimensions = "2D"
        cu.fill_mode = "BOTH"
        hgt = size * 0.74
        outline = [(-0.27, 0.0), (0.27, 0.0), (0.27, 0.15), (0.1, 0.15), (0.1, 1.0), (-0.07, 1.0),
                   (-0.3, 0.83), (-0.3, 0.65), (-0.08, 0.77), (-0.08, 0.15), (-0.27, 0.15)]
        sp = cu.splines.new("POLY")
        sp.points.add(len(outline) - 1)
        for p, (x, y) in zip(sp.points, outline):
            p.co = (x * hgt, y * hgt, 0.0, 1.0)
        sp.use_cyclic_u = True
    else:
        cu = bpy.data.curves.new("digit_" + ch, "FONT")
        cu.body = ch
        cu.size = size
        cu.align_x = "CENTER"
        cu.align_y = "CENTER"
        cu.offset = size * 0.05           # thicker, chunkier strokes
    cu.extrude = extrude
    cu.bevel_depth = 0.002
    cu.bevel_resolution = 1
    cu.resolution_u = 5
    tmp = bpy.data.objects.new("digit_tmp", cu)
    bpy.context.scene.collection.objects.link(tmp)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
    bpy.data.objects.remove(tmp)
    bpy.data.curves.remove(cu)
    bm = bmesh.new()
    bm.from_mesh(me)
    bpy.data.meshes.remove(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-6)
    # glyph extents -> exact centring
    lo = Vector((min(v.co.x for v in bm.verts), min(v.co.y for v in bm.verts), 0))
    hi = Vector((max(v.co.x for v in bm.verts), max(v.co.y for v in bm.verts), 0))
    c = (lo + hi) / 2
    bmesh.ops.translate(bm, verts=bm.verts[:], vec=-c)
    bmesh.ops.rotate(bm, verts=bm.verts[:], cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(90), 3, "X"))
    ngons = [f for f in bm.faces if len(f.verts) > 4]
    if ngons:
        bmesh.ops.triangulate(bm, faces=ngons, quad_method="BEAUTY", ngon_method="BEAUTY")
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return bm, (hi - lo)


def medal(name, place, cx, zc, panel_y, mat, field_mat=None, parent=None, steps=40):
    """Round metal coin with the embossed place number, its back sunk COIN_SINK into the panel."""
    r = COIN_R[place]
    bm = _spin_profile(coin_profile(r), steps)
    if field_mat is not None:
        for f in bm.faces:
            if all(abs(v.co.y + 0.016) < 1e-5 for v in f.verts):
                f.material_index = 1
    dbm, ext = digit_mesh(str(place), r * DIGIT_SIZE, DIGIT_EXTRUDE)
    # digit: back sunk into the field (-0.016), front proud of it, below the rim top
    dy = -0.016 - (DIGIT_EXTRUDE - 0.0025)
    bmesh.ops.translate(dbm, verts=dbm.verts[:], vec=(0, dy, 0))
    append_bm(bm, dbm)
    bmesh.ops.translate(bm, verts=bm.verts[:], vec=(cx, panel_y + COIN_SINK, zc))
    ob = mesh_object(name, bm, [mat] + ([field_mat] if field_mat is not None else []), smooth_angle=35,
                     parent=parent)
    box_uv(ob.data, scale=4.0)
    return ob, r, ext


def wire_points(x0, x1, z_end, sag, y, n=28):
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append(Vector((x0 + (x1 - x0) * t, y, z_end - sag * (1 - (2 * t - 1) ** 2))))
    return pts


def tube_bm(pts, radius, sides=8):
    """Closed (capped) tube along a polyline."""
    cu = bpy.data.curves.new("tube_tmp", "CURVE")
    cu.dimensions = "3D"
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for p, c in zip(sp.points, pts):
        p.co = (c.x, c.y, c.z, 1.0)
    cu.bevel_depth = radius
    cu.bevel_resolution = max(0, sides // 4 - 1)
    cu.use_fill_caps = True
    tmp = bpy.data.objects.new("tube_tmp", cu)
    bpy.context.scene.collection.objects.link(tmp)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
    bpy.data.objects.remove(tmp)
    bpy.data.curves.remove(cu)
    bm = bmesh.new()
    bm.from_mesh(me)
    bpy.data.meshes.remove(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-6)
    ng = [f for f in bm.faces if len(f.verts) > 4]
    if ng:
        bmesh.ops.triangulate(bm, faces=ng)
    return bm


def append_bm(dst, src):
    me = bpy.data.meshes.new("tmp_append")
    src.to_mesh(me)
    src.free()
    dst.from_mesh(me)
    bpy.data.meshes.remove(me)


def light_string(x0, x1, plate_bottom, panel_y):
    """(wire bmesh incl. sockets, bulbs bmesh, middle-bulb bottom z) for one block front."""
    y_wire = panel_y - PANEL_DEPTH - WIRE_R * 0.9      # resting on the panel frame
    z_end = plate_bottom - WIRE_END_DROP
    pts = wire_points(x0, x1, z_end, WIRE_SAG, y_wire)
    wire = tube_bm(pts, WIRE_R, sides=8)
    bulbs = bmesh.new()
    mid_bottom = None
    n = BULBS_PER_BLOCK
    for k in range(n):
        t = 0.08 + 0.84 * k / (n - 1)
        x = x0 + (x1 - x0) * t
        zw = z_end - WIRE_SAG * (1 - (2 * t - 1) ** 2)
        yb = panel_y - BULB_R - 0.003
        # socket: short cylinder from the wire down, forward to the bulb
        sb = bmesh.new()
        bmesh.ops.create_cone(sb, cap_ends=True, cap_tris=True, segments=12, radius1=SOCKET_R,
                              radius2=SOCKET_R * 0.9, depth=SOCKET_H)
        bmesh.ops.translate(sb, verts=sb.verts[:], vec=(x, (y_wire + yb) / 2, zw - SOCKET_H * 0.35))
        append_bm(wire, sb)
        zb = zw - SOCKET_H * 0.35 - SOCKET_H / 2 - BULB_R * 1.2 + 0.004
        bb = bmesh.new()
        bmesh.ops.create_uvsphere(bb, u_segments=14, v_segments=9, radius=BULB_R)
        bmesh.ops.scale(bb, verts=bb.verts[:], vec=(1, 1, 1.2))
        bmesh.ops.translate(bb, verts=bb.verts[:], vec=(x, yb, zb))
        append_bm(bulbs, bb)
        if k == n // 2:
            mid_bottom = zb - BULB_R * 1.2
    return wire, bulbs, mid_bottom


# ---------------------------------------------------------------- snow
MB_K = 0.575   # visible radius of a lone metaball ball = MB_K * radius (threshold 0.6, stiffness 2)


def snow_mesh(name, blobs, target_tris, z_cut=None, res=SNOW_RES, seed=0):
    """Metaball snow -> smoothed, decimated mesh. blobs: [(center, visible_radius, (sx, sy, sz))]."""
    mb = bpy.data.metaballs.new(name + "_mb")
    mb.resolution = res
    mb.render_resolution = res
    mb.threshold = 0.6
    for c, vr, s in blobs:
        e = mb.elements.new()
        e.type = "ELLIPSOID"
        e.co = c
        e.radius = vr / MB_K
        e.stiffness = 2.0
        e.size_x, e.size_y, e.size_z = s
    ob = bpy.data.objects.new(name + "mbobj", mb)
    bpy.context.scene.collection.objects.link(ob)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    bpy.data.objects.remove(ob)
    bpy.data.metaballs.remove(mb)
    tmp = bpy.data.objects.new(name + "_tmp", me)
    bpy.context.scene.collection.objects.link(tmp)
    sm = tmp.modifiers.new("smooth", "SMOOTH")
    sm.factor, sm.iterations = 0.6, 6
    ntri = sum(len(p.vertices) - 2 for p in me.polygons)
    dec = tmp.modifiers.new("dec", "DECIMATE")
    dec.ratio = min(1.0, target_tris / max(1, ntri))
    dg = bpy.context.evaluated_depsgraph_get()
    me2 = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
    bpy.data.objects.remove(tmp)
    bpy.data.meshes.remove(me)
    bm = bmesh.new()
    bm.from_mesh(me2)
    bpy.data.meshes.remove(me2)
    if z_cut is not None:
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-5, plane_co=(0, 0, z_cut), plane_no=(0, 0, 1),
                               clear_inner=True)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges[:], dist=1e-5)
    ng = [f for f in bm.faces if len(f.verts) > 4]
    if ng:
        bmesh.ops.triangulate(bm, faces=ng)
    loose = [v for v in bm.verts if not v.link_faces]
    if loose:
        bmesh.ops.delete(bm, geom=loose, context="VERTS")
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return bm


def rnd(seed):
    """Small deterministic random generator (no global random state)."""
    s = [seed * 2654435761 % 4294967296 or 1]

    def f(a=0.0, b=1.0):
        s[0] = (1103515245 * s[0] + 12345) % 2147483648
        return a + (b - a) * s[0] / 2147483648
    return f


def plate_snow_blobs(x0, x1, h, ends=("L", "R"), seed=1):
    """Puffy snow pillows on the plate's side ends, draping over the corners; the middle stays clear."""
    R = rnd(seed)
    out = []
    y_front, y_back = -DEPTH / 2, DEPTH / 2
    for end in ends:
        xe = x0 if end == "L" else x1
        sgn = 1 if end == "L" else -1
        # soft ridge along the side end (strongly overlapping, elongated along the end)
        n = 6
        for i in range(n):
            y = y_front + 0.10 + (DEPTH - 0.20) * i / (n - 1) + R(-0.015, 0.015)
            out.append(((xe + sgn * R(0.055, 0.07), y, h - 0.004), R(0.062, 0.074), (1.0, 1.5, 0.55)))
        for yc, ys in ((y_front, -1), (y_back, 1)):
            # big corner cap, a little outside the corner so it drapes over both edges
            out.append(((xe + sgn * 0.045, yc - ys * 0.045, h - 0.006), 0.082, (1.0, 1.0, 0.62)))
            # tongue along the front/back edge
            out.append(((xe + sgn * 0.14, yc - ys * 0.04, h - 0.004), 0.055, (1.35, 1.0, 0.5)))
            out.append(((xe + sgn * 0.20, yc - ys * 0.035, h - 0.006), 0.04, (1.3, 1.0, 0.45)))
            # drip hanging over the corner edge
            out.append(((xe + sgn * 0.035, yc + ys * 0.004, h - 0.05), 0.03, (1.25, 1.0, 1.3)))
            out.append(((xe + sgn * 0.10, yc + ys * 0.003, h - 0.035), 0.024, (1.4, 1.0, 1.2)))
        # a drip over the side edge
        for k in range(2):
            y = y_front + 0.3 + 0.3 * k + R(-0.03, 0.03)
            out.append(((xe - sgn * 0.004, y, h - 0.035), R(0.026, 0.03), (1.0, 1.4, 1.2)))
    return out


def base_drift_blobs(x0, x1, sides=("F", "L", "R"), seed=2):
    """Soft, rounded snow drift hugging the bottom of a body (front and the open sides)."""
    R = rnd(seed)
    out = []
    yf = -DEPTH / 2 + BODY_INSET
    if "F" in sides:
        n = max(7, int((x1 - x0) / 0.1) + 1)
        for i in range(n):
            x = x0 + 0.02 + (x1 - x0 - 0.04) * i / (n - 1) + R(-0.01, 0.01)
            out.append(((x, yf - R(0.0, 0.008), 0.0), R(0.072, 0.088), (1.5, 0.9, 1.25)))
    for s, xs in (("L", x0), ("R", x1)):
        if s not in sides:
            continue
        sgn = -1 if s == "L" else 1
        out.append(((xs + sgn * 0.005, yf + 0.005, 0.0), 0.085, (1.0, 1.0, 1.0)))   # round the corner
        n = 6
        for i in range(n):
            y = yf + 0.08 + (DEPTH - 2 * BODY_INSET - 0.2) * i / (n - 1) + R(-0.015, 0.015)
            out.append(((xs - sgn * 0.004, y, 0.0), R(0.07, 0.08) * (1 - 0.3 * i / (n - 1)), (0.9, 1.5, 1.2)))
    return out
