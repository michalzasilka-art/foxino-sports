"""TINY TEAM 2, the gadgets: python gad_build.py [out.glb]  (Blender's python or any with numpy). Near up to 1,000 triangles, far up to 250.
Frame: origin in the middle of the fist, y up, z ahead (his forearm, the way it works), x to his left. The grip leans 20 degrees ahead (measured on both hands, gad_hold.py); the screen looks back to him, so the lens behind him sees it.
One family: the same grip, the same round pot in the player's colour with a line of light, two vents and a screen; the head on top (gad_heads.py) is pearl and dark, its working part glows; a loose thing (antenna, propeller, flap) wobbles. Nodes: see GADGETS.md"""
import sys, os, json, numpy as np
from gad_lib import *
from gad_heads import ALL, UP
LEAN, PK, HK = 20, 1.25, 1.35; GR = rx(LEAN) @ Z2Y; POD = np.array([0, .234, .066]); PR = rx(-14); SCR = PR @ np.diag([-1, 1, -1.]); FOOT = np.array([0, .342, .062])
prof = lambda z: np.interp(z, [-.070, -.040, .0, .040, .066, .086], [.066, .086, .0935, .084, .060, 0])      # how fat the pot is along its own axis

def base(q, s):   # grip, collar, pot with the screen's ring. q = 1 near, 0 far; s = corners of the pot
    M = Mesh(); g = 9 if q else 5; k = lambda z, x=None: ((prof(z) if x is None else x) * PK, z * PK)
    if q:
        M.lathe('metal', [(0, -.138), (.027, -.133), (.035, -.115), (.031, -.100)], g, GR); M.lathe('dark', [(.031, -.100), (.0245, -.050), (.0262, .088)], g, GR, turn=20); M.lathe('metal', [(.027, .084), (.038, .092), (.039, .136)], g, GR)
        M.lathe('colour', [k(-.068), k(-.040), k(-.0075)], s, PR, POD); M.lathe('glow', [k(-.0075), k(.0075)], s, PR, POD); M.lathe('colour', [k(.0075), k(.040), k(.066), k(.086, 0)], s, PR, POD)      # the line of light runs round the pot
        M.lathe('shell', [[k(-.064, .073), k(-.080, .071)], [k(-.080, .071), k(-.088, .063), k(-.080, .053)]], s, PR, POD); M.lathe('dark', [k(-.0822, 0), k(-.0822, .0558)], s, PR, POD)      # the ring round the screen, the screen
        for sg in (-1, 1):      # two vents
            n = U(np.array([sg * .87, -.04, -.47])); at = np.array([n[0] * .099, -.004, -.0385]) * PK - n * .003; V = PR @ look(n); M.pillow('dark', soft([(-.022, -.034), (.022, -.034), (.022, .034), (-.022, .034)], .012, 1), .016, .005, V, POD + PR @ at, back=False)
            for y in (-.014, .008): M.flat('metal', [(-.013, y), (.013, y), (.013, y + .007), (-.013, y + .007)], V, POD + PR @ at + V @ [0, 0, .0095])
    else:
        M.lathe('dark', [(0, -.138), (.034, -.115), (.026, .02), (.038, .128)], g, GR); M.lathe('colour', [k(-.072, .068), k(-.004, .093)], s, PR, POD); M.lathe('glow', [k(-.004, .093), k(.012, .092)], s, PR, POD); M.lathe('colour', [k(.012, .092), k(.066, .060), k(.086, 0)], s, PR, POD); M.lathe('shell', [k(-.072, .068), k(-.082, .054)], s, PR, POD); M.lathe('dark', [k(-.082, 0), k(-.0815, .054)], s, PR, POD)
    return M

# ---------- the loose things: they stand on the pot, z = out
def antenna():
    M = Mesh(); M.lathe('metal', [(.026, -.010), (0, .018)], 6); M.tube('metal', [(.0135 * np.cos(TAU * 1.6 * t), .0135 * np.sin(TAU * 1.6 * t), .006 + .080 * t) for t in np.linspace(0, 1, 8)], .0085, 3, (None, None)); M.ball('glow', .033, 7, 4, None, (0, 0, .110)); return M
def propeller():
    M = Mesh(); M.lathe('metal', [(.020, -.012), (.012, .060)], 6); P = Mesh(); P.lathe('dark', [(.022, -.008), (.021, .012), (0, .026)], 7)
    for i in range(3): P.slab('glow' if i == 0 else 'shell', [(-.010, .012), (.014, .012), (.036, .066), (.018, .094), (-.020, .090), (-.024, .056)], .010, rz(120 * i) @ ry(18))
    return M, P
def flap():
    M = Mesh(); M.tube('dark', [(-.038, 0, 0), (.038, 0, 0)], .0130, 6, ('flat', 'flat'), up=(0, 0, 1.)); M.pillow('shell', soft([(-.036, .004), (.036, .004), (.043, .088), (-.043, .088)], [0, 0, .030, .030], 2), .021, .007, None, (0, 0, .002)); M.lathe('glow', [(.018, .012), (0, .0165)], 8, None, (0, .050, 0)); return M
LD = U(np.array([-.84, .46, -.28])); LO = U(LD * .8 + np.array([-.05, .62, 0])); LAT = POD + PR @ (LD * .0890 * PK)      # where the loose thing stands: on his right side, a little to the back; it points up and out

def jelly(n):   # the goo runs down the pot from the top in drips; at the back it stops above the screen
    M = Mesh(); a = np.arange(n) / n * TAU; V, N, T = [], [], []; e = np.where(np.arange(n) % 2 == 0, 78, 52) if n > 9 else np.full(n, 58); e = e - 16 * np.maximum(0, np.sin(a)) ** 2      # a: 0 = left, 90 = back
    for th, h in ((np.full(n, 20.), .007), (np.full(n, 42.), .009), (e, .007), (e + 3, -.004)):
        for x, u in zip(a, np.radians(th)):
            d = np.array([np.sin(u) * np.cos(x), np.cos(u), -np.sin(u) * np.sin(x)]); ax = PR.T @ d; lo, hi = 0., .12      # the skin of the pot in this direction
            for _ in range(24): m = (lo + hi) / 2; w = ax * m; lo, hi = (m, hi) if np.hypot(w[0], w[1]) < prof(w[2]) and w[2] < .086 else (lo, m)
            V.append(POD + d * (lo * PK + h)); N.append(d if h > 0 else U(d * .3 - np.array([0, .9, 0])))
    for i in range(3):
        for j in range(n): u, v = i * n + j, i * n + (j + 1) % n; T += [(u, v, u + n), (v, v + n, u + n)]
    V, N, T = np.array(V), np.array(N), np.array(T); f = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); T = T[:, ::-1] if (f * N[T[:, 0]]).sum(1)[:2 * n].sum() < 0 else T; return M.add('glow', V, N, T)

def nodes(n, q, end, s):
    d = ALL[n](q); M = base(q, s); own = 'frame' in d; fa, R = d.get('frame', (np.zeros(3), UP)); fa = np.asarray(fa, float); at = FOOT + fa * HK; pop = Mesh(); mv = {m[0]: m for m in d['move']}; move = []
    if d.get('K'): M.join(d['K'], None, FOOT, HK)
    if d.get('jelly'): M.join(jelly(d['jelly']))
    if d.get('H'): pop.join(d['H'], R.T, -R.T @ fa * HK, HK)
    kids = []; F = np.eye(3) if own else R.T
    for nm, p, m in d['moves']:
        P = F @ (np.asarray(p, float) - (0 if own else fa)) * HK; kids.append(dict(name=f'{n}_{nm}{end}', at=P, mesh=scaled(m, F))); w, what, ax, a, b = mv[nm]
        if what == 'position': o = P['xyz'.index(ax)]; a, b = o + a * HK, o + b * HK
        move.append([w, what, ax, round(float(a), 4), round(float(b), 4)])
    out = [dict(name=f'{n}_body{end}', mesh=M), dict(name=f'{n}_pop{end}', at=at, q=quat(R), mesh=pop if d.get('H') else None, kids=kids)]; T = pop.tris() + sum(k['mesh'].tris() for k in kids); d['move'] = move
    if q:
        out.append(dict(name=f'{n}_screen', at=POD + PR @ np.array([0, 0, -.0833 * PK]), q=quat(SCR), mesh=d['screen'])); T += d['screen'].tris(); lo = d['loose']
        if lo == 'propeller': m, pr = propeller(); L = look(LO); M.join(m, L, LAT); out.append(dict(name=f'{n}_loose', at=LAT + LO * .060, q=quat(L), mesh=pr)); T += pr.tris()
        elif lo == 'antenna': m = antenna(); out.append(dict(name=f'{n}_loose', at=LAT, q=quat(look(LO)), mesh=m)); T += m.tris()
        else: m = flap(); y = U(LO + LD * .35); x = U(np.cross(y, LD)); out.append(dict(name=f'{n}_loose', at=LAT + LD * .004, q=quat(np.stack([x, y, np.cross(x, y)], 1)), mesh=m)); T += m.tris()
    return out, T + M.tris(), d
def scaled(m, F): return Mesh().join(m, F, k=HK)
def fit(n, q, end, top, corners):   # as round a pot as the triangles allow
    for s in corners:
        r = nodes(n, q, end, s)
        if r[1] <= top: break
    return (*r, s)
def tree():
    out = []
    for n in ALL:
        a, t, d, s = fit(n, 1, '', 1000, (22, 20, 18, 16, 14)); b, u, _, v = fit(n, 0, '_far', 250, (12, 10, 9, 8)); print(f'{n:9s} near {t:5d} (pot {s})  far {u:4d} (pot {v})', 'TOO MANY' if t > 1000 or u > 250 else '')
        tp, td = d['tip']; tp = FOOT + np.asarray(tp, float) * HK; out.append(dict(name=n, kids=[*a, *b, dict(name=f'{n}_tip', at=tp, q=quat(look(td)))], extras={'move': d['move'], 'pop': round(d['pop'] * HK, 3), 'loose': d['loose'], 'reads': d['word'], **({'glow': d['glow']} if 'glow' in d else {})}))
    return out
if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__)); p = sys.argv[1] if len(sys.argv) > 1 else here + '/../../shared/future/models/gadgets.glb'; os.makedirs(os.path.dirname(p), exist_ok=True); T = tree(); glb(p, T); print(os.path.normpath(p), os.path.getsize(p))
    if len(sys.argv) < 2: json.dump(dict(hold=json.load(open(here + '/hands/hold.json')), pose=dict(carry=dict(R=[.55, -.85, .12], ER=[.2, .2, -.95], t=[0, .6]), use=dict(R=[.8, -.2, .5], ER=[.4, -.9, -.1], t=[0, .25])), gadgets={t['name']: t['extras'] for t in T}), open(here + '/../../shared/future/models/gadgets.json', 'w', newline='\n'), separators=(',', ':'))      # how each hand holds it, what moves
