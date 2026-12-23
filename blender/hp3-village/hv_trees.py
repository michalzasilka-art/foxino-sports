"""only the spruces, to look at them:  blender -b --factory-startup -P hv_trees.py -- OUT.npz"""
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hv_lib as H, hv_bake
from hv_lib import Kit, place
kit = Kit()
kit.geo(H.grid([[H.V3((x, y, .15 * H.noise(x, y, 3, 1))) for x in range(-20, 21)] for y in range(-6, 30)]).look("snow", ao=0, h=.7), "ground")
for i, (h, r, t, m) in enumerate(((10, 2.5, 7, 8), (7, 1.9, 6, 8), (4, 1.25, 5, 7), (10, 2.3, 7, 8))):
    g = H.spruce(h, r, t, m, i + 1); print("SPRUCE", h, len(g.F))
    kit.geo(g, "spruce", M=place((-7 + i * 4.4, 0, 0)), reach=.8)
for i in range(6):
    g = H.far_spruce(9, 2.1, i); print("FAR", len(g.F))
    kit.geo(g, "treefar", M=place((-10 + i * 4, 14, 0)))
kit.light((-4.8, -3.4, 2.6), power=9, R=11)
hv_bake.save(kit, sys.argv[sys.argv.index("--") + 1])
