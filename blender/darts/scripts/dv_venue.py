# dv_venue.py : darts-venue.glb (+ darts-venue-low.glb), the DARTS venue: a sunny garden-fair darts range (B4, 20 Dec)
#   blender -b --factory-startup --threads 4 -P dv_venue.py -- <out.glb> <high|low> [preview_dir]
# Built in GAME coordinates (three.js: +Y up). Lane 1's throw line is centred at the origin, the boards toward -Z.
# Lanes: 4 side by side, 2.2 m wide, centres x = 0, 2.2, 4.4, 6.6 (toward +X). Throw line z = 0, board face z = -2.4.
# Lane A's boards, stands and question signs go at the Board1..4 empties: x = lane, z = -2.4; the space x +-1.0, z -1.9..-3.0, y 0..3.4 is left clear.
# Look: the FoxSports lit low-poly look. One palette colour a face (COLOR_0, corner domain), no normals in the GLB (GLTFLoader -> flatShading),
# material 'Venue' with extras.lowpoly = true (three.js material.userData.lowpoly). No text, no real flags: the bunting is plain colours.
import bpy, bmesh, sys, math, os
from mathutils import Vector
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0] if argv else 'darts-venue.glb'
LOW = len(argv) > 1 and argv[1] == 'low'
PV = argv[2] if len(argv) > 2 else None
bpy.ops.wm.read_factory_settings(use_empty=True)

def cl(v, a, b): return max(a, min(b, v))
def lerp(a, b, t): return a + (b - a) * t
def sstep(a, b, x):
    t = cl((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def hh(n):
    x = math.sin(n * 127.1 + 311.7) * 43758.5453; return x - math.floor(x)
def vn2(x, y):
    xi, yi = math.floor(x), math.floor(y); xf, yf = x - xi, y - yi; u, v = xf * xf * (3 - 2 * xf), yf * yf * (3 - 2 * yf)
    a, b, c, d = hh(xi * 1.7 + yi * 57.3), hh((xi + 1) * 1.7 + yi * 57.3), hh(xi * 1.7 + (yi + 1) * 57.3), hh((xi + 1) * 1.7 + (yi + 1) * 57.3)
    return lerp(lerp(a, b, u), lerp(c, d, u), v)
def g2b(v): return (v[0], -v[2], v[1])   # game -> Blender (the glTF exporter turns it back)
def g_of(v): return Vector((v[0], v[2], -v[1]))
def lin(hx):
    c = [int(hx[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c) + (1.0,)
K = {k: lin(v) for k, v in dict(
    grass='8fd14f', grass2='88cc4b', mow='a2dc62', mow2='94d455', hedge='4fae4a', hedge2='3f9e44', hedget='62bd52', leaf='5cc24f', leaf2='46ad4c', leafd='389a45',
    trunk='8a5a36', wood='d49a5a', wood2='c58a4b', woodd='a86d38', white='f7f4ec', cream='fff3d6', line='ffffff', pole='f2efe6',
    red='ff6b5a', yel='ffd23a', blue='4fa3f7', green='5fd27a', orange='ff9f43', pink='ff8fc7', purple='a98bff', teal='35c6b0',
    straw='f0cf6a', straw2='e2bc55', hill='7cc95a', hill2='6dbb55', hillf='9fd88a', hillf2='b5e3a6', soil='9c6b44', flowc='fff7a8').items()}
FLAGS = [K['red'], K['yel'], K['blue'], K['green'], K['orange'], K['pink'], K['purple'], K['teal']]
LX = [0.0, 2.2, 4.4, 6.6]; LW = 2.2; BZ = -2.4; XL, XR = LX[0] - LW / 2, LX[-1] + LW / 2   # (the range: x -1.1 .. 7.7)
XC = (LX[0] + LX[-1]) / 2

class MB:
    def __init__(s): s.V, s.F, s.FC = [], [], []
    def v(s, p): s.V.append(Vector(p)); return len(s.V) - 1
    def f(s, idx, c): s.F.append(list(idx)); s.FC.append(c)
    def tris(s): return sum(len(f) - 2 for f in s.F)
MATS = {}
def mat(name):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = 0.9; b.inputs['Metallic'].default_value = 0.0
    a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Col'; nt.links.new(a.outputs['Color'], b.inputs['Base Color'])
    if name == 'Venue': m['lowpoly'] = True
    MATS[name] = m; return m
ROOT = bpy.data.objects.new('DartsVenue', None); bpy.context.scene.collection.objects.link(ROOT)
STATS = {}
def build(name, mb, mname='Venue'):
    me = bpy.data.meshes.new(name); me.from_pydata([g2b(p) for p in mb.V], [], mb.F); me.update()
    assert len(me.polygons) == len(mb.F), name
    for p in me.polygons: p.use_smooth = False
    ca = me.color_attributes.new('Col', 'BYTE_COLOR', 'CORNER'); me.color_attributes.active_color = ca
    for p, c in zip(me.polygons, mb.FC):
        for li in p.loop_indices: ca.data[li].color = c
    me.materials.append(mat(mname)); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    o.parent = ROOT; STATS[name] = mb.tris(); return o
def fixn(o, hint):   # per island: consistent winding, then turned to agree with hint(centroid, face centre) (game coords)
    bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); seen = set()
    for f0 in bm.faces:
        if f0.index in seen: continue
        isl, st = [], [f0]; seen.add(f0.index)
        while st:
            f = st.pop(); isl.append(f)
            for e in f.edges:
                for g in e.link_faces:
                    if g.index not in seen: seen.add(g.index); st.append(g)
        bmesh.ops.recalc_face_normals(bm, faces=isl)
        cen = g_of(sum((f.calc_center_median() for f in isl), Vector()) / len(isl))
        vote = sum(f.calc_area() * (1 if g_of(f.normal).dot(hint(cen, g_of(f.calc_center_median()))) > 0 else -1) for f in isl)
        if vote < 0:
            for f in isl: f.normal_flip()
    bm.to_mesh(o.data); bm.free(); o.data.update()
UP = lambda c, p: Vector((0, 1, 0))
OUT_ = lambda c, p: p - c
FRONT = lambda c, p: Vector((0, 0.2, 1))   # (flat cards: toward the players, +Z)

# ---------------- primitives (each closed, or sunk into what it stands on) ----------------
def ring_pts(c, r, n, ry, y=0.0, sx=1.0, sz=1.0):
    return [Vector((c.x + math.cos(ry + 2 * math.pi * k / n) * r * sx, c.y + y, c.z + math.sin(ry + 2 * math.pi * k / n) * r * sz)) for k in range(n)]
def prism(mb, c, r0, r1, hgt, n, ry, ctop, cside, top=True, bottom=False, sx=1.0, sz=1.0):
    L = [mb.v(p) for p in ring_pts(c, r0, n, ry, 0, sx, sz)]; H = [mb.v(p) for p in ring_pts(c, r1, n, ry, hgt, sx, sz)]
    for k in range(n):
        t = (k + 1) % n; mb.f([L[k], L[t], H[t], H[k]], cside(k) if callable(cside) else cside)
    if top: mb.f(H[::-1], ctop)
    if bottom: mb.f(L, cside(0) if callable(cside) else cside)
    return L, H
def box(mb, c, sx, sy, sz, ctop, cside, bottom=False, taper=1.0, cfront=None):   # (axis-aligned; c: the bottom's middle)
    lo = [Vector((c.x + dx * sx / 2, c.y, c.z + dz * sz / 2)) for dx, dz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    hi = [Vector((c.x + (p.x - c.x) * taper, c.y + sy, c.z + (p.z - c.z) * taper)) for p in lo]
    L = [mb.v(p) for p in lo]; H = [mb.v(p) for p in hi]
    for k in range(4):
        t = (k + 1) % 4; mb.f([L[k], L[t], H[t], H[k]], cfront if (cfront and k == 2) else cside)
    mb.f(H[::-1], ctop)
    if bottom: mb.f(L, cside)
def pyr(mb, c, r, hgt, n, ry, colr, base=True):
    B = [mb.v(p) for p in ring_pts(c, r, n, ry)]; A = mb.v(c + Vector((0, hgt, 0)))
    for k in range(n): mb.f([B[k], B[(k + 1) % n], A], colr(k) if callable(colr) else colr)
    if base: mb.f(B, colr(0) if callable(colr) else colr)
    return B, A
ICO_V = None
def ico(mb, c, r, squash, seed, colr, cbot=None):   # a jittered icosahedron (20 tris)
    global ICO_V
    if ICO_V is None:
        t = (1 + 5 ** 0.5) / 2; ICO_V = [Vector(v).normalized() for v in [(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t), (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)]]
    F = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    ids = [mb.v(c + Vector((v.x * r * (1 + 0.16 * (hh(seed * 3.1 + i * 7.7) - 0.5)), v.y * r * squash * (1 + 0.16 * (hh(seed * 3.1 + i * 7.7) - 0.5)), v.z * r * (1 + 0.16 * (hh(seed * 3.1 + i * 7.7) - 0.5))))) for i, v in enumerate(ICO_V)]
    for f in F:
        cy = sum(ICO_V[i].y for i in f) / 3; mb.f([ids[i] for i in f], cbot if (cbot and cy < -0.2) else colr)
def pick(seed, *cs): return cs[int(hh(seed) * len(cs)) % len(cs)]

# ---------------- the lawn: flat round the range, mown stripes along the lanes, gentle swells further out ----------------
def gy(x, z):   # (ground height: flat inside the fair, rising gently into the hills)
    d = math.hypot((x - XC) * 0.8, (z + 6) * 1.0)
    return sstep(26, 60, d) * (1.5 + 4.0 * vn2(x * 0.05 + 3, z * 0.05 + 1))
XS = sorted(set([-60, -42, -30, -22, -16, -11, -7, -4.4, -3.3, -2.2] + [XL + 1.1 * k for k in range(9)] + [8.8, 9.9, 11.4, 14, 17.5, 22, 28, 36, 48, 66]))
ZS = sorted(set([-90, -64, -46, -34, -26, -20, -15, -11, -8, -6, -4.6, -3.2, -2.0, -1.0, 0.0, 1.4, 3, 5, 8, 12, 18, 28]))
if LOW: XS = [x for x in XS if x not in (-42, -22, -11, 14, 36)]; ZS = [z for z in ZS if z not in (-64, -26, -11, 3, 18)]
mb = MB(); G = [[mb.v((x, gy(x, z) - (0.0), z)) for x in XS] for z in ZS]
for j in range(len(ZS) - 1):
    for i in range(len(XS) - 1):
        x0, x1, z0 = XS[i], XS[i + 1], ZS[j]; xm = (x0 + x1) / 2; zm = (z0 + ZS[j + 1]) / 2
        if XL - 0.01 <= xm <= XR + 0.01 and -4.6 <= zm <= 5:   # (the range: mown stripes, half a lane each)
            c = K['mow'] if int(round((xm - XL) / 1.1 - 0.5)) % 2 == 0 else K['mow2']
        else:
            c = K['grass'] if (i + j) % 2 == 0 or hh(i * 3.1 + j * 7.3) > 0.6 else K['grass2']
        a, b, cc, d = G[j][i], G[j][i + 1], G[j + 1][i + 1], G[j + 1][i]
        mb.f([a, b, cc], c); mb.f([a, cc, d], c)
lawn = build('SM_Lawn', mb); fixn(lawn, UP)

# ---------------- the throw decks: a low wooden deck per lane behind the throw line, the line itself white ----------------
mb = MB()
for li, x in enumerate(LX):
    box(mb, Vector((x, -0.05, 0.75)), 1.5, 0.13, 1.5, K['wood'], K['woodd'])   # (top y 0.08; z 0 .. 1.5)
    for k in range(1, 5):   # (plank seams: thin darker strips sunk into the deck top)
        box(mb, Vector((x - 0.75 + 0.3 * k, 0.07, 0.75)), 0.025, 0.02, 1.46, K['wood2'], K['wood2'])
    box(mb, Vector((x, 0.06, 0.05)), 1.4, 0.035, 0.07, K['line'], K['line'])   # (the throw line at z ~ 0, its front on z = 0.015)
decks = build('SM_Decks', mb); fixn(decks, OUT_)

# ---------------- between the lanes: low wooden planters with flowers, from the decks toward the boards ----------------
mb = MB()
EDGES = [XL - 0.15] + [XL + LW * k for k in range(1, 4)] + [XR + 0.15]
for ei, x in enumerate(EDGES):
    z0, z1 = 1.4, -1.75; zc = (z0 + z1) / 2; L_ = z0 - z1
    box(mb, Vector((x, -0.05, zc)), 0.32, 0.42, L_, K['wood2'], K['woodd'])
    box(mb, Vector((x, 0.30, zc)), 0.26, 0.08, L_ - 0.06, K['soil'], K['soil'])   # (soil, its sides sunk in the planter)
    n = 4 if LOW else 7
    for k in range(n):
        z = z1 + 0.25 + (L_ - 0.5) * k / (n - 1); s = ei * 13.1 + k * 3.7
        if LOW: ico(mb, Vector((x, 0.42, z)), 0.15, 0.8, s, pick(s, K['pink'], K['yel'], K['white'], K['red'], K['purple']), K['leaf2']); continue
        ico(mb, Vector((x, 0.40, z)), 0.13, 0.7, s, K['leaf2'], K['leafd'])
        ico(mb, Vector((x + 0.03 * (hh(s) - 0.5), 0.50, z + 0.05)), 0.085, 0.8, s + 1, pick(s, K['pink'], K['yel'], K['white'], K['red'], K['purple'], K['orange']))
plant = build('SM_Planters', mb); fixn(plant, OUT_)

# ---------------- behind the boards: a clipped hedge across the range with round topiary at the ends; picket fences down the sides ----------------
mb = MB(); HZ = -4.05
x = XL - 1.6; k = 0
while x < XR + 1.6:
    w = 1.1; hgt = 1.25 + 0.12 * (hh(k * 2.3) - 0.5); dep = 0.86 if k % 2 == 0 else 0.8
    box(mb, Vector((x + w / 2, -0.05, HZ - 0.02 * (k % 2))), w + 0.04, hgt + 0.05, dep, K['hedget'], K['hedge'], taper=0.93, cfront=K['hedge2'] if k % 2 else K['hedge'])
    x += w; k += 1
for xx in (XL - 2.1, XR + 2.1):   # (topiary balls on short trunks at the hedge's ends)
    prism(mb, Vector((xx, -0.05, HZ)), 0.38, 0.34, 0.55, 8, 0.2, K['wood2'], K['woodd'])
    ico(mb, Vector((xx, 1.2, HZ)), 0.7, 0.95, xx, K['leaf'], K['leafd'])
    if not LOW: ico(mb, Vector((xx, 2.05, HZ)), 0.42, 0.95, xx + 5, K['leaf2'], K['leafd'])
hedge = build('SM_Hedge', mb); fixn(hedge, OUT_)
mb = MB()
for side, xf in ((-1, XL - 2.6), (1, XR + 2.6)):   # (white picket fences down both sides, from behind the decks to the hedge)
    z0, z1 = 5.0, HZ + 0.5; n = int((z0 - z1) / (0.36 if not LOW else 0.6))
    for rail_y in (0.32, 0.68):
        box(mb, Vector((xf, rail_y, (z0 + z1) / 2)), 0.05, 0.09, z0 - z1 + 0.2, K['white'], K['pole'])
    for k in range(n + 1):
        z = z1 + (z0 - z1) * k / n
        box(mb, Vector((xf, -0.05, z)), 0.06 if k % 4 else 0.1, 0.86, 0.11 if k % 4 else 0.12, K['white'], K['pole'])
        pyr(mb, Vector((xf, 0.81, z)), 0.075, 0.14, 4, 0.785, K['white'], base=False)
fence = build('SM_Fence', mb); fixn(fence, OUT_)

# ---------------- bunting: poles at the lane edges behind the boards, plain-coloured flags on sagging strings; two long runs out to the tents ----------------
mb = MB(); PZ = -3.25; PH = 4.15
POLES = [Vector((x, 0, PZ)) for x in EDGES]
for p in POLES:
    prism(mb, p + Vector((0, -0.1, 0)), 0.06, 0.05, PH + 0.1, 6, 0, K['pole'], K['pole'])
    ico(mb, p + Vector((0, PH + 0.04, 0)), 0.1, 1.0, p.x, K['yel'])
poles = build('SM_Poles', mb); fixn(poles, OUT_); mb = MB()   # (closed parts: their own object, turned outward)
def bunting(a, b, sag, fw=0.26, gap=0.1, fh=0.3, seed=0.0):   # (a ribbon string, its flags hanging from its own verts, so they're one piece)
    L = (b - a).length; n = max(2, int(L / (fw + gap))); pts = []
    side = Vector((b.z - a.z, 0, -(b.x - a.x))).normalized() * 0.012
    for k in range(n + 1):
        for f in (0.0, fw / (fw + gap)):
            if k == n and f > 0: break
            t = (k + f) / n; p = a.lerp(b, t) - Vector((0, sag * 4 * t * (1 - t), 0)); pts.append(p)
    S = [(mb.v(p - side), mb.v(p + side)) for p in pts]
    for i in range(len(S) - 1): mb.f([S[i][0], S[i + 1][0], S[i + 1][1], S[i][1]], K['white'])
    for i in range(0, len(S) - 1, 2):
        m_ = (pts[i] + pts[i + 1]) / 2 - Vector((0, fh, 0)); tip = mb.v(m_)
        mb.f([S[i][0], S[i + 1][0], tip], FLAGS[int(i / 2 + seed) % len(FLAGS)])
for i in range(len(POLES) - 1):
    bunting(POLES[i] + Vector((0.05, PH - 0.05, 0)), POLES[i + 1] + Vector((-0.05, PH - 0.05, 0)), 0.32, seed=i * 3)
TENTS = [(-7.6, -8.6, 3.4, 0), (15.2, -9.4, 3.6, 1), (XC - 1.5, -17.5, 0, 2)]   # (x, z, size, kind 2 = the long marquee)
if not LOW:
    bunting(POLES[0] + Vector((-0.05, PH - 0.1, 0)), Vector((TENTS[0][0] + 1.7, 2.75, TENTS[0][1] + 1.7)), 0.5, seed=5)
    bunting(POLES[-1] + Vector((0.05, PH - 0.1, 0)), Vector((TENTS[1][0] - 1.8, 2.75, TENTS[1][1] + 1.8)), 0.5, seed=2)
bun = build('SM_Bunting', mb); fixn(bun, FRONT)

# ---------------- the fair: striped tents and a long marquee, hay bales, round trees ----------------
mb = MB()
STR = [(K['red'], K['white']), (K['blue'], K['white']), (K['yel'], K['orange'])]
def tent(x, z, s, kind, seed):
    ca, cb = STR[kind % 3]
    if kind < 2:   # (an open square tent: 4 poles, an 8-sided striped peaked roof, a scalloped valance)
        for dx, dz in ((-1, -1), (1, -1), (1, 1), (-1, 1)): prism(mb, Vector((x + dx * s * 0.46, -0.05, z + dz * s * 0.46)), 0.05, 0.05, 2.45, 5, 0, K['pole'], K['pole'])
        B, A = pyr(mb, Vector((x, 2.35, z)), s * 0.72, 1.5, 8, math.pi / 8, lambda k: ca if k % 2 == 0 else cb, base=True)
        for k in range(8):   # (the valance: one quad a side, hanging from the roof's rim verts)
            q0, q1 = mb.V[B[k]], mb.V[B[(k + 1) % 8]]; c_ = Vector((x, q0.y, z))
            q0, q1 = c_ + (q0 - c_) * 0.985 + Vector((0, 0.03, 0)), c_ + (q1 - c_) * 0.985 + Vector((0, 0.03, 0))   # (just inside the rim, crossing the roof's base: touching, not sharing its edges)
            t0, t1, d0, d1 = mb.v(q0), mb.v(q1), mb.v(q0 - Vector((0, 0.35, 0))), mb.v(q1 - Vector((0, 0.35, 0)))
            mb.f([t0, t1, d1, d0], cb if k % 2 == 0 else ca)
        ico(mb, Vector((x, 3.85, z)), 0.12, 1.0, seed, K['yel'])
        if not LOW:   # (a counter in front)
            box(mb, Vector((x, -0.05, z + s * 0.32)), s * 0.7, 0.95, 0.45, K['wood'], K['woodd'], cfront=ca)
    else:   # (the long marquee: a striped wall box, a ridge roof, peaked ends)
        Lx, Dz, Wh, Rh = 9.0, 5.0, 2.3, 1.7
        n = 6
        for k in range(n):   # (wall stripes as separate panels, one colour each, edge to edge)
            x0 = x - Lx / 2 + Lx * k / n
            box(mb, Vector((x0 + Lx / n / 2, -0.05, z)), Lx / n + (0.002 if k < n - 1 else 0), Wh, Dz - 0.01 * (k % 2), K['white'], ca if k % 2 == 0 else cb)
        R = [mb.v((x - Lx / 2 - 0.15, Wh - 0.1, z + Dz / 2 + 0.2)), mb.v((x + Lx / 2 + 0.15, Wh - 0.1, z + Dz / 2 + 0.2)),
             mb.v((x + Lx / 2 + 0.15, Wh - 0.1, z - Dz / 2 - 0.2)), mb.v((x - Lx / 2 - 0.15, Wh - 0.1, z - Dz / 2 - 0.2)),
             mb.v((x - Lx / 2 + 0.6, Wh + Rh, z)), mb.v((x + Lx / 2 - 0.6, Wh + Rh, z))]
        mb.f([R[0], R[1], R[5], R[4]], ca); mb.f([R[2], R[3], R[4], R[5]], ca); mb.f([R[1], R[2], R[5]], cb); mb.f([R[3], R[0], R[4]], cb); mb.f([R[0], R[3], R[2], R[1]], K['white'])
        for xx in (x - Lx / 2 + 0.6, x + Lx / 2 - 0.6): ico(mb, Vector((xx, Wh + Rh + 0.1, z)), 0.14, 1.0, xx, K['yel'])
for i, (x, z, s, kind) in enumerate(TENTS): tent(x, z, s, kind, i * 7.1)
BALES = [(-4.6, -6.2), (-5.4, -5.6), (11.6, -6.8), (12.6, -6.0), (12.1, -6.5)]
for i, (x, z) in enumerate(BALES[: (3 if LOW else 5)]):
    yb = 0.5 if i == 4 else -0.05
    box(mb, Vector((x, yb, z)), 1.0, 0.55, 0.6, K['straw'], K['straw2'])
fair = build('SM_Fair', mb); fixn(fair, OUT_)

mb = MB()
def rtree(p, h, seed, lod):
    prism(mb, p + Vector((0, -0.2, 0)), 0.16 * h / 4, 0.12 * h / 4, 0.5 * h, 5, seed, K['trunk'], K['trunk'])
    c = pick(seed, K['leaf'], K['leaf2'], K['leafd'])
    ico(mb, p + Vector((0, 0.62 * h, 0)), 0.3 * h, 0.92, seed, c, K['leafd'])
    if lod == 0: ico(mb, p + Vector((0.12 * h, 0.86 * h, 0.05 * h)), 0.19 * h, 0.9, seed + 3, K['leaf2'] if c != K['leaf2'] else K['leaf'], K['leafd'])
TREES = []
for i in range(60):
    a = math.pi * (1.06 + 0.88 * hh(i * 4.1)); r = 15 + 26 * hh(i * 2.7) ** 1.3   # (a fan in front: angles 190..348 deg, from the range's middle)
    x, z = XC + math.cos(a) * r * 1.25, -7 + math.sin(a) * r
    if any(math.hypot(x - tx, z - tz) < (6.5 if k_ == 2 else 3.6) for tx, tz, _, k_ in TENTS) or any(math.hypot(x - t[0], z - t[1]) < 3.4 for t in TREES): continue
    if XL - 3 < x < XR + 3 and z > -9: continue
    TREES.append((x, z, 4.2 + 2.6 * hh(i * 9.3)))
    if len(TREES) >= (14 if LOW else 26): break
for i, (x, z, h) in enumerate(TREES): rtree(Vector((x, gy(x, z), z)), h, i * 3.3, 1 if (LOW or math.hypot(x - XC, z) > 26) else 0)
trees = build('SM_Trees', mb); fixn(trees, OUT_)

# ---------------- far: soft hills, two rings of faceted ridges in front and to the sides (cheap low shapes) ----------------
mb = MB()
def ridge(r0, hmax, n, cs, seed, a0=math.pi * 0.98, a1=math.pi * 2.02):
    rows = []
    for k in range(n + 1):
        a = lerp(a0, a1, k / n); hgt = hmax * (0.45 + 0.55 * vn2(k * 0.55 + seed, 1.3)); rr = r0 * (1 + 0.06 * (hh(k * 1.9 + seed) - 0.5))
        bx, bz = XC + math.cos(a) * rr, -6 + math.sin(a) * rr; ox, oz = XC + math.cos(a) * (rr + 25), -6 + math.sin(a) * (rr + 25)
        rows.append((mb.v((bx, gy(bx, bz) - 0.6, bz)), mb.v(((bx + ox) / 2, hgt, (bz + oz) / 2)), mb.v((ox, -0.5, oz))))
    for k in range(n):
        a, b = rows[k], rows[k + 1]; c0 = cs[0] if k % 2 == 0 else cs[1]
        mb.f([a[0], b[0], b[1], a[1]], c0); mb.f([a[1], b[1], b[2], a[2]], cs[1] if k % 2 == 0 else cs[0])
ridge(58, 16, 14 if LOW else 22, (K['hill'], K['hill2']), 3.0)
ridge(88, 30, 10 if LOW else 16, (K['hillf'], K['hillf2']), 7.0)
hills = build('SM_Hills', mb); fixn(hills, lambda c, p: Vector((XC - p.x, 0.6 * abs(XC - p.x) + 30, -6 - p.z)))

for i, x in enumerate(LX):   # (markers for the game and lane A)
    for nm, p in (('Lane%d' % (i + 1), (x, 0.0, 0.0)), ('Board%d' % (i + 1), (x, 0.0, BZ))):
        e = bpy.data.objects.new(nm, None); bpy.context.scene.collection.objects.link(e); e.parent = ROOT; e.empty_display_size = 0.4; e.location = g2b(p)

tot = sum(STATS.values()); print('DV_TRIS', 'low' if LOW else 'high', tot, STATS)
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', use_selection=False, export_yup=True, export_apply=True,
                          export_vertex_color='ACTIVE', export_normals=False, export_texcoords=False, export_materials='EXPORT',
                          export_extras=True, export_animations=False)
print('DV_DONE', OUT)

# ---------------- previews (not exported): stand-ins for lane A's boards and signs and for Foxino; the game's behind-the-shoulder camera; a top view ----------------
if PV:
    mb = MB()
    for li, x in enumerate(LX):
        for k_, (r, col) in enumerate(((0.52, K['blue']), (0.4, K['yel']), (0.28, K['red']), (0.12, K['green']))):   # (flat discs facing +Z, each a little in front)
            z_ = BZ + 0.01 * k_; ids = [mb.v((x + math.cos(2 * math.pi * j / 20) * r, 1.73 + math.sin(2 * math.pi * j / 20) * r, z_)) for j in range(20)]; mb.f(ids, col)
        box(mb, Vector((x, 2.45, BZ - 0.1)), 1.8, 0.55, 0.08, K['cream'], K['cream'], cfront=K['cream'])
        box(mb, Vector((x - 0.5, -0.05, BZ - 0.2)), 0.1, 2.5, 0.1, K['woodd'], K['woodd']); box(mb, Vector((x + 0.5, -0.05, BZ - 0.2)), 0.1, 2.5, 0.1, K['woodd'], K['woodd'])
        prism(mb, Vector((x, 0.08, 0.35)), 0.2, 0.2, 0.9, 8, 0, K['orange'], K['orange']); ico(mb, Vector((x, 1.12, 0.35)), 0.2, 1.0, li, K['orange'])
    sb = build('PV_Stands', mb, 'PV'); fixn(sb, lambda c, p: Vector((0, 0, 1)) if abs(p.z - BZ) < 0.05 else p - c); STATS.pop('PV_Stands', None)
    sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE'
    try: sc.eevee.taa_render_samples = 16
    except Exception: pass
    w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs['Color'].default_value = (0.55, 0.75, 1.0, 1); bg.inputs['Strength'].default_value = 0.7
    sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN')); sc.collection.objects.link(sun); sun.data.energy = 3.2; sun.data.color = (1.0, 0.96, 0.88); sun.data.angle = math.radians(4)
    sd = Vector((0.45, 0.8, 0.4)).normalized(); sun.rotation_euler = (Vector(g2b(tuple(sd))) * -1).to_track_quat('-Z', 'Y').to_euler()
    sc.view_settings.view_transform = 'Standard'
    def shot(name, pos, look, fov=55, w_=1024, h_=474, ortho=None):
        cam = bpy.data.objects.new('C_' + name, bpy.data.cameras.new(name)); sc.collection.objects.link(cam); cam.data.clip_end = 1000
        if ortho: cam.data.type = 'ORTHO'; cam.data.ortho_scale = ortho
        else: cam.data.sensor_fit = 'VERTICAL'; cam.data.angle = math.radians(fov)
        P, L = Vector(g2b(pos)), Vector(g2b(look)); cam.location = P; cam.rotation_euler = (L - P).to_track_quat('-Z', 'Y').to_euler()
        sc.camera = cam; sc.render.resolution_x, sc.render.resolution_y = w_, h_; sc.render.filepath = PV + '/' + name + '.png'
        bpy.ops.render.render(write_still=True); print('DV_SHOT', name)
    for li in (0, 1):
        x = LX[li]
        shot('lane%d-port' % (li + 1), (x + 0.45, 2.05, 2.7), (x, 1.75, BZ), 62, 474, 1024)
        shot('lane%d-land' % (li + 1), (x + 0.45, 2.05, 2.7), (x, 1.75, BZ), 50, 1024, 474)
    shot('wide', (XC + 6, 5.5, 13), (XC, 1.4, -5), 50, 1024, 576)
    shot('top', (XC + 0.01, 80, -8), (XC, 0, -8.01), 0, 1024, 1024, ortho=48)
