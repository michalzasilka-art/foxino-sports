"""layouts.py: where the set pieces of lane B stand. Writes layout-start.json and layout-finish.json and checks every piece against the course.
  python layouts.py <folder with mtb_course.py and COURSE.json> <kit.json> <out folder>          (no bpy needed)
An entry: piece, s, d, up (metres over "base": ground = the ground there, ride = the ridden line at the same s, so for d 0; the terraces hang on that one),
  turn (radians, added to Course.turn(s, d), so 0 = the front looks at the trail), scale; "face" says the same in words:
  rider = the front looks at the rider who comes, ahead = it looks along the trail with him, trail = it looks at the trail.
In the game: rotation.y = T.heading(s) + (d >= 0 ? PI / 2 : -PI / 2) + turn, like mtb_course.py.   s of the finish pieces counts from finish.s, of the ramp from its foot."""
import json, math, os, sys
sys.dont_write_bytecode = True
SRC, KIT, OUT = sys.argv[1:4]
sys.path.insert(0, SRC)
from mtb_course import Course                                  # noqa: E402
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import start_rock                                              # noqa: E402

C = Course(os.path.join(SRC, 'COURSE.json'))
K = json.load(open(KIT))
PLANTS = dict(forest_pine_01=(0.3, 1.5, 1.8, 6.1), forest_tree_round_01=(0.3, 1.55, 1.7, 4.2), forest_boulder_01=(1.5, 1.7), forest_boulder_02=(1.4, 1.8), forest_boulder_03=(1.5, 1.4), forest_bush_01=(0.9, 0.95), forest_fern_01=(0.55, 0.55), forest_flowers_01=(0.5, 0.7))      # radius, height; trees: trunk, crown, from, top
K.setdefault('forest_hut_01', dict(size=dict(x=[-2.3, 2.3], y=[0, 4.28], z=[-2.17, 2.17])))     # Blender C's hut (forest-kit.glb)
F, RAMP = C.C['finish']['s'], C.C['jumps'][-1]['foot'] + 8


def it(piece, s, d, face='trail', add=0, scale=1.0, up=0.0, base='ground'):
    """add: degrees more, seen from above against the clock"""
    r = 1 if d >= 0 else -1
    t = {'trail': 0.0, 'rider': math.pi / 2 * r, 'ahead': -math.pi / 2 * r}[face] + math.radians(add)
    return dict(piece=piece, s=round(s, 2), d=round(d, 2), up=round(up, 3), base=base, turn=round(t, 4), scale=scale, face=face)


def lawn(piece, s, d, add=0, scale=1.0):
    """on a terrace of the start rock"""
    h = start_rock.level_at(s, d, 0.15)
    if h is None:
        raise SystemExit('LAYOUT %s at s %s d %s stands on no terrace' % (piece, s, d))
    return it(piece, s, d, 'trail', add, scale, max(h, start_rock.ground(s, d)) - start_rock.ride(s) - 0.03, 'ride')


START = [
    it('start_rock', start_rock.MID, 0, 'rider', base='ride'),
    *(it(p, 3, 0, 'rider', up=start_rock.level_at(3, 3.9) - start_rock.ride(3), base='ride') for p in ('start_gate', 'StartPlate')),      # on the top terraces, 3 m ahead: so a phone shows START while he waits
    it('forest_hut_01', -25, -2.6, 'ahead', scale=1.25),
    it('firewood', -23.6, 3.6, 'ahead', add=-14),
    it('lantern', -21.4, 1.0, 'ahead'),
    it('chop_block', -16.2, 5.3, 'ahead', add=-20),
    it('bench', -17.0, -5.6, 'trail', add=-24),
    it('bike_rack', -11.0, 5.6, 'trail', add=16),
    it('lantern', -12.6, -5.0, 'trail'),
    it('bunting', -19.4, 0.6, 'ahead'),
    # -- what grows and lies on the terraces, left then right (Blender C's plants, Blender D's boulders)
    lawn('forest_boulder_01', 0.6, -6.6, 30, 0.55), lawn('forest_bush_01', 2.9, -7, 60, 0.95), lawn('forest_flowers_01', 4, -5.3, 0, 1.1), lawn('forest_boulder_02', 7.2, -5.6, 80, 0.55),
    lawn('forest_fern_01', 8.5, -4.5, 20, 1.1), lawn('forest_pine_01', 7.9, -9.4, 0, 1.25), lawn('forest_flowers_01', 8.6, -7.2, 40, 1.15), lawn('forest_boulder_03', 11.3, -5.3, 10, 0.5),
    lawn('forest_tree_round_01', 11.9, -8.9, 40, 1.2), lawn('forest_flowers_01', 12.7, -11.2, 50, 1.2), lawn('forest_fern_01', 12.8, -4.6, 0, 1.1), lawn('forest_bush_01', 15.5, -5.1, 0, 1),
    lawn('forest_boulder_01', 15.9, -7.6, 200, 0.55), lawn('forest_pine_01', 16.5, -10.2, 90, 1.35), lawn('forest_boulder_02', 20.2, -5.6, 140, 0.68), lawn('forest_tree_round_01', 21.4, -10.2, 0, 1.25),
    lawn('forest_fern_01', 18.9, -4.85, 0, 1.2), lawn('forest_flowers_01', 23.4, -7.2, 30, 1.2), lawn('forest_bush_01', 20.4, -7.9, 0, 1.05), lawn('forest_bush_01', 1, 7.3, 0, 1),
    lawn('forest_fern_01', 4.6, 5.6, 0, 1.1), lawn('forest_boulder_01', 8.1, 5.9, 300, 0.6), lawn('forest_tree_round_01', 8.9, 9.6, 70, 1.25), lawn('forest_flowers_01', 10, 4.9, 10, 1.15),
    lawn('forest_boulder_02', 13.3, 5.5, 220, 0.52), lawn('forest_pine_01', 14, 9.2, 20, 1.3), lawn('forest_bush_01', 13.8, 11.8, 0, 1.1), lawn('forest_fern_01', 15.2, 5, 40, 1.15),
    lawn('forest_flowers_01', 15.3, 7, 0, 1.15), lawn('forest_boulder_03', 19.1, 6, 100, 0.64), lawn('forest_pine_01', 21.2, 10.2, 60, 1.3), lawn('forest_flowers_01', 21.6, 4.8, 0, 1.2),
    lawn('forest_bush_01', 23.4, 7.6, 80, 1.05),
]
FINISH = [
    it('big_ramp', RAMP, 0, 'rider'),
    it('finish_gate', F, 0, 'rider'), it('FinishPlate', F, 0, 'rider'),
    *(it(p, F + s, d, 'trail', add=a) for s, d, a, w in ((-7.0, -9.2, 10, 'a'), (-7.0, 9.2, -10, 'b'), (9.5, -9.2, 10, 'b'), (9.5, 9.2, -10, 'a')) for p in ('log_stand', 'log_stand_fans_' + w)),
    *(it('bunting', F + s, d, 'trail') for s in (19.2, 26.1) for d in (-6.6, 6.6)),
    it('lantern', F + 14.0, -6.9, 'trail'), it('lantern', F + 14.0, 6.9, 'trail'),
    it('bench', F + 22.0, -8.8, 'trail'), it('bike_rack', F + 22.0, 8.8, 'trail'),
    it('bunting', C.C['finish']['podium'] + 4.6, 0, 'rider', scale=1.6),      # behind the podium
]
GATES = {'start_gate': ((3.9, 0.58),), 'finish_gate': ((5.12, 1.85),), 'bunting': ((3.08, 0.14),)}     # of a gate only the posts count: |x|, half their width


def foot(i):
    """points of the piece's outline on the ground, as (s, d)"""
    k, z = i['scale'], K[i['piece']]['size']
    (x0, x1), (z0, z1) = z['x'], z['z']
    xs = [x0 + (x1 - x0) * n / 12 for n in range(13)]
    if i['piece'] in GATES:
        xs = [sg * (x + w * n / 3) for x, w in GATES[i['piece']] for sg in (-1, 1) for n in range(-3, 4)]
        z0, z1 = -0.4, 0.4
    a = i['turn'] + (math.pi / 2 if i['d'] >= 0 else -math.pi / 2)          # over the heading: x to his left at 0
    for x in xs:
        for w in (z0, (z0 + z1) / 2, z1):
            X, Z = (x * math.cos(a) + w * math.sin(a)) * k, (-x * math.sin(a) + w * math.cos(a)) * k
            yield i['s'] + Z, i['d'] - X, w == z0 or w == z1


def check(items, name):
    bad = 0
    seen = []
    for i in items:
        if i['piece'] in PLANTS:                               # on the lawn: whole inside its rim, off the trail, not in each other
            z, k, up = [q * i['scale'] for q in PLANTS[i['piece']]], i['scale'], i['up']
            tree = len(z) == 4
            why = {C.blocked(i['s'], i['d'], z[0], up + (z[3] if tree else z[1]), up), C.blocked(i['s'], i['d'], z[1], up + z[3], up + z[2]) if tree else None} - {None}
            for a in range(12):
                p = i['s'] + z[0] * 0.8 * math.cos(a * math.pi / 6), i['d'] + z[0] * 0.8 * math.sin(a * math.pi / 6)
                h = start_rock.level_at(*p)
                if h is None or h < start_rock.ride(i['s']) + up - 0.2:
                    why.add('hangs over the rim')
            for s, d, r, n in seen:
                if math.dist((s, d), (i['s'], i['d'])) < (r + z[0]) * 0.85:
                    why.add('stands in ' + n)
            seen.append((i['s'], i['d'], z[0], i['piece']))
            if abs(abs(i['d']) - 3.9) < z[0] + 0.6 and abs(i['s'] - 3) < z[0] + 0.6:
                why.add('stands in the gate')
            if why:
                bad += 1
                print('LAYOUT', name, i['piece'], i['s'], i['d'], '; '.join(sorted(map(str, why))))
            continue
        if i['piece'] in ('big_ramp', 'start_rock', 'StartPlate', 'FinishPlate') or 'fans' in i['piece']:
            continue
        top = K[i['piece']]['size']['y'][1] * i['scale']
        why = {C.blocked(s, d, 0.05, top) for s, d, _ in foot(i)} - {None}
        if i['piece'] in GATES:                                # they stand at the trail on purpose (posts outside |d| 3.2)
            why &= {'on the trail'}
        h = [C.ground(s, d) for s, d, _ in foot(i)]
        if i['piece'] == 'start_gate':                         # both trunks stand on the top terraces (a root may reach 8 cm over the lip)
            if any(abs((start_rock.level_at(s, math.copysign(max(abs(d), 3.42), d)) or 9) - i['up'] - start_rock.ride(3)) > 0.1 for s, d, _ in foot(i)):
                why.add('a trunk stands beside its terrace')
        elif max(h) - min(h) > 0.45:
            why.add('the ground is not level: %.2f m' % (max(h) - min(h)))
        for j in items:                                        # two pieces in one place
            if j is i or j['piece'] in ('big_ramp', 'start_rock', 'StartPlate', 'FinishPlate') or j['piece'] in PLANTS or 'fans' in j['piece'] or items.index(j) < items.index(i):
                continue
            A, B = [(s, d) for s, d, _ in foot(i)], [(s, d) for s, d, _ in foot(j)]
            near = min(math.dist(a, b) for a in A for b in B)
            if near < 0.35:
                why.add('stands in ' + j['piece'])
        if why:
            bad += 1
            print('LAYOUT', name, i['piece'], i['s'], i['d'], '; '.join(sorted(why)))
    return bad


bad = 0
for name, items in (('start', START), ('finish', FINISH)):
    bad += check(items, name)
    with open(os.path.join(OUT, 'layout-%s.json' % name), 'w') as f:
        f.write('[\n' + ',\n'.join(json.dumps(i) for i in items) + '\n]\n')
    print('LAYOUT', name, len(items), 'pieces written')
S_, D_ = list(range(-60, 131, 2)), (-60, -40, -30, -24, -17, -14, -12, -10, -8.5, -7, -5.5, -4, -2.75, 2.75, 4, 5.5, 7, 8.5, 10, 12, 14, 17, 24, 30, 40, 60)      # the hill at the start, only for preview/sets.html
at = lambda s, d, y: [round(v, 2) for v in (*(lambda p: (p[0], y - C.y(-4), p[1]))(C.pos(s, d)),)]
with open(os.path.join(OUT, 'preview-hill.json'), 'w') as f:
    json.dump(dict(s=S_, d=D_, hill=[[at(s, d, C.ground(s, d) - 0.03) for d in D_] for s in S_], trail=[[at(s, d, C.ride(s, 0) + (0.0 if abs(d) < 2.3 else 0.16 if abs(d) < 2.6 else -0.1)) for d in (-2.8, -2.5, -2.25, 2.25, 2.5, 2.8)] for s in S_]), f)
print('LAYOUT course version', C.C['version'], 'in the way:', bad)
