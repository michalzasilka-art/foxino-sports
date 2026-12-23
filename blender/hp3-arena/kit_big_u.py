"""ULTRA: the big air and the finish (Blender H, 23 Dec 2026). blender -b --factory-startup -P kit_big_u.py -- <out folder> [only the names that begin with ..]
-> arena-big-u-full.glb + arena-big-u.json; <name> = the ULTRA model, _M = a middle one, _H = the model of High, _LOD1 as today (see kit_u.py)."""
import sys
sys.path.insert(0, __file__.replace('\\', '/').rsplit('/', 1)[0])
ARG = sys.argv[sys.argv.index('--') + 1:]
OUT, ONLY = ARG[0], ARG[1:]
HERE_ = __file__.replace('\\', '/').rsplit('/', 1)[0]
SRC_ = open(HERE_ + '/kit_big.py', encoding='utf8').read()
exec(compile(SRC_[:SRC_.index("json.dump(dict(detail=DETAIL")], 'kit_big.py', 'exec'), globals())
import ku_stand as KS
import ku_steel as KT
from ku_lib import *

HAVE = json.load(open(HERE_ + '/../../sports/snow/models/hp3/arena-big.json', encoding='utf8'))
for k, v in INFO.items():
    h = HAVE['pieces'][k]
    assert h['tris'] == v['tris'] and [p['s'] for p in h.get('place', [])] == [p['s'] for p in v.get('place', [])], ('not the arena of the game', k, h['tris'], v['tris'])
KU = open(HERE_ + '/kit_u.py', encoding='utf8').read()            # take(), want(): the same as for the first kit
DROP = ('fan_', 'levelcrowd_')
exec(KU[KU.index("BY = {o.name"):KU.index("DROP = (")] + KU[KU.index("OBJ = [o for o"):KU.index("if want('stand'):")], globals())
if want('level'):
    near = []
    for l in (0, 1):
        g, lp = KS.stand_u(l)
        near.append(piece('tmp', course(g), course(lp)))
    left = [mirror(o, 'tmp') for o in near]
    take('level_R', near, [20, 52]), take('level_L', left, [20, 52])
if want('gate'):
    take('gate', [piece('tmp', *KT.gate_u(frame_at(GS), CO.y(GS), GS, CO.ground))], [70])

# ================================================================ out
DET = {**HAVE['detail'], 'ultra': {'gate': 90, 'scaffold': 130, 'crowd-bridge': 90, 'finish': 100, 'fine': FINE}}
json.dump({**HAVE, 'detail': DET, 'pieces': P}, open(OUT + '/arena-big-u.json', 'w'))
export(OUT + '/arena-big-u-full.glb', OBJ)
if NEW:
    export(OUT + '/arena-big-u-new.glb', NEW)
print('OUT', len(OBJ), 'pieces, triangles', sum(len(o.data.polygons) for o in OBJ))
