"""numbers -> GLB.   blender -b --factory-startup -P tn_build.py -- <out folder>     arena-full.glb + arena.json, racket-full.glb + racket.json (then tn_pack.cjs)"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
from tn_lib import *
import tn_arena as TA
import tn_props as TP
import tn_hand as TH

OUT = sys.argv[sys.argv.index('--') + 1]
r2 = lambda v: [round(x, 3) for x in v]


def put(name, bags, info, **more):
    """bags = near, light version; info gets triangles and box (game axes)"""
    for i, b in enumerate(bags):
        to_object(b, name + ('_LOD%d' % i if i else ''))
    V = bags[0].V
    lo, hi = [min(v[k] for v in V) for k in range(3)], [max(v[k] for v in V) for k in range(3)]
    info[name] = dict(tris=[len(b.F) for b in bags], box=[r2((lo[0], lo[2], -hi[1])), r2((hi[0], hi[2], -lo[1]))], **more)


clear()
I = {}
P = [TA.pieces(l) for l in (0, 1)]
for k in P[0]:
    put(k, [P[0][k], P[1][k]], I)
put('Net', [TP.net(0), TP.net(1)], I)
put('NetTape', [TP.net_tape(0), TP.net_tape(1)], I)
export(os.path.join(OUT, 'arena-full.glb'))
json.dump(I, open(os.path.join(OUT, 'arena.json'), 'w'))
json.dump(TA.seats(), open(os.path.join(OUT, 'seats.json'), 'w'))

clear()
I = {}
put('Racket', [TH.racket(0), TH.racket(1)], I, strings=[0, TH.RK['C'], 0], colours='M_ToyShiny_A and M_ToyShiny_B: change .color')
put('Ball', [TH.tball(0), TH.tball(1)], I)
export(os.path.join(OUT, 'racket-full.glb'))
json.dump(I, open(os.path.join(OUT, 'racket.json'), 'w'))
print('BUILT', OUT)
