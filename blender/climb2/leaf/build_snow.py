# build_snow.py - Jungle Climb v177 world 3 "snowy mountain" greenery (B2, 20 Dec 2026) -> climb2-snow-{pines,shrubs}.glb
#   blender -b --factory-startup --threads 4 -P build_snow.py -- --out <dir>
# Brief: night/briefs/CLIMB-JUNGLE-PLAN.md "v177+ FOUR WORLDS" (world 3: darker grey rock, snow on ledge tops and lips, snowy pines) and the lead:
# snowy pines (small, medium), snow-dusted shrubs and dwarf-pine clumps for ledges, a frosted fern. Same rules as the leafy kit (build_leaf.py):
# one mesh + one material per piece, identity transforms, smooth-shaded, colours in COLOR_0, no alpha, <= 600 tris a piece, pivot at the base (ground).
# The snow is painted in: the top of every pine tier, the crown of every lump and the frond tips go white / blue-white.
import bpy, sys, os, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_leaf as L
from build_leaf import MB, Vector as V, dome, tube, frond, blade, mix, UP, DOWN, OUTV, RIGHT, GROUND

PINE_D, PINE, PINE_L = '#1e3d31', '#2d5a44', '#4d7f5f'
SNOW, SNOW_B, FROST = '#f4f8fd', '#c9d8ea', '#dcecf4'
SHRUB_D, SHRUB = '#3a4a37', '#55684c'
BARK, BARK_D = '#6b4f37', '#4a3828'


def tier(mb, cz, R, h, S, rot, r, snow=0.62):
    """one pine tier: a jagged drooping skirt (2S points), a snow-capped cone over it, a dark underside; 6S tris, closed"""
    ring = []
    for k in range(2 * S):
        a = rot + math.pi * k / S; tip = k % 2 == 0; rr = R * (1.0 if tip else 0.7) * r.uniform(0.93, 1.07)
        ring.append(mb.vert((math.cos(a) * rr, math.sin(a) * rr, cz - (0.12 * h if tip else 0.0)), PINE if tip else mix(PINE_L, SNOW_B, 0.45)))
    mid = [mb.vert((math.cos(rot + 2 * math.pi * (j + 0.5) / S) * R * 0.48, math.sin(rot + 2 * math.pi * (j + 0.5) / S) * R * 0.48, cz + h * 0.45),
                   mix(SNOW_B, SNOW, 0.5) if r.random() < snow else mix(PINE_L, SNOW_B, 0.6)) for j in range(S)]
    apex, under = mb.vert((0, 0, cz + h), SNOW), mb.vert((0, 0, cz + 0.12 * h), PINE_D)
    c = Vector((0, 0, cz + 0.35 * h))
    for j in range(S):
        a, b, d = ring[2 * j], ring[2 * j + 1], ring[(2 * j + 2) % (2 * S)]
        m0, m1 = mid[j], mid[(j + 1) % S]
        mb.tri_away(a, b, m0, c); mb.tri_away(b, m1, m0, c); mb.tri_away(b, d, m1, c)
        mb.tri_away(m0, m1, apex, c)
    for k in range(2 * S):
        mb.tri_away(ring[k], ring[(k + 1) % (2 * S)], under, Vector((0, 0, cz + 0.5 * h)))


def pine(mb, base, H, R0, n, S, r, lean=0.0):
    """a snowy pine: a short trunk and n tiers narrowing upward, overlapping (each tier's skirt round the one below's cone)"""
    sub = MB(); sub.moved = 0
    tube(sub, [Vector((0, 0, -0.04)), Vector((0, 0, 0.12 * H + 0.05))], [0.035 * H + 0.02, 0.03 * H + 0.015], 6, [mix(BARK_D, BARK, 0), BARK])
    z, rot = 0.12 * H, r.uniform(0, 1)
    h = (H - z) / (1 + (n - 1) * 0.55)
    for i in range(n):
        t = i / max(1, n - 1); R = R0 * (1 - 0.62 * t) * r.uniform(0.94, 1.06)
        tier(sub, z, R, h * (1 - 0.15 * t), S, rot + i * 0.37, r)
        z += h * 0.55 * (1 - 0.1 * t)
    off = len(mb.v)
    for v, c in zip(sub.v, sub.c):                 # place: lean a little, then move to base
        v2 = Vector((v.x + lean * v.z, v.y, v.z)); mb.v.append(v2 + base); mb.c.append(c)
    mb.f += [(a + off, b + off, c + off) for a, b, c in sub.f]


def p_pine(H, R0, n, S, seed):
    mb = MB(); r = random.Random(seed); pine(mb, Vector((0, -R0 * 0.9, 0)), H, R0, n, S, r); return mb


def snow_ramp(lo, mid):
    """a lump: its colour low -> mid, white snow on the crown (t > ~0.62)"""
    return lambda t: mix(lo, mid, t / 0.55) if t < 0.55 else (mix(mid, SNOW_B, (t - 0.55) / 0.1) if t < 0.65 else mix(SNOW_B, SNOW, (t - 0.65) / 0.35))


def p_dwarf(spots, seed):
    """dwarf-pine clump for a ledge: a few knee-high snowy pines out of a low snow mound"""
    mb = MB(); r = random.Random(seed)
    w = max(abs(x) for x, _, _, _ in spots) + 0.25
    L.dome(mb, Vector((0, -0.3, 0.02)), (w, 0.28, 0.1), 6, snow_ramp(SNOW_B, SNOW), r)
    for (x, y, H, n) in spots:
        pine(mb, Vector((x, -0.3 + y, 0.0)), H, H * 0.42, n, 7, r, lean=r.uniform(-0.08, 0.08))
    return mb


def p_shrub(lumps, twigs, seed):
    """a snow-dusted shrub (pivot at its base): round dark-green lumps with snow on their crowns, a few bare twigs poking out"""
    mb = MB(); r = random.Random(seed); cs = []
    for (cx, cz, rx, rz) in lumps:
        c = Vector((cx, -0.22, cz)); cs.append((c, (rx, 0.2, rz))); dome(mb, c, (rx, 0.2, rz), 8, snow_ramp(SHRUB_D, SHRUB), r)
    for i in range(twigs):
        c, rad = cs[i % len(cs)]; az = r.uniform(-1.2, 1.2) + (0 if i % 2 else math.pi)
        d = Vector((math.cos(az) * 0.8, -0.3, abs(math.sin(az)) * 0.6 + 0.4)).normalized()
        p0 = c + Vector((d.x * rad[0] * 0.5, d.y * rad[1] * 0.5, d.z * rad[2] * 0.5)); p1 = p0 + d * (max(rad) * 0.9); p2 = p1 + (d + Vector((0.3, 0, 0.3))).normalized() * 0.12
        tube(mb, [p0, p1, p2], [0.012, 0.008, 0.0], 3, BARK_D)
    return mb


def p_frost_fern(nfr, Lf, pairs, seed):
    """a frosted fern clump: dark blue-green fronds going white toward the tips, a snow cap on its heart"""
    mb = MB(); r = random.Random(seed)
    dome(mb, Vector((0, -0.07, 0.03)), (0.11, 0.09, 0.07), 5, snow_ramp(PINE_D, PINE), r)
    for i in range(nfr):
        az = math.radians(-115 + 230 * (i + 0.5) / nfr + r.uniform(-7, 7)); el = math.radians(r.uniform(28, 62) if abs(az) < 1.6 else r.uniform(55, 72))
        d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
        frond(mb, Vector((0, -0.07, 0.04)) + d * 0.03, d, Lf * r.uniform(0.8, 1.1), pairs, PINE_D if i % 2 else PINE, FROST if i % 3 else SNOW,
              droop=0.4 if el < 1.0 else 0.25)
    return mb


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    M = L.make_mat('M_SnowPlant')
    G = {
        'pines': [
            ('SM_Snow_Pine_S', lambda: p_pine(1.3, 0.42, 4, 8, 1), 'small snowy pine, 1.3 m tall', GROUND),
            ('SM_Snow_Pine_M', lambda: p_pine(2.3, 0.7, 6, 8, 2), 'medium snowy pine, 2.3 m tall', GROUND),
            ('SM_Snow_DwarfPine_1', lambda: p_dwarf([(-0.22, 0.02, 0.55, 2), (0.05, -0.04, 0.75, 3), (0.3, 0.05, 0.5, 2)], 3), 'dwarf-pine clump for a ledge, about 0.9 m wide', GROUND),
            ('SM_Snow_DwarfPine_2', lambda: p_dwarf([(-0.5, 0.04, 0.5, 2), (-0.22, -0.05, 0.8, 3), (0.08, 0.03, 0.6, 2), (0.34, -0.04, 0.85, 2), (0.6, 0.05, 0.45, 2)], 4),
             'wider dwarf-pine clump for a ledge, about 1.5 m wide', GROUND),
        ],
        'shrubs': [
            ('SM_Snow_Shrub_1', lambda: p_shrub([(0, 0.2, 0.26, 0.2), (-0.24, 0.12, 0.2, 0.15), (0.25, 0.13, 0.19, 0.15)], 4, 5), 'snow-dusted shrub, about 0.8 m', GROUND),
            ('SM_Snow_Shrub_2', lambda: p_shrub([(0, 0.26, 0.3, 0.25), (-0.33, 0.16, 0.24, 0.18), (0.34, 0.17, 0.23, 0.19), (-0.1, 0.44, 0.2, 0.15), (0.15, 0.42, 0.2, 0.15)], 6, 6),
             'bigger snow-dusted shrub, about 1.2 m', GROUND),
            ('SM_Snow_Fern_1', lambda: p_frost_fern(10, 0.7, 7, 7), 'frosted fern clump, about 1.2 m across', GROUND),
        ],
    }
    rep = L.build_groups(G, M, 'climb2-snow')
    L.finish(rep, 'Jungle Climb v177 world 3 (snowy mountain) greenery: climb2-snow-{pines,shrubs}.glb. glTF +Y up, +Z out of the wall, metres; one mesh + '
                  'one material (M_SnowPlant) per piece, identity transforms; smooth-shaded, colours (snow painted in) in COLOR_0, no texture, no alpha; '
                  'material extras lowpoly/canyon/leaf = true. Pivots at the base, on the ground. Bounds in glTF axes.', 'snow.json', 'climb2-snow.blend')


if __name__ == '__main__':
    main()
