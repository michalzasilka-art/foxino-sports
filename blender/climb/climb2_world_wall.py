"""Jungle Climb v177 FOUR WORLDS wall tiles (B3): the deep-relief method of the v176 walls (climb2_sc_wall.py, b460fbb:
strata lips every 1.2-1.5 m at shared heights, big calm masses, all the relief at z -0.03..-0.4 behind the hold plane,
the outer 0.31 m of every tile the shared field P), with each world's own rock colour BY VERTEX COLOUR:

  blender -b --factory-startup -P climb2_world_wall.py -- <models_out_dir> [<blend_out>]

climb2-wall-w1.glb   SM_ClimbWall_W1_A..E  NATURE HILL: light grey rock (#cfcac2, a little warmer than the holds), green
                     moss on the faces that look up (the lips' tops, the masses' shoulders)
(world 2 DESERT      the v176 climb2-wall-s1..s5 tiles, flat #f7dcc0, unchanged)
climb2-wall-w3.glb   SM_ClimbWall_W3_A..E  SNOWY: dark grey rock (#6f737a, C3's world-3 rock), white snow caps on every
                     lip and up-facing face, the lips' noses rounded out a little more (a soft snow roll)
climb2-wall-w4.glb   SM_ClimbWall_W4_A..E  ICE: blue-white ice, smoother and calmer (wide flat-ish bands for the frosted
                     answer patches), frozen-waterfall flutes, chunky icicles hanging under the lips (in the heightfield:
                     no extra triangles)
climb2-wall-t12.glb  SM_ClimbWall_T12_A..B  transitions, the TOP tile row of the lower world: below the tile's top strata
climb2-wall-t23.glb  SM_ClimbWall_T23_A..B  lip (~3.2 m up) the lower world, from that lip's nose up the upper world (the
climb2-wall-t34.glb  SM_ClimbWall_T34_A..B  snow starts on that lip; on t34 icicles hang under it)

Every tile: the 33 x 33 welded grid, 2,048 tris, x -2..2, y 0..4, the GLB normals (match to 0.03 deg at the seams), one
material per file M_ClimbWall_<key> (vertex colour, roughness 0.9, extras lowpoly + sculpt + worldvc true: DRAW THE VERTEX
COLOURS). Seams: depth and normals match between ANY two tiles of any world; colours match between tiles of one world, and
a transition tile's bottom edge matches its lower world's tiles, its top edge its upper world's.
"""
import math
import os
import random
import sys

import bpy
import numpy as np

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "//"
BLEND = argv[1] if len(argv) > 1 else ""
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


def load_module(fname):
    src = open(os.path.join(HERE, fname), encoding="utf-8").read().replace("\nmain()", "\n")
    g = {"__name__": "lib_" + fname[:-3], "__file__": os.path.join(HERE, fname)}
    exec(compile(src, fname, "exec"), g)
    return g


WL = load_module("climb2_sc_wall.py")
hexc, sstep, waves, mask, line_v = WL["hexc"], WL["sstep"], WL["waves"], WL["mask"], WL["line_v"]
line_offs0 = WL["line_offs"]
RAMP0 = WL["RAMP"]
RAMPS = {"W4": 0.6}                 # (the ice's own relief right up to the seam band: no calm 1.3 m frame per tile)


def line_offs(key, var, u, w):
    """W4: the lips wander but never step up or down per tile (the steps drew a box on every tile)"""
    if key != "W4":
        return line_offs0(key, var, u, w)
    r = random.Random(WZ[key]["seed"] * 59 + WL["VI"](var) * 137)
    out = []
    for _ in WL["LINES"]:                   # (big uneven sags and humps, a sharper kink here and there: frozen run-off)
        a1, p1, f1 = r.uniform(0.1, 0.17), r.uniform(1.6, 3.2), r.uniform(0, TAU)
        a2, p2, f2 = r.uniform(0.04, 0.08), r.uniform(0.7, 1.2), r.uniform(0, TAU)
        ck, ca = r.uniform(-1.2, 1.2), r.uniform(-0.12, 0.12)
        out.append(w * (a1 * np.sin(TAU * u / p1 + f1) + a2 * np.sin(TAU * u / p2 + f2) + ca * np.exp(-((u - ck) / 0.35) ** 2)))
    return out


WL["line_offs"] = line_offs
LINES, TAU, CELL, R_AO, LO, HI = WL["LINES"], WL["TAU"], WL["CELL"], WL["R_AO"], WL["LO"], WL["HI"]

# ---------------------------------------------------------------- the worlds' tiles
WZ = {   # geometry (as the v176 zones) + which world's colour below / above the top lip, snow lips, ice features
    "W1": dict(seed=61, masses=(2, 3), mass_a=(0.17, 0.21), strata=1.0, cracks=(0, 1), lo=1, hi=1),
    "W3": dict(seed=71, masses=(2, 3), mass_a=(0.17, 0.21), strata=1.05, cracks=(0, 1), lo=3, hi=3, snow=(0, 1, 2)),
    "W4": dict(seed=83, masses=(1, 2), mass_a=(0.08, 0.12), strata=1.0, cracks=(0, 0), lo=4, hi=4, ice=(0, 1, 2), flutes=True),
    "T12": dict(seed=91, masses=(2, 3), mass_a=(0.17, 0.21), strata=1.0, cracks=(0, 1), lo=1, hi=2),
    "T23": dict(seed=97, masses=(2, 3), mass_a=(0.17, 0.21), strata=1.0, cracks=(0, 1), lo=2, hi=3, snow=(2,)),
    "T34": dict(seed=103, masses=(2, 3), mass_a=(0.15, 0.19), strata=1.05, cracks=(0, 0), lo=3, hi=4, snow=(0, 1), ice=(2,)),
}
SETS = [("W1", "ABCDE"), ("W3", "ABCDE"), ("W4", "ABCDE"), ("T12", "AB"), ("T23", "AB"), ("T34", "AB")]
for k, z in WZ.items():
    WL["ZONES"][k] = dict(z, tint=("ffffff", 0.0), bright=0.0)

raw0 = WL["raw"]


def hat(x):
    """a ridge with a shallow trough each side, zero mean across: the ice's flutes add no net height (a net rise
    would be taken back by the tile's lift as a step round the middle: the box)"""
    return np.exp(-x * x) - 0.5 * np.exp(-x * x / 4)


def extras(key, var, u, v, w, d, icem):
    """snow rolls on the lips' noses, frozen flutes, icicles under the lips; only in the tile's middle (w)"""
    z = WZ.get(key)
    if not z:
        return d, icem
    offs = line_offs(key, var, u, w)
    r = random.Random(z["seed"] * 17 + WL["VI"](var) * 409)
    add = np.zeros_like(u)
    for k in z.get("snow", ()):
        s = v - (line_v(k, u) + offs[k])
        add += 0.035 * np.exp(-((s - 0.07) / 0.1) ** 2)              # (a soft roll of snow on the nose's top)
    if z.get("flutes"):
        for _ in range(r.randint(6, 9)):                             # frozen flutes: curving ridges of uneven length,
            cu, wd, a = r.uniform(-1.75, 1.75), r.uniform(0.08, 0.26), r.uniform(0.03, 0.07)   # running over the lips
            v0 = r.uniform(-0.6, 1.8)
            v1 = v0 + r.uniform(1.6, 4.4)
            cv = cu + r.uniform(0.04, 0.12) * np.sin(TAU * v / r.uniform(1.1, 2.6) + r.uniform(0, TAU)) + r.uniform(-0.1, 0.1) * (v - v0)
            wv = wd * (0.7 + 0.5 * sstep(v0, v1, v))                   # (thin at the top, fatter where it pooled)
            add += a * hat((u - cv) / wv) * sstep(v0 - 0.2, v0 + 0.3, v) * (1 - sstep(v1 - 0.3, v1 + 0.2, v))
        for _ in range(r.randint(2, 4)):                             # frozen drips: a thin run ending in a round bead
            cu, v1, L = r.uniform(-1.75, 1.75), r.uniform(0.4, 3.6), r.uniform(0.3, 0.8)
            add += 0.03 * np.exp(-((u - cu) / 0.06) ** 2) * sstep(v1 - 0.05, v1 + 0.1, v) * (1 - sstep(v1 + L - 0.1, v1 + L, v))
            add += 0.06 * np.exp(-(((u - cu) / 0.12) ** 2 + ((v - v1) / 0.11) ** 2))
        if r.random() < 0.6:                                         # a frozen waterfall: one wide, leaning column
            cu, wd = r.uniform(-1.2, 1.2), r.uniform(0.3, 0.55)
            v0, v1 = r.uniform(0.2, 1.0), r.uniform(2.6, 3.9)
            cv = cu + r.uniform(-0.12, 0.12) * (v - 2) + 0.08 * np.sin(TAU * v / 2.3 + r.uniform(0, TAU))
            add += r.uniform(0.06, 0.1) * hat((u - cv) / wd) * sstep(v0, v0 + 0.8, v) * (1 - sstep(v1 - 0.8, v1, v))
    d = d + w * add
    for k in z.get("ice", ()):                                       # icicles: clusters of 1-4 cones under the nose
        lv = line_v(k, u) + offs[k]
        cones = []
        for _ in range(r.randint(1, 3)):
            cc = r.uniform(-1.7, 1.7)
            for _ in range(r.randint(1, 4)):
                cones.append(cc + r.uniform(-0.28, 0.28))
        for ui in cones:
            L, r0 = r.uniform(0.25, 0.9), r.uniform(0.09, 0.2)
            t = (lv - v) / L                                         # 0 at the nose .. 1 at the tip
            rad = r0 * np.clip(1 - t, 0, 1) ** 0.75 + 1e-4
            q = (u - ui) / rad
            inside = (t >= -0.03) & (t <= 1) & (np.abs(q) < 1)
            di = np.where(inside, -0.035 - 0.1 * np.clip(t, 0, 1) - 0.14 * q * q, -9.0)
            d = d + w * (np.maximum(d, di) - d)
            icem = np.maximum(icem, w * inside * (di > d - 1e-6))
    return d, icem


def raw_world(key, var, u, v):
    d, cr = raw0(key, var, u, v)
    if key in WZ:
        d, ice = extras(key, var, u, v, mask(u, v), d, np.zeros_like(u))
        cr = ice                                  # (the crack channel carries the icicles to the colours)
    return d, cr


WL["raw"] = raw_world

# ---------------------------------------------------------------- colour per world
ROCK1, MOSS_D, MOSS_L = hexc("cfcac2"), hexc("5d8732"), hexc("8db54b")
ROCK3, ROCK3D, SNOW, SNOW_S = hexc("6f737a"), hexc("5b5f67"), hexc("f3f7fb"), hexc("d8e2ee")
ICE_D, ICE_M, ICE_T, ICE_AO = hexc("a6c9e8"), hexc("dcedf9"), hexc("f4fafe"), hexc("7eaad3")
ICICLE, ICICLE_TIP = hexc("eef7fd"), hexc("bfe0f5")
DESERT = hexc("f7dcc0")
W_MOSS = WL["wave_set"](13, 6, 3, 0.25)
W_SNOW = WL["wave_set"](29, 8, 4, 0.5)


def mixa(a, b, t):
    t = np.clip(t, 0, 1)[..., None]
    return a * (1 - t) + b * t


def terms(D):
    E = R_AO + 1
    n = D.shape[0] - 2 * E
    core = D[E:E + n, E:E + n]
    ao = np.zeros((n, n))
    for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)]:
        best = np.zeros((n, n))
        L = math.hypot(dx, dy) * CELL
        for k in range(1, R_AO + 1):
            sh = D[E + k * dy:E + k * dy + n, E + k * dx:E + k * dx + n]
            best = np.maximum(best, (sh - core) / (k * L))
        ao += np.arctan(best) / (math.pi / 2)
    ao /= 8
    dv = (D[E + 1:E + 1 + n, E:E + n] - D[E - 1:E - 1 + n, E:E + n]) / (2 * CELL)
    up = np.clip(-dv, -1.5, 1.5)
    out = (core - LO) / (HI - LO)
    return core, ao, up, out


def palette(world, core, ao, up, out, uu, vv, ice=None):
    n = core.shape[0]
    rec = np.clip(1.6 * (ao - 0.03), 0, 1)                           # (AO only in the real recesses)
    if world == 2:
        return np.broadcast_to(DESERT, (n, n, 3)).copy()
    if world == 1:
        C = mixa(np.broadcast_to(ROCK1, (n, n, 3)), ROCK1 * 0.8, rec + 0.15 * (1 - out))
        mn = waves(W_MOSS, uu, vv)
        m = sstep(0.12, 0.45, up + 0.35 * mn) * (0.8 + 0.2 * np.tanh(3 * mn))
        moss = mixa(np.broadcast_to(MOSS_D, (n, n, 3)), MOSS_L, sstep(0.3, 1.0, up))
        return mixa(C, moss, m * 0.95)
    if world == 3:
        C = mixa(np.broadcast_to(ROCK3, (n, n, 3)), ROCK3D, rec + 0.2 * (1 - out))
        sn = sstep(0.25, 0.55, up + 0.3 * waves(W_SNOW, uu, vv))
        snow = mixa(np.broadcast_to(SNOW_S, (n, n, 3)), SNOW, sstep(0.45, 0.9, up))
        return mixa(C, snow, sn)
    C = mixa(np.broadcast_to(ICE_D, (n, n, 3)), ICE_M, sstep(0.05, 0.6, out))
    C = mixa(C, ICE_T, sstep(0.45, 1.0, up) * 0.55 + 0.3 * sstep(0.8, 1.0, out))
    C = mixa(C, ICE_AO, rec * 0.8)
    if ice is not None:
        C = mixa(C, mixa(np.broadcast_to(ICICLE, (n, n, 3)), ICICLE_TIP, 1 - sstep(-0.25, -0.12, core)), sstep(0.2, 0.6, ice))
    return C


def make_colours(key, var):
    z = WZ[key]

    def fn(_key, D, TONE, CR, uu, vv):
        core, ao, up, out = terms(D)
        E = R_AO + 1
        n = core.shape[0]
        ice = CR[E:E + n, E:E + n]
        lo = palette(z["lo"], core, ao, up, out, uu, vv, ice if z["lo"] == 4 else None)
        if z["hi"] == z["lo"]:
            return np.clip(lo, 0, 1)
        hi = palette(z["hi"], core, ao, up, out, uu, vv, ice if z["hi"] == 4 else None)
        lv = line_v(2, uu) + line_offs(key, var, uu, mask(uu, vv))[2]
        sw = sstep(lv - 0.06, lv + 0.0, vv)                          # (the upper world from the top lip's nose up)
        return np.clip(mixa(lo, hi, sw), 0, 1)
    return fn


def material(key):
    m = WL["sc_material"](f"M_ClimbWall_{key}")
    m["worldvc"] = True
    return m


def main():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    rep = {}
    for si, (key, vars_) in enumerate(SETS):
        mat = material(key)
        objs, rng = [], []
        WL["RAMP"] = RAMPS.get(key, RAMP0)
        for var in vars_:
            WL["colours"] = make_colours(key, var)
            ob, nflip, dmin, dmax = WL["build_tile"](key, var, f"SM_ClimbWall_{key}_{var}", mat)
            objs.append(ob)
            rng.append((round(dmin, 3), round(dmax, 3)))
        bpy.ops.object.select_all(action='DESELECT')
        for o in objs:
            o.select_set(True)
        f = f"climb2-wall-{key.lower()}.glb"
        path = os.path.join(OUT, f)
        bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_yup=True,
                                  export_apply=True, export_materials='EXPORT', export_extras=True, export_cameras=False,
                                  export_lights=False, export_vertex_color='MATERIAL', export_normals=True)
        rep[f] = {"tris_per_tile": len(objs[0].data.polygons), "bytes": os.path.getsize(path), "depth": rng}
        for i, o in enumerate(objs):
            o.location = (i * 4.4, 0, si * 4.4)
    if BLEND:
        bpy.ops.wm.save_as_mainfile(filepath=BLEND)
    print("CLIMB2_WORLD_WALL", rep)


if __name__ != "lib_climb2_world_wall":
    main()
