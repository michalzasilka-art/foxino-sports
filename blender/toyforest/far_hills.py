"""Toy Trail: the far forest (Blender B), one mesh for the whole ring round him.

  blender -b --factory-startup --threads 4 -P far_hills.py -- --lib <folder with Blender C's toy_lib.py> --out <folder>   -> far-hills.glb

Three layers in three greens: round hills at 320 m, pointed pines at 250 m, round tree tops at 190 m; their feet fade into the haze #CFEFE6. Drawn like
a piece of the sky: it moves with the camera (origin = the lens), no light, no haze, no depth writing, right after the sky and before all the rest. The
colours are final. The triangles lie in the file from far to near: that is the drawing order, so NEVER run gltfpack over it.
Ahead = the course's +Z. At most 7 degrees over the horizon, so that a phone still shows sky over it.
"""
import math
import os
import random
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(HERE, '..', 'toybeach'))
import far_worlds as FW                                                                # noqa: E402  (reads --lib and --out)
from toy_lib import Geo, export                                                        # noqa: E402


def cutout(az, el, R, foot=-6.0):
    """a flat layer: the outline el over the angles az, its normals all toward him"""
    g = Geo()
    rows = [[g.v(FW.at(a, R, FW.up(R, foot if low else e)), -FW.at(a, 1)) for a, e in zip(az, el)] for low in (True, False)]
    g.strip(rows[0], rows[1], closed=False)
    return g


def hills():
    w = FW.World('forest', '#CFEFE6')
    L = [(-150, 5.6, 34), (-104, 7.0, 30), (-62, 5.8, 26), (-28, 7.2, 24), (4, 5.4, 20), (30, 7.0, 22), (66, 5.9, 26), (106, 7.1, 30), (150, 6.0, 34)]
    w.add(FW.sheet_of(FW.span(-180, 180, 64), 320, FW.bumps(-6, *((a, h + 6, x) for a, h, x in L)), -6, rows=2), '#8CCDBD', '#79BDB8', top=0.50, foot=1.0, el0=-3, el1=5, light='#B9E3B4')
    r = random.Random(3)

    def crowns(w0, w1, us, base, amp, shape):
        E = [-180.0]
        while E[-1] < 180:
            E.append(E[-1] + r.uniform(w0, w1))
        E[-1] = 180.0
        az, el = [], []
        for a, b in zip(E, E[1:]):
            h = amp * r.uniform(0.75, 1.25) * (b - a)
            for u in us:
                az.append(a + (b - a) * u)
                el.append(base((a + b) / 2) + h * shape(u))
        az.append(180.0)
        el.append(base(180))
        return az, el
    B = FW.bumps(-6, *((a, h + 6, x) for a, h, x in ((-160, 2.5, 40), (-96, 3.6, 34), (-44, 2.6, 26), (-8, 3.5, 22), (40, 2.3, 28), (92, 3.4, 34), (155, 2.7, 40))))
    w.add(cutout(*crowns(2.35, 3.9, (0, 0.46, 0.54), B, 0.80, lambda u: 1.0 if u else 0.0), 250), '#5DBB92', '#5DBB92', top=0.34, foot=1.0, el0=-3.4, el1=3.6, light='#8FDB86', sun=0)     # pines
    B2 = FW.bumps(-6, *((a, h + 6, x) for a, h, x in ((-150, 1.7, 40), (-84, 1.2, 34), (-30, 1.8, 26), (14, 1.0, 24), (58, 1.8, 30), (120, 1.4, 40))))
    w.add(cutout(*crowns(6.4, 9.4, (0, 0.08, 0.26, 0.5, 0.74, 0.92), B2, 0.25, lambda u: max(0.0, 1 - (2 * u - 1) ** 2) ** 0.5), 190), '#4FBE6E', '#4FBE6E', top=0.18, foot=1.0, el0=-3.6, el1=1.6, light='#A6E46C', sun=0)    # round tops
    return w.mesh()


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    ob = hills()
    ob.name = ob.data.name = 'FarHills'
    os.makedirs(FW.OUT, exist_ok=True)
    export([ob], os.path.join(FW.OUT, 'far-hills.glb'))
    P = [v.co for v in ob.data.vertices]
    print('HILLS triangles', len(ob.data.polygons), 'highest', round(max(math.degrees(math.atan2(p.z, math.hypot(p.x, p.y))) for p in P), 1), 'degrees', os.path.getsize(os.path.join(FW.OUT, 'far-hills.glb')), 'bytes')
