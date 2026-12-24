"""TINY TEAM 2, the things both hands hold: python touch_build.py -> shared/future/models/touch.glb and the part "touch" in gadgets.json
handle (Foxino's glove pulls him there, he hangs on it), wheel, lever, tray (for two), key (winds something up). Shapes after Blender C's kit and Blender B's tray, sizes after Foxino's arms (30 cm, shoulders 87 cm high, 21 cm apart).
Every place for a hand is THE SAME GRIP as on the gadgets (dark rubber 5 cm thick, a turquoise ring at both ends = here you can hold), so the measured fingers of hands/hold.json and hold_left.json fit everywhere.
Metres, y up, the player comes from -z and looks to +z, +x is on his left (as in the kit). Nodes as in gadgets.glb: X, X_body, X_move, X_screen, X_loose, far: X_body_far, X_move_far."""
import sys, os, json, numpy as np
from gad_lib import *
from gad_heads import ALL, sign, bar, tri, arc
import gad_build as GB
HERE = os.path.dirname(os.path.abspath(__file__)); FACE = np.diag([-1., 1, -1]); IN = .17; WA, KA = .275, .25; GL, GE = .105, .118      # signs look to -z; a grip's middle sits 17 cm from the middle of a bar; half a grip, with its light ring

def along(d): d = U(np.asarray(d, float)); u = np.array([0, 0, 1.]) if abs(d[2]) < .9 else np.array([0, 1., 0]); x = U(np.cross(u, d)); return np.stack([x, np.cross(d, x), d], 1)
def grip(M, c, d, q, r1=.046, s=7):      # dark rubber, thin where the fingers are; the light rings open to the fat part next to it (r1)
    R = along(d); s = s if q else 4
    if q: M.lathe('dark', [(.034, -GL), (.0245, -.055), (.0245, .055), (.034, GL)], s, R, c); M.lathe('glow', [(r1, -GE), (.034, -GL)], s, R, c); M.lathe('glow', [(.034, GL), (r1, GE)], s, R, c)
    else: M.lathe('dark', [(.030, -GE), (.030, GE)], s, R, c)
def fat(M, mat, pts, q, r=.046, ends=(None, None), tan=(None, None), up=(0, 1., 0)): M.tube(mat, pts, r, 7 if q else 4, ends, up=up, tan=tan)      # up = where the first corner of the grip lies: ring and fat piece share their corners, nothing gapes
def dome(M, c, q, r=.105, mat='shell', R=FACE):      # the round screen of the family: ring, dark glass
    s = 14 if q else 7
    if q: M.lathe(mat, [[(r * .96, -.05), (r, .0), (r * .90, .022)], [(r * .90, .022), (r * .76, .012)]], s, R, c); M.lathe('dark', [(r * .775, .0125), (0, .0125)], s, R, c)
    else: M.lathe(mat, [(r, -.04), (r * .8, .016)], s, R, c); M.lathe('dark', [(r * .8, .016), (0, .016)], s, R, c)
def screen(m, c, k=1.55): return dict(name='screen', at=np.asarray(c, float) + FACE @ [0, 0, .0140], q=quat(FACE), mesh=Mesh().join(m, None, k=k))
def base(M, q, z=.24, r=.27):      # the foot on the floor, behind the wheel: his shoes have room in front of it
    s = 14 if q else 7; N, M = M, Mesh(); M.lathe('metal', [(r, 0), (r, .055), (r - .04, .085)] if q else [(r, 0), (r - .04, .085)], s, Z2Y); M.lathe('glow', [(r - .04, .085), (r - .068, .092)], s, Z2Y) if q else None; M.lathe('shell', [(r - .068, .092), (.12, .135), (.088, .190), (.058, .199)] if q else [(r - .04, .085), (.085, .185), (.050, .190)], s, Z2Y); N.join(M, None, (0, 0, z))

TILT = 25      # the wheel leans like in a bus: Foxino reaches it, and the lens behind and above him sees its face
def wheel(q):
    Y = .80; A = WA; C = A / np.cos(np.pi / 6); B, W, H = Mesh(), Mesh(), Mesh(); o = np.array([0, Y, 0]); base(B, q); s = 10 if q else 5; X = rx(TILT)
    B.tube('shell', [[0, .175, .24], [0, .42, .225], [0, Y - .09, .15]], [.071, .066, .062], s, (None, None), up=(0, 0, 1.)); H.lathe('colour', [(.080, .050), (.112, .075), (.112, .165), (.080, .215), (0, .228)] if q else [(.04, .050), (.09, .055), (.112, .17), (0, .228)], s); H.tube('metal', [[0, 0, .08], [0, 0, -.05]], .040, 8 if q else 4, (None, None)); dome(H, [0, 0, -.075], q); B.join(H, X, o)
    for i in range(6):
        a = np.pi / 3 * i; n = np.array([np.cos(a), np.sin(a), 0]); t = np.array([-n[1], n[0], 0]); grip(W, n * A, t, q)
        b = a + np.pi / 6; v = np.array([np.cos(b), np.sin(b), 0]); w = np.array([-v[1], v[0], 0]); p0 = n * A + t * GE; n2 = np.array([np.cos(a + np.pi / 3), np.sin(a + np.pi / 3), 0]); t2 = np.array([-n2[1], n2[0], 0]); p2 = n2 * A - t2 * GE; fat(W, 'colour' if i % 2 == 0 else 'shell', [p0, v * (C - .008) - w * .022, v * (C - .008) + w * .022, p2] if q else [p0, v * C, p2], q, [.046, .060, .060, .046] if q else [.031, .062, .031], tan=(t, t2), up=-v)
        if i % 2 == 0: W.tube('metal', [v * .068, v * (C - .04)], [.024, .021], 6 if q else 3, (None, None), up=(0, 0, 1.))
    W.lathe('metal', [(.036, -.034), (.098, -.022), (.098, .022), (.036, .034)] if q else [(.036, -.03), (.09, 0), (.036, .03)], s, None)
    P = lambda x, g: [x * np.cos(np.radians(g)), x * np.sin(np.radians(g))]; sc = screen(sign(np.r_[arc(.60, .90, 25, 300, 9), [P(.42, 25), P(.76, -14), P(1.08, 25)]]), [0, 0, -.075]); sc['q'] = quat(X @ FACE); sc['at'] = o + X @ (np.array([0, 0, -.075]) + FACE @ [0, 0, .0140])
    return B, W, o, sc, [['move', 'rotation', 'z', 0, round(TAU, 4)]], 'a big wheel to turn: six grips, the hands take the next one', [], quat(X)

def lever(q):
    H = .74; B, W = Mesh(), Mesh(); P = np.array([0, .06, 0]); O = soft([(-.26, -.23), (.26, -.23), (.26, .23), (-.26, .23)], .13, 4 if q else 1)
    F = rx(-90); B.pillow('metal', O, .16, .03, F, (0, .0, .13), back=False); I = O * .84; B.pillow('shell', I, .11, .025, F, (0, .06, .13), back=False)
    n = 10 if q else 3; t = np.radians(np.linspace(0, 180, n)); prof = np.c_[np.cos(t) * .155, np.sin(t) * .155]      # the drum: he sees the arm run in its slot
    for sg in (-1, 1): B.pillow('colour', prof, .11, .018, ry(90 * sg), (sg * .105, .10, 0))
    B.lathe('dark', [(.142, -.055), (.142, .055)], 18 if q else 6, ry(90) @ rz(0), (0, .10, 0), k=(1, 1, 1), arc=1.)
    W.tube('metal', [[0, .04, 0], [0, H - .03, 0]], [.044, .036], 11 if q else 4, (None, None), up=(0, 0, 1.))
    if q: W.lathe('glow', [(.034, .398), (.0475, .404), (.0475, .428), (.038, .434)], 11, Z2Y); W.lathe('colour', [(.040, .43), (.062, .455), (.067, .50), (.061, H - .07), (.040, H - .02)], 11, Z2Y)
    cross(W, [0, H, 0], q)
    return B, W, P, None, [['move', 'rotation', 'x', -.38, .18]], 'a lever to push away and pull back, with a bar for two hands'

def cross(W, c, q, z=0):      # a bar for two hands: grip, fat middle, grip, fat round ends
    c = np.asarray(c, float); X = np.array([1., 0, 0]); m = IN - GE; e = IN + GE
    for sg in (-1, 1): grip(W, c + X * sg * IN, X, q)
    fat(W, 'colour', [c - X * m, c, c + X * m], q, [.046, .062, .046] if q else [.031, .062, .031])
    for sg in (-1, 1): W.tube('colour', [c + X * sg * e, c + X * sg * (e + .035)], [.046, .056] if q else [.031, .056], 7 if q else 4, (None, 'round'), up=(0, 1., 0))

HX = .285
def handle(q):      # origin = the middle between the two grips; it floats. The head has room between the hands (Foxino's arms are shorter than his head is high)
    B = Mesh(); s = 14 if q else 7; Z = np.array([0, 0, 1.])
    for sg in (-1, 1):
        c = np.array([sg * HX, 0, 0]); grip(B, c, Z, q)
        for u in (-1, 1):
            if q: B.tube('colour', [[sg * HX, 0, u * GE], [sg * HX, .006, u * (GE + .032)], [sg * HX, .044, u * (GE + .054)]], [.046, .050, .040], 7, (None, 'round'), up=(1., 0, 0), tan=(Z * u, [0, .9, u * .3]))
            B.tube('glow', [[sg * HX, .040, u * (GE + .054)], [sg * HX, .105, u * (GE + .042)], [sg * (HX - .010), .200, u * .044]] if q else [[sg * HX, 0, u * GE], [sg * HX, .05, u * (GE + .04)], [sg * (HX - .012), .19, u * .03]], .025 if q else [.031, .040, .034], 6 if q else 4, (None, None), up=(1., 0, 0))
        if q: B.ball('colour', .066, 9, 5, None, [sg * (HX - .014), .215, 0])
        B.tube('shell', [[sg * (HX - .02), .22, 0], [sg * .205, .335, 0], [sg * .115, .415, 0], [sg * .06, .445, 0]] if q else [[sg * HX, .17, 0], [sg * .06, .445, 0]], [.044, .046, .046, .044] if q else .05, 8 if q else 4, (None, None), up=(0, 0, 1.))
    y = .455; B.lathe('shell', [(0, y - .095), (.075, y - .080), (.122, y - .035)] if q else [(0, y - .09), (.122, y - .035)], s, Z2Y); B.lathe('colour', [(.122, y - .035), (.134, y), (.122, y + .035)] if q else [(.122, y - .035), (.122, y + .035)], s, Z2Y); B.lathe('shell', [(.122, y + .035), (.075, y + .080), (0, y + .097)] if q else [(.122, y + .035), (0, y + .097)], s, Z2Y)
    kids = []
    if q: dome(B, [0, y, -.120], q, .080); mm, pr = GB.propeller(); L = along([0, 1, 0]); B.join(mm, L, [0, y + .090, 0]); kids = [dict(name='loose', at=np.array([0, y + .150, 0]), q=quat(L), mesh=Mesh().join(pr, None, k=1.35))]
    return B, None, np.zeros(3), screen(ALL['grab'](1)['screen'], [0, y, -.120], 1.12) if q else None, [], 'a handle that floats: the grab glove pulls Foxino to it and he hangs on it, one hand in each ring', kids

def tray(q):      # origin = the middle of the plate, y 0 = where the things stand. One of them at each end, both hands
    M = Mesh(); X = np.array([1., 0, 0]); F = rx(-90); D, WX = .46, .50; O = soft([(-WX, -D), (WX, -D), (WX, D), (-WX, D)], .17, 4 if q else 1); Z = D + .20; y = .0; m = IN - GE; e = IN + GE
    M.pillow('shell', O * .985, .05, .018, F, (0, -.025, 0)); ring = np.c_[O[:, 0], np.full(len(O), .008), -O[:, 1]]; M.tube('metal', ring[::1], .030, 6 if q else 3, closed=True, up=(0, 1., 0))
    if q:
        a, b = O * .80, O * .765; k = len(O); M.add('glow', np.r_[np.c_[a[:, 0], np.full(k, .0017), -a[:, 1]], np.c_[b[:, 0], np.full(k, .0017), -b[:, 1]]], [(0, 1., 0)] * (2 * k), [t for i in range(k) for t in ((i, (i + 1) % k, k + i), ((i + 1) % k, k + (i + 1) % k, k + i))])
    for s2 in (-1, 1):
        R = np.diag([s2 * -1., 1, s2 * -1.]) ; c = np.array([0, y, -Z])
        G = Mesh()
        for sg in (-1, 1):
            grip(G, c + X * sg * IN, X, q); L = [[sg * e, y, -Z], [sg * (e + .060), y, -Z + .018], [sg * (e + .082), y, -Z + .085], [sg * (e + .082), y, -D + .01]] if q else [[sg * e, y, -Z], [sg * (e + .08), y, -Z + .06], [sg * (e + .08), y, -D + .01]]
            G.tube('colour', L, .046 if q else [.031, .052, .046], 7 if q else 4, (None, None), up=(0, 1., 0), tan=(X * sg, None))
        G.tube('colour', [c - X * m, c, c + X * m], [.046, .058, .046] if q else [.031, .058, .031], 7 if q else 4, (None, None), up=(0, 1., 0)); G.tube('metal', [c, [0, -.004, -D + .02]], .028, 6 if q else 3, (None, None), up=(0, 1., 0)); M.join(G, R)
    return M, None, np.zeros(3), None, [], 'the serving tray for two: one at each end'

def key(q):      # origin = the wall, the key sticks out to -z; axis 80 cm over the floor is right for both
    B, W = Mesh(), Mesh(); s = 14 if q else 7; Z = -.30; A = KA
    B.lathe('metal', [(.165, -.02), (.165, .015), (.135, .035)] if q else [(.165, -.02), (.135, .035)], s, FACE); B.lathe('glow', [(.135, .035), (.112, .038)], s, FACE); B.lathe('dark', [(.112, .038), (.060, .020), (0, .020)] if q else [(.112, .038), (0, .038)], s, FACE)
    W.tube('metal', [[0, 0, .06], [0, 0, Z]], .036, 8 if q else 4, (None, None), up=(0, 1., 0))
    if q: W.lathe('colour', [(.036, .070), (.062, .085), (.062, .115), (.036, .130)], 8, FACE)
    c = np.array([0, 0, Z]); Y = np.array([0, 1., 0])
    for sg in (-1, 1):
        grip(W, c + [sg * A, 0, 0], Y, q, s=10)
        for u in (-1, 1): L = [[sg * A, u * GE, Z], [sg * (A - .012), u * (GE + .050), Z], [sg * (A - .060), u * (GE + .088), Z], [sg * (A - .125), u * (GE + .062), Z], [sg * .05, u * .062, Z]] if q else [[sg * A, u * GE, Z], [sg * (A - .06), u * (GE + .08), Z], [sg * .05, u * .06, Z]]; W.tube('shell', L, [.046, .054, .058, .056, .046] if q else [.031, .058, .046], 10 if q else 4, (None, None), up=(0, 0, 1.), tan=(Y * u, None), turn=-90 * u)
    W.lathe('colour', [(0, -.075), (.080, -.062), (.105, -.02), (.105, .03), (.088, .045)] if q else [(0, -.07), (.105, -.02), (.09, .045)], s, FACE, c); dome(W, c + [0, 0, -.045], q, .098)
    P = lambda x, g: [x * np.cos(np.radians(g)), x * np.sin(np.radians(g))]; a, x = np.linspace(-60, 470, 15), np.linspace(.18, .72, 15)      # a spring that is wound up
    sc = screen(sign(np.array([P(b + .09, g) for g, b in zip(a, x)] + [P(.96, 470), P(.74, 508), P(.44, 470)] + [P(b - .09, g) for g, b in zip(a[::-1], x[::-1])])), c + [0, 0, -.045], 1.42); sc['in'] = 'move'
    return B, W, np.zeros(3), sc, [['move', 'rotation', 'z', -.4, .4]], 'a wind-up key with two wings: he turns it to and fro, it clicks on by itself like a ratchet'

# ---------- where the hands go. bar = towards the thumb, ahead = the way of the forearm, both seen from the node that moves; hold.json and hold_left.json say how a hand sits on the grip
LEAN = np.radians(20); CA, SA = np.cos(LEAN), np.sin(LEAN); qm = lambda q: (lambda x, y, z, w: np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]))(*q)
HOLD = {'R': json.load(open(HERE + '/hands/hold.json')), 'L': json.load(open(HERE + '/hands/hold_left.json'))}
def hand(w, s, at, thumb, ahead):
    b = U(np.asarray(thumb, float)); n = np.asarray(ahead, float); n = U(n - b * (n @ b)); G = np.stack([np.cross(b, n), b, n], 1) @ np.array([[1, 0, 0], [0, CA, SA], [0, -SA, CA]]); h = HOLD[s][w]; Q = qm(h['q']); R = G @ Q.T; p = np.asarray(at, float) - R @ np.array(h['p'])
    return dict(p=[round(float(x), 4) for x in p], q=[round(float(x), 5) for x in quat(R)])
TURN = json.load(open(HERE + '/hands/turn.json')) if os.path.exists(HERE + '/hands/turn.json') else {}      # degrees round the bar for each of them (found in touch.html: the wrist bends least)
def pair(n, at, thumb, ahead, k='', other=None):      # at, thumb of the LEFT hand (x > 0); the right one is its mirror. ahead turns round the bar by TURN
    o = {}; mir = np.array([-1., 1, 1])
    for w in 'ab':
        d = np.radians(TURN.get(n + k, {}).get(w, 0)); at_, b, a = [np.asarray(v, float) for v in (at, (other or {}).get(w, thumb), ahead)]; c = np.cross(U(b), U(a)); a = a * np.cos(d) + c * np.sin(d); o[w] = dict(L=hand(w, 'L', at_, b, a), R=hand(w, 'R', at_ * mir, b * mir, a * mir))
    o['at'] = [float(x) for x in at]; o['turn'] = {w: TURN.get(n + k, {}).get(w, 0) for w in 'ab'}; o['thumb'] = {w: [float(x) for x in (other or {}).get(w, thumb)] for w in 'ab'}; return o
def holds():
    at = lambda g: ([WA * np.cos(g), WA * np.sin(g), 0], [-np.sin(g), np.cos(g), 0]); mid = lambda y: ([IN, y, 0], [-1, 0, 0])
    J = dict(handle=dict(node='body', **pair('handle', [HX, 0, 0], [0, 0, -1], [0, 1, 0])), wheel=dict(node='move', next=60, **pair('wheel', *at(0), [0, 0, 1])), lever=dict(node='move', **pair('lever', *mid(.74), [0, 0, 1])),
             tray=dict(node='body', other='turn the tray by 180 degrees', **pair('tray', [IN, 0, -.66], [1, 0, 0], [0, 0, 1], other={'b': [-1, 0, 0]})), key=dict(node='move', **pair('key', [KA, 0, -.30], [0, 1, 0], [0, 0, 1])))
    for n in J: J[n].update(stand={w: STAND[n][w] for w in 'ab'}, pose=STAND[n]['pose'], more=STAND[n].get('more', {}), zero=STAND[n].get('zero', 0))
    return J
# how they stand: d = from him to the origin of the thing (metres), y = its height over his floor (handle: measured with his root .12 over the floor); pose = the numbers of acting.js at rest, more = what comes on top for every radian of the moving part, counted from zero (the lever leans to him a little: his toes have room before its foot) (his body goes with it, his arms alone are too short)
E = [.9, -.4, -.2]; turning = dict(pose=dict(y=-.1, h=[6, 0, 0], c=[12, 0, 0], n=[-4, 0, 0], E=E), more=dict(x=.05, h=[0, -10, 0], c=[0, -30, 0], n=[0, 30, 0]))
STAND = dict(handle=dict(a=dict(d=-.09, y=1.34), b=dict(d=-.09, y=1.76), pose=dict(y=.04, c=[-6, 0, 0], n=[-14, 0, 0], E=[.7, 0, -.5])), wheel=dict(a=dict(d=.24, y=0), b=dict(d=.54, y=0), **turning), key=dict(a=dict(d=.62, y=.8), b=dict(d=.70, y=.8), **turning),
             lever=dict(zero=-.1, a=dict(d=.34, y=0), b=dict(d=.61, y=0), pose=dict(y=-.12, h=[6, 0, 0], c=[10, 0, 0], n=[-6, 0, 0], E=E), more=dict(z=.35, h=[50, 0, 0], c=[45, 0, 0], n=[-60, 0, 0])), tray=dict(a=dict(d=.95, y=.66), b=dict(d=1.05, y=.66), pose=dict(y=-.1, h=[-3, 0, 0], c=[-6, 0, 0], n=[4, 0, 0], E=[.7, -.5, -.5])))
THINGS = dict(handle=handle, wheel=wheel, lever=lever, tray=tray, key=key)
def tree():
    out = []
    for n, f in THINGS.items():
        kids = []; T = {}
        for q, end in ((1, ''), (0, '_far')):
            B, W, o, sc, mv, word, *more = f(q); t = B.tris(); kids.append(dict(name=f'{n}_body{end}', mesh=B)); mk = None
            if W is not None: mk = dict(name=f'{n}_move{end}', at=o, mesh=W, kids=[]); mk.update(q=more[1]) if len(more) > 1 else None; kids.append(mk); t += W.tris()
            for k in ([sc] if sc and q else []) + (more[0] if more and q else []): k = dict(k); w = k.pop('in', None); k['name'] = f"{n}_{k['name']}"; t += k['mesh'].tris(); (mk['kids'] if w else kids).append(k)
            T[q] = t
        print(f'{n:7s} near {T[1]:5d}  far {T[0]:4d}'); out.append(dict(name=n, kids=kids, extras=dict(move=mv, reads=word, loose='propeller' if n == 'handle' else None)))
    return out
if __name__ == '__main__':
    M = HERE + '/../../shared/future/models/'; T = tree(); glb(M + 'touch.glb', T); print(os.path.getsize(M + 'touch.glb')); J = json.load(open(M + 'gadgets.json')); J['left'] = HOLD['L']; J['touch'] = holds(); [J['touch'][t['name']].update(move=t['extras']['move'], reads=t['extras']['reads']) for t in T]; json.dump(J, open(M + 'gadgets.json', 'w', newline='\n'), separators=(',', ':'))
