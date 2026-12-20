"""Jungle Climb v173 LOW-POLY ledges, summit and podium (B3). Same files, names, empties and contracts as climb2_props.py:

  blender -b --factory-startup -P climb2_lp_props.py -- <models_out_dir> [<blend_out>]

climb2-ledge.glb   SM_Climb2_Ledge_1 .. _5 (8 m wide x -4..4, ~1 m deep, 0.4 m thick, top at the origin, back 0.2 m into the
                   wall = Blender +Y / GLB -Z, front toward the climber; flat ends so ledges chain), each a row of chunky
                   blocks with a lime grass slab on top (a 4-6 cm overhang) and 20 cm terrace steps on its front; child
                   SM_Climb2_Ledge_<k>_Plants: low-poly bushes, leaf-blade fans and hanging vines in the gaps between the
                   four lanes (x ~ -3.6, -1.8, 0, 1.8, 3.6), never on a lane (x = -2.7, -0.9, 0.9, 2.7 +- 0.45).
climb2-summit.glb  SM_Climb2_Summit: a flat grassy block plateau (x -12..12, y -0.62..16, top z 0 where the climbers walk,
                   20-40 cm terraces rising toward the back and the sides; the lip steps down to z -1.0 over the wall's
                   top edge), children SM_Climb2_Summit_Grass / _Flowers / _Rocks / _Plants (blocky trees, bushes) and
                   SM_Climb2_Summit_Podium: a blocky 1-2-3 podium (gold, silver, bronze blocks with grass tops, no text)
                   with its _Plants; empties Podium_Spot, Podium_1/2/3 (step tops 1.0 / 0.7 / 0.45), Podium_4, as before.
Flat-shaded (one normal a face), one solid palette colour a face (no painted light or AO: lit in game). Materials
M_Climb2_Ledge (rock), M_Climb2_Grass (plateau), M_Climb2_Podium (podium, boulders), M_Climb2_Leaf (plants): vertex colour,
roughness 0.9, no metal, extras lowpoly true.
"""
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Vector
from mathutils.geometry import tessellate_polygon

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "//"
BLEND = argv[1] if len(argv) > 1 else ""
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

LANES = (-2.7, -0.9, 0.9, 2.7)
GAPS = (-3.6, -1.8, 0.0, 1.8, 3.6)


def hexc(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


LIME, LIME2, LIME3 = hexc("8fd14f"), hexc("7cc142"), hexc("9bd95c")
LEAF = [hexc("3fae5a"), hexc("6cc644"), hexc("4bb84f")]
TRUNK = hexc("8a5a3c")
FLOWERS = [hexc("ffd23a"), hexc("ff8a3d"), hexc("ff6fa8"), hexc("6fa8ff"), hexc("f4f4f0")]
ROCK = {1: ["8d7a66", "82694f", "9a7f63"], 2: ["9a9a96", "8b8c88", "a9a8a2"], 3: ["a8957e", "9c8a73", "b3a289"],
        4: ["7f8fa6", "71819a", "8c9bb0"], 5: ["d9b57c", "cfa66b", "e2c28d"]}
STEP_P = {1: 0.5, 2: 0.3, 3: 0.4, 4: 0.6, 5: 0.8}            # how often a block has its 20 cm terrace step
MEDAL = {1: hexc("ffd23a"), 2: hexc("a9b4bf"), 3: hexc("d98c4a")}
SAND = [hexc("d9b57c"), hexc("cfa66b"), hexc("e2c28d")]
POD = Vector((0.0, 6.0))
POD_R = 2.6
PODIUM = ((1, 0.0, 1.00), (2, 1.12, 0.70), (3, -1.12, 0.45))
SX, SY = 12.0, 16.0


def lin(c):
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


# ---------------------------------------------------------------- building blocks: faces with one colour each
class Mesh:
    def __init__(self):
        self.bm = bmesh.new()
        self.col = {}

    def face(self, pts, c, want=None):
        """want: the side the face must face (its winding is turned to match)"""
        if want is not None:
            n = Vector()
            for a, b in zip(pts, pts[1:] + pts[:1]):
                a, b = Vector(a), Vector(b)
                n += Vector(((a.y - b.y) * (a.z + b.z), (a.z - b.z) * (a.x + b.x), (a.x - b.x) * (a.y + b.y)))
            if n.dot(Vector(want)) < 0:
                pts = list(reversed(pts))
        vs = [self.bm.verts.new(p) for p in pts]
        f = self.bm.faces.new(vs)
        self.col[f] = c
        return f

    def poly(self, pts, c, want=None):
        """a flat polygon (maybe concave): split in triangles that never overlap"""
        P = [Vector(p) for p in pts]
        for t in tessellate_polygon([P]):
            self.face([P[i] for i in t], c, want)

    def prism_x(self, prof, x0, x1, cols, caps=(True, True), cap_col=None):
        """a profile (y, z) swept along x; cols: one colour per profile edge (None: no face)"""
        n = len(prof)
        area = sum(prof[i][0] * prof[(i + 1) % n][1] - prof[(i + 1) % n][0] * prof[i][1] for i in range(n))
        sg = 1.0 if area > 0 else -1.0                         # (CCW in (y, z): the outside is to the right of each edge)
        for i in range(n):
            if cols[i] is None:
                continue
            (y0, z0), (y1, z1) = prof[i], prof[(i + 1) % n]
            self.face([(x0, y0, z0), (x1, y0, z0), (x1, y1, z1), (x0, y1, z1)], cols[i], (0.0, sg * (z1 - z0), -sg * (y1 - y0)))
        for x, on, w in ((x0, caps[0], -1.0), (x1, caps[1], 1.0)):
            if on:
                self.poly([(x, y, z) for (y, z) in prof], cap_col or cols[-1], (w, 0.0, 0.0))

    def box(self, lo, hi, cols, skip=()):
        """an axis box; cols: dict side -> colour (top, bottom, front -y, back +y, left -x, right +x)"""
        (x0, y0, z0), (x1, y1, z1) = lo, hi
        F = {"top": [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)],
             "bottom": [(x0, y0, z0), (x0, y1, z0), (x1, y1, z0), (x1, y0, z0)],
             "front": [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)],
             "back": [(x0, y1, z0), (x0, y1, z1), (x1, y1, z1), (x1, y1, z0)],
             "left": [(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)],
             "right": [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)]}
        W = {"top": (0, 0, 1), "bottom": (0, 0, -1), "front": (0, -1, 0), "back": (0, 1, 0), "left": (-1, 0, 0), "right": (1, 0, 0)}
        for k, pts in F.items():
            if k not in skip:
                self.face(pts, cols.get(k, cols.get("side")), W[k])

    def ico(self, at, r, scale, cfn, sub=2, rot=0.0):
        """a low-poly ball (bmesh subdivisions 2 = the UI's subdiv 1: 80 faces); cfn(normal) -> colour"""
        tmp = bmesh.new()
        bmesh.ops.create_icosphere(tmp, subdivisions=sub, radius=r)
        ca, sa = math.cos(rot), math.sin(rot)
        vm = {}
        for v in tmp.verts:
            x, y, z = v.co.x * scale[0], v.co.y * scale[1], v.co.z * scale[2]
            vm[v] = self.bm.verts.new((at[0] + ca * x - sa * y, at[1] + sa * x + ca * y, at[2] + z))
        for f in tmp.faces:
            nf = self.bm.faces.new([vm[v] for v in f.verts])
            nf.normal_update()
            self.col[nf] = cfn(nf.normal)
        tmp.free()

    def cone(self, base, r, h, sides, c, rot=0.0, c_side=None):
        """a pyramid / cone crown (sides 4: a pyramid)"""
        ring = [self.bm.verts.new((base[0] + r * math.cos(rot + 2 * math.pi * i / sides),
                                   base[1] + r * math.sin(rot + 2 * math.pi * i / sides), base[2])) for i in range(sides)]
        tip = self.bm.verts.new((base[0], base[1], base[2] + h))
        for i in range(sides):
            f = self.bm.faces.new((ring[i], ring[(i + 1) % sides], tip))
            self.col[f] = c if (c_side is None or i % 2) else c_side
        f = self.bm.faces.new(list(reversed(ring)))
        self.col[f] = c

    def blade(self, base, ang, tilt, length, width, c):
        """one flat leaf blade (a long diamond: 2 triangles), double-sided material"""
        d = Vector((math.cos(ang) * math.sin(tilt), math.sin(ang) * math.sin(tilt), math.cos(tilt)))
        side = Vector((-math.sin(ang), math.cos(ang), 0.0)) * width * 0.5
        b = Vector(base)
        m = b + d * length * 0.45
        t = b + d * length
        self.face([b, m + side, t], c)
        self.face([b, t, m - side], c)

    def to_object(self, name, mat, parent=None, weld=True, flip_check=False):
        bm = self.bm
        if weld:
            bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
        if flip_check:
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        order = [self.col[f] for f in bm.faces]
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        for p in me.polygons:
            p.use_smooth = False
        uv = me.uv_layers.new(name="UVMap")                    # (box-projected, 2 m a repeat: no texture, Unity-ready)
        for p in me.polygons:
            ax = max(range(3), key=lambda a: abs(p.normal[a]))
            a, b = [(1, 2), (0, 2), (0, 1)][ax]
            for li in p.loop_indices:
                co = me.vertices[me.loops[li].vertex_index].co
                uv.data[li].uv = (co[a] * 0.5, co[b] * 0.5)
        ca = me.color_attributes.new("Col", 'BYTE_COLOR', 'CORNER')
        for p in me.polygons:
            c = (*lin(order[p.index]), 1.0)
            for li in p.loop_indices:
                ca.data[li].color = c
        me.materials.append(mat)
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        if parent:
            ob.parent = parent
        return ob


def lp_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    v = nt.nodes.new("ShaderNodeVertexColor")
    v.layer_name = "Col"
    nt.links.new(v.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.9
    b.inputs["Metallic"].default_value = 0.0
    if "Specular IOR Level" in b.inputs:
        b.inputs["Specular IOR Level"].default_value = 0.3
    m["lowpoly"] = True
    return m


def leafc(rng):
    return rng.choice(LEAF)


def bush(M, at, size, rng):
    """2-3 low-poly balls in a clump"""
    for k in range(rng.choice((2, 3, 3))):
        a = rng.uniform(0, 6.28)
        r = size * rng.uniform(0.7, 1.0) * (1.0 if k == 0 else 0.75)
        off = 0.0 if k == 0 else size * 0.75
        c = leafc(rng)
        M.ico((at[0] + off * math.cos(a), at[1] + off * math.sin(a), at[2] + r * 0.55), r, (1.0, 1.0, 0.8),
              lambda n, c=c: c, rot=rng.uniform(0, 6.28))


def fan(M, at, size, rng, n=5):
    c = leafc(rng)
    for k in range(n):
        M.blade(at, 2 * math.pi * k / n + rng.uniform(-0.3, 0.3), rng.uniform(0.35, 0.75), size * rng.uniform(0.8, 1.1),
                size * 0.28, c if k % 2 else LEAF[1])


def flower(M, at, rng, c=None):
    c = c or rng.choice(FLOWERS[:4])
    fan(M, at, 0.22, rng, n=3)
    M.ico((at[0], at[1], at[2] + 0.2), 0.06, (1, 1, 0.7), lambda n: c, sub=1)        # (20 faces)


def tree(M, at, h, rng):
    """a blocky jungle tree: a trunk box and 2-3 stacked crowns (pyramids or cubes)"""
    w = 0.12 + 0.03 * h
    M.box((at[0] - w, at[1] - w, at[2]), (at[0] + w, at[1] + w, at[2] + h * 0.55), {"side": TRUNK}, skip=("bottom", "top"))
    z = at[2] + h * 0.45
    rot = rng.uniform(0, 1.57)
    for k in range(rng.choice((2, 3))):
        r = h * (0.42 - 0.1 * k)
        c = LEAF[k % 3]
        if rng.random() < 0.65:
            M.cone((at[0], at[1], z), r, h * 0.42, 4, c, rot=rot + k * 0.4, c_side=LEAF[(k + 1) % 3])
            z += h * 0.24
        else:
            s = r * 0.75
            M.box((at[0] - s, at[1] - s, z), (at[0] + s, at[1] + s, z + s * 1.3), {"side": c, "top": LEAF[(k + 1) % 3],
                                                                                   "bottom": c})
            z += s * 1.3 - 0.06                                 # (the next crown starts inside this one: no shared plane)
    return z


# ---------------------------------------------------------------- ledges
def ledge(k, mat_rock, mat_leaf):
    rng = random.Random(100 + k)
    pal = [hexc(h) for h in ROCK[k]]
    M = Mesh()
    fronts = []                                                # (x0, x1, the slab's front y) per block
    xs = [-4.0]
    while xs[-1] < 4.0 - 1e-6:
        nx = xs[-1] + rng.uniform(1.1, 2.1)
        xs.append(4.0 if 4.0 - nx < 0.9 else nx)
    for b in range(len(xs) - 1):
        x0 = xs[b] + (0.0 if b == 0 else 0.006)               # (12 mm apart: no coplanar faces at the joints)
        x1 = xs[b + 1] - (0.0 if b == len(xs) - 2 else 0.006)
        f = -rng.uniform(0.86, 0.98)                           # the block's front (rock face)
        o = rng.uniform(0.04, 0.06)                            # the grass slab's overhang
        st = rng.random() < STEP_P[k]
        rc = rng.choice(pal)
        fronts.append((x0, x1, f - o))
        prof = [(0.2, 0.0), (f - o, 0.0), (f - o, -0.08), (f, -0.08)]
        cols = [LIME, LIME, LIME2]
        if st:
            s = rng.uniform(0.14, 0.2)
            prof += [(f, -0.26), (f + s, -0.26), (f + s, -0.33)]
            cols += [rc, LIME if k != 5 or rng.random() < 0.4 else rc, rc]
            fb = f + s
        else:
            prof += [(f, -0.33)]
            cols += [rc]
            fb = f
        prof += [(fb + 0.14, -0.42), (0.2, -0.42)]              # a facet under the front edge, then the bottom
        cols += [rc, rc, None]                                 # (the back stays open: it is inside the wall)
        M.prism_x(prof, x0, x1, cols, cap_col=rc)
    ob = M.to_object(f"SM_Climb2_Ledge_{k}", mat_rock)
    P = Mesh()
    gaps = list(GAPS)
    rng.shuffle(gaps)
    for i, gx in enumerate(gaps):
        y = -rng.uniform(0.35, 0.6)
        if i < 2:
            bush(P, (gx + rng.uniform(-0.1, 0.1), y, 0.0), rng.uniform(0.16, 0.22), rng)
        elif i < 4:
            flower(P, (gx + rng.uniform(-0.08, 0.08), y, 0.0), rng) if rng.random() < 0.5 else fan(P, (gx, y, 0.0), 0.32, rng)
        if i in (0, 2, 4) and k != 5:                           # a vine of flat leaves hanging over the lip
            c = leafc(rng)
            fy = next(fy for (a, b, fy) in fronts if a - 0.01 <= gx <= b + 0.01)   # this block's slab front
            n = rng.choice((3, 4))
            zb = -0.08 - 0.18 * n
            sy = lambda z: fy - 0.08 * (-0.08 - z) / (-0.08 - zb)  # the stem hangs from the slab's lower front edge, leaning out a little
            P.face([(gx - 0.015, fy, -0.08), (gx + 0.015, fy, -0.08), (gx + 0.015, sy(zb), zb), (gx - 0.015, sy(zb), zb)], LEAF[0], (0, -1, 0.3))
            z = -0.10
            for j in range(n):                                  # leaves pinned to the stem at their tip, leaning out (each one its own plane)
                w, hh = 0.11, 0.22
                y0 = sy(z)
                ly = y0 - 0.03 - 0.015 * (j % 2)
                P.face([(gx, y0, z), (gx + w, ly, z - hh * 0.5), (gx, ly - 0.01, z - hh), (gx - w, ly, z - hh * 0.5)], c if j % 2 else LEAF[1], (0, -1, 0))
                z -= 0.18
    pl = P.to_object(f"SM_Climb2_Ledge_{k}_Plants", mat_leaf, parent=ob)
    return ob, pl


# ---------------------------------------------------------------- summit
XS = [-12.0 + 2.0 * i for i in range(13)]
YS = [-0.62, 1.0, 3.0, 5.0, 7.0, 9.0, 11.0, 13.0, 15.0, 16.0]


def cell_h(i, j, rng):
    xc, yc = (XS[i] + XS[i + 1]) / 2, (YS[j] + YS[j + 1]) / 2
    if j == 0 or (Vector((xc, yc)) - POD).length < POD_R + 1.2 or (abs(xc) < 2.5 and yc < POD.y + 2):
        return 0.0
    steps = 0
    steps += max(0, int((yc - 8.0) / 2.6))                     # up toward the back
    steps += max(0, int((abs(xc) - 6.0) / 2.0))                # and toward the sides
    steps += rng.choice((0, 0, 0, 1))
    return min(steps, 4) * rng.choice((0.25, 0.25, 0.3))


def summit(mat_grass, mat_rock, mat_leaf):
    rng = random.Random(7)
    nx, ny = len(XS) - 1, len(YS) - 1
    H = [[cell_h(i, j, rng) for i in range(nx)] for j in range(ny)]
    M = Mesh()
    sidec = lambda: rng.choice(SAND)
    for j in range(ny):
        for i in range(nx):
            h = H[j][i]
            g = (LIME, LIME2)[(j + (1 if h > 0 else 0)) % 2] if (i + j) % 5 else LIME3     # stripes of two limes
            M.face([(XS[i], YS[j], h), (XS[i + 1], YS[j], h), (XS[i + 1], YS[j + 1], h), (XS[i], YS[j + 1], h)], g, (0, 0, 1))
            if i + 1 < nx and H[j][i + 1] != h:                 # terrace walls between cells, facing the lower one
                a, b = sorted((h, H[j][i + 1]))
                x = XS[i + 1]
                M.face([(x, YS[j], a), (x, YS[j + 1], a), (x, YS[j + 1], b), (x, YS[j], b)], sidec(), (1 if H[j][i + 1] < h else -1, 0, 0))
            if j + 1 < ny and H[j + 1][i] != h:
                a, b = sorted((h, H[j + 1][i]))
                y = YS[j + 1]
                M.face([(XS[i], y, a), (XS[i + 1], y, a), (XS[i + 1], y, b), (XS[i], y, b)], sidec(), (0, 1 if H[j + 1][i] < h else -1, 0))
    for j in range(ny):                                        # skirts at the sides and the back, down to -1
        y0 = 0.2 if j == 0 else YS[j]
        for x, i in ((XS[0], 0), (XS[-1], nx - 1)):
            M.face([(x, y0, -1.0), (x, YS[j + 1], -1.0), (x, YS[j + 1], H[j][i]), (x, y0, H[j][i])], sidec(), (x, 0, 0))
    for i in range(nx):
        M.face([(XS[i], YS[-1], -1.0), (XS[i + 1], YS[-1], -1.0), (XS[i + 1], YS[-1], H[-1][i]), (XS[i], YS[-1], H[-1][i])], sidec(), (0, 1, 0))
    # the lip over the wall's top edge: the grass slab, a 20 cm step back, rock down to -1.0, under it back into the wall
    prof = [(-0.62, 0.0), (-0.62, -0.08), (-0.57, -0.08), (-0.57, -0.42), (-0.47, -0.42), (-0.47, -1.0), (0.2, -1.0), (0.2, 0.0)]
    cols = [LIME, LIME2, SAND[1], LIME, SAND[0], SAND[2], None, None]
    xs = [-12.0, -7.0, -2.5, 2.5, 7.5, 12.0]
    for b in range(len(xs) - 1):                               # (one strip: the colours of its faces change at x joints)
        M.prism_x(prof, xs[b], xs[b + 1], cols, caps=(b == 0, b == len(xs) - 2), cap_col=SAND[1])
    ob = M.to_object("SM_Climb2_Summit", mat_grass)

    def hat(x, y):
        for j in range(ny):
            if YS[j] <= y < YS[j + 1]:
                for i in range(nx):
                    if XS[i] <= x < XS[i + 1]:
                        return H[j][i]
        return 0.0

    def free(x, y, m=0.4):                                     # on one cell's top (not across a terrace wall), off the way
        if (Vector((x, y)) - POD).length < POD_R + 0.3 or (abs(x) < 1.6 and y < POD.y):
            return False
        h = hat(x, y)
        return all(abs(hat(x + dx, y + dy) - h) < 1e-6 for dx in (-m, m) for dy in (-m, m)) and -SX + 0.6 < x < SX - 0.6 and 0.4 < y < SY - 0.6

    taken = []                                                 # (bushes, rocks, flowers, fans: never two on one spot)

    def spot(rmin, rmax, m=0.4, tries=400, gap=0.7):
        for _ in range(tries):
            a, r = rng.uniform(0, 6.28), rng.uniform(rmin, rmax)
            x, y = POD.x + math.cos(a) * r, POD.y + math.sin(a) * r
            if free(x, y, m) and all((x - u) ** 2 + (y - v) ** 2 > gap * gap for (u, v) in taken):
                taken.append((x, y))
                return x, y, hat(x, y)
        return None

    for (x, y, h) in ((-9.4, 13.6, 0), (-7.4, 15.5, 0), (9.4, 14.0, 0), (10.6, 9.6, 0), (-10.6, 8.4, 0), (6.8, 15.5, 0), (0.6, 15.5, 0),
                      (-3.4, 15.5, 0), (-9.0, 3.0, 0), (9.6, 2.2, 0), (-4.6, 8.4, 0), (5.0, 9.6, 0), (-3.4, 12.6, 0), (6.4, 4.4, 0),
                      (-6.6, 5.0, 0), (3.2, 13.2, 0)):
        taken.append((x, y))                                   # (the trees and the boulders)

    G = Mesh()
    for _ in range(46):
        p = spot(POD_R + 0.3, 11.0, 0.25, gap=0.45)
        if p:
            fan(G, p, rng.uniform(0.22, 0.34), rng)
    gr = G.to_object("SM_Climb2_Summit_Grass", mat_leaf, parent=ob)
    F = Mesh()
    for _ in range(28):
        p = spot(POD_R + 0.3, 8.0, 0.2, gap=0.45)
        if p:
            flower(F, p, rng)
    fl = F.to_object("SM_Climb2_Summit_Flowers", mat_leaf, parent=ob)
    R = Mesh()
    rk_spots = ((-9.0, 3.0, 0.55), (9.6, 2.2, 0.45), (-4.6, 8.4, 0.45), (5.0, 9.6, 0.4), (-3.4, 12.6, 0.55), (6.4, 4.4, 0.35),
                (-6.6, 5.0, 0.4), (3.2, 13.2, 0.35))
    for (x, y, r) in rk_spots:
        h = hat(x, y)
        tone = rng.choice([hexc("9a9a96"), hexc("a9a8a2"), hexc("8b8c88")])
        R.ico((x, y, h + r * 0.2), r, (1.0, 0.9, 0.72), lambda n, t=tone: LIME if n.z > 0.72 else t, rot=rng.uniform(0, 6.28))
    rk = R.to_object("SM_Climb2_Summit_Rocks", mat_rock, parent=ob)
    PL = Mesh()
    for (x, y, h) in ((-9.4, 13.6, 3.6), (-7.4, 15.5, 3.0), (9.4, 14.0, 3.8), (10.6, 9.6, 3.0), (-10.6, 8.4, 3.2), (6.8, 15.5, 2.8),
                      (0.6, 15.5, 3.4), (-3.4, 15.5, 2.6)):                # (each on one cell: away from the cell borders)
        tree(PL, (x, y, hat(x, y)), h, rng)
    for _ in range(14):
        p = spot(POD_R + 1.0, 12.0, 0.45)
        if p:
            bush(PL, p, rng.uniform(0.22, 0.34), rng)
    pf = PL.to_object("SM_Climb2_Summit_Plants", mat_leaf, parent=ob)
    pod, podpl = podium(bpy.data.materials["M_Climb2_Podium"], mat_leaf, rng)
    pod.parent = ob
    kids = [gr, fl, pf, rk, pod, podpl]
    spotE = bpy.data.objects.new("Podium_Spot", None)
    spotE.empty_display_type = 'ARROWS'
    spotE.location = (POD.x, POD.y, 0.0)
    bpy.context.scene.collection.objects.link(spotE)
    spotE.parent = ob
    kids.append(spotE)
    for (place, x, h) in PODIUM:
        e = bpy.data.objects.new(f"Podium_{place}", None)
        e.empty_display_type = 'PLAIN_AXES'
        e.location = (x, POD.y, h)
        bpy.context.scene.collection.objects.link(e)
        e.parent = ob
        kids.append(e)
    e = bpy.data.objects.new("Podium_4", None)
    e.empty_display_type = 'PLAIN_AXES'
    e.location = (0.55, POD.y - 1.5, 0.0)
    bpy.context.scene.collection.objects.link(e)
    e.parent = ob
    kids.append(e)
    return ob, kids


def podium(mat, mat_leaf, rng):
    """three blocks, chamfered corners: gold 1st (1.0 m), silver 2nd (0.7), bronze 3rd (0.45), each with a lime grass slab
    on top (its top = the step height, where Podium_N stands), no numbers"""
    M = Mesh()
    W, D, CH, SL, O = 0.54, 0.55, 0.08, 0.08, 0.03
    for (place, x, h) in PODIUM:
        def ring(w, d, c, z):
            return [(x + px, POD.y + py, z) for (px, py) in ((-w + c, -d), (w - c, -d), (w, -d + c), (w, d - c), (w - c, d),
                                                             (-w + c, d), (-w, d - c), (-w, -d + c))]
        body_b, body_t = ring(W, D, CH, 0.0), ring(W, D, CH, h - SL)
        out = lambda a, b: ((a[0] + b[0]) / 2 - x, (a[1] + b[1]) / 2 - POD.y, 0.0)
        for i in range(8):                                     # the block's sides (no top: the slab covers it; no bottom: ground)
            M.face([body_b[i], body_b[(i + 1) % 8], body_t[(i + 1) % 8], body_t[i]], MEDAL[place], out(body_b[i], body_b[(i + 1) % 8]))
        sb, st = ring(W + O, D + O, CH + O * 0.4, h - SL), ring(W + O, D + O, CH + O * 0.4, h)
        for i in range(8):
            M.face([sb[i], sb[(i + 1) % 8], st[(i + 1) % 8], st[i]], LIME2, out(sb[i], sb[(i + 1) % 8]))
        M.poly(list(sb), LIME2, (0, 0, -1))
        M.poly(st, LIME, (0, 0, 1))
    ob = M.to_object("SM_Climb2_Summit_Podium", mat)
    P = Mesh()
    for (x, y) in ((-2.2, POD.y + 0.2), (2.25, POD.y - 0.1), (-1.9, POD.y + 0.9), (2.0, POD.y + 0.8)):
        bush(P, (x, y, 0.0), rng.uniform(0.2, 0.26), rng)
    for (x, y) in ((-1.7, POD.y - 0.75), (1.75, POD.y - 0.7)):
        flower(P, (x, y, 0.0), rng, c=FLOWERS[0])
    pl = P.to_object("SM_Climb2_Summit_Podium_Plants", mat_leaf, parent=ob)   # (a child of the podium, as before)
    return ob, pl


# ---------------------------------------------------------------- out
def export(objs, path):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_yup=True, export_apply=True,
                              export_materials='EXPORT', export_extras=True, export_cameras=False, export_lights=False,
                              export_vertex_color='MATERIAL', export_normals=True)
    import glb_bytecolors
    print("BYTECOLORS", os.path.basename(path), glb_bytecolors.convert(path))


def tris(o):
    if o.type != 'MESH':
        return 0
    o.data.calc_loop_triangles()
    return len(o.data.loop_triangles)


def main():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    rock = lp_mat("M_Climb2_Ledge")
    grassm = lp_mat("M_Climb2_Grass")
    podm = lp_mat("M_Climb2_Podium")
    leafm = lp_mat("M_Climb2_Leaf")
    leafm.use_backface_culling = False
    report, led = {}, []
    for k in range(1, 6):
        ob, pl = ledge(k, rock, leafm)
        led += [ob, pl]
        report[ob.name] = {"rock": tris(ob), "plants": tris(pl)}
    sm, kids = summit(grassm, podm, leafm)
    report[sm.name] = {"plateau": tris(sm), **{c.name: tris(c) for c in kids if c.type == 'MESH'}}
    out = OUT.rstrip("/\\")
    export(led, out + "/climb2-ledge.glb")
    export([sm] + kids, out + "/climb2-summit.glb")
    for i, o in enumerate([o for o in led if o.parent is None]):
        o.location = (0, 0, i * 1.2)
    sm.location = (0, 3, 0)
    if BLEND:
        bpy.ops.wm.save_as_mainfile(filepath=BLEND)
    report["bytes"] = {f: os.path.getsize(out + "/" + f) for f in ("climb2-ledge.glb", "climb2-summit.glb")}
    print("CLIMB2_LP_PROPS", report)


main()
