"""Makes a finished rider file small: python hr_slim.py <in.glb> <out.glb> [picture.webp]
Meshes: EXT_meshopt_compression, written here (codec of meshoptimizer, vertex format 0 and index format 1; the game's own decoder reads it). Loss-free for the shipped Foxino.
Files with float meshes (Rob, Bruno, Holly) are put on a 16-bit grid first (0.03 mm) and their points sorted by use.
Clips: a glTF clip list costs 170 KB of text for 966 channels, so all clips are one packed block: extras.clips; clips(g, THREE) in boots.js turns it back into g.animations. Same keys as before, joints to 12 bits (0.02 degrees)."""
import sys, json, struct, os, numpy as np
CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}; NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}


def group(v, bits):
    if bits == 8: return bytes(v)
    if not bits: return b'' if not any(v) else None
    s = (1 << bits) - 1; o = bytearray(); per = 8 // bits
    for i in range(0, 16, per):
        b = 0
        for x in v[i:i + per]: b = b << bits | min(x, s)
        o.append(b)
    o += bytes(x for x in v if x >= s); return bytes(o)


def pack_rows(a):
    """meshopt attribute codec, format 0. a: (count, stride) bytes, stride a multiple of 4"""
    n, st = a.shape; out = bytearray(b'\xa0'); size = min(8192 // st & ~15, 256); last = a[0].astype(np.int64)
    for s in range(0, n, size):
        B = a[s:s + size].astype(np.int64); D = np.diff(np.vstack([last, B]), axis=0) & 255; D = np.where(D > 127, (255 - D) * 2 + 1, D * 2) & 255; last = B[-1]; D = np.vstack([D, np.zeros((-len(D) % 16, st), np.int64)])
        for k in range(st):
            col = D[:, k].tolist(); G = [col[i:i + 16] for i in range(0, len(col), 16)]; head = bytearray((len(G) + 3) // 4); body = bytearray()
            for i, g in enumerate(G):
                c = [(len(x), m, x) for m, x in ((m, group(g, b)) for m, b in enumerate((0, 2, 4, 8))) if x is not None]; _, m, x = min(c, key=lambda q: q[:2]); head[i // 4] |= m << (i % 4) * 2; body += x
            out += head + body
    return bytes(out + b'\0' * max(0, 32 - st) + a[0].tobytes())


AUX = [0x00, 0x76, 0x87, 0x56, 0x67, 0x78, 0xa9, 0x86, 0x65, 0x89, 0x68, 0x98, 0x01, 0x69, 0, 0]
def pack_tris(ix):
    """meshopt triangle codec, format 1: order and winding of the triangles stay, only the first corner may change"""
    code, data = bytearray(), bytearray(); ef = [(-1, -1)] * 16; vf = [-1] * 16; eo = vo = nx = la = 0
    def free(v):
        nonlocal la; d = v - la; d = d * 2 if d >= 0 else -d * 2 - 1; la = v
        while True:
            data.append(d & 127 | (128 if d > 127 else 0)); d >>= 7
            if not d: break
    def edge(a, b): nonlocal eo; ef[eo] = (a, b); eo = eo + 1 & 15
    def vert(v): nonlocal vo; vf[vo] = v; vo = vo + 1 & 15
    def seen(v): return next((i for i in range(16) if vf[vo - 1 - i & 15] == v), -1)
    for t in range(0, len(ix), 3):
        a, b, c = (int(x) for x in ix[t:t + 3]); fe = next(((i, r) for i in range(15) for r, e in enumerate(((a, b), (b, c), (c, a))) if ef[eo - 1 - i & 15] == e), None)
        if fe:
            a, b, c = ((a, b, c), (b, c, a), (c, a, b))[fe[1]]; f = seen(c)
            if 1 <= f < 13: k = f
            elif c == nx: k = 0; nx += 1
            elif c + 1 == la: k = 13; la = c
            elif c == la + 1: k = 14; la = c
            else: k = 15
            code.append(fe[0] << 4 | k)
            if k == 15: free(c)
            if k == 0 or k >= 13: vert(c)
            edge(c, b); edge(a, c)
        else:
            if b == nx: a, b, c = b, c, a
            elif c == nx: a, b, c = c, a, b
            reset = (a, b, c) == (0, 1, 2) and nx > 0
            if reset: nx = 0; vf[:] = [-1] * 16
            fb, fc = seen(b), seen(c); ka = 15
            if a == nx: ka = 0; nx += 1
            def small(f, v):
                nonlocal nx
                if 0 <= f < 14: return f + 1
                if v == nx: nx += 1; return 0
                return 15
            kb = small(fb, b); kc = small(fc, c); x = kb << 4 | kc; i = AUX.index(x) if x in AUX[:14] else -1
            if ka == 0 and i >= 0 and not reset: code.append(0xf0 | i)
            else: code.append(0xf0 | 14 | ka); data.append(x)
            for k, v in ((ka, a), (kb, b), (kc, c)):
                if k == 15: free(v)
            for k, v in ((ka, a), (kb, b), (kc, c)):
                if k in (0, 15): vert(v)
            edge(b, a); edge(c, b); edge(a, c)
    return b'\xe1' + bytes(code) + bytes(data) + bytes(AUX)


def quats(q, bits=12):
    """meshopt quaternion filter: the largest part is left out"""
    m = (1 << bits - 1) - 1; i = np.abs(q).argmax(1); r = np.arange(len(q)); s = np.where(q[r, i] < 0, -1, 1); O = np.array([[1, 2, 3], [2, 3, 0], [3, 0, 1], [0, 1, 2]])[i]; o = np.zeros((len(q), 4), np.int16)
    for k in range(3): o[:, k] = np.round(np.clip(q[r, O[:, k]] * s * 2 ** .5, -1, 1) * m)
    o[:, 3] = m & ~3 | i; return o


class Slim:
    def __init__(s, path):
        b = open(path, 'rb').read(); n = struct.unpack_from('<I', b, 12)[0]; s.j = json.loads(b[20:20 + n]); s.b = b[28 + n:]; s.views, s.bin, s.raw = [], bytearray(), 0
    def bytes(s, i): v = s.j['bufferViews'][i]; o = v.get('byteOffset', 0); return s.b[o:o + v['byteLength']]
    def acc(s, i):
        a = s.j['accessors'][i]; v = s.j['bufferViews'][a['bufferView']]; d = np.dtype(CT[a['componentType']]); c = NC[a['type']]; st = v.get('byteStride') or d.itemsize * c; o = v.get('byteOffset', 0) + a.get('byteOffset', 0)
        return np.ndarray((a['count'], c), d, s.b, o, (st, d.itemsize)).copy()
    def put(s, d): s.bin += b'\0' * (-len(s.bin) % 4); o = len(s.bin); s.bin += d; return o
    def plain(s, d, **k): s.views.append(dict(buffer=0, byteOffset=s.put(d), byteLength=len(d), **k)); return len(s.views) - 1
    def packed(s, d, mode, count, stride, filt=None, **k):
        size = count * stride; s.views.append(dict(buffer=1, byteOffset=s.raw, byteLength=size, **{a: b for a, b in k.items() if b}, extensions=dict(EXT_meshopt_compression=dict(buffer=0, byteOffset=s.put(d), byteLength=len(d), byteStride=stride, count=count, mode=mode, **({'filter': filt} if filt else {}))))); s.raw += size + (-size % 4); return len(s.views) - 1
    def rows(s, a, **k): a = np.ascontiguousarray(a); raw = np.frombuffer(a.tobytes(), np.uint8).reshape(len(a), -1); assert raw.shape[1] % 4 == 0; return s.packed(pack_rows(raw), 'ATTRIBUTES', len(a), raw.shape[1], **k)

    def grid(s):
        """float meshes to 16 bits; all meshes of the skin on one grid, the skin's own matrices take the scale"""
        j = s.j; P = [p for m in j['meshes'] for p in m['primitives']]; new = {}; X = {id(p): s.acc(p['attributes']['POSITION']).astype(float) for p in P}; A = np.vstack(list(X.values())); lo = A.min(0); k = float((A.max(0) - lo).max() / 65535); assert len(j['skins']) == 1
        def acc(a, typ, norm=False, **k): j['accessors'].append(dict(bufferView=-1, componentType={np.dtype(v): c for c, v in CT.items()}[a.dtype], count=len(a), type=typ, **({'normalized': True} if norm else {}), **k)); new[len(j['accessors']) - 1] = a; return len(j['accessors']) - 1
        for p in P:
            at = p['attributes']; ix = s.acc(p['indices']).ravel(); _, first, inv = np.unique(ix, return_index=True, return_inverse=True); order = np.argsort(np.argsort(first)); keep = ix[np.sort(first)]; ix = order[inv.ravel()].astype(np.uint16)
            pad = lambda a, t: np.hstack([a, np.zeros((len(a), 1))]).astype(t); q = np.round((X[id(p)][keep] - lo) / k); nn = s.acc(at['NORMAL'])[keep].astype(float); nn = nn / np.linalg.norm(nn[:, :3], axis=1, keepdims=True); w = s.acc(at['WEIGHTS_0'])[keep].astype(float); w = np.round(w / w.sum(1, keepdims=True) * 255).astype(int); w[np.arange(len(w)), w.argmax(1)] += 255 - w.sum(1)
            at['POSITION'] = acc(pad(q, np.uint16), 'VEC3', min=q.min(0).astype(int).tolist(), max=q.max(0).astype(int).tolist()); at['NORMAL'] = acc(pad(np.round(nn[:, :3] * 127), np.int8), 'VEC3', True); at['JOINTS_0'] = acc(np.where(w > 0, s.acc(at['JOINTS_0'])[keep], 0).astype(np.uint8), 'VEC4'); at['WEIGHTS_0'] = acc(w.astype(np.uint8), 'VEC4', True)
            if 'TEXCOORD_0' in at: u = s.acc(at['TEXCOORD_0'])[keep]; u = u / np.iinfo(u.dtype).max if u.dtype.kind in 'iu' else u; assert u.min() >= 0 and u.max() <= 1, (u.min(), u.max()); at['TEXCOORD_0'] = acc(np.round(u * 65535).astype(np.uint16), 'VEC2', True)
            if 'COLOR_0' in at: at['COLOR_0'] = acc(s.acc(at['COLOR_0'])[keep], 'VEC4', True)
            p['indices'] = acc(ix.reshape(-1, 1), 'SCALAR')
        i = j['skins'][0]['inverseBindMatrices']; M = s.acc(i).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float); G = np.diag([k, k, k, 1.]); G[:3, 3] = lo; new[i] = (M @ G).transpose(0, 2, 1).reshape(-1, 16).astype(np.float32); return new

    def clips(s):
        j = s.j; nodes = []; [nodes.append(c['target']['node']) for a in j['animations'] for c in a['channels'] if c['target']['node'] not in nodes and c['target']['path'] == 'rotation']; mv = sorted({c['target']['node'] for a in j['animations'] for c in a['channels'] if c['target']['path'] == 'translation'})
        chan = [('rotation', n) for n in nodes] + [('translation', n) for n in mv]; C, T, Q, P, names = [], [], [], {n: [] for n in mv}, []
        for a in j['animations']:
            ch = {(c['target']['path'], c['target']['node']): a['samplers'][c['sampler']] for c in a['channels']}; assert set(ch) == set(chan), a['name']; D = max(float(s.acc(x['input'])[-1, 0]) for x in ch.values()); n = round(D * 60); names.append([a['name'], round(D, 4)])
            for c in chan:
                t = s.acc(ch[c]['input'])[:, 0] / D * n; f = np.round(t).astype(int); assert np.abs(t - f).max() < 2e-2, (a['name'], np.abs(t - f).max()); v = s.acc(ch[c]['output']).astype(float)
                if len(v) == 2 and np.abs(v[0] - v[1]).max() < 1e-6: v, f = v[:1], f[:1]
                C.append(len(f)); T.append(np.diff(f, prepend=0))
                if c[0] == 'rotation': Q.append(v / np.linalg.norm(v, axis=1, keepdims=True))
                else: P[c[1]].append(v)
        bx = {n: (np.vstack(P[n]).min(0), max(1e-9, float(np.ptp(np.vstack(P[n]), axis=0).max()) / 65535)) for n in mv}; M = []                                              # (moves: 16 bits over the whole way of that joint)
        for a in range(len(names)):
            for n in mv: M.append(np.hstack([np.round((P[n][a] - bx[n][0]) / bx[n][1]), np.zeros((len(P[n][a]), 1))]))
        four = lambda x: np.concatenate([x, np.zeros(-len(x) % 4, int)]).astype(np.uint8).reshape(-1, 4); C, T = np.array(C), np.concatenate(T); assert C.max() < 256 and T.max() < 256
        qq = quats(np.vstack(Q)); out = dict(names=names, turn=nodes, move=[[n, [round(float(x), 7) for x in bx[n][0]], float('%.7g' % bx[n][1])] for n in mv], count=s.rows(four(C)), time=s.rows(four(T)), rot=s.packed(pack_rows(np.frombuffer(qq.tobytes(), np.uint8).reshape(-1, 8)), 'ATTRIBUTES', len(qq), 8, 'QUATERNION'), pos=s.rows(np.vstack(M).astype(np.uint16)))
        j.setdefault('extras', {})['clips'] = out; j['animations'] = []; return len(qq)

    def write(s, path, pic=None):
        j = s.j; P = [p for m in j['meshes'] for p in m['primitives']]; used = {a for p in P for a in p['attributes'].values()}; new = s.grid() if any(j['accessors'][p['attributes']['POSITION']]['componentType'] == 5126 for p in P) else {}
        keys = s.clips(); del j['animations']; inds = {p['indices'] for p in P}; use = sorted({a for p in P for a in p['attributes'].values()} | inds | {a for p in P for t in p.get('targets', []) for a in t.values()} | {k['inverseBindMatrices'] for k in j['skins']}); ren = {o: n for n, o in enumerate(use)}; old = {}; A = [j['accessors'][i] for i in use]
        def view(v, count_rows=None):                                                       # an old piece, packed as it is
            if v not in old: V = j['bufferViews'][v]; st = V.get('byteStride'); d = np.frombuffer(s.bytes(v), np.uint8); old[v] = s.rows(d.reshape(-1, st), byteStride=st, target=34962) if st else s.plain(d.tobytes())
            return old[v]
        for i, a in zip(use, A):
            if i in inds: ix = (new[i] if i in new else s.acc(i)).ravel(); a.pop('byteOffset', None); a['bufferView'] = s.packed(pack_tris(ix), 'TRIANGLES', len(ix), 2, byteStride=None, target=34963); a['componentType'] = 5123; assert ix.max() < 65536
            elif i in new: d = new[i]; a.pop('byteOffset', None); a['bufferView'] = s.plain(d.tobytes()) if a['type'] == 'MAT4' else s.rows(d, byteStride=d.dtype.itemsize * d.shape[1], target=34962)
            else:
                if 'bufferView' in a: a['bufferView'] = view(a['bufferView'])
                if 'sparse' in a: [a['sparse'][k].update(bufferView=view(a['sparse'][k]['bufferView'])) for k in ('indices', 'values')]
        for p in P: p['attributes'] = {k: ren[v] for k, v in p['attributes'].items()}; p['indices'] = ren[p['indices']]; [t.update({k: ren[v] for k, v in t.items()}) for t in p.get('targets', [])]
        for k in j['skins']: k['inverseBindMatrices'] = ren[k['inverseBindMatrices']]
        im = j['images'][0]; d = open(pic, 'rb').read() if pic else s.bytes(im['bufferView']); im['bufferView'] = s.plain(d); ext = set(j.get('extensionsUsed', [])) | {'EXT_meshopt_compression', 'KHR_mesh_quantization'}; need = set(j.get('extensionsRequired', [])) | {'EXT_meshopt_compression', 'KHR_mesh_quantization'}
        if pic: im['mimeType'] = 'image/webp'; ext.add('EXT_texture_webp'); need.add('EXT_texture_webp'); j['textures'] = [{**{k: v for k, v in t.items() if k != 'source'}, 'extensions': {'EXT_texture_webp': {'source': t['source']}}} for t in j['textures']]
        if new:                                                                             # (rivals: places of the resting joints to a millionth, and nothing that says who made the picture)
            for n in j['nodes']:
                for k in ('translation', 'rotation', 'scale', 'matrix'):
                    if k in n: n[k] = [round(float(x), 7) for x in n[k]]
        c = j['extras']['clips']; n = (len(d), sum(s.views[c[k]]['extensions']['EXT_meshopt_compression']['byteLength'] for k in ('count', 'time', 'rot', 'pos'))); s.bin += b'\0' * (-len(s.bin) % 4); j.update(accessors=A, bufferViews=s.views, extensionsUsed=sorted(ext), extensionsRequired=sorted(need), buffers=[dict(byteLength=len(s.bin)), dict(byteLength=s.raw, extensions=dict(EXT_meshopt_compression=dict(fallback=True)))])
        t = json.dumps(j, separators=(',', ':')).encode(); t += b' ' * (-len(t) % 4); open(path, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(t) + len(s.bin)) + struct.pack('<I4s', len(t), b'JSON') + t + struct.pack('<I4s', len(s.bin), b'BIN\0') + s.bin); return (len(t), *n), keys


if __name__ == '__main__':
    a = sys.argv[1:]; n, keys = Slim(a[0]).write(a[1], a[2] if len(a) > 2 else None); print('%-16s %7d -> %6d bytes (text %d, picture %d, clips %d with %d joint keys)' % (os.path.basename(a[1]), os.path.getsize(a[0]), os.path.getsize(a[1]), *n, keys))
