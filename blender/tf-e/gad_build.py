"""TINY TEAM 2, the gadgets: python gad_build.py [out.glb]  (Blender's python or any with numpy). Near < 700 triangles, far < 200.
Frame: origin in the middle of the fist, y up, z ahead (his forearm, the way it works), x to his left. The grip leans 20 degrees ahead (measured on both hands, gad_hold.py); the screen looks back to him, so the lens behind him sees it.
Nodes of a gadget (example grab): grab > grab_body, grab_screen (the picture sign), grab_pop (slides out along its own z), in it grab_move (the part that works), sometimes grab_move2; far version: the same with _far at the end; grab_tip = an empty where the light comes out (z = the way).
grab's extras: move = [[node, 'rotation' | 'position' | 'scale', axis, at rest, at work], ...], pop = how far grab_pop slides back"""
import sys, os, json, numpy as np
from gad_lib import *
LEAN = 20; GR = rx(LEAN) @ Z2Y; POD = np.array([0, .190, .050]); PR = rx(-14)      # the pod: its screen looks a little up
SCR = PR @ np.diag([-1, 1, -1.])
def base(q, cap=True, r=1.):
    """grip, collar, pod with the screen's ring. q = 1 near, 0 far"""
    M = Mesh(); g = 9 if q else 5; s = 12 if q else 8; k = lambda z, x: (x * r, z * r)
    if q:
        M.lathe('metal', [(0, -.138), (.025, -.134), (.035, -.117), (.031, -.100)], g, GR); M.lathe('dark', [(.031, -.100), (.0245, -.055), (.0245, .045), (.028, .090)], g, GR, turn=20); M.lathe('metal', [[(.027, .086), (.038, .092)], [(.038, .092), (.038, .112)]], g, GR)
        M.lathe('colour', [k(-.070, .066), k(-.034, .089), k(.012, .093), k(.052, .078), k(.078, .048), *([k(.086, 0)] if cap else [])], s, PR, POD)
        M.lathe('shell', [[k(-.064, .073), k(-.082, .070)], [k(-.082, .070), k(-.088, .062), k(-.080, .052)]], s, PR, POD); M.lathe('dark', [k(-.085, .0), k(-.081, .054)], s, PR, POD)
    else:
        M.lathe('dark', [(0, -.138), (.034, -.115), (.026, .02), (.036, .10)], g, GR); M.lathe('colour', [k(-.074, .066), k(-.004, .095), k(.070, .058), *([k(.086, 0)] if cap else [])], s, PR, POD); M.lathe('dark', [k(-.078, 0), k(-.074, .066)], s, PR, POD)
    return M
def sign(*lines, r=1.):   # the picture on the screen, in its own node: x to the right as he sees it, y up, 1 = 4 cm
    M = Mesh()
    for line in lines: M.flat('glow', np.asarray(line) * .041 * r)
    return M
def bar(a, b, w): a, b = np.array(a, float), np.array(b, float); d = U(b - a); n = np.array([-d[1], d[0]]) * w / 2; return [a - n, b - n, b + n, a + n]
UP = Z2Y      # the pop of a head that comes out at the top: its z is up, its x is x, its y looks back

def grab(q):
    M = base(q); s = 10 if q else 6; c = np.array([0, .268, .048])
    M.lathe('metal', [(.054, -.016), (.069, .000), (.064, .024)] if q else [(.060, -.014), (.062, .024)], s, Z2Y, c)      # the cuff
    H = Mesh(); H.ball('shell', 1, 9 if q else 6, 4 if q else 2, Z2Y, [0, .072, .002], (.080, .040, .064), lo=-62, hi=66)
    if q: H.lathe('glow', [(.036, .032), (.025, .042), (0, .0455)], 8, None, [0, .072, 0])
    F = Mesh()      # three fat fingers on one hinge
    for x, a, l in ((-.058, 17, .104), (0, 0, .122), (.058, -17, .104)): p = [rz(a) @ np.array([0, y * l, z]) + [x, 0, 0] for y, z in ((-.04, 0), (.62, .003), (1, .026))]; two(F, 'shell', 'glow', p, 1, [.0285, .0285, .026] if q else .031, 6 if q else 4, ('round' if q else None, 'round' if q else 'flat'))
    T = Mesh(); p = [np.array(v) for v in ((-.018, -.006, -.004), (.034, .012, .004), (.064, .050, .018))]; two(T, 'shell', 'glow', p, 1, [.029, .029, .0265], 6 if q else 4, (None, 'round' if q else 'flat'))
    hand = [(-.5, -.8), (.5, -.8), (.62, .0), (.62, .8), (.32, .8), (.3, .2), (.16, .2), (.14, .95), (-.14, .95), (-.16, .2), (-.3, .2), (-.32, .8), (-.62, .8), (-.62, .0)]
    return dict(body=M, screen=sign(hand, bar((-.55, -.6), (-1.0, -.02), .27)), pop=(c, UP, H, .10), moves=[('move', [0, .380, .044], F), ('move2', [.066, .322, .056], T)], tip=([0, .345, .10], [0, 0, 1]),
        move=[['move', 'rotation', 'x', 0, 1.25], ['move2', 'rotation', 'z', 0, -1.2]], word='a big hand that closes')
def spring(q):
    M = base(q); A = rx(26); at = np.array([0, .254, .062]); s = 13 if q else 8; L = .112
    M.lathe('shell', [[(.066, -.016), (.075, .004), (.068, .024)], [(.068, .024), (0, .024)]] if q else [(.068, -.012), (.062, .022), (0, .022)], 12 if q else 6, A @ Z2Y, at)
    C = Mesh(); n = 16; R = lambda t: .050 + .006 * np.cos(np.pi * t)
    if q: C.tube('metal', [(R(t) * np.cos(TAU * 2.25 * t), R(t) * np.sin(TAU * 2.25 * t), L * t) for t in np.linspace(0, 1, n)], .0155, 4, (None, None))
    else: C.lathe('metal', [(.060, 0), (.040, L * .5), (.054, L)], 4)
    P = Mesh(); P.torus('colour', .134, .025, s, 5 if q else 3, wide=1.05, turn=0 if q else 90); P.lathe('dark', [(.118, .010), (0, .002)], s)      # the mat, a little hollow
    if q: P.lathe('glow', [(.086, .0110), (.056, .0090)], s)
    P.lathe('shell', [(0, -.018), (.120, -.010)], s)
    zig = [bar((-.62, .66), (.62, .66), .3), bar((-.5, .34), (.5, .06), .2), bar((.5, .06), (-.5, -.22), .2), bar((-.5, -.22), (.5, -.5), .2), bar((-.62, -.74), (.62, -.74), .24)]
    return dict(body=M, screen=sign(*zig), pop=(at + A @ [0, .018, 0], A @ Z2Y, None, .05), local=True, moves=[('move2', [0, 0, 0], C), ('move', [0, 0, L + .010], P)], tip=(at + A @ [0, .16, 0], A @ [0, 1, 0]),
        move=[['move', 'position', 'z', L + .010, .042], ['move2', 'scale', 'z', 1, .32]], word='a small trampoline on a spring')
ALL = {'grab': grab, 'spring': spring}

def nodes(n, q, end):
    d = f = ALL[n](q); at, R, H, back = d['pop']; at = np.asarray(at, float); pop = Mesh()
    if H: pop.join(H, None if d.get('local') else R.T)
    kids = []
    for nm, p, m in d['moves']:
        if d.get('local'): kids.append(dict(name=f'{n}_{nm}{end}', at=p, mesh=m))
        else: kids.append(dict(name=f'{n}_{nm}{end}', at=R.T @ (np.asarray(p, float) - at), mesh=Mesh().join(m, R.T)))
    out = [dict(name=f'{n}_body{end}', mesh=d['body']), dict(name=f'{n}_pop{end}', at=at, q=quat(R), mesh=pop if H else None, kids=kids)]
    if q: out.append(dict(name=f'{n}_screen', at=POD + PR @ np.array([0, 0, -.0885]), q=quat(SCR), mesh=d['screen']))
    t = d['body'].tris() + (pop.tris() if H else 0) + sum(m.tris() for _, _, m in d['moves']) + (d['screen'].tris() if q else 0); return out, t, d
def quat(m):
    t = np.trace(m); w = np.sqrt(max(0, 1 + t)) / 2
    if w > 1e-3: return np.array([m[2, 1] - m[1, 2], m[0, 2] - m[2, 0], m[1, 0] - m[0, 1], 4 * w * w]) / (4 * w)
    i = int(np.argmax(np.diag(m))); j, k = (i + 1) % 3, (i + 2) % 3; s = np.sqrt(1 + m[i, i] - m[j, j] - m[k, k]) * 2; q = np.zeros(4); q[i] = s / 4; q[j] = (m[j, i] + m[i, j]) / s; q[k] = (m[k, i] + m[i, k]) / s; q[3] = (m[k, j] - m[j, k]) / s; return q
def look(d):   # a turn whose z is d
    d = U(d); x = U(np.cross([0, 1, 0], d)) if abs(d[1]) < .99 else np.array([1., 0, 0]); return np.stack([x, np.cross(d, x), d], 1)
def tree():
    out = []
    for n in ALL:
        a, t, d = nodes(n, 1, ''); b, u, _ = nodes(n, 0, '_far'); V = np.concatenate([x for m in MATS for x in d['body'].p[m][0]]); print(f'{n:9s} near {t:4d} far {u:4d}', 'TOO MANY' if t > 700 or u > 200 else '')
        out.append(dict(name=n, kids=[*a, *b, dict(name=f'{n}_tip', at=d['tip'][0], q=quat(look(d['tip'][1])))], extras={'move': d['move'], 'pop': d['pop'][3], 'reads': d['word']}))
    return out
if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__)); p = sys.argv[1] if len(sys.argv) > 1 else here + '/../../tinyteam2/models/gadgets.glb'; os.makedirs(os.path.dirname(p), exist_ok=True); T = tree(); glb(p, T); print(os.path.normpath(p), os.path.getsize(p))
    if len(sys.argv) < 2: json.dump(dict(hold=json.load(open(here + '/hands/hold.json')), gadgets={t['name']: t['extras'] for t in T}), open(here + '/../../tinyteam2/models/gadgets.json', 'w', newline='\n'), separators=(',', ':'))      # how each hand holds it, what moves
