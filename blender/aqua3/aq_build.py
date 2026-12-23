"""AQUA ISLANDS 3: builds every new piece with its light versions and the places.
  blender -b --factory-startup --threads 4 -P aq_build.py -- --out OUT [--only Wave]   -> OUT/aqua3-full.glb, OUT/aqua3.json     then: node aq_pack.cjs OUT <gltfpack folder> <sports/snow/models/aqua>"""
import os
import sys
import time

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
argv = sys.argv[sys.argv.index('--') + 1:]
arg = lambda k, d=None: argv[argv.index('--' + k) + 1] if '--' + k in argv else d
import bpy
from aq_lib import *

PIECES = {}   # name: (function, how many versions, paint, places [{u, r, y, turn}], more)
EXTRA = {}
for m in ('aq_wave', 'aq_falls', 'aq_banks'):
    if os.path.exists(os.path.join(HERE, m + '.py')):
        mod = __import__(m)
        PIECES.update(mod.PIECES)
        EXTRA['people'] = getattr(mod, 'PEOPLE', EXTRA.get('people', []))


W = json.load(open(os.path.join(HERE, 'shore.json')))
EXTRA['river'] = {k: W[k] for k in ('L', 'R', 'reach')}
EXTRA['tunnel'] = [92.0, 129.0]


def main():
    out = arg('out')
    os.makedirs(out, exist_ok=True)
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    col = bpy.context.scene.collection
    only = [k for k in arg('only', '').split(',') if k]
    objs, info = [], {}
    for name, (fn, versions, paint, places, *more) in PIECES.items():
        if only and name not in only:
            continue
        t0, t = time.time(), []
        for l in range(versions):
            Q.l = l
            ob = T.to_object(fn(), name + ('', '_LOD1', '_LOD2')[l], col, paint)
            objs.append(ob)
            t.append(T.tris(ob))
        Q.l = 0
        B = [v.co for v in bpy.data.objects[name].data.vertices]
        g = lambda p: [round(p[0], 2), round(p[2], 2), round(-p[1], 2)]
        lo, hi = g([min(b[k] for b in B) for k in range(3)]), g([max(b[k] for b in B) for k in range(3)])
        info[name] = dict(tris=t, min=[lo[0], lo[1], hi[2]], max=[hi[0], hi[1], lo[2]], places=[{k: round(v, 3) for k, v in p.items()} for p in places], **(more[0] if more else {}))
        print('BUILT', name, t, info[name]['min'], info[name]['max'], round(time.time() - t0, 1), 's', flush=True)
    T.export(objs, os.path.join(out, 'aqua3-full.glb'))
    json.dump(dict(note='Aqua Islands 3, new pieces (Blender B, blender/aqua3). A piece stands on the river: u = metres along the lap, r = metres to his right, y = height, turn = extra rotation.y; local +z = along the river, +x = his left. detail: from which distance _LOD1 / _LOD2 (on Low: detailLow, or 0.6 x detail)',
                   detail=[30, 70], pieces=info, **EXTRA), open(os.path.join(out, 'aqua3.json'), 'w'))
    print('TOTAL', len(objs), 'objects', sum(sum(v['tris']) for v in info.values()), 'triangles')


main()
