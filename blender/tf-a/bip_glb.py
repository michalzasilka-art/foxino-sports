"""The finished file: colours with soft shade in the corners, three distances, one GLB (numpy only, a few seconds):  python bip_glb.py <out.glb>
Nodes: body, heart (child of body), ball, armL, armR, eye, pupil, lidT, lidB, top_lamp, top_propeller, top_spoon, top_star, top_phones, top_cap; further away the same with _1 and _2.   Meshes are called m-<node>, so no name of a mesh looks like the name of a node.
Materials, all white, the colour is in COLOR_0 (linear):  colour_tint = takes the colour of the Bip whole · glow_tint = the heart, a lamp in his colour · shell, dark, metal, glow, shell_iris (honey gold, the same for all), colour_star = their own colour. The first word is the kind of shared/future/future.js"""
import sys, json, struct; import bip as B, tops; from bip_lib import *
lin = lambda h: np.array([(c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))])
OWN = dict(tint='FFFFFF', iris='FFFFFF', heart='FFFFFF', shell='F6F1EA', dark='262A45', metal='DDE0E8', glow='FFE3A0', star='F7B02E'); NAME = dict(tint='colour_tint', iris='shell_iris', heart='glow_tint', star='colour_star')
HONEY = np.array([lin(h) for h in ('FFCB57', 'F9AE2B', 'E18A14', 'A9590B')])
q = np.arange(40) + .5; _r, _f = np.sqrt(q / 40), q * 2.39996; RAYS = np.c_[_r * np.cos(_f), _r * np.sin(_f), np.sqrt(1 - q / 40)]


def shadow(V, N, T, far=.075):
    """how open the sky is over every point: 1 = free, 0 = closed (things further than `far` do not count)"""
    a, b, c = T; e1, e2 = b - a, c - a; out = np.ones(len(V)); t1 = unit(np.cross(N, np.where(abs(N[:, 1:2]) < .9, Y3, X3))); t2 = np.cross(N, t1); O = V + N * .0012
    for k in range(0, len(V), 40):
        s = slice(k, k + 40); o = O[s][:, None]; d = RAYS[None, :, :1] * t1[s][:, None] + RAYS[None, :, 1:2] * t2[s][:, None] + RAYS[None, :, 2:] * N[s][:, None]; hit = np.zeros(d.shape[:2])
        near = (np.linalg.norm(((a + b + c) / 3)[None] - O[s].mean(0), axis=2)[0] < far + .16); E1, E2, P = e1[near], e2[near], a[near]
        for j in range(d.shape[1]):
            h = np.cross(d[:, j][:, None], E2[None]); det = (E1[None] * h).sum(2); det = np.where(abs(det) < 1e-14, 1e-14, det); z = o - P[None]; u = (z * h).sum(2) / det; w = np.cross(z, E1[None]); v = (w * d[:, j][:, None]).sum(2) / det; t = (E2[None] * w).sum(2) / det; ok = (u > -1e-6) & (v > -1e-6) & (u + v < 1 + 1e-6) & (t > 1e-6) & (t < far); hit[:, j] = np.where(ok, 1 - t / far, 0).max(1)
        out[s] = 1 - hit.mean(1)
    return out
def even(m, l, dark=.42):
    """points of the body that lie under the fold, the belly or the hatch are never seen, but their darkness would run out over the edge: they take the light of their neighbours"""
    l = l.copy(); _, w = np.unique(np.round(m.V, 5), axis=0, return_inverse=True); w = w.reshape(-1); L = np.full(w.max() + 1, 9.); np.minimum.at(L, w, l); E = np.concatenate([m.F[:, [0, 1]], m.F[:, [1, 2]], m.F[:, [2, 0]]])[np.tile(m.m == 'tint', 3)]; E = np.unique(np.sort(w[E], 1), axis=0); bad = L < dark
    for _ in range(4):
        s, c = np.zeros(len(L)), np.zeros(len(L))
        for a, b in ((0, 1), (1, 0)): ok = ~bad[E[:, a]]; np.add.at(s, E[ok, b], L[E[ok, a]]); np.add.at(c, E[ok, b], 1)
        new = bad & (c > 0); L[new] = s[new] / c[new]; bad &= ~new
    t = np.zeros(len(l), bool); t[np.unique(m.F[m.m == 'tint'])] = True; return np.where(t & (l < dark), np.maximum(L[w], dark), l)
tri = lambda m: (m.V[m.F[:, 0]], m.V[m.F[:, 1]], m.V[m.F[:, 2]])


def paint(m, name, light=None, E=None):
    """one Mesh -> [(material, V, N, C, F)]: every material has its own points"""
    out = []; light = np.ones(len(m.V)) if light is None else light
    for mat in dict.fromkeys(m.m):
        F = m.F[m.m == mat]; u, inv = np.unique(F, return_inverse=True); V, N = m.V[u], m.N[u]; mt = 'heart' if name == 'heart' else mat; c = np.tile(lin(OWN[mt]), (len(u), 1)); l = light[u]
        if mt == 'tint': c *= (.93 + .07 * np.clip((V[:, 1:2] - .12) / .25, 0, 1)) * (.86 if name.startswith('lid') else 1)
        if mt == 'iris': a = np.degrees(np.arccos(np.clip(unit(V - E) @ E_DIR, -1, 1))); a = a * 48 / a.max(); c = np.stack([np.interp(a, [30, 38, 44, 48], HONEY[:, k]) for k in range(3)], 1)
        if name == 'eye': c = np.tile(lin('FFF8EA'), (len(u), 1))          # a warm white
        if mt == 'dark' and name == 'pupil': a = np.degrees(np.arccos(np.clip(unit(V - E) @ E_DIR, -1, 1))); c = c * np.interp(a, [0, 15, 30], [1.25, .95, .55])[:, None]
        if mt == 'glow': y = np.clip((V[:, 1:2] - V[:, 1].min()) / max(np.ptp(V[:, 1]), 1e-6), 0, 1); w = np.clip(1.6 * y - .1 + .35 * N[:, 1:2], 0, 1); c = lin('FFB84A') * (1 - w) + lin('FFF3CC') * w          # deep and warm at its foot, bright at the top: a bulb, not a flat disc
        if mt == 'heart': c = c * (.80 + .20 * np.clip((V[:, 1:2] - V[:, 1].min()) / np.ptp(V[:, 1]), 0, 1))
        if mt != 'glow' and mt != 'heart': s = np.clip(.34 + .66 * l, 0, 1)[:, None]; c = c * (s ** (A(.92, 1.06, .96) if mt != 'tint' else A(1, 1, 1)))
        out.append((mat if name != 'heart' else 'heart', V, N, np.clip(c, 0, 1), inv.reshape(-1, 3)))
    return out


def everything(lod):
    """{node: ([(material, V, N, C, F)], origin)} with the light worked out"""
    global E_DIR; P = B.build(lod); T = {n: tops.build(n, lod) for n in tops.NAMES}; out = {}; body, E = P['body'][0], P['eye'][1]; tip = P['pupil'][0].V; E_DIR = unit(P['pupil'][0].N[np.argmax(np.linalg.norm(tip - tip.mean(0), axis=1) * 0 + (unit(tip - E) @ unit(P['pupil'][0].N.mean(0))))])
    solid = [tri(body), tri(P['eye'][0]), tri(P['ball'][0])]; S = tuple(np.concatenate(x) for x in zip(*solid)); out['body'] = (paint(body, 'body', even(body, shadow(body.V, body.N, S))), P['body'][1]); out['eye'] = (paint(P['eye'][0], 'eye', shadow(P['eye'][0].V, P['eye'][0].N, S)), E)
    for k in ('ball', 'heart', 'armL', 'armR', 'pupil', 'lidT', 'lidB'):
        if k in P: m, o = P[k]; l = np.interp(m.V[:, 1] - o[1], [-.05, .0, .02], [1, .86, .72]) if k.startswith('arm') else None; out[k] = (paint(m, k, l, E), o)
    for n, (m, o) in T.items(): m = m.move(t=o); s = tuple(np.concatenate(x) for x in zip(tri(m), tri(body))); out['top_' + n] = (paint(m, n, shadow(m.V, m.N, s)), o)
    return out


class Glb:
    def __init__(s): s.j = dict(asset=dict(version='2.0', generator='bip_glb.py'), scene=0, scenes=[dict(nodes=[], name='bips')], nodes=[], meshes=[], materials=[], accessors=[], bufferViews=[], buffers=[]); s.d = []; s.mat = {}
    def put(s, a, typ, target, mm=False):
        a = np.ascontiguousarray(a); s.j['bufferViews'].append(dict(buffer=0, byteLength=a.nbytes, target=target)); s.d.append(a.tobytes()); q = dict(bufferView=len(s.d) - 1, componentType={'uint16': 5123, 'float32': 5126}[a.dtype.name], count=len(a), type=typ)
        if mm: q['min'], q['max'] = a.min(0).tolist(), a.max(0).tolist()
        s.j['accessors'].append(q); return len(s.j['accessors']) - 1
    def material(s, k):
        if k not in s.mat: s.mat[k] = len(s.mat); s.j['materials'].append(dict(name=NAME.get(k, k), pbrMetallicRoughness=dict(baseColorFactor=[1, 1, 1, 1], metallicFactor=1. if k == 'metal' else 0., roughnessFactor=dict(metal=.25, dark=.35, star=.3).get(k, .30)), **({'emissiveFactor': [.6, .5, .3]} if k in ('glow', 'heart') else {})))
        return s.mat[k]
    def node(s, name, parts, o, parent=None, po=0.):
        pr = [dict(attributes=dict(POSITION=s.put((V - o).astype('f4'), 'VEC3', 34962, True), NORMAL=s.put(unit(N).astype('f4'), 'VEC3', 34962), COLOR_0=s.put(C.astype('f4'), 'VEC3', 34962)), indices=s.put(F.reshape(-1).astype('u2'), 'SCALAR', 34963), material=s.material(m)) for m, V, N, C, F in parts]; s.j['meshes'].append(dict(name='m-' + name.replace('_', '-'), primitives=pr)); s.j['nodes'].append(dict(name=name, mesh=len(s.j['meshes']) - 1, translation=[round(float(x), 6) for x in o - po])); i = len(s.j['nodes']) - 1; (s.j['scenes'][0]['nodes'] if parent is None else s.j['nodes'][parent].setdefault('children', [])).append(i); return i
    def save(s, f):
        b = b''
        for v, d in zip(s.j['bufferViews'], s.d): v['byteOffset'] = len(b); b += d + b'\0' * (-len(d) % 4)
        s.j['buffers'] = [dict(byteLength=len(b))]; t = json.dumps(s.j, separators=(',', ':')).encode(); t += b' ' * (-len(t) % 4); open(f, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(t) + len(b)) + struct.pack('<I4s', len(t), b'JSON') + t + struct.pack('<I4s', len(b), b'BIN\0') + b); return 28 + len(t) + len(b)


if __name__ == '__main__':
    g = Glb()
    for lod in range(3):
        P = everything(lod); tail = '_%d' % lod if lod else ''; b = g.node('body' + tail, *P['body']); n = lambda k: sum(len(p[4]) for p in P[k][0])
        for k in P:
            if k != 'body': g.node(k + tail, *P[k], **(dict(parent=b, po=P['body'][1]) if k == 'heart' else {}))
        main = sum(n(k) for k in P if not k.startswith('top_')); print('distance', lod, 'without a top', main, '| tops', {k[4:]: n(k) for k in P if k.startswith('top_')}); lod or print({k: [round(float(x), 4) for x in P[k][1]] for k in P})
    print(sys.argv[1], g.save(sys.argv[1]) // 1024, 'KB', len(g.j['nodes']), 'nodes', [m['name'] for m in g.j['materials']])
