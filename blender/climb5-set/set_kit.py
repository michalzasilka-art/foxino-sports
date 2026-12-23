"""blender -b --factory-startup --threads 2 -P set_kit.py -- <out folder> gear|board|camp|summit      builds one group: <group>-full.glb and <group>.json (sizes in the file's axes, empties as points)"""
import importlib
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from set_lib import *

A = sys.argv[sys.argv.index('--') + 1:]
OUT = A[0]
os.makedirs(OUT, exist_ok=True)
MATS = {k: dict(double=k in ('M_ToyLeaf', 'M_ToyFlag')) for k in ('M_Toy', 'M_ToyShiny', 'M_ToyFace', 'M_ToyGlow', 'M_ToyLeaf', 'M_ToyFar', 'M_ToySnow', 'M_ToyStone', 'M_ToyGrass', 'M_ToyFlag', 'M_ToyHalo')}
for grp in A[1:]:
    t, M, info = time.time(), importlib.import_module(grp.split('-')[0]), {}
    M.LOW = '-' in grp                                              # summit-low = the same places and names with fewer triangles, for quality Low
    W = getattr(M, 'WORLD', False)
    N, E = M.build(lambda name, g, at=None, **kw: node(name, g, at, W, info, **kw))
    for n in N:                                                     # (the count says what is in the file)
        if n.get('mesh') and n['name'] in info:
            info[n['name']]['tris'] = sum(len(m[1][3]) for m in n['mesh'])
    s = -1 if W else 1
    pts = {k: [round(s * p[0], 4), round(p[2], 4), round(-s * p[1], 4)] for k, p in E.items()}
    N += [dict(name=k, at=p) for k, p in pts.items()]
    used = {m for n in N if n.get('mesh') for m, _ in n['mesh']}
    write_glb(os.path.join(OUT, grp + '-full.glb'), N, {k: v for k, v in MATS.items() if k in used})
    json.dump(dict(pieces=info, points=pts, **getattr(M, 'INFO', {})), open(os.path.join(OUT, grp + '.json'), 'w'))
    print('KIT', grp, sum(i['tris'] for i in info.values()), {k: i['tris'] for k, i in info.items() if 'reak' not in k}, 'seconds', round(time.time() - t, 1))
