"""One picture of the arena: puts Foxino into the scene and writes the camera and the light. Plain Python, no Blender.
  python shot.py <arena.scn> <view name> <out.scn> <out.json>"""
import json, pickle, sys
import numpy as np
sys.dont_write_bytecode = True
from nl_io import Scene

src, name, oscn, ojs = sys.argv[1:5]
S = Scene()
S.items, S.tex, S.puffs, S.blob, S.size = pickle.load(open(src.replace('.scn', '.pkl'), 'rb'))
M = json.load(open(src.replace('.scn', '.json')))
fox = np.load(src.replace('.scn', '-fox.npz'))
unit = lambda v: np.asarray(v, float) / np.linalg.norm(v)
lin = lambda h: np.array([(c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))])


def basis(yaw, pitch, roll):
    f = np.array([np.sin(yaw) * np.cos(pitch), np.cos(yaw) * np.cos(pitch), np.sin(pitch)])
    r = unit(np.cross(f, [0, 0, 1.])); u = np.cross(r, f)
    c, s = np.cos(roll), np.sin(roll)
    return r * c + u * s, u * c - r * s, f


def screen(p, eye, B, fov, asp):
    d = np.asarray(p, float) - eye; k = 1 / np.tan(np.radians(fov / 2)) / 2; z = d @ B[2]
    return np.array([.5 + d @ B[0] / z * k / asp, .5 - d @ B[1] / z * k])


def solve(eye, fov, asp, a, wa, b, wb, start=(.4, .1, .2)):
    """turn the camera until point a lies at wa (x, y on the picture) and point b at wb (x only)"""
    q = np.array(start, float)
    f = lambda q: np.concatenate([screen(a, eye, basis(*q), fov, asp) - wa, screen(b, eye, basis(*q), fov, asp)[:1] - wb])
    for _ in range(60):
        e = f(q); J = np.stack([(f(q + np.eye(3)[i] * 1e-4) - e) / 1e-4 for i in range(3)], 1)
        q = q - np.linalg.solve(J, e) * .7
    return q


def rot(rx, ry, rz):
    a, b, c = np.radians([rx, ry, rz])
    X = np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]]); Y = np.array([[np.cos(b), 0, np.sin(b)], [0, 1, 0], [-np.sin(b), 0, np.cos(b)]]); Z = np.array([[np.cos(c), -np.sin(c), 0], [np.sin(c), np.cos(c), 0], [0, 0, 1]])
    return Y @ X @ Z


def put_fox(R, at, k=1.35):
    V, N, U, F = (fox[c] for c in 'VNUF')
    c = np.array([0, 0, .30])
    P = (V - c) @ R.T * k + at; Q = N @ R.T
    base = np.zeros(len(F), bool); base[:212] = N[F[:212]].mean(1)[:, 2] < -.35
    S.add('fox', P, Q, F[~base], None, U, mat='toy', tex=0, rim=1.7, lum=.16, haze=0)
    # the base of the board, bright: orange, a cream blade, violet ends (Blender E makes the real boards)
    fb = F[base]; x, y = V[:, 0], V[:, 1]
    o, cr, vi = lin('#FF8A1E'), lin('#FFF1D2'), lin('#6B3BE8')
    # finer triangles, so the colours have clean edges
    VV, NN, CC, FF = [], [], [], []
    for t in fb:
        A, B, C = V[t]; n = 14
        for i in range(n):
            for j in range(n - i):
                for tri in (((i, j), (i + 1, j), (i, j + 1)),) + ((((i + 1, j), (i + 1, j + 1), (i, j + 1)),) if j < n - i - 1 else ()):
                    pts = [A + (B - A) * a / n + (C - A) * b / n for a, b in tri]; m = np.mean(pts, 0); w = m[0] + m[1] * .9
                    c = vi if abs(m[0]) > .335 else cr if (abs(w) < .055 or .095 < abs(w) < .125) else o
                    for p in pts: FF.append(len(VV)); VV.append(p); NN.append(N[t].mean(0)); CC.append(c)
    S.add('foxbase', (np.array(VV) - [0, 0, .30]) @ R.T * k + at, np.array(NN) @ R.T, np.array(FF).reshape(-1, 3), np.array(CC), mat='toy', rim=1.2, lum=.22, haze=0, shiny=.25, gloss=30)


exec(open(__file__.replace('shot.py', 'views.py'), encoding='utf8').read())
view = VIEWS[name]()
S.save(oscn)
json.dump(view, open(ojs, 'w'), indent=1)
