"""the skeleton of penalty/models/foxino-football.glb (65 bones, untouched) + EarL, EarR, Curl; reads Blender E's move files; poses a mesh.
Body coordinates (fx_body) = the file's world minus C."""
import json, struct, os, sys, numpy as np
from fx_lib import *
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(HERE)); PRE = 'mixamorig:'
def quatm(q):
    x, y, z, w = np.moveaxis(np.asarray(q, float), -1, 0); return np.stack([np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], -1), np.stack([2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], -1), np.stack([2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], -1)], -2)
def trs(q):
    if 'matrix' in q: return np.array(q['matrix'], float).reshape(4, 4).T
    M = np.eye(4); M[:3, :3] = quatm(q.get('rotation', [0, 0, 0, 1])) * np.array(q.get('scale', [1, 1, 1])); M[:3, 3] = q.get('translation', [0, 0, 0]); return M
b = open(REPO + '/penalty/models/foxino-football.glb', 'rb').read(); n = struct.unpack_from('<I', b, 12)[0]; J = json.loads(b[20:20 + n]); JN = J['nodes']; joints = J['skins'][0]['joints']; PAR = {c: i for i, q in enumerate(JN) for c in q.get('children', [])}
short = lambda s: s.split(':')[-1].replace('mixamorig', '')
NAMES = [short(JN[k]['name']) for k in joints]; RAW = [JN[k]['name'] for k in joints]
def world(k): M = trs(JN[k]); return M if k not in PAR else world(PAR[k]) @ M
W0 = {short(JN[k]['name']): world(k) for k in joints}; ROOT = joints[NAMES.index('Hips')]; BASE = world(PAR[ROOT]) if ROOT in PAR else np.eye(4); LOC = {short(JN[k]['name']): trs(JN[k]) for k in joints}; UP = {short(JN[k]['name']): (short(JN[PAR[k]]['name']) if PAR.get(k) in joints else None) for k in joints}
C = np.array([W0['Hips'][0, 3], 0, W0['Head'][2, 3]]); HS, HO = 1.05, A(0, .670, 0)          # size of the head and place of its joint in fx_build
EXTRA = {'EarL': A(.098, .148, -.028), 'EarR': A(-.098, .148, -.028), 'Curl': A(.0, .182, .030)}          # in head coordinates; their axes are the world's at rest (x his left, y up, z where he looks)
for k, p in EXTRA.items(): M = np.eye(4); M[:3, 3] = p * HS + HO + C; W0[k] = M; UP[k] = 'Head'; LOC[k] = np.linalg.inv(W0['Head']) @ M; NAMES.append(k)
IX = {k: i for i, k in enumerate(NAMES)}; ORDER = sorted(NAMES, key=lambda k: (lambda f: f(f, k))(lambda f, q: 0 if UP[q] is None else 1 + f(f, UP[q]))); INV = {k: np.linalg.inv(W0[k]) for k in NAMES}
def W(c):
    """rows of weights from a cage's dicts"""
    M = np.zeros((len(c.w), len(NAMES)))
    for i, d in enumerate(c.w):
        for k, v in (d or {}).items(): M[i, IX[k]] += v
    s = M.sum(1, keepdims=True); return M / np.where(s > 0, s, 1)
def one(n, **k): M = np.zeros((n, len(NAMES))); [M.__setitem__((slice(None), IX[a]), v) for a, v in k.items()]; return M
SW = [IX[k.replace('Left', '#').replace('Right', 'Left').replace('#', 'Right') if k[:3] != 'Ear' else ('EarR' if k == 'EarL' else 'EarL')] for k in NAMES]
swap = lambda M: M[:, SW]
def four(M, k=4):
    """the four strongest bones per point, in 255ths"""
    i = np.argsort(-M, 1)[:, :k]; w = np.take_along_axis(M, i, 1); w = w / w.sum(1, keepdims=True); q = np.floor(w * 255); r = 255 - q.sum(1); o = np.argsort(-(w * 255 - q), 1)
    for a in range(k): q[np.arange(len(q)), o[:, a]] += (r > a)
    i = np.where(q > 0, i, 0); return i, q.astype(int)
class Moves:
    def __init__(s, path):
        b = open(path, 'rb').read(); n = struct.unpack_from('<I', b, 4)[0]; s.H = json.loads(b[8:8 + n]); s.b = b; s.o = 8 + n; s.m = s.H['moves']; s.fist = None
    def use(s, path):
        """the grip and the fist of the new hand (fx_fist.py)"""
        g = json.load(open(path)); s.fist = g['fist']; s.H['grip'] = g['grip']; return s
    def at(s, name, t):
        """bones (world, body coordinates: rest -> pose) and the ball / racket"""
        m = s.m[name]; last = m['n'] - 1; x = t / m['T'] * last; x = x % last if m.get('loop') else min(max(x, 0), last); f = min(int(x), last - 1); st = s.H['step']; B = s.H['bones']; Q = 32767 / 2 ** -.5 * .999
        def row(f):
            a = np.frombuffer(s.b, '<i2', 3 + 3 * len(B), s.o + m['at'] + f * st).astype(int); q = a[3:].reshape(-1, 3); k = (q[:, 0] & 1) + 2 * (q[:, 1] & 1); v = np.stack([(q[:, 0] & ~1) / Q, (q[:, 1] & ~1) / Q, q[:, 2] / Q], 1); w = np.sqrt(np.maximum(0, 1 - (v ** 2).sum(1))); R = np.zeros((len(B), 4))
            for i in range(len(B)): R[i] = np.insert(v[i], k[i], w[i])
            return a[:3] / 16384, R, np.frombuffer(s.b, 'u1', 4, s.o + m['at'] + f * st + st - 4) / 200
        u = x - f; p0, q0, c0 = row(f); p1, q1, c1 = row(f + 1); q1 = q1 * np.sign((q0 * q1).sum(1, keepdims=True) + 1e-12); q = q0 * (1 - u) + q1 * u; q /= np.linalg.norm(q, axis=1, keepdims=True); c = c0 * (1 - u) + c1 * u; L = {}
        for k, r in zip(B, q): M = LOC[k].copy(); sc = np.linalg.norm(M[:3, :3], axis=0); M[:3, :3] = quatm(r) * sc; L[k] = M
        L['Hips'][:3, 3] = p0 * (1 - u) + p1 * u
        for k, (x, y, z, most) in s.H['fingers'].items():
            a = np.radians(most) * c[(0 if k[0] == 'L' else 1) + (2 if 'Index' in k else 0)] / 2; ax = unit(A(x, y, z)); M = np.eye(4); q = np.append(ax * np.sin(a), np.cos(a))
            if s.fist and k in s.fist: h = min(1., c[1 + (2 if 'Index' in k else 0)] / .72); f = np.array(s.fist[k]); th = 2 * np.arccos(np.clip(f[3], -1, 1)) * h / 2; q = np.append(unit(f[:3] + 1e-12) * np.sin(th), np.cos(th))
            M[:3, :3] = quatm(q); L[k] = LOC[k] @ M
        return pose(L)
    def grip(s, P):
        g = s.H['grip']; M = np.eye(4); M[:3, :3] = quatm(g[3:7]); M[:3, 3] = g[:3]; return P['#']['RightHand'] @ M
def pose(L):
    """L: changed local matrices -> skin matrices (len(NAMES), 4, 4) in body coordinates; '#': the bones' worlds in the file"""
    X = {}
    for k in ORDER: X[k] = (BASE if UP[k] is None else X[UP[k]]) @ L.get(k, LOC[k])
    T0, T1 = np.eye(4), np.eye(4); T0[:3, 3] = C; T1[:3, 3] = -C; return {'S': np.array([T1 @ X[k] @ INV[k] @ T0 for k in NAMES]), '#': X}
def skin(V, N, idx, w, P):
    M = (P['S'][idx] * (w / 255.)[..., None, None]).sum(1); v = np.einsum('nij,nj->ni', M[:, :3, :3], V) + M[:, :3, 3]; return v, unit(np.einsum('nij,nj->ni', M[:, :3, :3], N))
