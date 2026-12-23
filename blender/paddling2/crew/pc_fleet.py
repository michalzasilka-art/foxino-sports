"""Pictures of the whole fleet from the game's lens: python pc_fleet.py <fleet.json> <out.png> [height]   (VIEW = names of VIEWS, comma between)"""
import json, os, sys
sys.dont_write_bytecode = True; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from pc_lib import *
import pc_look as K
VIEWS = dict(race=((0, 2.75, -6.6), (0, 1.0, 3.), 72, .5625), wide=((0, 2.5, -6.9), (0, .9, 3.), 51, 1.78), menu=((1.3, 1.7, 9.6), (0, .95, 0), 45, 1.), duel=((2.1, 1.5, -2.6), (4.2, .8, 1.2), 55, 1.), drum=((.0, 1.75, .2), (0, 1.35, 3.2), 45, 1.), side=((-1.9, 1.3, -3.4), (-4.2, .75, .6), 50, 1.), bows=((-5.5, 1.6, 7.5), (-6.4, .9, .5), 50, 1.3), far=((0, 3.4, -24.), (0, .8, 0), 30, 2.))
it = [tuple(np.array(d[k]).reshape(-1, 3) for k in 'vnfc') for d in json.load(open(sys.argv[1]))]; H = int(sys.argv[3]) if len(sys.argv) > 3 else 700
for v in (os.environ.get('VIEW') or 'race').split(','): e, l, f, a = VIEWS[v]; K.png(sys.argv[2].replace('.png', f'-{v}.png'), K.render(it, e, l, f, int(H * a), H, ss=2, shadow=False)); print(v, flush=True)
