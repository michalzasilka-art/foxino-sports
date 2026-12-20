"""Jungle Climb caves with fire (B3): a cave mouth with a campfire, a small alcove with a tiny fire, and the wall tile the
mouth sits in. They fit the v176 deep one-colour walls (climb2_sc_wall.py): #f7dcc0 rock, smooth normals, the same
material flags.

  blender -b --factory-startup -P climb2_cave.py -- <models_out_dir> [<blend_out>]

Axes as the wall tiles: GLB +Y up, the front toward +Z (the climber), the wall plane at z 0, the rock relief behind it.

climb2-cave-tile.glb   SM_ClimbCave_Tile: a 4 x 4 m wall tile (the 33 x 33 welded grid, 2,048 tris, x -2..2, y 0..4) like
                       climb2-wall-s*: its outer 0.31 m is the shared field P, so it seams with every s1..s5 tile. In its
                       middle the rock is flattened to z -0.38 around the mouth, and inside the mouth it drops in a pocket to
                       z -1.75, behind the cave's shell. Place it like a wall tile, but never turned or mirrored, and put
                       climb2-cave-mouth over it (below).
climb2-cave-mouth.glb  SM_ClimbCave_Mouth: the cave's rock shell (an irregular rounded arch lip with a skirt that tucks into
                       the wall, the inside darker toward a warm dim brown at the back, a flat floor), 2.6 m wide, 2.2 m tall,
                       1.55 m deep. ORIGIN = the floor's middle on the wall plane = the tile's (x 0, y 0.75, z 0); the tile
                       is 4 m wide and 4.32 m tall in the game, so scale this by (1, 1.08, 1) about its origin, set at
                       tile height 0.81 m. Children: FireSpot (a ring of stones, logs and glowing coals: the flame goes
                       at its origin), FireLight (an empty 0.35 m above it, for the light / glow), Torch_L and Torch_R
                       (a torch on an iron bracket on each side of the lip), each with an empty TorchFlame_L / _R at
                       its tip.
climb2-cave-alcove.glb SM_ClimbCave_Alcove: a small rock niche (opening 1.1 x 1.05 m, 0.55 m deep) that stands out of any
                       wall tile (its back 2 cm in front of the plane, its skirt tucking 0.45 m back into the relief), so it
                       needs no special tile. ORIGIN = the niche floor's middle on the wall plane. Children FireSpot (a tiny
                       fire), FireLight, Torch_L / Torch_R with TorchFlame_L / _R. It stands 0.6 m out: put it off the
                       routes (the outer columns).

Materials M_ClimbCave_Rock (the shells), M_ClimbCave_Camp (stones, logs, torches) and the tile's M_ClimbCave_Tile: vertex
colour, roughness 0.9, no metal, extras lowpoly true + sculpt true (draw smooth, use the GLB normals). No text.
"""
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "//"
BLEND = argv[1] if len(argv) > 1 else ""
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
TAU = 2 * math.pi


def load_module(fname, extra=None):
    """the props / wall scripts' helpers, without running their main()"""
    src = open(os.path.join(HERE, fname), encoding="utf-8").read().replace("\nmain()", "\n")
    g = {"__name__": "lib_" + fname[:-3], "__file__": os.path.join(HERE, fname)}
    exec(compile(src, fname, "exec"), g)
    return g


PR = load_module("climb2_sc_props.py")
WL = load_module("climb2_sc_wall.py")
Mesh, sc_mat, export, tris, hexc, mix, sstep = PR["Mesh"], PR["sc_mat"], PR["export"], PR["tris"], PR["hexc"], PR["mix"], PR["sstep"]

ROCK = hexc("f7dcc0")
DIM = hexc("b98a64")         # a warm dim brown a little way in
BACK = hexc("7d5540")        # at the back
GLOW = hexc("f0a668")        # the fire's warm light on the rock near it
STONES = [hexc("a39383"), hexc("958878"), hexc("b5a693"), hexc("8c8073")]
BARK, BARK2, CUT = hexc("7a4a2a"), hexc("68401f"), hexc("e3b47e")
COAL, EMBER = hexc("5a2c1c"), hexc("e0662e")
IRON, WOOD, WRAP = hexc("54525a"), hexc("8a5a34"), hexc("b07a45")


# ---------------------------------------------------------------- a cave shell: rings around an arch, swept from the
# skirt that tucks into the wall, over the lip, in along the walls to a domed back
class Shell:
    """the opening's outline: a boxy arch on top (a, b_top), a flat floor at z 0 (b_bot below the centre), wobbling;
    prof: (rr, y) from the skirt's back edge to the back's middle (rr: the outline's scale, y: depth, + into the wall)"""

    def __init__(self, a, b_top, b_bot, prof, nt, seed, wob=0.1, lipw=0.05, noise=0.06, drop=0.7, ex=2.2):
        self.a, self.bt, self.bb, self.prof, self.nt, self.drop = a, b_top, b_bot, prof, nt, drop
        r = random.Random(seed)
        self.ph = [r.uniform(0, TAU) for _ in range(12)]
        self.wob, self.lipw, self.noise = wob, lipw, noise
        self.yc = b_bot
        self.ex = ex

    def m(self, th):
        p = self.ph
        return 1 + self.wob * (0.45 * math.sin(2 * th + p[7]) + 0.35 * math.sin(3 * th + p[0]) + 0.25 * math.sin(5 * th + p[1])
                               + 0.12 * math.sin(8 * th + p[2]))

    def f_bot(self, s):
        return min(1.0, abs(s) / 0.35) ** 0.5

    def outline(self, th, rr):
        """the (x, z) of the outline scaled by rr at angle th (from the bottom's middle, counter-clockwise from the front)"""
        c, s = math.cos(th), math.sin(th)
        ox = self.a * math.copysign(abs(c) ** (2 / self.ex), c) * self.m(th)
        if s >= 0:
            return rr * ox, self.yc + rr * self.bt * s ** (2 / 2.3) * self.m(th + 1.3)
        g = rr / 0.8 if rr < 0.8 else (1.0 if rr <= 1.0 else 1 + self.drop / self.bb * (rr - 1))
        return rr * ox, self.yc - self.bb * self.f_bot(s) * g        # (the floor stays flat out to rr 0.8)

    def point(self, th, k):
        rr, y = self.prof[k]
        x, z = self.outline(th, rr)
        p = self.ph
        if 1.02 < rr < 1.4:                                   # the lip: its front wobbles in and out
            y += self.lipw * (math.sin(4 * th + p[3]) + 0.6 * math.sin(7 * th + p[4]))
        s = math.sin(th)
        floor = s < -0.3 and rr <= 1.0
        amp = 0.0 if floor else self.noise * (1 if rr <= 1.0 else 1.4)
        if rr > 1.15:                                          # the skirt: soft strata bands like the walls'
            y += 0.05 * math.sin(TAU * z / 1.25 + p[8]) * min(1.0, (1.45 - rr) / 0.2 + 0.3)
        if amp and 0 < rr:                                     # soft lumps, out from the cave's axis
            n = (math.sin(3 * th + 1.7 * k + p[5]) * 0.5 + math.sin(6 * th - 0.9 * k + p[6]) * 0.3
                 + math.sin(2 * th + 0.6 * k + p[9]) * 0.4)
            dx, dz = x, z - self.yc
            L = math.hypot(dx, dz) or 1
            x, z = x + amp * n * dx / L, z + amp * n * dz / L
        return Vector((x, y, z))

    def build(self, M, colfn):
        """rings, the last profile point (rr 0) a single vertex: a fan"""
        rings = []
        for k in range(len(self.prof) - 1):
            ring = []
            for i in range(self.nt):
                th = -math.pi / 2 + TAU * i / self.nt
                p = self.point(th, k)
                ring.append(M.v(p.to_tuple(), colfn(p, k, th)))
            rings.append(ring)
        rr, y = self.prof[-1]
        cp = Vector((0.0, y, self.yc * 0.85))
        cv = M.v(cp.to_tuple(), colfn(cp, len(self.prof) - 1, 0.0))
        nt = self.nt
        for a, b in zip(rings, rings[1:]):
            for i in range(nt):
                j = (i + 1) % nt
                M.f([a[i], a[j], b[j], b[i]])
        last = rings[-1]
        for i in range(nt):
            M.f([last[i], last[(i + 1) % nt], cv])
        return rings


def shell_colour(sh, fire, inner_from, deep=1.0, rock=None, warm_in=False):
    """the outside #f7dcc0 (or rock); inside (from profile index inner_from on) darker toward the back; warm near the
    fire. warm_in (the snowy caves): warm brown from just inside the lip, against the cold grey outside"""
    rock = rock or ROCK

    def fn(p, k, th):
        c = rock
        if k >= inner_from:
            t = sstep(sh.prof[inner_from][1], sh.prof[-1][1], p.y) * deep
            if warm_in:
                c = mix(mix(rock, DIM, 0.75), DIM, sstep(0.0, 0.25, t))
                c = mix(c, BACK, sstep(0.3, 1.0, t))
            else:
                c = mix(rock, DIM, sstep(0.0, 0.55, t))
                c = mix(c, BACK, sstep(0.5, 1.0, t))
        elif k == inner_from - 1:                            # the lip's inner edge: a touch darker
            c = mix(rock, DIM, 0.45 if warm_in else 0.12)
        d = (p - fire).length
        g = 0.5 * (1 - sstep(0.2, 1.9, d)) if k >= inner_from - 1 else 0.0
        return mix(c, GLOW, g)
    return fn


# ---------------------------------------------------------------- the camp: stones, logs, coals; torches
def lowball(M, at, r, scale, rng, cfn, us=6, vs=4):
    tmp = bmesh.new()
    bmesh.ops.create_uvsphere(tmp, u_segments=us, v_segments=vs, radius=r)
    rot = rng.uniform(0, TAU)
    ca, sa = math.cos(rot), math.sin(rot)
    vm = {}
    for vt in tmp.verts:
        j = 1 + rng.uniform(-0.12, 0.12)
        x, y, z = vt.co.x * scale[0] * j, vt.co.y * scale[1] * j, vt.co.z * scale[2] * j
        vm[vt] = M.v((at[0] + ca * x - sa * y, at[1] + sa * x + ca * y, at[2] + z), cfn(vt.co.normalized()))
    for fc in tmp.faces:
        M.bm.faces.new([vm[vt] for vt in fc.verts])
    tmp.free()


def cyl(M, p0, p1, r0, r1, side, cap, seg=6, rot=0.0):
    """a hexagonal prism from p0 to p1 (radius r0 .. r1), side colour per vertex, the caps a flat colour"""
    p0, p1 = Vector(p0), Vector(p1)
    ax = (p1 - p0).normalized()
    u = ax.cross(Vector((0, 0, 1)) if abs(ax.z) < 0.9 else Vector((1, 0, 0))).normalized()
    w = ax.cross(u)
    A, B = [], []
    for i in range(seg):
        t = rot + TAU * i / seg
        d = u * math.cos(t) + w * math.sin(t)
        A.append(M.v((p0 + d * r0).to_tuple(), side))
        B.append(M.v((p1 + d * r1).to_tuple(), side))
    for i in range(seg):
        j = (i + 1) % seg
        M.f([A[i], A[j], B[j], B[i]], want=((A[i].co + A[j].co) / 2 - p0 - ax * ((A[i].co + A[j].co) / 2 - p0).dot(ax)).to_tuple())
    if cap:
        M.poly(B, ax.to_tuple(), c=cap)
        M.poly(A, (-ax).to_tuple(), c=cap)


def campfire(M, rng, ring_r=0.3, n_st=8, st_r=0.085, logs=5, log_l=0.5, log_r=0.05):
    """around (0,0,0) on a floor at z 0 (Blender z up): a ring of stones, logs leaning together, glowing coals"""
    for i in range(n_st):
        t = TAU * (i + rng.uniform(-0.15, 0.15)) / n_st
        rr = ring_r * rng.uniform(0.94, 1.06)
        sc = (rng.uniform(1.05, 1.35), rng.uniform(0.85, 1.0), rng.uniform(0.62, 0.8))
        base = rng.choice(STONES)
        lowball(M, (rr * math.cos(t), rr * math.sin(t), st_r * sc[2] * 0.62), st_r, sc, rng,
                lambda n, base=base: mix(base, hexc("6d6358"), 0.35 * max(0.0, -n.z)))
    # coals: a low dome in the middle
    k = 8
    rim = [M.v((0.17 * math.cos(TAU * i / k), 0.17 * math.sin(TAU * i / k), -0.01), COAL) for i in range(k)]
    top = M.v((0.0, 0.0, 0.05), EMBER)
    mid = [M.v((0.1 * math.cos(TAU * (i + 0.5) / k), 0.1 * math.sin(TAU * (i + 0.5) / k), 0.035), mix(COAL, EMBER, 0.6)) for i in range(k)]
    for i in range(k):
        j = (i + 1) % k
        M.f([rim[i], rim[j], mid[i]], want=(0, 0, 1))
        M.f([rim[j], mid[j], mid[i]], want=(0, 0, 1))
        M.f([mid[i], mid[j], top], want=(0, 0, 1))
    # logs: leaning together over the coals (a little teepee), one lying across
    for i in range(logs - 1):
        t = TAU * (i + 0.3 + rng.uniform(-0.08, 0.08)) / (logs - 1)
        b = Vector((0.2 * math.cos(t), 0.2 * math.sin(t), 0.025))
        top_p = Vector((0.03 * math.cos(t), 0.03 * math.sin(t), log_l * 0.62))
        top_p = b + (top_p - b).normalized() * log_l * 0.8
        cyl(M, b, top_p, log_r, log_r * 0.85, rng.choice((BARK, BARK2)), CUT, rot=rng.uniform(0, 1))
    t = rng.uniform(0, TAU)
    d = Vector((math.cos(t), math.sin(t), 0))
    cyl(M, Vector((0, 0, log_r * 0.9)) - d * log_l * 0.55 + Vector((0.0, 0.0, 0.0)), Vector((0, 0, log_r * 0.9)) + d * log_l * 0.55,
        log_r * 1.05, log_r, BARK, CUT, rot=0.4)


def torch(M, base, normal, up_tilt=0.35, L=0.42, s=1.0, lean=None):
    """an iron bracket on the rock at base (its plate 2 cm into it), a wooden torch with a wrapped head; returns the
    tip (for TorchFlame)"""
    n = Vector(normal).normalized()
    up = Vector((0, 0, 1))
    side = n.cross(up).normalized()
    plate_c = Vector(base) - n * 0.02
    # the plate: a little box
    hw, hh, ht = 0.05 * s, 0.09 * s, 0.025 * s
    corners = []
    for dz in (-hh, hh):
        for dx in (-hw, hw):
            for dn in (-ht, ht):
                corners.append(M.v((plate_c + side * dx + up * dz + n * dn).to_tuple(), IRON))
    c = corners
    for f, w in (((0, 1, 3, 2), -side), ((4, 6, 7, 5), side), ((0, 4, 5, 1), -up), ((2, 3, 7, 6), up), ((0, 2, 6, 4), -n), ((1, 5, 7, 3), n)):
        M.f([c[i] for i in f], want=w.to_tuple())
    # the arm out to the ring, the torch through the ring
    ring = Vector(base) + n * 0.13 * s + up * 0.02 * s
    cyl(M, plate_c + n * 0.02, ring, 0.014 * s, 0.014 * s, IRON, IRON, seg=4)
    ln = Vector(lean).normalized() if lean is not None else n
    d = (up * math.cos(up_tilt) + ln * math.sin(up_tilt)).normalized()
    p0 = ring - d * L * 0.45 * s
    p1 = ring + d * L * 0.55 * s
    cyl(M, p0, p1, 0.026 * s, 0.032 * s, WOOD, mix(WOOD, BARK, 0.5), seg=6)
    h1 = p1 + d * 0.12 * s
    cyl(M, p1 - d * 0.01, h1, 0.05 * s, 0.058 * s, WRAP, mix(WRAP, COAL, 0.55), seg=6)
    return h1


def empty(name, loc, parent, size=0.15):
    e = bpy.data.objects.new(name, None)
    e.empty_display_type = 'PLAIN_AXES'
    e.empty_display_size = size
    e.location = loc
    bpy.context.scene.collection.objects.link(e)
    e.parent = parent
    return e


def obj_at(M, name, mat, origin, parent):
    """M's verts are relative to origin: the object sits there (so its node's position is that point)"""
    ob = M.to_object(name, mat, parent=None, weld=True, sharp=50.0)
    ob.location = origin
    ob.parent = parent
    return ob


def flip_if(M, probe_face_pred, want):
    """make the shell's normals face the air: check the faces probe_face_pred picks, flip all if they disagree"""
    M.bm.normal_update()
    sel = [f for f in M.bm.faces if probe_face_pred(f)]
    s = sum(f.normal.dot(Vector(want)) for f in sel)
    if s < 0:
        bmesh.ops.reverse_faces(M.bm, faces=list(M.bm.faces))
    return len(sel), s


# ---------------------------------------------------------------- snow (the snowy world's caves)
ROCK3 = hexc("6f737a")                                      # C3's world-3 rock
SNOWC, SNOWS = hexc("f3f7fb"), hexc("d3deeb")


def snow_on(M, rings, inner, seed):
    """white on the outer rock's up-facing verts (the lip's top, the shelf, the skirt's shoulders), a little patchy"""
    M.bm.normal_update()
    r = random.Random(seed)
    ph = [r.uniform(0, TAU) for _ in range(3)]
    for k, ring in enumerate(rings[:inner]):
        for vt in ring:
            nz = vt.normal.z
            nzz = nz + 0.15 * math.sin(3.1 * vt.co.x + ph[0]) * math.sin(2.3 * vt.co.z + ph[1])
            sn = sstep(0.3, 0.62, nzz)
            if sn > 0:
                M.vcol[vt] = mix(M.vcol[vt], mix(SNOWS, SNOWC, sstep(0.55, 0.85, nz)), sn)


def tube(M, pts, radii, flat, seg=6):
    """a soft snow roll along pts (radius per point, the cross-section flattened by flat), its ends capped"""
    rings = []
    N = len(pts)
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, N - 1)] - pts[max(i - 1, 0)]).normalized()
        upv = Vector((0, 0, 1)) - t * t.z
        if upv.length < 1e-3:
            upv = Vector((0, -1, 0))
        upv.normalize()
        side = t.cross(upv)
        ring = []
        for j in range(seg):
            a = TAU * j / seg
            q = p + side * radii[i] * math.cos(a) + upv * radii[i] * flat * math.sin(a)
            ring.append(M.v(q.to_tuple(), SNOWC if math.sin(a) > -0.2 else SNOWS))
        rings.append((ring, p))
    for (a, pa), (b, pb) in zip(rings, rings[1:]):
        for j in range(seg):
            k = (j + 1) % seg
            m = (a[j].co + a[k].co + b[j].co + b[k].co) / 4
            M.f([a[j], a[k], b[k], b[j]], want=(m - (pa + pb) / 2).to_tuple())
    t0 = (pts[1] - pts[0]).normalized()
    t1 = (pts[-1] - pts[-2]).normalized()
    M.poly(rings[0][0], (-t0).to_tuple())
    M.poly(rings[-1][0], t1.to_tuple())


def snow_caps(sh, roll_k=(2, 3), roll_r=0.15, n_roll=16, drifts=True, drift_k=5, drift_r=0.09, n_drift=5):
    """the SnowCap mesh: a soft roll along the top of the arch's lip, two little drifts on the floor's front edge"""
    S = Mesh()
    a0, a1 = math.radians(22), math.radians(158)
    pts, rad = [], []
    for i in range(n_roll):
        th = a0 + (a1 - a0) * i / (n_roll - 1)
        p = (sh.point(th, roll_k[0]) + sh.point(th, roll_k[1])) / 2 + Vector((0, 0, 0.5 * roll_r))
        tap = sstep(0.0, 0.35, min(th - a0, a1 - th))
        pts.append(p)
        rad.append(roll_r * (0.15 + 0.85 * tap))
    tube(S, pts, rad, 0.7)
    if drifts:
        for lo, hi in ((-65, -25), (-155, -115)):
            pts, rad = [], []
            for i in range(n_drift):
                th = math.radians(lo + (hi - lo) * i / (n_drift - 1))
                pts.append(sh.point(th, drift_k) + Vector((0, 0, 0.005)))
                rad.append(drift_r * (0.2 + 0.8 * math.sin(math.pi * i / (n_drift - 1))))
            tube(S, pts, rad, 0.45)
    return S


# ---------------------------------------------------------------- the pieces
V_F = 0.75                         # the mouth's floor in the cave tile (tile metres from its bottom)
MOUTH = dict(a=1.3, b_top=1.6, b_bot=0.6,
             prof=[(1.45, 0.45), (1.4, 0.2), (1.33, -0.1), (1.22, -0.27), (1.1, -0.3), (1.03, -0.2), (1.0, -0.05),
                   (1.0, 0.45), (0.97, 0.95), (0.85, 1.3), (0.55, 1.5), (0.0, 1.55)],
             inner=6, nt=48, seed=7)
ALCOVE = dict(a=0.55, b_top=0.8, b_bot=0.25,
              prof=[(1.45, 0.45), (1.4, 0.12), (1.32, -0.3), (1.2, -0.52), (1.1, -0.6), (1.03, -0.55), (1.0, -0.42),
                    (0.98, -0.2), (0.9, -0.06), (0.65, -0.02), (0.0, -0.02)],
              inner=6, nt=36, seed=19)


def make_mouth(mat_rock, mat_camp, snow=False):
    P = MOUTH
    sh = Shell(P["a"], P["b_top"], P["b_bot"], P["prof"], 44 if snow else P["nt"], P["seed"], wob=0.1, lipw=0.06, noise=0.08)
    fire = Vector((0.05, 0.35, 0.0))
    M = Mesh()
    rings = sh.build(M, shell_colour(sh, fire + Vector((0, 0, 0.3)), P["inner"], rock=ROCK3 if snow else None, warm_in=snow))
    n, s = flip_if(M, lambda f: f.calc_center_median().z < 0.05 and 0.1 < f.calc_center_median().y < 0.9 and abs(f.calc_center_median().x) < 0.6, (0, 0, 1))
    if snow:
        snow_on(M, rings, P["inner"], 3)
    rock = M.to_object("SM_ClimbCave_Mouth" + ("_Snow" if snow else ""), mat_rock, weld=True, sharp=70.0)
    if snow:
        snow_caps(sh).to_object("SnowCap", mat_rock, parent=rock, weld=True, sharp=70.0)
    rng = random.Random(5)
    C = Mesh()
    campfire(C, rng, n_st=7 if snow else 8)
    fs = obj_at(C, "FireSpot", mat_camp, fire, rock)
    empty("FireLight", fire + Vector((0, 0, 0.35)), rock)
    for nm, side in (("L", -1), ("R", 1)):
        th = math.pi / 2 - side * (math.pi / 2 - math.radians(12)) if side > 0 else math.pi / 2 + (math.pi / 2 - math.radians(12))
        # (the lip's outer face, a little above the middle: the outline point there at rr 1.3, on the lip's front)
        x, z = sh.outline(th, 1.3)
        k = 3
        p = sh.point(th, k)
        q = sh.point(th + 0.04, k)
        r_ = sh.point(th, k + 1)
        nrm = (q - p).cross(r_ - p).normalized()
        if nrm.y > 0:
            nrm = -nrm
        T = Mesh()
        tip = torch(T, (0, 0, 0), nrm, up_tilt=0.3, lean=(0.35 * side, -1.0, 0.0))
        to = obj_at(T, "Torch_" + nm, mat_camp, p, rock)
        empty("TorchFlame_" + nm, tip + Vector((0, 0, 0.05)), to)
    return rock, sh, rings


def make_alcove(mat_rock, mat_camp, snow=False):
    P = ALCOVE
    sh = Shell(P["a"], P["b_top"], P["b_bot"], P["prof"], P["nt"], P["seed"], wob=0.09, lipw=0.04, noise=0.045, drop=0.6)
    fire = Vector((0.0, -0.28, 0.0))
    M = Mesh()
    rings = sh.build(M, shell_colour(sh, fire + Vector((0, 0, 0.18)), P["inner"], deep=0.55, rock=ROCK3 if snow else None, warm_in=snow))
    flip_if(M, lambda f: f.calc_center_median().z < 0.03 and -0.45 < f.calc_center_median().y < -0.1 and abs(f.calc_center_median().x) < 0.3, (0, 0, 1))
    if snow:
        snow_on(M, rings, P["inner"], 4)
    rock = M.to_object("SM_ClimbCave_Alcove" + ("_Snow" if snow else ""), mat_rock, weld=True, sharp=70.0)
    if snow:
        snow_caps(sh, roll_r=0.09, n_roll=12, drift_r=0.05, n_drift=4).to_object("SnowCap", mat_rock, parent=rock, weld=True, sharp=70.0)
    rng = random.Random(9)
    C = Mesh()
    campfire(C, rng, ring_r=0.17, n_st=6, st_r=0.055, logs=4, log_l=0.3, log_r=0.032)
    obj_at(C, "FireSpot", mat_camp, fire, rock)
    empty("FireLight", fire + Vector((0, 0, 0.22)), rock)
    for nm, side in (("L", -1), ("R", 1)):
        th = math.radians(8) if side > 0 else math.pi - math.radians(8)
        p = sh.point(th, 3)
        q = sh.point(th + 0.05, 3)
        r_ = sh.point(th, 4)
        nrm = (q - p).cross(r_ - p).normalized()
        if nrm.y > 0:
            nrm = -nrm
        T = Mesh()
        tip = torch(T, (0, 0, 0), nrm, L=0.32, s=0.8, up_tilt=0.3, lean=(0.35 * side, -1.0, 0.0))
        to = obj_at(T, "Torch_" + nm, mat_camp, p, rock)
        empty("TorchFlame_" + nm, tip + Vector((0, 0, 0.04)), to)
    return rock, sh


# ---------------------------------------------------------------- the cave tile: the wall field with the mouth's pocket
def polar_outline(sh, rr_scale_bottom=0.0, n=720):
    """the outline (rr 1) as a radius by angle about its centre (0, yc): for rr of any point; rr_scale_bottom moves the
    bottom down (the pocket reaches under the floor)"""
    import numpy as np
    pts = []
    for i in range(n):
        th = -math.pi / 2 + TAU * i / n
        x, z = sh.outline(th, 1.0)
        if math.sin(th) < 0:
            z -= rr_scale_bottom * sh.f_bot(math.sin(th))
        pts.append((math.atan2(z - sh.yc, x), math.hypot(x, z - sh.yc)))
    pts.sort()
    A = np.array([p[0] for p in pts])
    R = np.array([p[1] for p in pts])
    A = np.concatenate([A - TAU, A, A + TAU])
    R = np.concatenate([R, R, R])
    return A, R


def make_cave_tile(sh, snow=False):
    import numpy as np
    A0, R0 = polar_outline(sh)
    A1, R1 = polar_outline(sh, rr_scale_bottom=0.32)
    base_field = WL["field"]

    def rr_of(u, v, A, R):
        dz = v - (V_F + sh.yc)
        ang = np.arctan2(dz, u)
        rad = np.hypot(u, dz)
        return rad / np.interp(ang, A, R)

    def cave_field(key, var, u, v):
        d, t, c = base_field("S3", "B", u, v)
        w = WL["mask"](u, v)
        fl = (1 - WL["sstep"](1.45, 1.65, rr_of(u, v, A0, R0))) * WL["sstep"](0.0, 0.35, w)
        d = d * (1 - fl) + (-0.38) * fl
        pk = 1 - WL["sstep"](0.97, 1.1, rr_of(u, v, A1, R1))
        d = d * (1 - pk) + (-1.75) * pk
        return d, t, c * (1 - fl)

    WL["field"] = cave_field
    col0 = WL["colours"]
    if snow:                                   # (the snowy world's tile colours: they match climb2-wall-w3 at the seams)
        WW = load_module("climb2_world_wall.py")
        WL["colours"] = WW["make_colours"]("W3", "A")
        mat = WL["sc_material"]("M_ClimbCave_Tile_Snow")
        mat["worldvc"] = True
    else:
        mat = WL["sc_material"]("M_ClimbCave_Tile")
    ob, nflip, dmin, dmax = WL["build_tile"]("S3", "B", "SM_ClimbCave_Tile" + ("_Snow" if snow else ""), mat)
    WL["field"] = base_field
    WL["colours"] = col0
    return ob, dmin, dmax


def check_pocket(tile, rings, ox, oz):
    """every shell vertex (but the skirt's back two rings, which tuck into the relief) must have the tile at least
    2 cm behind it: no tile showing inside the cave or through the lip"""
    dg = bpy.context.evaluated_depsgraph_get()
    bvh = BVHTree.FromObject(tile, dg)
    bad = {}
    for k, ring in enumerate(rings):
        for vt in ring:
            p = Vector((vt.co.x + ox, vt.co.y + 0.02, vt.co.z + oz))
            hit = bvh.ray_cast(p, Vector((0, -1, 0)), 5.0)
            if hit[0] is not None:
                bad[k] = bad.get(k, 0) + 1
    return bad


def main():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    rep = {}
    mat_rock, mat_camp = sc_mat("M_ClimbCave_Rock"), sc_mat("M_ClimbCave_Camp")
    rock, sh, rings = make_mouth(mat_rock, mat_camp)
    # (rings hold bmesh verts of a freed bmesh: re-sample the positions for the check)
    pos = [[sh.point(-math.pi / 2 + TAU * i / sh.nt, k) for i in range(sh.nt)] for k in range(len(sh.prof) - 1)]
    tile, dmin, dmax = make_cave_tile(sh)

    class _V:
        def __init__(self, p):
            self.co = p
    bad = check_pocket(tile, [[_V(p) for p in r] for r in pos], 0.0, V_F)
    print("CAVE_POCKET violations by ring (0 = the skirt's back edge):", bad)
    fam = lambda r: [r] + [c for c in r.children_recursive]
    for name, objs in (("climb2-cave-mouth.glb", fam(rock)), ("climb2-cave-tile.glb", [tile])):
        export(objs, os.path.join(OUT, name))
        rep[name] = {o.name: tris(o) for o in objs if o.type == 'MESH'}
    for o in fam(rock):                                  # (free the names for the alcove's FireSpot, Torch_L ...)
        o.name = "mouth_" + o.name
    alc, ash = make_alcove(mat_rock, mat_camp)
    bad_names = [o.name for o in fam(alc) if "." in o.name]
    assert not bad_names, bad_names
    export(fam(alc), os.path.join(OUT, "climb2-cave-alcove.glb"))
    rep["climb2-cave-alcove.glb"] = {o.name: tris(o) for o in fam(alc) if o.type == 'MESH'}
    for o in fam(alc):
        o.name = "alcove_" + o.name
    tile.name = "desert_" + tile.name
    srock, ssh, _r = make_mouth(mat_rock, mat_camp, snow=True)
    spos = [[ssh.point(-math.pi / 2 + TAU * i / ssh.nt, k) for i in range(ssh.nt)] for k in range(len(ssh.prof) - 1)]
    stile, sdmin, sdmax = make_cave_tile(ssh, snow=True)
    print("CAVE_POCKET snow violations by ring:", check_pocket(stile, [[_V(p) for p in r] for r in spos], 0.0, V_F))
    for name, objs in (("climb2-cave-mouth-snow.glb", fam(srock)), ("climb2-cave-tile-snow.glb", [stile])):
        export(objs, os.path.join(OUT, name))
        rep[name] = {o.name: tris(o) for o in objs if o.type == 'MESH'}
    for o in fam(srock):
        o.name = "smouth_" + o.name
    salc, _s = make_alcove(mat_rock, mat_camp, snow=True)
    bad_names = [o.name for o in fam(salc) if "." in o.name]
    assert not bad_names, bad_names
    export(fam(salc), os.path.join(OUT, "climb2-cave-alcove-snow.glb"))
    rep["climb2-cave-alcove-snow.glb"] = {o.name: tris(o) for o in fam(salc) if o.type == 'MESH'}
    salc.location = (5, 0, 4)
    srock.location = (-5, 0, 4 + V_F)
    stile.location = (-5, 0, 4)
    for f, d in rep.items():
        d["TOTAL"] = sum(d.values())
        d["bytes"] = os.path.getsize(os.path.join(OUT, f))
    rep["tile_depth"] = (round(dmin, 3), round(dmax, 3))
    alc.location = (5, 0, 0)
    tile.location = (-5, 0, -V_F)
    if BLEND:
        bpy.ops.wm.save_as_mainfile(filepath=BLEND)
    print("CLIMB2_CAVE", rep)


main()
