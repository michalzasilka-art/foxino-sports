"""The finished rider file: python hr_pack.py <out.glb> [clip names, comma]
foxino-hp3.glb = the shipped foxino-snowrider.glb: body, skin, face keys and colour picture byte for byte, the skeleton as it was; all old clips and the old board are out;
new: board, goggles, open helmet, knee guards as ONE skinned piece ('Gear', M_ToyShiny, vertex colours) + the see-through pane ('GearPane', M_ToyGlass), the face key 'Fierce', the clips of hr_clips.py and hr_tricks.py."""
from hr_draft import *
from hr_tricks import CLIPS
FIERCE = dict(stance_idle=.35, ride=.55, steep=.8, tuck=1, carve_right=.85, carve_left=.85, crouch=.9, pump=.7, pop=1, air=.6, land=.8, land_deep=1, wobble=1, look_back=.5, brake=.6, cheer=0.)
CTS = {'uint8': 5121, 'int8': 5120, 'uint16': 5123, 'float32': 5126, 'int16': 5122}


def thin(t, v, p, tol):
    """keeps only the keys that are needed: tol = degrees or metres (Blender A's tb_pack.py)"""
    keep = [0, len(v) - 1]; st = [(0, len(v) - 1)]
    while st:
        a, b = st.pop()
        if b - a < 2: continue
        i = np.arange(a + 1, b); w = ((t[i] - t[a]) / (t[b] - t[a]))[:, None]
        e = np.degrees(np.linalg.norm(qlog(qmul(qinv(slerp(np.repeat(v[a][None], len(i), 0), np.repeat(v[b][None], len(i), 0), w)), v[i])), axis=1)) if p == 'rotation' else np.abs(v[a] * (1 - w) + v[b] * w - v[i]).max(1)
        if e.max() > tol or (p == 'rotation' and np.degrees(np.linalg.norm(qlog(qmul(qinv(v[a]), v[b])))) > 100): k = int(i[e.argmax()]) if e.max() > tol else (a + b) // 2; keep.append(k); st += [(a, k), (k, b)]
    k = np.array(sorted(set(keep))); return t[k], v[k]


def fierce(r, body):
    """one more face key (Blender A's recipe): teeth together, corners back, eyes narrow, brows down to the nose; made for MouthClosed = 1"""
    s = next(x for x in r.skins() if x[0] == body); m = r.j['meshes'][r.N[body]['mesh']]; T = m['primitives'][s[1]]['targets']; nm = m['extras']['targetNames']; g = lambda k: {n: sparse(r, t[k]) if 'sparse' in r.j['accessors'][t[k]] else r.acc(t[k]).astype(float) for n, t in zip(nm, T)}; k0 = r.N[body]['scale'][0]; raw = s[2] * k0; tg = {n: v * k0 for n, v in g('POSITION').items()}; tn = g('NORMAL')
    MIX = {'MouthClosed': -.52, 'MouthSmile': -.25, 'EyesClosed': .20}; d = sum(v * tg[n] for n, v in MIX.items()); brow = np.zeros((len(raw), 3)); z = .975 / 1.0
    for k in ('EyeClosedL', 'EyeClosedR'):
        q = np.abs(tg[k]).max(1) > 1e-3; lo, hi = raw[q].min(0), raw[q].max(0); c = np.array([(lo[0] + hi[0]) / 2, hi[1] + .012, hi[2]]); w = np.exp(-(((raw - c) / [(hi[0] - lo[0]) * .62, .020, .05]) ** 2).sum(1)); mid = r.N[body]['translation'][0]; side = np.sign(c[0] + mid); inn = np.clip(.5 - (raw[:, 0] - c[0]) * side / (hi[0] - lo[0]), 0, 1); brow += (w * (.003 + .010 * inn))[:, None] * [0, -1, .15]
    d = d + brow; d[np.linalg.norm(d, axis=1) < 5e-5] = 0; return d / k0, sum(v * tn[n] for n, v in MIX.items())


class Out:
    """the file while it is being put together: old pieces are copied byte for byte, new ones go behind them"""
    def __init__(s, r): s.j = json.loads(json.dumps(r.j)); s.d = [r.bin[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']] for v in s.j['bufferViews']]
    def view(s, a, target=None, stride=None): a = np.ascontiguousarray(a); s.j['bufferViews'].append(dict(buffer=0, byteLength=a.nbytes, **({'target': target} if target else {}), **({'byteStride': stride} if stride else {}))); s.d.append(a.tobytes()); return len(s.d) - 1
    def acc(s, a, typ, norm=False, target=None, mm=False, count=None):
        d = dict(bufferView=s.view(a, target, a.strides[0] if target == 34962 else None), componentType=CTS[a.dtype.name], count=count or len(a), type=typ)
        if norm: d['normalized'] = True
        if mm: d['min'], d['max'] = np.asarray(a.min(0), float).tolist(), np.asarray(a.max(0), float).tolist()
        s.j['accessors'].append(d); return len(s.j['accessors']) - 1

    def write(s, path):
        j = s.j; pr = [p for m in j['meshes'] for p in m['primitives']]
        def renum(key, used): m = {o: n for n, o in enumerate(sorted(used))}; j[key] = [j[key][o] for o in sorted(used)]; return m
        m = renum('meshes', {n['mesh'] for n in j['nodes'] if 'mesh' in n}); [n.update(mesh=m[n['mesh']]) for n in j['nodes'] if 'mesh' in n]; pr = [p for q in j['meshes'] for p in q['primitives']]
        A = {a for p in pr for a in [*p['attributes'].values(), p['indices'], *[v for t in p.get('targets', []) for v in t.values()]]} | {k['inverseBindMatrices'] for k in j['skins']} | {q[k] for a in j['animations'] for q in a['samplers'] for k in ('input', 'output')}; m = renum('accessors', A)
        for p in pr: p['attributes'] = {k: m[a] for k, a in p['attributes'].items()}; p['indices'] = m[p['indices']]; [t.update({k: m[v] for k, v in t.items()}) for t in p.get('targets', [])]
        for k in j['skins']: k['inverseBindMatrices'] = m[k['inverseBindMatrices']]
        for a in j['animations']: [q.update(input=m[q['input']], output=m[q['output']]) for q in a['samplers']]
        V = {a['bufferView'] for a in j['accessors'] if 'bufferView' in a} | {a['sparse'][k]['bufferView'] for a in j['accessors'] if 'sparse' in a for k in ('indices', 'values')} | {i['bufferView'] for i in j['images']}; D_ = [s.d[o] for o in sorted(V)]; m = renum('bufferViews', V)
        for a in j['accessors']:
            if 'bufferView' in a: a['bufferView'] = m[a['bufferView']]
            if 'sparse' in a: [a['sparse'][k].update(bufferView=m[a['sparse'][k]['bufferView']]) for k in ('indices', 'values')]
        for i in j['images']: i['bufferView'] = m[i['bufferView']]
        B = bytearray()
        for v, d in zip(j['bufferViews'], D_): B += b'\0' * (-len(B) % 4); v['byteOffset'] = len(B); B += d
        B += b'\0' * (-len(B) % 4); j['buffers'] = [dict(byteLength=len(B))]; open(path, 'wb').write(glb(j, B)); return len(B)


def gear_in(o, fox, body, nodes_under):
    """board, helmet, goggles, knee guards on the body's own skin: every piece fixed to one joint"""
    r = fox.r; r.skins(); P0, Q0 = fox.p.P0, fox.p.Q0; M = np.zeros((len(r.N), 4, 4)); M[:, :3, :3] = qmat(Q0) * r.SW[:, None, None]; M[:, :3, 3] = P0; M[:, 3, 3] = 1; j = o.j; jn = list(r.J); n = 0
    parts = [('Board', p, True) for p in fox.board] + [(b, p, False) for b, p in fox.gear]; j['materials'] += [dict(name='M_ToyShiny', pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=.45)), dict(name='M_ToyGlass', alphaMode='BLEND', pbrMetallicRoughness=dict(baseColorFactor=[*[round(float(c), 4) for c in fox.gear[0][1].col[0] * 0 + K.lin(K.h2('FF9A2E'))], .36], metallicFactor=0, roughnessFactor=.2))]; mt = len(j['materials'])
    for name, glass in (('Gear', False), ('GearPane', True)):
        if not any((p.mat == 'M_ToyGlass') == glass for _, p, _ in parts): continue                    # (the rivals' goggles have no see-through pane)
        X, N, C, J, F, k = [], [], [], [], [], 0
        for b, p, onboard in parts:
            if (p.mat == 'M_ToyGlass') != glass: continue
            i = r.ix[b]; A = np.linalg.inv(M[i] @ r.IBM[jn.index(i)]); V = p.V + P0[i] if onboard else p.V
            key = np.round(np.hstack([V, p.N, p.col]), 5); _, a, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); X.append(V[a] @ A[:3, :3].T + A[:3, 3]); nn = p.N[a] @ A[:3, :3].T; N.append(nn / np.linalg.norm(nn, axis=1, keepdims=True)); C.append(p.col[a]); J.append(np.full(len(a), jn.index(i))); F.append(inv.ravel()[p.F] + k); k += len(a)
        X, N, C, J, F = np.vstack(X), np.vstack(N), np.vstack(C), np.concatenate(J), np.vstack(F); n += len(F); J4 = np.zeros((len(J), 4), np.uint8); J4[:, 0] = J; W4 = np.zeros((len(J), 4), np.uint8); W4[:, 0] = 255; N4 = np.zeros((len(N), 4), np.int8); N4[:, :3] = np.round(N * 127)
        at = dict(POSITION=o.acc(X.astype(np.float32), 'VEC3', target=34962, mm=True), NORMAL=o.acc(N4, 'VEC3', True, 34962), JOINTS_0=o.acc(J4, 'VEC4', target=34962), WEIGHTS_0=o.acc(W4, 'VEC4', True, 34962))
        if not glass: C4 = np.full((len(C), 4), 255, np.uint8); C4[:, :3] = np.clip(np.round(C * 255), 0, 255); at['COLOR_0'] = o.acc(C4, 'VEC4', True, 34962)
        j['meshes'].append(dict(name=name, primitives=[dict(attributes=at, indices=o.acc(F.astype(np.uint16).reshape(-1, 1), 'SCALAR', target=34963, count=F.size), material=mt - 1 if glass else mt - 2)])); j['nodes'].append(dict(name=name, mesh=len(j['meshes']) - 1, skin=j['nodes'][body]['skin'])); j['nodes'][nodes_under]['children'].append(len(j['nodes']) - 1)
    if not any(p.mat == 'M_ToyGlass' for _, p, _ in parts): j['materials'].pop()
    return n


def boots(o, fox):
    """where the two boots stand on the board (place + turn in the board's own frame): sports/snow/models/hp3/boots.js reads it"""
    p = fox.p; X = p.X; T, R = p.local(CLIPS['ride'][2](0.)); W, Q = fox.r.fk(T, R); b = X['Board']; s = float(np.mean(fox.r.SW[b])); o.j['nodes'][b]['extras'] = dict(boots=[[round(float(v), 6) for v in (*(qrot(qinv(Q[b]), W[i] - W[b]) / s), *qmul(qinv(Q[b]), Q[i]))] for i in (X['LeftFoot'], X['RightFoot'])])


def animate(o, fox, body, names, tols=((.14, 4e-4), (.28, 7e-4))):
    """the clips, thinned; all keys in three shared pieces"""
    j = o.j; j['animations'] = []; share, seen = {}, {}; nm = j['meshes'][j['nodes'][body]['mesh']].get('extras', {}).get('targetNames', []); nk = len(nm); info = {}
    def put(a, typ, mm=False):
        a = np.round(np.clip(a, -1, 1) * 32767).astype(np.int16) if typ == 'VEC4' else np.asarray(a, np.float32); key = (a.tobytes(), typ)
        if key in seen: return seen[key]
        if typ not in share: j['bufferViews'].append(dict(buffer=0, byteLength=0)); o.d.append(b''); share[typ] = [len(o.d) - 1, bytearray()]
        s = share[typ]; d = dict(bufferView=s[0], byteOffset=len(s[1]), componentType=5122 if typ == 'VEC4' else 5126, count=len(a), type=typ, **({'normalized': True} if typ == 'VEC4' else {}), **(dict(min=[float(a.min())], max=[float(a.max())]) if mm else {})); s[1].extend(a.tobytes()); j['accessors'].append(d); seen[key] = len(j['accessors']) - 1; return seen[key]
    for n in names:
        T, lp = CLIPS[n][:2]; tol = tols[0 if lp else 1]; ts, TT, RR, swing = bake(fox, CLIPS[n]); A = dict(name=n, channels=[], samplers=[]); k0 = len(share.get('VEC4', [0, b''])[1])
        if lp: TT[-1], RR[-1] = TT[0], RR[0]
        def chan(node, path, t, v, typ): A['samplers'].append(dict(input=put(t, 'SCALAR', True), output=put(v, typ))); A['channels'].append(dict(sampler=len(A['samplers']) - 1, target=dict(node=int(node), path=path)))
        for i in fox.p.nodes:
            for path, v, typ, tl in ([('translation', TT[:, i], 'VEC3', tol[1])] if i in (fox.p.X['Hips'], fox.p.X['Board']) else []) + [('rotation', RR[:, i], 'VEC4', tol[0])]:
                t, q = thin(ts, v, path, tl)
                if path == 'rotation': q = q / np.linalg.norm(q, axis=1, keepdims=True)
                if len(t) == 2 and np.abs(q[0] - q[1]).max() < 2e-5: q = q[[0, 0]]
                chan(i, path, t, q, typ)
        if nk: w = np.zeros((2, nk)); w[:, nm.index('MouthClosed')] = 1; w[:, nm.index('Fierce')] = FIERCE.get(n, 1. if 'slam' in n else .8); chan(body, 'weights', np.array([0, T]), w.reshape(-1, 1), 'SCALAR')
        j['animations'].append(A); info[n] = (round(T, 2), len(share['VEC4'][1]) - k0, round(float(swing), 1))
    for i, b in share.values(): o.d[i] = bytes(b); j['bufferViews'][i]['byteLength'] = len(b)
    return info


def fox_file(path, names=None):
    fox = Fox(); r = fox.r; body = fox.body; dead = next(i for i, n in enumerate(r.N) if 'mesh' in n and i != body); d, dn = fierce(Rider(os.path.join(MODELS, 'foxino-snowrider.glb')), body); o = Out(r); j = o.j
    for k in ('mesh', 'skin', 'translation', 'rotation', 'scale'): j['nodes'][dead].pop(k, None)
    j['nodes'][dead]['name'] = 'OldBoard'; root = next(i for i, n in enumerate(j['nodes']) if n.get('name') == 'Foxino'); p = j['meshes'][j['nodes'][body]['mesh']]['primitives'][0]; q = np.nonzero(np.abs(d).max(1) > 0)[0]; ix = o.view(q.astype(np.uint16)); t = {}
    for key, v in (('POSITION', d[q]), ('NORMAL', dn[q])): v = v.astype(np.float32); iv = o.view(v); j['accessors'].append(dict(componentType=5126, count=len(d), type='VEC3', min=np.minimum(v.min(0), 0).astype(float).tolist(), max=np.maximum(v.max(0), 0).astype(float).tolist(), sparse=dict(count=len(q), indices=dict(bufferView=ix, componentType=5123), values=dict(bufferView=iv)))); t[key] = len(j['accessors']) - 1
    m = j['meshes'][j['nodes'][body]['mesh']]; p['targets'].append(t); m['extras']['targetNames'].append('Fierce'); m['weights'] = [0.] * len(p['targets']); n = gear_in(o, fox, body, root); boots(o, fox); info = animate(o, fox, body, names or list(CLIPS)); o.write(path); return n, len(q), info


if __name__ == '__main__':
    a = sys.argv[1]; os.makedirs(os.path.dirname(os.path.abspath(a)), exist_ok=True); n, q, info = fox_file(a, sys.argv[2].split(',') if len(sys.argv) > 2 else None); print(os.path.basename(a), os.path.getsize(a), 'bytes, gear', n, 'triangles, Fierce moves', q, 'points'); [print('   %-14s %5.2f s %6d bytes  elbow/knee swing %.0f deg a frame' % (k, *v)) for k, v in info.items()]
