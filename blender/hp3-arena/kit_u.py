"""ULTRA: the arena's repeating pieces (Blender H, 23 Dec 2026). blender -b --factory-startup -P kit_u.py -- <out folder> [only the names that begin with ..]
-> arena-kit-u-full.glb + arena-kit-u.json. All of today's pieces come along (kit.py builds them again): <name> = the ULTRA model, <name>_M = a middle one, <name>_H = the model of High; _LOD1, _LOD2 as they are.
Places, boxes and points are the ones of models/hp3/arena-kit.json."""
import sys
sys.path.insert(0, __file__.replace('\\', '/').rsplit('/', 1)[0])
ARG = sys.argv[sys.argv.index('--') + 1:]
OUT, ONLY = ARG[0], ARG[1:]
HERE_ = __file__.replace('\\', '/').rsplit('/', 1)[0]
SRC = open(HERE_ + '/kit.py', encoding='utf8').read()
exec(compile(SRC[:SRC.index("json.dump(dict(detail=DETAIL")], 'kit.py', 'exec'), globals())
import ku_stand as KS
import ku_steel as KT
import ku_pipe as KP
import ku_show as KW
from ku_lib import *

HAVE = json.load(open(HERE_ + '/../../sports/snow/models/hp3/arena-kit.json', encoding='utf8'))
for k, v in INFO.items():                                          # the same arena as the one in the game?
    h = HAVE['pieces'][k]
    assert h['tris'] == v['tris'] and [p['s'] for p in h['place']] == [p['s'] for p in v['place']], ('not the arena of the game', k, h['tris'], v['tris'])
BY = {o.name: o for o in OBJ}
DROP = ('fan_', 'crowd_')                                          # (the people are sports/toy/crowd now)
OBJ = [o for o in OBJ if not o.name.startswith(DROP)]
P = {k: dict(v) for k, v in HAVE['pieces'].items() if not k.startswith(DROP)}
FINE, NEW = {}, []


def take(name, objs, steps):
    """objs = the ULTRA model and perhaps a middle one; steps = up to which distance each is shown"""
    o = BY[name]
    o.name = name + '_H'
    for q, n in zip(objs, (name, name + '_M')):
        q.name = n
        OBJ.append(q), NEW.append(q)
    FINE[name] = steps
    P[name] = {**P[name], 'fine': [len(q.data.polygons) for q in objs], 'materials': [m.name for m in objs[0].data.materials]}
    print('ULTRA', name, P[name]['fine'], '<-', P[name]['tris'], 'to', steps, 'm')


want = lambda n: not ONLY or any(n.startswith(k) for k in ONLY)
if want('stand'):
    near = []
    for l in (0, 1):
        g, lp = KS.stand_u(l)
        near.append(piece('tmp', course(g, S), course(lp, S)))
    left = [mirror(o, 'tmp') for o in near]
    take('stand_R', near, [20, 52]), take('stand_L', left, [20, 52])
if want('ring'):
    take('ring', [piece('tmp', *KT.ring_u())], [48])
    take('ring_legs', [piece('tmp', KT.legs_u())], [60])
if want('pipe'):
    take('pipe', [KP.pipe_u(0), KP.pipe_u(1)], [20, 46])
    take('pipe_in', [KP.pipe_in_u()], [60]), take('pipe_out', [KP.pipe_out_u()], [60])
    AM = AMAX
    take('pipe_track_a', [KP.track_u(AM * .97, -7, -AM * .97, 7, .17)[0]], [60]), take('pipe_track_b', [KP.track_u(-AM * .96, -5.5, AM * .90, 6.2, .14)[0]], [60])
if want('mast'):
    take('mast', [piece('tmp', *KW.mast_u(MH, FOOT, TILT))], [48])
if want('stand_end'):
    take('stand_end_a', [piece('tmp', course(KW.stand_end_u(-1)))], [45]), take('stand_end_b', [piece('tmp', course(KW.stand_end_u(1)))], [45])

# ================================================================ out
seats = [[k, round(x, 3), round(a, 3), round(z, 3), 0, 1, 0] for k, x, a, z in KS.places()]
DET = {**HAVE['detail'], 'ultra': {**HAVE['detail']['high'], 'stand': [24, 50, 150], 'mast': [90, 160], 'pipe_in': 110, 'pipe_out': 110, 'ring': 110, 'pipe_track': 70, 'fine': FINE}}
json.dump({**HAVE, 'detail': DET, 'seats': {**HAVE['seats'], 'ultra': seats}, 'pieces': P}, open(OUT + '/arena-kit-u.json', 'w'))
export(OUT + '/arena-kit-u-full.glb', OBJ)
if NEW:
    export(OUT + '/arena-kit-u-new.glb', NEW)                      # (only the new ones, for the checks)
print('OUT', len(OBJ), 'pieces, triangles', sum(len(o.data.polygons) for o in OBJ))
