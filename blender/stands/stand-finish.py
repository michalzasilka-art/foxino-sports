"""MTB finish grandstand (FoxSports mountain bike, sport=mtb).

One straight 11 m stand section, faceted low-poly, one material "Main", per-face vertex colours
(COLOR_0) with baked soft occlusion. Blender axes: X along the trail, -Y = front (glTF +Z, towards
the trail), +Y = back (glTF -Z), Z up. Origin at ground level under the front centre.
Tier t spans y = t..t+1 with a flat top at z = 0.45 / 0.95 / 1.45.

Headless:  blender -b --factory-startup -P stand-finish.py -- --out <dir> [--preview <png>]
  writes <dir>/stand-finish.glb (FULL, <= 5000 tris) and <dir>/stand-finish-m.glb (LOW, <= 2000 tris)
Live:      exec this file with __name__ != "__main__", then call make_object(scene, low=False).
"""
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

NAME = "SM_MTB_StandFinish"


# ---------------------------------------------------------------- palette (sRGB hex, as in the game)
def H(h):
    return ((h >> 16 & 255) / 255, (h >> 8 & 255) / 255, (h & 255) / 255)


def lin(c):
    c = max(0.0, min(1.0, c))
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


W1, W2, W3, WD = H(0xb07a48), H(0x9b6a3e), H(0xc08a55), H(0x7a5230)
TEAM = [H(0xff4d6d), H(0xffc23a), H(0x36d6e0), H(0x7b3fd1), H(0x2fbf6a)]
CREAM = H(0xf4e6c6)
LAMP = H(0xffd36b)
TOP = [0.45, 0.95, 1.45]          # tier tops (contract)


def roof_u(y):
    """underside of the canopy fabric: rises towards the front"""
    return 3.80 + (3.35 - y) * 0.2


class Builder:
    def __init__(self):
        self.bm = bmesh.new()
        self.cid = self.bm.faces.layers.int.new("cid")
        self.pal = []

    def c(self, col):
        if col not in self.pal:
            self.pal.append(col)
        return self.pal.index(col)

    def _close(self, faces):
        bmesh.ops.recalc_face_normals(self.bm, faces=faces)
        return faces

    # axis-aligned box; cols: a colour or a dict by side (+x -x +y -y +z -z, 'all' default)
    def box(self, x0, x1, y0, y1, z0, z1, cols, M=None, skip=()):
        P = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
             (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
        if M is not None:
            P = [M @ Vector(p) for p in P]
        v = [self.bm.verts.new(p) for p in P]
        sides = {"-z": (0, 3, 2, 1), "+z": (4, 5, 6, 7), "-y": (0, 1, 5, 4),
                 "+y": (2, 3, 7, 6), "-x": (3, 0, 4, 7), "+x": (1, 2, 6, 5)}
        fs = []
        for k, ids in sides.items():
            if k in skip:
                continue
            f = self.bm.faces.new([v[i] for i in ids])
            col = cols.get(k, cols.get("all")) if isinstance(cols, dict) else cols
            f[self.cid] = self.c(col)
            fs.append(f)
        if not skip:
            self._close(fs)
        return fs

    # beam (box) from p0 to p1 with cross-section w (sideways) x h (up)
    def beam(self, p0, p1, w, h, cols):
        p0, p1 = Vector(p0), Vector(p1)
        d = p1 - p0
        L = d.length
        ax = d.normalized()
        up = Vector((0, 0, 1)) if abs(ax.z) < 0.95 else Vector((1, 0, 0))
        side = ax.cross(up).normalized()
        up2 = side.cross(ax).normalized()
        M = Matrix((
            (ax.x, side.x, up2.x, p0.x),
            (ax.y, side.y, up2.y, p0.y),
            (ax.z, side.z, up2.z, p0.z),
            (0, 0, 0, 1)))
        return self.box(0, L, -w / 2, w / 2, -h / 2, h / 2, cols, M=M)

    # (y,z) profile extruded along x with cuts xs; colfn(edge_i, seg_i, p_a, p_b) -> colour
    def extrude(self, prof, xs, colfn, capcol=None):
        rings = [[self.bm.verts.new((x, y, z)) for (y, z) in prof] for x in xs]
        n = len(prof)
        fs = []
        for s in range(len(xs) - 1):
            A, B = rings[s], rings[s + 1]
            for i in range(n):
                j = (i + 1) % n
                f = self.bm.faces.new((A[i], A[j], B[j], B[i]))
                f[self.cid] = self.c(colfn(i, s, prof[i], prof[j]))
                fs.append(f)
        if capcol is not None:
            for R in (rings[0], rings[-1]):
                f = self.bm.faces.new(R)
                f[self.cid] = self.c(capcol)
                fs.append(f)
            self._close(fs)
        else:
            # open ends: orient by the profile's winding
            bmesh.ops.recalc_face_normals(self.bm, faces=fs)
        return fs

    # n-gon prism (lantern parts), axis z
    def prism(self, cx, cy, z0, z1, r0, r1, n, col, capcols=None):
        lo = [self.bm.verts.new((cx + r0 * math.cos(2 * math.pi * k / n + 0.3), cy + r0 * math.sin(2 * math.pi * k / n + 0.3), z0)) for k in range(n)]
        if r1 <= 1e-4:
            hi = [self.bm.verts.new((cx, cy, z1))]
        else:
            hi = [self.bm.verts.new((cx + r1 * math.cos(2 * math.pi * k / n + 0.3), cy + r1 * math.sin(2 * math.pi * k / n + 0.3), z1)) for k in range(n)]
        fs = []
        for k in range(n):
            j = (k + 1) % n
            vs = (lo[k], lo[j], hi[0]) if len(hi) == 1 else (lo[k], lo[j], hi[j], hi[k])
            f = self.bm.faces.new(vs)
            f[self.cid] = self.c(col)
            fs.append(f)
        f = self.bm.faces.new(list(reversed(lo)))
        f[self.cid] = self.c(capcols or col)
        fs.append(f)
        if len(hi) > 1:
            f = self.bm.faces.new(hi)
            f[self.cid] = self.c(capcols or col)
            fs.append(f)
        return self._close(fs)

    # folded tent sheet over x0..x1, y0..y1: flat underside at zf(y), eaves th above, ridges +h
    def tent(self, x0, x1, y0, y1, n, th, h, zf):
        bm, out = self.bm, []
        xs = [x0 + (x1 - x0) * j / (2 * n) for j in range(2 * n + 1)]
        T, Bo = {}, {}
        for y in (y0, y1):
            T[y] = [bm.verts.new((x, y, zf(y) + th + (h if j % 2 else 0.0))) for j, x in enumerate(xs)]
            Bo[y] = [bm.verts.new((xs[2 * k], y, zf(y))) for k in range(n + 1)]
        f_, b_ = y0, y1
        for j in range(2 * n):
            f = bm.faces.new((T[f_][j], T[f_][j + 1], T[b_][j + 1], T[b_][j]))
            k = j // 2
            f[self.cid] = self.c(CREAM if j % 2 == 0 else TEAM[k % 5])
            out.append(f)
        for k in range(n):
            f = bm.faces.new((Bo[f_][k], Bo[b_][k], Bo[b_][k + 1], Bo[f_][k + 1]))
            f[self.cid] = self.c(shade(CREAM, 0.92) if k % 2 == 0 else shade(TEAM[k % 5], 0.92))
            out.append(f)
            for y in (y0, y1):
                f = bm.faces.new((Bo[y][k], Bo[y][k + 1], T[y][2 * k + 2], T[y][2 * k + 1], T[y][2 * k]))
                f[self.cid] = self.c(TEAM[k % 5] if y == y0 else shade(TEAM[k % 5], 0.9))
                out.append(f)
        for k, j in ((0, 0), (n, 2 * n)):
            f = bm.faces.new((Bo[f_][k], T[f_][j], T[b_][j], Bo[b_][k]))
            f[self.cid] = self.c(CREAM)
            out.append(f)
        return self._close(out)

    # flat triangular pennant (thin prism), pointing down, in the x-z plane at y0..y1
    def pennant(self, xa, xb, ztop, drop, y0, y1, col):
        xm = (xa + xb) / 2
        pts = [(xa, ztop), (xb, ztop), (xm, ztop - drop)]
        F = [self.bm.verts.new((x, y0, z)) for x, z in pts]
        B = [self.bm.verts.new((x, y1, z)) for x, z in pts]
        fs = [self.bm.faces.new(F), self.bm.faces.new(list(reversed(B)))]
        for i in range(3):
            j = (i + 1) % 3
            fs.append(self.bm.faces.new((F[i], B[i], B[j], F[j])))
        for f in fs:
            f[self.cid] = self.c(col)
        return self._close(fs)


def shade(col, k):
    return tuple(max(0.0, min(1.0, ch * k)) for ch in col)


# ---------------------------------------------------------------- the stand
def build(low=False):
    B = Builder()
    rnd = random.Random(11)

    # 1. stepped tier body, cut into plank lengths along x (open ends: the end walls cover them)
    nseg = 5 if low else 10
    xs = [-5.52 + 11.04 * k / nseg for k in range(nseg + 1)]
    # each riser has a lighter seat-edge band (top 10 cm) in the profile itself, so nothing sticks out
    prof = [(0.0, -0.3)]
    for t in range(3):
        if t:
            prof += [(float(t), TOP[t - 1])]
        prof += [(float(t), TOP[t] - 0.10), (float(t), TOP[t])]
        if not low:
            prof += [(t + 0.5, TOP[t])]
    prof += [(3.0, 1.45), (3.0, -0.3)]
    tv = [rnd.uniform(0.95, 1.05) for _ in range(64)]

    def tier_col(i, s, a, b):
        (ya, za), (yb, zb) = a, b
        if abs(za - zb) < 1e-6 and za > 0:            # seat tops: planks, alternating shades
            board = int(min(ya, yb) * 2 + 0.01)
            return shade((W1, W3)[(s + board) % 2], tv[(s * 7 + board) % 64])
        if abs(ya - yb) < 1e-6 and ya < 2.99:        # risers: edge band + boards
            if max(za, zb) in TOP:
                return shade(W3, 1.06)
            return shade(W2, tv[(s * 3 + i) % 64])
        if abs(ya - yb) < 1e-6:                       # back wall boards
            return shade((WD, W2)[s % 2], 0.95)
        return WD                                     # bottom (removed later)
    B.extrude(prof, xs, tier_col)

    # 2. end walls (cheeks) following the steps, 12 cm proud of each tier
    cheek = [(-0.06, -0.3), (-0.06, 0.57), (0.95, 0.57), (0.95, 1.07), (1.95, 1.07), (1.95, 1.57), (3.06, 1.57), (3.06, -0.3)]
    for sx in (-1, 1):
        x0, x1 = (5.45, 5.63) if sx > 0 else (-5.63, -5.45)
        B.extrude(cheek, [x0, x1], lambda i, s, a, b: WD if abs(a[1] - b[1]) < 1e-6 and a[1] > 0 else W2, capcol=W1)
        # cap boards on the cheek steps (low version skips)
        # 3. stairs outside each cheek, six steps up to the top tier
        n = 6
        ys = [-0.35 + 0.42 * k for k in range(n)]
        hs = [TOP[2] * (k + 1) / n for k in range(n)]
        sp = [(ys[0], -0.3)]
        for k in range(n):
            sp.append((ys[k], hs[k]))
            sp.append((ys[k + 1] if k + 1 < n else 3.0, hs[k]))
        sp.append((3.0, -0.3))
        sx0, sx1 = (5.58, 6.18) if sx > 0 else (-6.18, -5.58)

        def stair_col(i, s, a, b):
            if abs(a[1] - b[1]) < 1e-6 and a[1] > 0:
                return shade((W3, W1)[(i // 2) % 2], 1.0)
            return W2 if a[0] < 2.99 else WD
        B.extrude(sp, [sx0, sx1], stair_col, capcol=W2)
        if not low:
            # handrail on the outer edge
            hx = sx * 6.11
            A_ = (-0.14, hs[0] + 0.85)
            B_ = (1.95, hs[5] + 0.85)
            slope = (B_[1] - A_[1]) / (B_[0] - A_[0])
            for py, tz in ((-0.14, hs[0]), (0.70, hs[2]), (1.54, hs[4]), (2.9, hs[5])):
                rz = A_[1] + (min(py, 1.95) - A_[0]) * slope
                B.box(hx - 0.035, hx + 0.035, py - 0.035, py + 0.035, tz - 0.05, rz + 0.012, W2)
            B.beam((hx, A_[0] - 0.08, A_[1] - 0.08 * slope), (hx, B_[0] + 0.03, B_[1] + 0.03 * slope), 0.08, 0.06, W3)
            B.beam((hx, B_[0] - 0.03, B_[1]), (hx, 2.95, B_[1]), 0.081, 0.061, W3)

    # 4. front kick-board: posts, painted panels in the team colours, a wooden cap (top 0.78)
    px = [-5.47, -3.28, -1.09, 1.09, 3.28, 5.47] if not low else [-5.47, -1.82, 1.82, 5.47]
    for x in px:
        B.box(x - 0.06, x + 0.06, -0.14, 0.02, -0.3, 0.74, W2)
    for k in range(len(px) - 1):
        col = TEAM[k % 5] if not low else TEAM[(k * 2) % 5]
        B.box(px[k] + 0.04, px[k + 1] - 0.04, -0.10, -0.04, -0.3, 0.72, {"all": col, "-y": col})
    B.box(-5.56, 5.56, -0.165, -0.01, 0.70, 0.78, {"all": W3, "+z": shade(W3, 1.08)})

    # 5. back: battens and a rail behind the top tier
    if not low:
        for z in (0.15, 0.9):
            B.box(-5.5, 5.5, 2.99, 3.05, z, z + 0.12, W2)
        for x in (-4.55, -3.64, -2.73, -0.91, 0.0, 0.91, 2.73, 3.64, 4.55):
            B.box(x - 0.035, x + 0.035, 3.01, 3.08, 1.2, 2.08, W2)
    B.box(-5.5, 5.5, 3.005, 3.115, 2.02, 2.12, W3)

    # 6. shade canopy on posts at the back edge of the top tier
    posts = (-5.45, -1.82, 1.82, 5.45)
    for x in posts:
        B.box(x - 0.07, x + 0.07, 2.98, 3.12, -0.3, 3.82, {"all": W1, "+y": W2})
        B.beam((x, 3.36, roof_u(3.36) - 0.06), (x, 1.49, roof_u(1.49) - 0.06), 0.10, 0.14, W2)
        if not low:
            B.beam((x, 3.03, 3.18), (x, 2.35, roof_u(2.35) - 0.06), 0.08, 0.08, W1)
    B.box(-5.6, 5.6, 2.99, 3.11, 3.62, 3.76, W2)                  # back beam on the posts
    B.box(-5.8, 5.8, 1.50, 1.62, 4.0, roof_u(1.62) + 0.02, {"all": W3, "-y": shade(W3, 1.04)})   # front fascia
    # tent canopy: five little peaks (ridges run front-back), each slope striped cream / team colour
    B.tent(-5.75, 5.75, 1.47, 3.38, 5, 0.07, 0.36, roof_u)
    # pennant valance along the front fascia
    npn = 10 if low else 20
    span = 10.8
    for k in range(npn):
        xa = -span / 2 + span * k / npn + 0.03
        xb = -span / 2 + span * (k + 1) / npn - 0.03
        B.pennant(xa, xb, 4.06, 0.40, 1.548, 1.572, TEAM[k % 5])
    # two lanterns hanging off the fascia ends
    if not low:
        for sx in (-1, 1):
            cx = sx * 5.70
            B.box(cx - 0.015, cx + 0.015, 1.545, 1.575, 3.56, 4.03, WD)
            B.prism(cx, 1.56, 3.50, 3.62, 0.14, 0.0, 6, WD)
            B.prism(cx, 1.56, 3.26, 3.52, 0.11, 0.11, 6, LAMP)
            B.prism(cx, 1.56, 3.20, 3.28, 0.13, 0.13, 6, WD)

    # drop the faces under the ground skirt (never seen)
    bm = B.bm
    bm.normal_update()
    kill = [f for f in bm.faces if f.normal.z < -0.99 and max(v.co.z for v in f.verts) < -0.29]
    bmesh.ops.delete(bm, geom=kill, context="FACES_ONLY")
    bmesh.ops.delete(bm, geom=[e for e in bm.edges if not e.link_faces], context="EDGES")
    loose = [v for v in bm.verts if not v.link_faces]
    bmesh.ops.delete(bm, geom=loose, context="VERTS")
    # n-gons (stepped caps) -> triangles; quads stay
    ng = [f for f in bm.faces if len(f.verts) > 4]
    bmesh.ops.triangulate(bm, faces=ng, quad_method="BEAUTY", ngon_method="BEAUTY")
    bm.normal_update()
    return B


# ---------------------------------------------------------------- baked soft shading
def bake_colors(B, rays=40, reach=2.2):
    bm, cid, pal = B.bm, B.cid, B.pal
    bvh = BVHTree.FromBMesh(bm)
    dirs = []
    for i in range(rays):
        u = (i + 0.5) / rays
        v = (i * 0.6180339887) % 1.0
        r = math.sqrt(u)
        a = 2 * math.pi * v
        dirs.append((r * math.cos(a), r * math.sin(a), math.sqrt(max(0.0, 1 - u))))
    rnd = random.Random(5)
    for f in bm.faces:
        n = f.normal.copy()
        t = n.orthogonal().normalized()
        b = n.cross(t)
        cen = f.calc_center_median()
        base = pal[f[cid]]
        jit = 1.0 + (rnd.random() - 0.5) * 0.05
        for l in f.loops:
            p = l.vert.co + (cen - l.vert.co) * 0.03 + n * 0.004
            occ = 0
            for dx, dy, dz in dirs:
                w = t * dx + b * dy + n * dz
                hit = bvh.ray_cast(p, w, reach)
                if hit[0] is not None:
                    occ += 1
                elif w.z < -1e-4 and p.z > -0.05 and (-p.z / w.z) < reach:
                    occ += 1                      # the ground
            ao = 1.0 - occ / rays
            k = (0.40 + 0.60 * ao) * jit
            if n.z < -0.5:
                k *= 0.72                         # undersides
            if p.z < 0.0:
                k *= 0.6
            l_col = tuple(lin(c) * k for c in base) + (1.0,)
            l[B.colL] = l_col


def make_object(scene=None, low=False, name=NAME):
    B = build(low)
    B.colL = B.bm.loops.layers.float_color.new("Col")
    bake_colors(B, rays=28 if low else 40)
    me = bpy.data.meshes.new(name)
    B.bm.to_mesh(me)
    B.bm.free()
    for p in me.polygons:
        p.use_smooth = False
    # float -> byte colour attribute (smaller GLB)
    fa = me.color_attributes["Col"]
    vals = [0.0] * (len(me.loops) * 4)
    fa.data.foreach_get("color", vals)
    me.color_attributes.remove(fa)
    ba = me.color_attributes.new("Col", "BYTE_COLOR", "CORNER")
    ba.data.foreach_set("color", vals)
    me.color_attributes.active_color = ba
    me.color_attributes.render_color_index = 0
    if "cid" in me.attributes:
        me.attributes.remove(me.attributes["cid"])
    me.materials.append(main_material())
    ob = bpy.data.objects.new(name, me)
    (scene or bpy.context.scene).collection.objects.link(ob)
    return ob


def main_material():
    m = bpy.data.materials.get("Main")
    if m:
        return m
    m = bpy.data.materials.new("Main")
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Roughness"].default_value = 0.8
    bsdf.inputs["Metallic"].default_value = 0.0
    ca = nt.nodes.new("ShaderNodeVertexColor")
    ca.layer_name = "Col"
    nt.links.new(ca.outputs["Color"], bsdf.inputs["Base Color"])
    return m


# ---------------------------------------------------------------- headless: export + preview
def export_glb(ob, path):
    for o in bpy.context.scene.objects:
        o.select_set(False)
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.export_scene.gltf(
        filepath=path, export_format="GLB", use_selection=True, export_apply=True,
        export_yup=True, export_texcoords=False, export_normals=True,
        export_vertex_color="ACTIVE", export_materials="EXPORT",
        export_draco_mesh_compression_enable=False, export_cameras=False, export_lights=False,
        export_animations=False, export_skins=False, export_morph=False, export_extras=False)


def preview(ob, png):
    sc = bpy.context.scene
    # ground, fans, light, world
    gm = bpy.data.materials.new("PrevGround")
    gm.use_nodes = True
    gb = next(n for n in gm.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    gb.inputs["Base Color"].default_value = (lin(0.56), lin(0.76), lin(0.36), 1)
    gb.inputs["Roughness"].default_value = 1.0
    bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 6, 0))
    bpy.context.object.data.materials.append(gm)
    fcols = [0xff4d6d, 0xffc23a, 0x36d6e0, 0x7b3fd1, 0x2fbf6a, 0xff8a3d, 0x4d8dff, 0xf06fd0, 0xe5483a]
    skins = [0xf2c9a0, 0xd9a273, 0x8a5a3c, 0xf7dcc0, 0xb9793f]
    mats = {}

    def mat(h):
        if h not in mats:
            m = bpy.data.materials.new("P%06x" % h)
            m.use_nodes = True
            bb = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
            bb.inputs["Base Color"].default_value = tuple(lin(c) for c in H(h)) + (1,)
            bb.inputs["Roughness"].default_value = 0.8
            mats[h] = m
        return mats[h]
    rnd = random.Random(3)
    for t in range(3):
        for k in range(10):
            x, y, z = -4.9 + 1.1 * k, t + 0.5, TOP[t]
            parts = [((0.42, 0.26, 0.62), (x, y, z + 0.31), rnd.choice(fcols)),
                     ((0.70, 0.11, 0.11), (x, y, z + 0.9), None),
                     ((0.30, 0.30, 0.30), (x, y, z + 0.79), rnd.choice(skins))]
            body = parts[0][2]
            for dim, loc, h in parts:
                bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
                o = bpy.context.object
                o.scale = dim
                o.data.materials.append(mat(h if h else body))
    sun = bpy.data.lights.new("Sun", "SUN")
    sun.energy = 3.2
    sun.color = (1.0, 0.86, 0.68)
    sun.angle = math.radians(3)
    so = bpy.data.objects.new("Sun", sun)
    sc.collection.objects.link(so)
    so.rotation_euler = (math.radians(60), 0, math.radians(-70))
    w = bpy.data.worlds.new("W")
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.55, 0.62, 0.78, 1)
    bg.inputs["Strength"].default_value = 0.9
    sc.world = w
    sc.view_settings.view_transform = "Standard"
    try:
        sc.render.engine = "BLENDER_EEVEE"
    except TypeError:
        sc.render.engine = "BLENDER_EEVEE_NEXT"
    try:
        sc.eevee.taa_render_samples = 32
    except Exception:
        pass
    sc.render.resolution_x, sc.render.resolution_y = 800, 533
    sc.render.film_transparent = False
    cams = [
        ("rider", (-13.0, -7.5, 1.6), (0.8, 1.4, 1.8), 30),
        ("front", (0.0, -17.0, 3.0), (0.0, 1.4, 1.7), 33),
        ("high", (-8.0, -11.0, 12.5), (0.0, 1.4, 1.3), 34),
        ("back", (8.0, 14.0, 4.5), (0.0, 1.5, 1.6), 33),
    ]
    tiles = []
    base = os.path.splitext(png)[0]
    for nm, loc, tgt, lens in cams:
        cd = bpy.data.cameras.new(nm)
        cd.lens = lens
        co = bpy.data.objects.new(nm, cd)
        sc.collection.objects.link(co)
        co.location = loc
        d = Vector(tgt) - Vector(loc)
        co.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        sc.camera = co
        p = "%s_%s.png" % (base, nm)
        sc.render.filepath = p
        bpy.ops.render.render(write_still=True)
        tiles.append(p)
    # 2x2 sheet
    W, Hh = 800, 533
    sheet = [0.0] * (1600 * 1066 * 4)
    import array
    sheet = array.array("f", sheet)
    for i, p in enumerate(tiles):
        im = bpy.data.images.load(p)
        px = array.array("f", [0.0]) * (W * Hh * 4)
        im.pixels.foreach_get(px)
        col, row = i % 2, 1 - i // 2           # image rows go bottom-up
        for yy in range(Hh):
            src = yy * W * 4
            dst = ((row * Hh + yy) * 1600 + col * W) * 4
            sheet[dst:dst + W * 4] = px[src:src + W * 4]
        bpy.data.images.remove(im)
        os.remove(p)
    out = bpy.data.images.new("sheet", 1600, 1066, alpha=False)
    out.pixels.foreach_set(sheet)
    out.filepath_raw = png
    out.file_format = "PNG"
    out.save()


def _args():
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    d = {}
    for i in range(0, len(a) - 1, 2):
        d[a[i].lstrip("-")] = a[i + 1]
    return d


if __name__ == "__main__" and bpy.app.background:
    A = _args()
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    outdir = A.get("out")
    full = make_object(low=False)
    tris = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons)
    print("TRIS_FULL", tris(full))
    if outdir:
        export_glb(full, os.path.join(outdir, "stand-finish.glb"))
    low = make_object(low=True, name=NAME + "_LOW")
    print("TRIS_LOW", tris(low))
    if outdir:
        low.name = NAME + "_tmp"
        full.name = NAME + "_F"
        low.name = NAME
        full.data.name = NAME + "_F"
        low.data.name = NAME
        export_glb(low, os.path.join(outdir, "stand-finish-m.glb"))
        low.name = NAME + "_LOW"
        full.name = NAME
        full.data.name = NAME
    bpy.data.objects.remove(low)
    if A.get("preview"):
        preview(full, A["preview"])
