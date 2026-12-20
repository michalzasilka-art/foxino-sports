"""Jungle Climb v175 "SUNLIT CANYON" ledges, summit and podium (B3): soft sculpted sandstone, smooth normals, the warm
palette by vertex colour with baked AO. Same files, names, empties and contracts as v173 (climb2_lp_props.py, ec3de68):

  blender -b --factory-startup -P climb2_sc_props.py -- <models_out_dir> [<blend_out>]

climb2-ledge.glb   SM_Climb2_Ledge_1 .. _5 (8 m wide x -4..4, ~1 m deep, ~0.45 m thick, the walking top flat at z 0,
                   back 0.2 m into the wall = Blender +Y / GLB -Z, front toward the climber; flat ends with the same
                   profile at both, so ledges chain): a rounded sandstone shelf, its nose bulging and tucking under like
                   the walls' strata; tinted like its zone's wall. Child SM_Climb2_Ledge_<k>_Plants: olive shrubs, dry
                   grass tufts, a hanging vine, a rope coil on two, only in the gaps between the four lanes.
climb2-summit.glb  SM_Climb2_Summit: a sunny sandstone mesa top (x -12..12, y -0.62..16, flat z 0 where the climbers walk,
                   soft terraces rising toward the back and the sides; the lip rounds down to z -1.0 over the wall's top
                   edge), children SM_Climb2_Summit_Grass (dry tufts) / _Flowers (small desert blossoms) / _Rocks
                   (sandstone boulders) / _Plants (olive shrubs, two small olive trees) and SM_Climb2_Summit_Podium: gold,
                   silver and bronze stone blocks (no text) with its _Plants; empties Podium_Spot, Podium_1/2/3 (step
                   tops 1.0 / 0.7 / 0.45), Podium_4, as before.
Materials M_Climb2_Ledge (ledge rock), M_Climb2_Grass (the mesa), M_Climb2_Podium (podium, boulders), M_Climb2_Leaf (plants):
vertex colour, roughness 0.9, no metal, extras lowpoly true + sculpt true (draw SMOOTH). Edges sharper than 55 degrees are
marked sharp (the ends, the podium's top edges).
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
TAU = 2 * math.pi


def hexc(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def mix(a, b, t):
    return tuple(x * (1 - t) + y * t for x, y in zip(a, b))


GRAD = [hexc("a8492a"), hexc("c8643a"), hexc("e08a4f"), hexc("f3b277"), hexc("ffd9a6")]
TINT = {1: ("cf9a45", 0.22), 2: ("b9532f", 0.22), 3: ("e08a4f", 0.0), 4: ("e7a08e", 0.26), 5: ("efcfa3", 0.3), 0: ("f0c48c", 0.12)}
OLIVE = [hexc("6f7d34"), hexc("7f8c3c"), hexc("8e9a48"), hexc("5f6c2c")]
DRY = [hexc("d9bf78"), hexc("c9a95a"), hexc("e3cf91")]
TRUNK = hexc("7a5a3e")
ROPE, ROPE2 = hexc("c8a26a"), hexc("a9844f")
BLOSSOM = [hexc("ffd23a"), hexc("f4efe0"), hexc("ef8fa0")]
MEDAL = {1: hexc("e8b83a"), 2: hexc("aeb6bf"), 3: hexc("c98250")}
MEDAL_TOP = {1: hexc("ffd96a"), 2: hexc("d3d9df"), 3: hexc("e2a273")}
POD = Vector((0.0, 6.0))
POD_R = 2.6
PODIUM = ((1, 0.0, 1.00), (2, 1.12, 0.70), (3, -1.12, 0.45))
SX, SY = 12.0, 16.0


def sand(t, zone=0):
    """the palette position 0 (crevice) .. 1 (top-facing highlight), in a zone's tint"""
    t = min(max(t, 0.0), 1.0)
    x = t * (len(GRAD) - 1)
    i = min(int(x), len(GRAD) - 2)
    c = mix(GRAD[i], GRAD[i + 1], x - i)
    tc, tk = TINT[zone]
    if tk:
        tcol = hexc(tc)
        c = tuple(a * (1 - tk) + b * tk * (0.55 + 0.9 * t) for a, b in zip(c, tcol))
    return tuple(min(max(v, 0.0), 1.0) for v in c)


def lin(c):
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def sstep(a, b, x):
    t = min(max((x - a) / (b - a), 0.0), 1.0)
    return t * t * (3 - 2 * t)


# ---------------------------------------------------------------- a mesh with a colour per vertex (smooth) or per face
class Mesh:
    def __init__(self):
        self.bm = bmesh.new()
        self.vcol = {}                      # vert -> colour (smooth pieces)
        self.fcol = {}                      # face -> colour (overrides: flat bits like blades)

    def v(self, p, c=None):
        vt = self.bm.verts.new(p)
        if c is not None:
            self.vcol[vt] = c
        return vt

    def f(self, vs, want=None, c=None):
        if want is not None:
            n = Vector()
            pts = [vt.co for vt in vs]
            for a, b in zip(pts, pts[1:] + pts[:1]):
                n += Vector(((a.y - b.y) * (a.z + b.z), (a.z - b.z) * (a.x + b.x), (a.x - b.x) * (a.y + b.y)))
            if n.dot(Vector(want)) < 0:
                vs = list(reversed(vs))
        fc = self.bm.faces.new(vs)
        if c is not None:
            self.fcol[fc] = c
        return fc

    def poly(self, vs, want, c=None):
        P = [vt.co.copy() for vt in vs]
        for t in tessellate_polygon([P]):
            if (P[t[1]] - P[t[0]]).cross(P[t[2]] - P[t[0]]).length < 1e-7:
                continue                                       # (collinear points on the profile: no zero-area triangle)
            self.f([vs[i] for i in t], want, c)

    def ico(self, at, r, scale, cfn, sub=2, rot=0.0):
        """a smooth ball; cfn(local normal) -> colour per vertex"""
        tmp = bmesh.new()
        bmesh.ops.create_icosphere(tmp, subdivisions=sub, radius=r)
        ca, sa = math.cos(rot), math.sin(rot)
        vm = {}
        for vt in tmp.verts:
            x, y, z = vt.co.x * scale[0], vt.co.y * scale[1], vt.co.z * scale[2]
            n = vt.co.normalized()
            vm[vt] = self.v((at[0] + ca * x - sa * y, at[1] + sa * x + ca * y, at[2] + z), cfn(n, vt.co))
        for fc in tmp.faces:
            self.bm.faces.new([vm[vt] for vt in fc.verts])
        tmp.free()

    def blade(self, base, ang, tilt, length, width, c):
        d = Vector((math.cos(ang) * math.sin(tilt), math.sin(ang) * math.sin(tilt), math.cos(tilt)))
        side = Vector((-math.sin(ang), math.cos(ang), 0.0)) * width * 0.5
        b = Vector(base)
        m = b + d * length * 0.45
        t = b + d * length
        vb, v1, vt_, v2 = self.v(b), self.v(m + side), self.v(t), self.v(m - side)
        self.f([vb, v1, vt_], c=c)
        self.f([vb, vt_, v2], c=c)

    def to_object(self, name, mat, parent=None, weld=True, sharp=55.0):
        bm = self.bm
        if weld:
            # (remove_doubles keeps one of each pair: carry the colour over by position)
            byp = {}
            for vt, c in self.vcol.items():
                byp[tuple(round(x, 4) for x in vt.co)] = c
            bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
            self.vcol = {vt: byp.get(tuple(round(x, 4) for x in vt.co)) for vt in bm.verts}
        bm.normal_update()
        cos_lim = math.cos(math.radians(sharp))
        sharp_e = set()
        for e in bm.edges:
            if len(e.link_faces) == 2 and e.link_faces[0].normal.dot(e.link_faces[1].normal) < cos_lim:
                sharp_e.add(e.index)
        bm.verts.index_update()
        bm.edges.index_update()
        bm.faces.index_update()
        fcols = [self.fcol.get(fc) for fc in bm.faces]
        vcols = [self.vcol.get(vt) for vt in bm.verts]
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        for p in me.polygons:
            p.use_smooth = True
        if sharp_e:
            at = me.attributes.get("sharp_edge") or me.attributes.new("sharp_edge", 'BOOLEAN', 'EDGE')
            for i in sharp_e:
                at.data[i].value = True
        uv = me.uv_layers.new(name="UVMap")                    # (box-projected, 2 m a repeat: no texture)
        for p in me.polygons:
            ax = max(range(3), key=lambda a: abs(p.normal[a]))
            a, b = [(1, 2), (0, 2), (0, 1)][ax]
            for li in p.loop_indices:
                co = me.vertices[me.loops[li].vertex_index].co
                uv.data[li].uv = (co[a] * 0.5, co[b] * 0.5)
        ca = me.color_attributes.new("Col", 'BYTE_COLOR', 'CORNER')
        for p in me.polygons:
            for li in p.loop_indices:
                c = fcols[p.index] or vcols[me.loops[li].vertex_index] or (1.0, 0.0, 1.0)
                ca.data[li].color = (*lin(c), 1.0)
        me.materials.append(mat)
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        if parent:
            ob.parent = parent
        return ob


def sc_mat(name):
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
    m["sculpt"] = True
    return m


# ---------------------------------------------------------------- plants and bits
def shrub(M, at, size, rng, n=None):
    """an olive shrub: 2-3 soft balls, darker underneath, a light top"""
    for k in range(n or rng.choice((2, 3))):
        a = rng.uniform(0, TAU)
        r = size * rng.uniform(0.75, 1.0) * (1.0 if k == 0 else 0.72)
        off = 0.0 if k == 0 else size * 0.7
        base = rng.choice(OLIVE)
        M.ico((at[0] + off * math.cos(a), at[1] + off * math.sin(a), at[2] + r * 0.5 + 0.017 * k), r, (1.0, 1.0, 0.78),
              lambda n, co, b=base: mix(mix(b, OLIVE[3], 0.55), mix(b, hexc("b7bd6a"), 0.45), sstep(-0.7, 0.9, n.z)),
              rot=rng.uniform(0, TAU))


def tuft(M, at, size, rng, n=6):
    for k in range(n):
        M.blade(at, TAU * k / n + rng.uniform(-0.15, 0.15), 0.3 + 0.25 * (k % 2) + rng.uniform(0.0, 0.08), size * rng.uniform(0.7, 1.1),
                size * 0.12, DRY[k % 3])


def blossom(M, at, rng, c=None):
    c = c or rng.choice(BLOSSOM)
    tuft(M, at, 0.2, rng, n=3)
    M.ico((at[0], at[1], at[2] + 0.18), 0.05, (1, 1, 0.7), lambda n, co: c, sub=1)


def olive_tree(M, at, h, rng):
    """a small gnarled olive tree: a leaning 5-sided trunk and two soft crowns"""
    lean = Vector((rng.uniform(-0.25, 0.25), rng.uniform(-0.25, 0.25), 1.0))
    rings = []
    for k, (z, r) in enumerate(((0.0, 0.13), (0.3, 0.09), (0.6, 0.075))):
        c = Vector(at) + lean * (z * h)
        rings.append([M.v((c.x + r * math.cos(TAU * i / 5), c.y + r * math.sin(TAU * i / 5), c.z),
                          mix(TRUNK, hexc("4d3826"), 0.5 if k == 0 else 0.0)) for i in range(5)])
    for a, b in zip(rings, rings[1:]):
        for i in range(5):
            M.f([a[i], a[(i + 1) % 5], b[(i + 1) % 5], b[i]], want=(math.cos(TAU * (i + 0.5) / 5), math.sin(TAU * (i + 0.5) / 5), 0))
    top = Vector(at) + lean * (0.6 * h)
    for k in range(2):
        a = rng.uniform(0, TAU)
        off = 0.0 if k == 0 else h * 0.22
        r = h * (0.34 if k == 0 else 0.26)
        base = OLIVE[k % 3]
        M.ico((top.x + off * math.cos(a), top.y + off * math.sin(a), top.z + r * 0.45 + k * 0.08 * h), r, (1.0, 1.0, 0.7),
              lambda n, co, b=base: mix(mix(b, OLIVE[3], 0.6), mix(b, hexc("b7bd6a"), 0.5), sstep(-0.6, 0.9, n.z)),
              rot=rng.uniform(0, TAU))


def rope_coil(M, at, rng):
    """a coil of rope lying on the ledge: three stacked rings (a 10 x 5 torus each)"""
    for k, (R, z) in enumerate(((0.2, 0.035), (0.15, 0.09), (0.10, 0.145))):
        rr = 0.035
        rings, cen = [], []
        for i in range(10):
            a = TAU * i / 10
            cen.append(Vector((at[0] + R * math.cos(a), at[1] + R * math.sin(a), at[2] + z)))
            ring = []
            for j in range(5):
                b = TAU * j / 5
                x = (R + rr * math.cos(b)) * math.cos(a)
                y = (R + rr * math.cos(b)) * math.sin(a)
                ring.append(M.v((at[0] + x, at[1] + y, at[2] + z + rr * math.sin(b)), ROPE if (i + j + k) % 3 else ROPE2))
            rings.append(ring)
        for i in range(10):
            for j in range(5):
                a, b = rings[i], rings[(i + 1) % 10]
                q = [a[j], b[j], b[(j + 1) % 5], a[(j + 1) % 5]]
                mid = sum((vt.co for vt in q), Vector()) / 4
                M.f(q, want=(mid - (cen[i] + cen[(i + 1) % 10]) / 2).to_tuple())
    # (winding: recalculated for the coil only)


# ---------------------------------------------------------------- ledges
NX_L = 33                                   # x samples over 8 m (0.25 m apart)
PROF = [("a", 0.2, 0.0), ("a", -0.1, 0.0), ("r", 0.30, 0.0), ("r", 0.13, -0.006), ("r", 0.045, -0.03), ("r", 0.0, -0.085),
        ("r", -0.012, -0.145), ("r", 0.012, -0.205), ("r", 0.05, -0.26), ("r", 0.10, -0.31), ("r", 0.18, -0.355),
        ("r", 0.30, -0.39), ("r", 0.46, -0.415), ("a", -0.2, -0.435), ("a", 0.2, -0.445)]


def ledge(k, mat_rock, mat_leaf):
    rng = random.Random(500 + k)
    ph = [rng.uniform(0, TAU) for _ in range(8)]

    def per(x, z, i0, amp):                  # periodic over the 8 m span (the ends match)
        return amp * (math.sin(TAU * x / 8 + ph[i0] + 2.2 * z) * 0.6 + math.sin(TAU * 2 * x / 8 + ph[i0 + 1] - 3.0 * z) * 0.3
                      + math.sin(TAU * 3 * x / 8 + ph[i0 + 2] + 5.0 * z) * 0.25)

    M = Mesh()
    xs = [-4.0 + 8.0 * i / (NX_L - 1) for i in range(NX_L)]
    grid = []
    for x in xs:
        f = -0.95 + per(x, 0.0, 0, 0.05)                          # the nose line wanders (the walking top stays flat)
        col = []
        for i, (kind, a, z) in enumerate(PROF):
            if kind == "a":
                y = a
            else:
                y = f + a
                if z < -0.02:
                    y += per(x, z, 3, 0.075) * sstep(0.02, 0.09, -z) + per(4 * x, 2 * z, 5, 0.02)
                    z = z + per(x, 0.5, 1, 0.045) * sstep(0.02, 0.1, -z) * sstep(0.0, 0.08, z + 0.44)   # (the lip line rises and falls)
            col.append((x, y, z))
        grid.append(col)
    # colour by the profile position and the surface: the top sunlit, the nose lit, under the bulge in shadow, the
    # underside deep; noise for patches
    verts = []
    for ci, col in enumerate(grid):
        row = []
        for i, (x, y, z) in enumerate(col):
            pos = i / (len(PROF) - 1)
            if z > -0.001:
                t = 0.83 + per(x, 0.3 + y, 2, 0.06) - 0.22 * sstep(-0.35, 0.15, y)      # (AO where it meets the wall)
            elif z > -0.1:
                t = 0.74
            elif z > -0.2:
                t = 0.55
            elif z > -0.33:
                t = 0.40
            else:
                t = 0.22 - 0.08 * sstep(0.6, 1.0, pos)
            t += per(x, z * 3.0, 4, 0.05)
            row.append(M.v((x, y, z), sand(t, k)))
        verts.append(row)
    for ci in range(NX_L - 1):
        for i in range(len(PROF) - 1):
            a, b = verts[ci][i], verts[ci + 1][i]
            c, d = verts[ci + 1][i + 1], verts[ci][i + 1]
            ya, za = grid[ci][i][1], grid[ci][i][2]
            yb, zb = grid[ci][i + 1][1], grid[ci][i + 1][2]
            M.f([a, b, c, d], want=(0.0, zb - za, -(yb - ya)))      # (the profile runs forward, down, back: out = (dz, -dy))
    for ci, w in ((0, -1.0), (NX_L - 1, 1.0)):                   # the flat ends (the same profile at both: ledges chain)
        M.poly(verts[ci], (w, 0.0, 0.0))
    ob = M.to_object(f"SM_Climb2_Ledge_{k}", mat_rock)
    # plants and bits, only in the gaps
    P = Mesh()
    gaps = list(GAPS)
    rng.shuffle(gaps)
    for i, gx in enumerate(gaps):
        y = -rng.uniform(0.4, 0.6)
        if i < 2:
            shrub(P, (gx + rng.uniform(-0.1, 0.1), y, 0.0), rng.uniform(0.17, 0.23), rng)
        elif i < 4:
            tuft(P, (gx + rng.uniform(-0.1, 0.1), y, 0.0), 0.32, rng)
        elif k in (2, 4):
            rope_coil(P, (gx, -0.45, 0.0), rng)
        if i in (0, 3) and k != 5:                                 # a vine hanging over the nose: a stem, olive leaves
            f = -0.95 + per(gx, 0.0, 0, 0.05)
            n = rng.choice((3, 4))
            zb = -0.04 - 0.17 * n
            sy = lambda z: f - 0.02 - 0.12 * sstep(0.0, 0.3, -z)
            zs = [-0.01] + [-0.1 - 0.16 * j for j in range(n)] + [zb]
            yoff = lambda z: 0.03 * (1 - sstep(0.0, 0.05, -0.01 - z))   # (the top of the stem tucks into the nose)
            stem = [(P.v((gx - 0.012, sy(z) + yoff(z), z)), P.v((gx + 0.012, sy(z) + yoff(z), z))) for z in zs]
            for (l0, r0), (l1, r1) in zip(stem, stem[1:]):
                P.f([l0, r0, r1, l1], want=(0, -1, 0), c=OLIVE[3])
            for j in range(n):                                     # a leaf pinned at its tip to a stem vertex
                w, hh = 0.09, 0.17
                tip = stem[j + 1][j % 2]
                z, y0 = tip.co.z, tip.co.y
                ly = y0 - 0.025 - 0.012 * (j % 2)
                lv = [tip, P.v((gx + w, ly, z - hh * 0.5)), P.v((gx, ly - 0.01, z - hh)), P.v((gx - w, ly, z - hh * 0.5))]
                P.f(lv, want=(0, -1, 0), c=OLIVE[j % 3])
    pl = P.to_object(f"SM_Climb2_Ledge_{k}_Plants", mat_leaf, parent=ob)
    return ob, pl


# ---------------------------------------------------------------- summit
SXS = [-12.0 + 0.6 * i for i in range(41)]
SYS = [-0.62, -0.2] + [0.4 + 0.6 * i for i in range(26)] + [16.0]


def hfun(x, y):
    t = 1.45 * sstep(8.5, 15.5, y) + 1.0 * sstep(6.0, 11.4, abs(x)) * (0.6 + 0.4 * sstep(0.0, 10.0, y))
    if t <= 0:
        return 0.0
    q = t / 0.36
    fl = math.floor(q)
    h = 0.36 * (fl + sstep(0.6, 1.0, q - fl))                     # soft terraces: flat treads, rounded risers
    return h + 0.05 * sstep(0.0, 0.4, t) * (math.sin(1.3 * x + 0.7 * y) * 0.6 + math.sin(0.5 * x - 1.7 * y + 1.0) * 0.4)


LIP = [(-0.62, 0.0), (-0.668, -0.06), (-0.675, -0.16), (-0.635, -0.29), (-0.575, -0.42), (-0.53, -0.6), (-0.49, -0.8),
       (-0.47, -1.0)]


def summit(mat_grass, mat_rock, mat_leaf):
    rng = random.Random(7)
    M = Mesh()
    nx, ny = len(SXS), len(SYS)
    H = [[hfun(x, y) for x in SXS] for y in SYS]

    def tcol(i, j):                                               # the sunny top: light sand, AO at the foot of a riser
        h = H[j][i]
        lap = 0.0
        cnt = 0
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if 0 <= i + di < nx and 0 <= j + dj < ny:
                lap += H[j + dj][i + di] - h
                cnt += 1
        lap /= max(cnt, 1)
        gx = (H[j][min(i + 1, nx - 1)] - H[j][max(i - 1, 0)]) / 1.2
        gy = (H[min(j + 1, ny - 1)][i] - H[max(j - 1, 0)][i]) / 1.2
        slope = math.hypot(gx, gy)
        x, y = SXS[i], SYS[j]
        t = 0.84 + 0.05 * math.sin(0.9 * x + 0.4 * y) * math.sin(0.35 * x - 0.8 * y + 1.0) - 0.9 * max(lap, 0.0) - 0.28 * min(slope, 1.0)
        return sand(t, 0)

    V = [[M.v((SXS[i], SYS[j], H[j][i]), tcol(i, j)) for i in range(nx)] for j in range(ny)]
    for j in range(ny - 1):
        for i in range(nx - 1):
            M.f([V[j][i], V[j][i + 1], V[j + 1][i + 1], V[j + 1][i]], want=(0, 0, 1))
    # the lip: rounded down to -1.0 over the wall's top edge (front row shared with the plateau)
    lipv = [V[0]]
    for k, (y, z) in enumerate(LIP[1:], 1):
        row = []
        for i, x in enumerate(SXS):
            wob = 0.03 * math.sin(1.7 * x + 3.0 * z) * sstep(0.03, 0.2, -z)
            t = [0.74, 0.66, 0.55, 0.42, 0.5, 0.45, 0.38][k - 1] + 0.05 * math.sin(0.8 * x + 4 * z)
            row.append(M.v((x, y + wob, z), sand(t, 0)))
        lipv.append(row)
    for k in range(len(lipv) - 1):
        for i in range(nx - 1):
            M.f([lipv[k][i], lipv[k][i + 1], lipv[k + 1][i + 1], lipv[k + 1][i]], want=(0, -1, 0.3))
    # skirts down to -1.0 at the sides and the back (a soft bulge half way)
    def skirt(edge, out):
        top = edge
        mid = [M.v((vt.co.x + out[0] * 0.08, vt.co.y + out[1] * 0.08, (vt.co.z - 1.0) / 2), sand(0.45, 0)) for vt in top]
        bot = [M.v((vt.co.x, vt.co.y, -1.0), sand(0.3, 0)) for vt in top]
        for a, b in ((top, mid), (mid, bot)):
            for i in range(len(top) - 1):
                M.f([a[i], a[i + 1], b[i + 1], b[i]], want=(out[0], out[1], 0))
        return bot
    skirt([V[j][0] for j in range(ny)], (-1, 0))
    skirt([V[j][nx - 1] for j in range(ny)], (1, 0))
    skirt(V[ny - 1], (0, 1))
    ob = M.to_object("SM_Climb2_Summit", mat_grass)

    def hat(x, y):
        return hfun(x, y)

    def free(x, y, m=0.4):
        if (Vector((x, y)) - POD).length < POD_R + 0.3 or (abs(x) < 1.6 and y < POD.y):
            return False
        h = hat(x, y)
        return all(abs(hat(x + dx, y + dy) - h) < 0.03 for dx in (-m, m) for dy in (-m, m)) and -SX + 0.7 < x < SX - 0.7 and 0.4 < y < SY - 0.7

    taken = []

    def spot(rmin, rmax, m=0.4, tries=400, gap=0.7):
        for _ in range(tries):
            a, r = rng.uniform(0, TAU), rng.uniform(rmin, rmax)
            x, y = POD.x + math.cos(a) * r, POD.y + math.sin(a) * r
            if free(x, y, m) and all((x - u) ** 2 + (y - v) ** 2 > gap * gap for (u, v) in taken):
                taken.append((x, y))
                return x, y, hat(x, y)
        return None

    TREES = ((-8.8, 13.4, 2.4), (9.2, 12.2, 2.1))
    ROCKS = ((-9.0, 3.0, 0.55), (9.6, 2.2, 0.45), (-4.6, 9.0, 0.45), (5.2, 9.6, 0.4), (-3.4, 12.8, 0.6), (3.6, 13.4, 0.4))
    for (x, y, _) in TREES + ROCKS:
        taken.append((x, y))
    G = Mesh()
    for _ in range(34):
        p = spot(POD_R + 0.3, 11.5, 0.25, gap=0.5)
        if p:
            tuft(G, p, rng.uniform(0.24, 0.36), rng, n=5)
    gr = G.to_object("SM_Climb2_Summit_Grass", mat_leaf, weld=False, parent=ob)
    F = Mesh()
    for _ in range(12):
        p = spot(POD_R + 0.3, 8.0, 0.2, gap=0.5)
        if p:
            blossom(F, p, rng)
    fl = F.to_object("SM_Climb2_Summit_Flowers", mat_leaf, weld=False, parent=ob)
    R = Mesh()
    for (x, y, r) in ROCKS:
        h = hat(x, y)
        tone = rng.uniform(-0.05, 0.05)
        R.ico((x, y, h + r * 0.18), r, (1.0, 0.85, 0.7),
              lambda n, co, tn=tone: sand(0.5 + tn + 0.38 * n.z - 0.12 * max(0.0, -n.y), 0), rot=rng.uniform(0, TAU))
    rk = R.to_object("SM_Climb2_Summit_Rocks", mat_rock, parent=ob)
    PL = Mesh()
    for (x, y, h) in TREES:
        olive_tree(PL, (x, y, hat(x, y)), h, rng)
    for _ in range(7):
        p = spot(POD_R + 1.0, 12.0, 0.45)
        if p:
            shrub(PL, p, rng.uniform(0.24, 0.34), rng, n=2)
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
    """three stone blocks, chamfered (octagon), a rounded top edge: gold 1st (1.0 m), silver 2nd (0.7), bronze 3rd
    (0.45); the top = the step height, where Podium_N stands; no numbers, no text"""
    M = Mesh()
    W, D, CH, B = 0.54, 0.55, 0.1, 0.05
    for (place, x, h) in PODIUM:
        def ring(w, d, c, z, col):
            return [M.v((x + px, POD.y + py, z), col) for (px, py) in ((-w + c, -d), (w - c, -d), (w, -d + c), (w, d - c),
                                                                       (w - c, d), (-w + c, d), (-w, d - c), (-w, -d + c))]
        base = MEDAL[place]
        r0 = ring(W + 0.03, D + 0.03, CH, 0.0, mix(base, (0.25, 0.18, 0.12), 0.45))      # (a dark foot: AO on the ground)
        r1 = ring(W + 0.01, D + 0.01, CH, h * 0.3, mix(base, (0.3, 0.2, 0.12), 0.18))
        rg = ring(W - 0.015, D - 0.015, CH, h * 0.42, mix(base, (0.3, 0.2, 0.12), 0.32))   # (a strata groove)
        r1b = ring(W + 0.005, D + 0.005, CH, h * 0.55, base)
        r2 = ring(W, D, CH, h - B, mix(base, MEDAL_TOP[place], 0.3))
        r3 = ring(W - B, D - B, CH * 0.8, h, MEDAL_TOP[place])
        jr = random.Random(place * 7)
        for rr in (r1, rg, r1b, r2):                                 # (chiselled: the sides are not quite straight)
            for vt in rr:
                vt.co.x += jr.uniform(-0.018, 0.018)
                vt.co.y += jr.uniform(-0.018, 0.018)
        for a, b in ((r0, r1), (r1, rg), (rg, r1b), (r1b, r2), (r2, r3)):
            for i in range(8):
                M.f([a[i], a[(i + 1) % 8], b[(i + 1) % 8], b[i]], want=(((a[i].co + a[(i + 1) % 8].co) / 2 - Vector((x, POD.y, 0))).to_tuple()[:2] + (0.3,)))
        M.poly(r3, (0, 0, 1))
    ob = M.to_object("SM_Climb2_Summit_Podium", mat, sharp=40.0)
    P = Mesh()
    for (x, y) in ((-2.2, POD.y + 0.2), (2.25, POD.y - 0.1)):
        shrub(P, (x, y, 0.0), rng.uniform(0.22, 0.27), rng, n=2)
    for (x, y) in ((-1.8, POD.y + 0.9), (1.9, POD.y + 0.8)):
        tuft(P, (x, y, 0.0), 0.3, rng, n=5)
    for (x, y) in ((-1.7, POD.y - 0.75), (1.75, POD.y - 0.7)):
        blossom(P, (x, y, 0.0), rng, c=BLOSSOM[0])
    pl = P.to_object("SM_Climb2_Summit_Podium_Plants", mat_leaf, parent=ob, weld=False)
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


def fix_windings(o, outward_from=None):
    """recalculate a closed piece's windings (the rope coils, the balls are already right)"""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()


def main():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    rock = sc_mat("M_Climb2_Ledge")
    grassm = sc_mat("M_Climb2_Grass")
    podm = sc_mat("M_Climb2_Podium")
    leafm = sc_mat("M_Climb2_Leaf")
    leafm.use_backface_culling = False
    report, led = {}, []
    for k in range(1, 6):
        ob, pl = ledge(k, rock, leafm)
        led += [ob, pl]
        report[ob.name] = {"rock": tris(ob), "plants": tris(pl)}
    sm, kids = summit(grassm, podm, leafm)
    report[sm.name] = {"plateau": tris(sm), **{c.name: tris(c) for c in kids if c.type == 'MESH'}}
    report["summit_total"] = tris(sm) + sum(tris(c) for c in kids)
    out = OUT.rstrip("/\\")
    export(led, out + "/climb2-ledge.glb")
    export([sm] + kids, out + "/climb2-summit.glb")
    for i, o in enumerate([o for o in led if o.parent is None]):
        o.location = (0, 0, i * 1.2)
    sm.location = (0, 3, 0)
    if BLEND:
        bpy.ops.wm.save_as_mainfile(filepath=BLEND)
    report["bytes"] = {f: os.path.getsize(out + "/" + f) for f in ("climb2-ledge.glb", "climb2-summit.glb")}
    print("CLIMB2_SC_PROPS", report)


main()
