"""numbers -> GLB.   blender -b --factory-startup -P tn_build.py -- <out folder>     arena-full.glb + arena.json, racket-full.glb + racket.json (then tn_pack.cjs)"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
from tn_lib import *
import tn_arena as TA
import tn_props as TP
import tn_hand as TH
import tn_round as TR

OUT = sys.argv[sys.argv.index('--') + 1]
r2 = lambda v: [round(x, 3) for x in v]


def put(name, bags, info, uv=None, **more):
    """bags = near, light version; info gets triangles and box (game axes)"""
    for i, b in enumerate(bags):
        to_object(b, name + ('_LOD%d' % i if i else ''), uv=uv)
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
two = lambda f, *q, keep='G', k=1.0: [Bag().add(f(*q, l=l), Matrix.Scale(k, 4)).one(keep) for l in (0, 1)]
for n, p in (('Trees', 'C'), ('Trees_L', 'L'), ('Trees_R', 'R')):
    put(n, [TR.trees(l, p).one() for l in (0, 1)], I)
put('Hills', two(TR.hills), I)
put('Flood', two(TR.flood), I)
put('Poles', two(TR.poles), I)
for n, c in (('Violet', ('vio', 'lilac')), ('Orange', ('orange', 'orange_l')), ('Turquoise', ('teal', 'sky'))):
    put('Flag_' + n, two(TR.cloth, *c, keep='F'), I)
put('Board', two(TR.board), I)
P_, uv = TR.screen_quad()
put('Screen', [Bag().quad(P_, 'white', -Y)], I, uv=uv)
put('Chair', two(TP.chair, k=.78), I, seat=[0, round(.78 * 2.06, 2), 0])
put('Bench', two(TR.seat_group), I)
put('BallBasket', two(TP.basket, k=.86), I)
put('Tree', two(TP.tree, k=.76), I)
for n, p in (('Garland', 'far'), ('Garland_L', 'L'), ('Garland_R', 'R')):
    put(n, [TR.garland_ring(l, p).one() for l in (0, 1)], I)
put('Snow', two(TR.snow_all, keep='W'), I)
put('Snowman', two(TR.snowman), I)
put('Gift', two(TP.gift), I)
export(os.path.join(OUT, 'arena-full.glb'))
W_ = TR.places()
flags = [(q[0], q[1], q[2] + TR.POLE - .52, 0, q[4]) for q in W_.pop('Pennant')]
at = lambda q: [round(q[0], 2), round(q[2], 2), round(-q[1], 2), round(q[3], 2)]
PL = {k: [at(q) for q in v] for k, v in W_.items()}
PL['Screen'] = PL['Board']
for q in flags:
    PL.setdefault('Flag_' + q[4], []).append(at(q))
json.dump(PL, open(os.path.join(OUT, 'places.json'), 'w'))
json.dump(I, open(os.path.join(OUT, 'arena.json'), 'w'))
json.dump(TA.seats(), open(os.path.join(OUT, 'seats.json'), 'w'))

clear()
I = {}
put('Racket', [TH.racket(0), TH.racket(1)], I, strings=[0, TH.RK['C'], 0], colours='M_ToyShiny_A and M_ToyShiny_B: change .color')
put('Ball', [TH.tball(0), TH.tball(1)], I)
put('Cup', [TH.cup(0).one('L'), TH.cup(1).one('L')], I)
export(os.path.join(OUT, 'racket-full.glb'))
json.dump(I, open(os.path.join(OUT, 'racket.json'), 'w'))
print('BUILT', OUT)
