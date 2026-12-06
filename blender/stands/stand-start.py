"""FoxSports MTB: the START grandstand (SM_MTB_StandStart), built procedurally.

A half-circle stand of three tiers round the back of the start, open towards the trail (+Z in the game, -Y in Blender).
Faceted low-poly look: flat faces, per-face vertex colours (COLOR_0) in one material "Main", soft shading baked into the colours.

Contract (game coords, metres, origin = centre of the half circle at ground level):
  arc from 58 deg to 302 deg measured from +Z round through -Z; tier t top flat at y = 0.45 + 0.5 t over
  r = 9.075 + 1.05 t .. 10.125 + 1.05 t, clear 1.6 m above; everything within +-56 deg of +Z clear inside r = 14.

Usage (headless):
  blender -b --factory-startup -P stand-start.py -- export <dir>      -> <dir>/stand-start.glb, <dir>/stand-start-m.glb (+ .blend sources)
  blender -b --factory-startup -P stand-start.py -- preview <png>     -> 1600x1066 2x2 sheet (placeholder fans only in the preview)
In a live Blender: exec this file, then build(low=False) makes the object in the current scene.
"""
import math
import os
import sys

import bmesh
import bpy
from mathutils import Vector

# ---------------- palette (sRGB hex) ----------------
W1, W2, W3, WD = 0xb07a48, 0x9b6a3e, 0xc08a55, 0x7a5230
RED, YEL, CYA, PUR, GRN = 0xff4d6d, 0xffc23a, 0x36d6e0, 0x7b3fd1, 0x2fbf6a
CREAM, LANT = 0xf4ead2, 0xffd98a
SEC_COL = [RED, YEL, CYA, PUR]          # kick-board panels per seating section
PEN_COL = [RED, YEL, CYA, PUR, GRN]     # bunting

A0, A1 = 58.0, 302.0                    # the arc (deg from game +Z through -Z)
AISLES = [120.0, 180.0, 240.0]
TH = [0.45, 0.95, 1.45]                 # tier tops
R_IN = [9.075, 10.125, 11.175]          # tier inner edges (outer = +1.05)
KB_IN, KB_OUT, KB_TOP = 8.93, 9.08, 0.75    # front kick-board
WALL_OUT, WALL_TOP = 12.45, 2.45        # back wall (inner face = 12.225)
CAN_F, CAN_B = 8.70, 12.85              # canopy radial extent
POST_R0, POST_R1 = 12.30, 12.50


def zu(r):          # canopy underside height at radius r (rises towards the front)
    return 4.86 + (r - CAN_F) * (-0.70 / (CAN_B - CAN_F))


def zt(r):          # canopy top
    return zu(r) + 0.14


def srgb2lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hex_rgb(h):
    return ((h >> 16) & 255) / 255.0, ((h >> 8) & 255) / 255.0, (h & 255) / 255.0


class Geo:
    def __init__(self, K):
        self.K = K
        self.bm = bmesh.new()
        self.cid = self.bm.faces.layers.int.new("cid")
        self.kd = self.bm.faces.layers.int.new("kd")
        self.pal, self.palidx = [], {}

    def col(self, h):
        if h not in self.palidx:
            self.palidx[h] = len(self.pal)
            self.pal.append(h)
        return self.palidx[h]

    def P(self, r, a, z):          # polar (game angle a in rad) -> Blender point
        r *= self.K
        return Vector((r * math.sin(a), -r * math.cos(a), z))

    def er(self, a):
        return Vector((math.sin(a), -math.cos(a), 0.0))

    def et(self, a):
        return Vector((math.cos(a), math.sin(a), 0.0))

    def face(self, vs, h, kind=0):
        f = self.bm.faces.new(vs)
        f[self.cid] = self.col(h)
        f[self.kd] = kind
        return f

    def hexa(self, pts, cols, kind=0):
        """closed 8-corner solid: pts = 4 'start' corners then the 4 matching 'end' corners (each a loop).
        cols: one colour or a list of 6 (start, end, then the 4 sides)."""
        v = [self.bm.verts.new(p) for p in pts]
        if not isinstance(cols, (list, tuple)):
            cols = [cols] * 6
        self.face([v[0], v[1], v[2], v[3]], cols[0], kind)
        self.face([v[7], v[6], v[5], v[4]], cols[1], kind)
        for i in range(4):
            j = (i + 1) % 4
            self.face([v[i], v[i + 4], v[j + 4], v[j]], cols[2 + i], kind)

    def beam(self, A, B, w, h, side_hint, col, ext=0.0, kind=0):
        """box along A->B, width w along side_hint (made perpendicular), height h."""
        d = (B - A).normalized()
        A, B = A - d * ext, B + d * ext
        s = (side_hint - d * side_hint.dot(d)).normalized()
        u = s.cross(d).normalized()
        c = [s * (w / 2) + u * (h / 2), -s * (w / 2) + u * (h / 2), -s * (w / 2) - u * (h / 2), s * (w / 2) - u * (h / 2)]
        self.hexa([A + q for q in c] + [B + q for q in c], col, kind)

    def polar_box(self, a, r0, r1, hw, z0, z1, col, kind=0):
        e_r, e_t = self.er(a), self.et(a)
        K = self.K
        loop = lambda z: [e_r * r0 * K - e_t * hw + Vector((0, 0, z)), e_r * r1 * K - e_t * hw + Vector((0, 0, z)),
                          e_r * r1 * K + e_t * hw + Vector((0, 0, z)), e_r * r0 * K + e_t * hw + Vector((0, 0, z))]
        self.hexa(loop(z0) + loop(z1), col, kind)

    def sweep(self, prof, angs, colfn, caps=(None, None), kind_fn=None):
        """closed profile [(r, z)] swept over the angle list; colfn(seg, edge) -> (hex, kind)."""
        n = len(prof)
        rings = [[self.bm.verts.new(self.P(r, a, z)) for (r, z) in prof] for a in angs]
        for i in range(len(angs) - 1):
            for j in range(n):
                j2 = (j + 1) % n
                h, kind = colfn(i, j)
                self.face([rings[i][j], rings[i][j2], rings[i + 1][j2], rings[i + 1][j]], h, kind)
        if caps[0] is not None:
            self.face(list(reversed(rings[0])), caps[0], 0)
        if caps[1] is not None:
            self.face(rings[-1], caps[1], 0)

    def lathe(self, c, prof, sides, cols, rot=0.0):
        """closed solid of revolution about the vertical through c; prof [(rad, dz)] bottom->top; cols per band, then bottom/top caps."""
        rings = []
        for (rad, dz) in prof:
            rings.append([self.bm.verts.new(c + Vector((rad * math.cos(rot + 2 * math.pi * k / sides),
                                                         rad * math.sin(rot + 2 * math.pi * k / sides), dz))) for k in range(sides)])
        for b in range(len(rings) - 1):
            for k in range(sides):
                k2 = (k + 1) % sides
                self.face([rings[b][k], rings[b][k2], rings[b + 1][k2], rings[b + 1][k]], cols[b], 3 if cols[b] == LANT else 0)
        self.face(list(reversed(rings[0])), cols[-2], 0)
        self.face(rings[-1], cols[-1], 0)


def layout(low):
    hw = math.degrees(1.1 / 9.6) / 2           # aisle half-width (deg): 1.1 m wide at the first fan line
    secs, prev = [], A0
    for c in AISLES:
        secs.append((prev, c - hw))
        prev = c + hw
    secs.append((prev, A1))
    step = 6.7                                  # same arc facets in both versions (ring edges within 1 cm of the contract)
    angs, kinds = [], []
    for si, (a, b) in enumerate(secs):
        n = max(1, round((b - a) / step))
        for k in range(n):
            angs.append(a + (b - a) * k / n)
            kinds.append(si)
        if si < len(secs) - 1:
            angs.append(b)
            kinds.append(-1)
    angs.append(A1)
    seg_mean = (A1 - A0) / (len(angs) - 1)
    h = math.radians(seg_mean) / 2
    K = (1 + 1 / math.cos(h)) / 2               # vertex radius factor: chords straddle the contract radius
    return [math.radians(x) for x in angs], kinds, secs, K


def build(low=False, name="SM_MTB_StandStart", collection=None):
    angs, kinds, secs, K = layout(low)
    g = Geo(K)

    # ---------- 1. the stepped body: risers, plank tops, back wall (one closed sweep) ----------
    if low:
        prof = [(R_IN[0], -0.3), (R_IN[0], TH[0]), (R_IN[1], TH[0]), (R_IN[1], TH[1]), (R_IN[2], TH[1]), (R_IN[2], TH[2]),
                (R_IN[2] + 1.05, TH[2]), (R_IN[2] + 1.05, WALL_TOP), (WALL_OUT, WALL_TOP), (WALL_OUT, -0.3)]
        # edge roles
        roles = ["riser", "top0", "riser", "top0", "riser", "top0", "wallin", "walltop", "wallout1", "bottom"]
    else:
        prof, roles = [], []
        for t in range(3):
            prof.append((R_IN[t], -0.3 if t == 0 else TH[t - 1]))
            roles.append("riser")
            for b in range(3):
                prof.append((R_IN[t] + 0.35 * b, TH[t]))
                roles.append("top%d" % b)
        prof += [(R_IN[2] + 1.05, TH[2]), (R_IN[2] + 1.05, WALL_TOP), (WALL_OUT, WALL_TOP), (WALL_OUT, 1.6), (WALL_OUT, 0.65), (WALL_OUT, -0.3)]
        roles += ["wallin", "walltop", "wallout0", "wallout1", "wallout2", "bottom"]
    tier_of_edge = []
    t = -1
    for rl in roles:
        if rl == "riser":
            t += 1
        tier_of_edge.append(t)

    def body_col(i, j):
        rl, aisle = roles[j], kinds[i] < 0
        if rl == "riser":
            return (YEL if aisle else W2), 0
        if rl.startswith("top"):
            if aisle:
                return W3, 1
            b = int(rl[3])
            alt = (i + tier_of_edge[j] + b) % 2
            return (W1 if alt else W3), 1
        return {"wallin": W2, "walltop": W3, "wallout0": W2, "wallout1": W1, "wallout2": W2, "bottom": WD}[rl], 0
    g.sweep(prof, angs, body_col, caps=(W2, W2))

    # ---------- 2. kick-board along the front of each seating section (gaps at the aisles) ----------
    if low:
        kprof = [(KB_IN, -0.25), (KB_OUT, -0.25), (KB_OUT, KB_TOP), (KB_IN, KB_TOP)]
    else:
        kprof = [(KB_IN, -0.25), (KB_OUT, -0.25), (KB_OUT, KB_TOP), (KB_IN, KB_TOP), (KB_IN, 0.60)]
    for si in range(len(secs)):
        idx = [i for i, k in enumerate(kinds) if k == si]
        sub = angs[idx[0]: idx[-1] + 2]
        pc = SEC_COL[si]

        def kcol(i, j, pc=pc):
            if j == 0:
                return WD, 0
            if j == 1:
                return W2, 0
            if j == 2:
                return W3, 0
            if low:
                return pc, 0
            return (W1, 0) if j == 3 else (pc, 0)
        g.sweep(kprof, sub, kcol, caps=(WD, WD))
        if not low:     # battens at every joint of the kick-board
            for a in sub:
                g.polar_box(a, KB_IN - 0.035, KB_IN + 0.02, 0.04, -0.2, KB_TOP - 0.03, WD)

    # ---------- 3. aisle steps in front of the kick-board gaps ----------
    for c in AISLES:
        g.polar_box(math.radians(c), 8.66, KB_OUT, 0.5, -0.25, 0.225, W3)

    # ---------- 4. roof posts on the back wall, rafters, braces; pilasters between ----------
    NP = 19
    post_angs = [math.radians(A0 + (A1 - A0) * k / (NP - 1)) for k in range(NP)]
    # (the end posts stand centred on the arc ends: corner posts, still > 57 deg from +Z)
    for a in post_angs:
        g.polar_box(a, POST_R0, POST_R1, 0.1, -0.25, zu(POST_R0) + 0.04, WD)
        # rafter under the canopy: top 3 cm inside the canopy, vertical end faces
        rb, rf = 12.55, 8.84
        e_r, e_t = g.er(a), g.et(a)
        loop = lambda r: [e_r * r * K - e_t * 0.07 + Vector((0, 0, zu(r) - 0.15)), e_r * r * K + e_t * 0.07 + Vector((0, 0, zu(r) - 0.15)),
                          e_r * r * K + e_t * 0.07 + Vector((0, 0, zu(r) + 0.03)), e_r * r * K - e_t * 0.07 + Vector((0, 0, zu(r) + 0.03))]
        g.hexa(loop(rb) + loop(rf), WD)
        # diagonal brace from the post to the rafter
        A = e_r * (12.40 * K) + Vector((0, 0, 3.25))
        B = e_r * (10.9 * K) + Vector((0, 0, zu(10.9) - 0.08))
        g.beam(A, B, 0.1, 0.1, e_t, WD, ext=0.06)
    if not low:
        for k in range(NP - 1):
            a = math.radians(A0 + (A1 - A0) * (k + 0.5) / (NP - 1))
            g.polar_box(a, POST_R0, POST_R1, 0.09, -0.25, WALL_TOP + 0.17, WD)

    # ---------- 5. the canopy: striped fabric roof on the rafters ----------
    cprof = [(CAN_F, zu(CAN_F)), (CAN_B, zu(CAN_B)), (CAN_B, zt(CAN_B)), (CAN_F, zt(CAN_F))]
    if low:
        cangs = angs
    else:
        cangs = []
        for i in range(len(angs) - 1):
            cangs += [angs[i], (angs[i] + angs[i + 1]) / 2]
        cangs.append(angs[-1])
    g.sweep(cprof, cangs, lambda i, j: ((GRN if i % 2 == 0 else CREAM), 2), caps=(GRN, GRN))

    if not low:
        # ---------- 6. scalloped valance: little hanging triangles under the canopy's front edge ----------
        rv, L = 8.775, (math.radians(A1 - A0)) * 8.775 * K
        nt = int(L / 0.5)
        for k in range(nt):
            a = math.radians(A0) + (k + 0.5) / nt * math.radians(A1 - A0)
            e_r, e_t = g.er(a), g.et(a)
            ztop, zb = zu(rv) + 0.03, zu(rv) - 0.22
            tri = lambda r: [e_r * r * K - e_t * 0.225 + Vector((0, 0, ztop)), e_r * r * K + e_t * 0.225 + Vector((0, 0, ztop)),
                             e_r * r * K + Vector((0, 0, zb))]
            f, b = tri(rv - 0.015), tri(rv + 0.015)
            v = [g.bm.verts.new(p) for p in f + b]
            c = GRN if k % 2 == 0 else CREAM
            g.face([v[0], v[1], v[2]], c, 2)
            g.face([v[5], v[4], v[3]], c, 2)
            for i in range(3):
                i2 = (i + 1) % 3
                g.face([v[i], v[i + 3], v[i2 + 3], v[i2]], c, 2)

        # ---------- 7. lanterns hanging from each rafter tip ----------
        for a in post_angs:
            e_r = g.er(a)
            rl = 8.95
            rbot = zu(rl) - 0.15
            cz = rbot - 0.40
            cpt = e_r * (rl * K) + Vector((0, 0, cz))
            g.beam(cpt + Vector((0, 0, 0.13)), e_r * (rl * K) + Vector((0, 0, rbot + 0.03)), 0.025, 0.025, g.et(a), WD)
            g.lathe(cpt, [(0.06, -0.15), (0.10, -0.11), (0.10, 0.07), (0.13, 0.09), (0.04, 0.16)], 6,
                    [WD, LANT, WD, WD, WD, WD], rot=a)

        # ---------- 8. bunting between the roof posts, above the back wall ----------
        pc = 0
        for k in range(NP - 1):
            a0, a1 = post_angs[k], post_angs[k + 1]
            P0 = g.er(a0) * (12.40 * K) + Vector((0, 0, 3.45))
            P2 = g.er(a1) * (12.40 * K) + Vector((0, 0, 3.45))
            P1 = (P0 + P2) / 2 + Vector((0, 0, -0.30))
            up = Vector((0, 0, 1))
            for (A, B, w) in ((P0, P1, 0.025), (P1, P2, 0.019)):
                d = (B - A).normalized()
                side = d.cross(up).normalized()
                g.beam(A, B, w, w, side, CREAM, ext=0.012)
            for tpar in (0.16, 0.34, 0.66, 0.84):
                if tpar < 0.5:
                    A, B, tt = P0, P1, tpar * 2
                else:
                    A, B, tt = P1, P2, (tpar - 0.5) * 2
                d = (B - A).normalized()
                side = d.cross(up).normalized()
                c = A.lerp(B, tt)
                hw = 0.13
                top0, top1 = c - d * hw, c + d * hw
                tip = c + Vector((0, 0, -0.30))
                pts = [top0, top1, tip]
                f = [p + side * 0.005 for p in pts]
                b = [p - side * 0.005 for p in pts]
                v = [g.bm.verts.new(p) for p in f + b]
                col = PEN_COL[pc % len(PEN_COL)]
                pc += 1
                g.face([v[0], v[1], v[2]], col, 0)
                g.face([v[5], v[4], v[3]], col, 0)
                for i in range(3):
                    i2 = (i + 1) % 3
                    g.face([v[i], v[i + 3], v[i2 + 3], v[i2]], col, 0)

    return finish(g, name, collection)


def shade(kind, n, p, K):
    if kind == 3:
        return 1.0
    if kind == 2:                                   # canopy fabric: underside in its own shade
        return 1.0 if n.z > 0.3 else (0.74 if n.z < -0.3 else 0.9)
    if kind == 1:                                   # tier tops: darker towards the next riser
        r = math.hypot(p.x, p.y) / K
        f = min(1.0, max(0.0, ((r - R_IN[0]) % 1.05) / 1.05))
        return 1.0 - 0.18 * f ** 1.6
    if n.z > 0.7:
        return 1.0
    if n.z < -0.7:
        return 0.58
    s = 0.6 + 0.4 * min(1.0, max(0.0, (p.z + 0.3) / 2.2)) ** 0.7
    rh = math.hypot(p.x, p.y)
    if rh > 1e-6 and (p.x * n.x + p.y * n.y) / rh > 0.5:   # faces looking away from the trail (behind)
        s *= 0.88
    return s


def finish(g, name, collection):
    bm = g.bm
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    ng = [f for f in bm.faces if len(f.verts) > 4]
    if ng:
        bmesh.ops.triangulate(bm, faces=ng, quad_method="BEAUTY", ngon_method="BEAUTY")
    bm.normal_update()
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    # per-corner colours with the baked shading
    attr = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
    cid = me.attributes["cid"].data
    kd = me.attributes["kd"].data
    cols = []
    for poly in me.polygons:
        h = g.pal[cid[poly.index].value]
        base = hex_rgb(h)
        k = kd[poly.index].value
        for li in poly.loop_indices:
            p = me.vertices[me.loops[li].vertex_index].co
            s = shade(k, poly.normal, p, g.K)
            cols.append((li, [srgb2lin(min(1.0, c * s)) for c in base] + [1.0]))
    for li, c in cols:
        attr.data[li].color = c
    me.color_attributes.active_color = attr
    me.color_attributes.render_color_index = me.color_attributes.find("Col")
    me.attributes.remove(me.attributes["cid"])
    me.attributes.remove(me.attributes["kd"])
    for poly in me.polygons:
        poly.use_smooth = False
    bm.free()
    me.materials.append(main_material())
    ob = bpy.data.objects.new(name, me)
    (collection or bpy.context.scene.collection).objects.link(ob)
    return ob


def main_material():
    m = bpy.data.materials.get("Main")
    if m:
        return m
    m = bpy.data.materials.new("Main")
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    ca = nt.nodes.new("ShaderNodeVertexColor")
    ca.layer_name = "Col"
    ca.location = (-300, 200)
    nt.links.new(ca.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.8
    bsdf.inputs["Metallic"].default_value = 0.0
    return m


# ---------------- headless entry points ----------------
def _clear():
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    for coll in (bpy.data.meshes, bpy.data.materials, bpy.data.cameras, bpy.data.lights):
        for d in list(coll):
            coll.remove(d)


def export(outdir):
    os.makedirs(outdir, exist_ok=True)
    res = {}
    for low, fn in ((False, "stand-start.glb"), (True, "stand-start-m.glb")):
        _clear()
        ob = build(low=low)
        bpy.ops.object.select_all(action="DESELECT")
        ob.select_set(True)
        bpy.context.view_layer.objects.active = ob
        path = os.path.join(outdir, fn)
        bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_yup=True, export_apply=True,
                                  export_vertex_color="ACTIVE", export_normals=True, export_texcoords=False,
                                  export_materials="EXPORT", export_draco_mesh_compression_enable=False, export_animations=False,
                                  export_skins=False, export_morph=False, export_cameras=False, export_lights=False)
        bpy.ops.wm.save_as_mainfile(filepath=path.replace(".glb", ".blend"))
        res[fn] = {"tris": sum(len(p.vertices) - 2 for p in ob.data.polygons), "bytes": os.path.getsize(path)}
    print("EXPORT", res)


def fans_mesh(K):
    """placeholder block fans on the tier centre lines, like the game's (preview only)."""
    import random
    rnd = random.Random(7)
    bm = bmesh.new()
    cl = bm.faces.layers.int.new("cid")
    pal = [RED, YEL, CYA, PUR, GRN, 0xf07a2a, 0xffffff & 0xf4f0e8]
    skin = [0xf2c9a0, 0xd9a070, 0x8d5a3b]
    allc = pal + skin
    a0, a1 = math.radians(A0), math.radians(A1)

    def box(c, sx, sy, sz, rot, ci):
        r = bmesh.ops.create_cube(bm, size=1.0)
        vs = r["verts"]
        for v in vs:
            v.co = Vector((v.co.x * sx, v.co.y * sy, v.co.z * sz))
            x, y = v.co.x, v.co.y
            v.co.x, v.co.y = x * math.cos(rot) - y * math.sin(rot), x * math.sin(rot) + y * math.cos(rot)
            v.co += c
        for f in {f for v in vs for f in v.link_faces}:
            f[cl] = ci
    for t, th in enumerate(TH):
        r = 9.6 + t * 1.05
        n = int(r * (a1 - a0) / 1.5)
        for k in range(n):
            a = a0 + (a1 - a0) * (k + 0.5) / n
            p = Vector((r * math.sin(a), -r * math.cos(a), th))
            ci = rnd.randrange(len(pal))
            box(p + Vector((0, 0, 0.31)), 0.42, 0.26, 0.62, a, ci)
            box(p + Vector((0, 0, 1.0)), 0.7, 0.11, 0.11, a, ci)
            box(p + Vector((0, 0, 0.79)), 0.3, 0.3, 0.3, a, len(pal) + rnd.randrange(len(skin)))
    me = bpy.data.meshes.new("PreviewFans")
    bm.to_mesh(me)
    bm.free()
    attr = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
    cid = me.attributes["cid"].data
    for poly in me.polygons:
        c = [srgb2lin(x) for x in hex_rgb(allc[cid[poly.index].value])] + [1.0]
        for li in poly.loop_indices:
            attr.data[li].color = c
    me.materials.append(main_material())
    ob = bpy.data.objects.new("PreviewFans", me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def preview(png):
    _clear()
    sc = bpy.context.scene
    ob = build(low=False)
    fans_mesh(1.0)
    # ground
    gm = bpy.data.meshes.new("Ground")
    gm.from_pydata([(-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)], [], [(0, 1, 2, 3)])
    gmat = bpy.data.materials.new("GroundMat")
    gmat.use_nodes = True
    gb = next(n for n in gmat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    gb.inputs["Base Color"].default_value = [srgb2lin(c) for c in hex_rgb(0x79b04e)] + [1]
    gb.inputs["Roughness"].default_value = 0.95
    gm.materials.append(gmat)
    sc.collection.objects.link(bpy.data.objects.new("Ground", gm))
    # warm evening light
    sun = bpy.data.lights.new("Sun", "SUN")
    sun.energy = 3.2
    sun.color = (1.0, 0.80, 0.58)
    sun.angle = math.radians(3)
    so = bpy.data.objects.new("Sun", sun)
    so.rotation_euler = (math.radians(62), 0, math.radians(-35))
    sc.collection.objects.link(so)
    w = sc.world or bpy.data.worlds.new("World")
    sc.world = w
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.78, 0.62, 0.46, 1)
    bg.inputs["Strength"].default_value = 0.9
    try:
        sc.render.engine = "BLENDER_EEVEE"
    except TypeError:
        sc.render.engine = "BLENDER_EEVEE_NEXT"
    sc.view_settings.view_transform = "AgX" if "AgX" in [i.identifier for i in sc.view_settings.bl_rna.properties["view_transform"].enum_items] else "Standard"
    sc.render.resolution_x, sc.render.resolution_y = 800, 533
    sc.render.image_settings.file_format = "PNG"
    cam_d = bpy.data.cameras.new("Cam")
    cam = bpy.data.objects.new("Cam", cam_d)
    sc.collection.objects.link(cam)
    sc.camera = cam
    shots = [  # (location, look-at, lens) in Blender coords (game x, -z, y)
        ((0, -6, 2.5), (0, 8, 2.2), 18),            # from the start platform, looking back up the trail
        ((19, -21, 15), (0, 2, 1.0), 26),           # high 3/4
        ((27, -2, 3.5), (0, 0, 1.8), 30),           # side
        ((-6, 30, 7), (0, 0, 1.6), 28),             # back
    ]
    tiles = []
    base = os.path.splitext(png)[0]
    for k, (loc, tgt, lens) in enumerate(shots):
        cam.location = loc
        cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        cam_d.lens = lens
        sc.render.filepath = "%s_%d.png" % (base, k)
        bpy.ops.render.render(write_still=True)
        tiles.append(sc.render.filepath)
    # 2x2 sheet
    W, H = 1600, 1066
    import array
    sheet = array.array("f", [0.0] * (W * H * 4))
    for k, fp in enumerate(tiles):
        im = bpy.data.images.load(fp)
        tw, th_ = im.size
        px = array.array("f", [0.0] * (tw * th_ * 4))
        im.pixels.foreach_get(px)
        ox = (k % 2) * 800
        oy = (1 - k // 2) * 533       # image rows start at the bottom
        for y in range(th_):
            dst = ((oy + y) * W + ox) * 4
            src = y * tw * 4
            sheet[dst: dst + tw * 4] = px[src: src + tw * 4]
        bpy.data.images.remove(im)
    out = bpy.data.images.new("sheet", W, H, alpha=False)
    out.pixels.foreach_set(sheet)
    out.filepath_raw = png
    out.file_format = "PNG"
    out.save()
    for fp in tiles:
        os.remove(fp)
    print("PREVIEW", png)


if __name__ == "__main__" and "--" in sys.argv:
    args = sys.argv[sys.argv.index("--") + 1:]
    if args and args[0] == "export":
        export(args[1])
    elif args and args[0] == "preview":
        preview(args[1])
