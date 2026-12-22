"""A rider on the toy bike as items for tb_look.render. Rider files are read as plain copies (mtb-bike/glbio.mjs decode)."""
import os, sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'jetski-carve')]
from jr_rig import Rider, qrot, qinv, qmul, axis, mix, slerp, qexp, qlog
from tb_bike import *
import tb_look as K
FLIP = np.array([-1, 1, -1.]); PIV = {'frame': np.zeros(3), 'pegs': np.zeros(3), 'crank': BB, 'pedal_L': BB + [.072, 0, -PED], 'pedal_R': BB + [-.072, 0, PED], 'wheel_front': AF, 'wheel_rear': AR, 'fork_bars': np.array([0, .19, .203])}


def normals(p):
    n = np.zeros_like(p.v)
    for f in p.f:
        a = p.v[list(f)]; c = np.zeros(3)
        for i in range(1, len(f) - 1): c += np.cross(a[i] - a[0], a[i + 1] - a[0])
        n[list(f)] += c
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
tris = lambda F: np.array([(f[0], f[i], f[i + 1]) for f in F for i in range(1, len(f) - 1)])


def paint(p, st):
    z = p.zone; r = K.lin(RAMP[st['MSA'.index(z)] if z in 'MSA' else {'T': 'tyre', 'L': 'lens'}[z]]); y = p.v[:, 1]; N = normals(p); t = np.full(len(y), .6) if p.node == 'wheel' else np.clip(.5 * (y - y.min()) / max(np.ptp(y), 1e-6) + .25 * N[:, 1] + .25, 0, 1)
    return np.stack([np.interp(t, [0, .4, .74, 1], r[[2, 1, 1, 0], j]) for j in range(3)], 1), N


class OnBike:
    def __init__(s, who, folder, L=0):
        s.r = Rider(f'{folder}/{who}-dec.glb'); s.who = who; s.tex = dict(np.load(f'{folder}/{who}-tex.npz')); P, W = bike(who, L) if L != 'lite' else __import__('tb_lite').bike(who); s.parts = []
        for p in P: s.parts.append((p.node if p.node in PIV else 'frame', p.v - PIV[p.node], p))
        for p in W: s.parts += [('wheel_front', p.v, p), ('wheel_rear', p.v, p)]
        s.col = {id(p): paint(p, SETS[who]) for _, _, p in s.parts}

    def items(s, pose, steer=0, roll=0, k=1.3, at=(0, 0, 0)):
        r = s.r; T, R_ = pose; P, Q = r.fk(T, R_); o = []; b = r.ix['mtb_bike']; S = r.SW[b]
        for i, kk, V, N, F in r.skin(T, R_):
            if 'skin' not in r.N[i]: continue
            n = f'{i}_{kk}'; o.append((V, N, F, (s.tex['u' + n], s.tex['t' + n]) if 't' + n in s.tex else np.tile(s.tex['f' + n][:3], (len(V), 1))))
        fq = axis(np.array([0, .9409, .3386]), np.degrees(steer))
        for node, v, p in s.parts:
            i = r.ix[node if node != 'pegs' else 'frame']; q, c = Q[i], P[i]
            if node == 'pegs': q, c = Q[r.ix['frame']], P[r.ix['frame']]
            C, N = s.col[id(p)]; V, M = v * FLIP * S, N * FLIP
            if steer and node in ('fork_bars', 'wheel_front'):
                f = r.ix['fork_bars']; off = P[i] - P[f]; q = qmul(qmul(Q[f], fq), qmul(qinv(Q[f]), Q[i])); c = P[f] + qrot(qmul(qmul(Q[f], fq), qinv(Q[f])), off)
            o.append((qrot(q, V) + c, qrot(q, M), tris(p.f), C))
        rq = axis([0, 0, 1], roll); return [(qrot(rq, V * k) + at, qrot(rq, N), F, C) for V, N, F, C in o]


def chase(x=0, z=0, fov=50, down=17, back=3.6, look=.85):
    a = np.radians(down); return (x, look + back * np.sin(a), z - back * np.cos(a)), (x, look, z), fov
