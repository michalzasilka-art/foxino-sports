"""blender -b --factory-startup --threads 2 -P hall_kit.py -- <out folder> [board | hall | all]     builds the pieces, writes <group>-full.glb and <group>.json"""
import importlib
import json
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dh_lib import *

A = sys.argv[sys.argv.index('--') + 1:]
OUT, WHAT = A[0], A[1] if len(A) > 1 else 'all'
os.makedirs(OUT, exist_ok=True)
for grp in ('board', 'hall'):
    if WHAT not in ('all', grp) or not os.path.exists(os.path.join(HERE, grp + '.py')):
        continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    col = bpy.context.scene.collection
    M = importlib.import_module(grp)
    obs, info = [], {}
    for name, f in M.PIECES.items():
        g, kw = f()
        o = T.to_object(g, name, col, paint_kw=kw)
        obs.append(o)
        P = [v.co for v in o.data.vertices]
        lo, hi = [min(p[i] for p in P) for i in range(3)], [max(p[i] for p in P) for i in range(3)]
        info[name] = dict(tris=len(o.data.polygons), min=[round(lo[0], 3), round(lo[2], 3), round(-hi[1], 3)], max=[round(hi[0], 3), round(hi[2], 3), round(-lo[1], 3)])      # (three.js axes)
    T.export(obs, os.path.join(OUT, grp + '-full.glb'))
    json.dump(dict(pieces=info, **getattr(M, 'INFO', {})), open(os.path.join(OUT, grp + '.json'), 'w'))
    print('KIT', grp, sum(i['tris'] for i in info.values()), {k: i['tris'] for k, i in info.items()})
