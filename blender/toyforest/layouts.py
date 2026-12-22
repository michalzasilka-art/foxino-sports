"""layouts.py: where the set pieces of lane B stand. Writes layout-start.json and layout-finish.json and checks every piece against the course.
  python layouts.py <folder with mtb_course.py and COURSE.json> <kit.json> <out folder>          (no bpy needed)
An entry: piece, s, d, up, turn (radians, added to Course.turn(s, d), so 0 = the front looks at the trail), scale, colour; "face" says the same in words:
  rider = the front looks at the rider who comes, ahead = it looks along the trail with him, trail = it looks at the trail.
In the game: rotation.y = T.heading(s) + (d >= 0 ? PI / 2 : -PI / 2) + turn, like mtb_course.py.   s of the finish pieces counts from finish.s, of the ramp from its foot."""
import json, math, os, sys
sys.dont_write_bytecode = True
SRC, KIT, OUT = sys.argv[1:4]
sys.path.insert(0, SRC)
from mtb_course import Course                                  # noqa: E402

C = Course(os.path.join(SRC, 'COURSE.json'))
K = json.load(open(KIT))
K.setdefault('forest_hut_01', dict(size=dict(x=[-2.3, 2.3], y=[0, 4.28], z=[-2.17, 2.17])))     # Blender C's hut (forest-kit.glb)
F, RAMP = C.C['finish']['s'], C.C['jumps'][-1]['foot'] + 8


def it(piece, s, d, face='trail', add=0, scale=1.0, up=0.0, part='', of=None):
    """add: degrees more, seen from above against the clock"""
    r = 1 if d >= 0 else -1
    t = {'trail': 0.0, 'rider': math.pi / 2 * r, 'ahead': -math.pi / 2 * r}[face] + math.radians(add)
    return dict(piece=piece, s=round(s, 2), d=round(d, 2), up=up, turn=round(t, 4), scale=scale, face=face)


START = [
    it('start_gate', 3, 0, 'rider'), it('StartPlate', 3, 0, 'rider'),       # 3 m down the steep start: the cloth hangs clear over the riders in a phone picture
    it('forest_hut_01', -25, -2.6, 'ahead', scale=1.25),
    it('firewood', -23.6, 3.6, 'ahead', add=-14),
    it('lantern', -21.4, 1.0, 'ahead'),
    it('chop_block', -16.2, 5.3, 'ahead', add=-20),
    it('bench', -17.0, -5.6, 'trail', add=-24),
    it('bike_rack', -11.0, 5.6, 'trail', add=16),
    it('lantern', -12.6, -5.0, 'trail'),
    it('bunting', -19.4, 0.6, 'ahead'),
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
    for i in items:
        if i['piece'] in ('big_ramp', 'StartPlate', 'FinishPlate') or 'fans' in i['piece']:
            continue
        top = K[i['piece']]['size']['y'][1] * i['scale']
        why = {C.blocked(s, d, 0.05, top) for s, d, _ in foot(i)} - {None}
        if i['piece'] in GATES:                                # they stand at the trail on purpose (posts outside |d| 3.2)
            why &= {'on the trail'}
        h = [C.ground(s, d) for s, d, _ in foot(i)]
        if i['piece'] == 'start_gate':                         # on the steep start: no trunk may hang in the air
            if min(h) < C.ground(i['s'], i['d']) + K[i['piece']]['size']['y'][0]:
                why.add('a trunk hangs %.2f m over the ground' % (C.ground(i['s'], i['d']) + K[i['piece']]['size']['y'][0] - min(h)))
        elif max(h) - min(h) > 0.45:
            why.add('the ground is not level: %.2f m' % (max(h) - min(h)))
        for j in items:                                        # two pieces in one place
            if j is i or j['piece'] in ('big_ramp', 'StartPlate', 'FinishPlate') or 'fans' in j['piece'] or items.index(j) < items.index(i):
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
print('LAYOUT course version', C.C['version'], 'in the way:', bad)
