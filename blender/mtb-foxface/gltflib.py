# gltflib.py: a small glTF reader + node FK in numpy (run with Blender's Python). Works on a decoded GLB (no meshopt).
import json, struct
import numpy as np

CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}
NORM = {5120: 127.0, 5121: 255.0, 5122: 32767.0, 5123: 65535.0}

class GLB:
    def __init__(self, path):
        b = open(path, 'rb').read(); jl = struct.unpack('<I', b[12:16])[0]
        self.j = json.loads(b[20:20 + jl]); self.bin = b[28 + jl:]
        self.name2node = {n.get('name'): i for i, n in enumerate(self.j['nodes']) if n.get('name')}
        self.parent = {}
        for i, n in enumerate(self.j['nodes']):
            for c in n.get('children', []): self.parent[c] = i

    def acc(self, i, raw=False):
        a = self.j['accessors'][i]; v = self.j['bufferViews'][a['bufferView']]; dt = np.dtype(CT[a['componentType']]); n = NC[a['type']]
        st = v.get('byteStride', dt.itemsize * n); off = v.get('byteOffset', 0) + a.get('byteOffset', 0)
        out = np.zeros((a['count'], n), dt)
        buf = np.frombuffer(self.bin, np.uint8)
        for k in range(n):
            idx = off + np.arange(a['count']) * st + k * dt.itemsize
            out[:, k] = np.frombuffer(np.stack([buf[idx + q] for q in range(dt.itemsize)], 1).tobytes(), dt)
        if raw: return out
        if a.get('normalized'): return np.maximum(out.astype(np.float64) / NORM[a['componentType']], -1.0)
        return out.astype(np.float64)

    def rest(self, i):
        n = self.j['nodes'][i]
        return (np.array(n.get('translation', [0, 0, 0]), float), np.array(n.get('rotation', [0, 0, 0, 1]), float), np.array(n.get('scale', [1, 1, 1]), float))

    def clip(self, name):
        """{node: {path: (times, values)}}"""
        an = next(a for a in self.j['animations'] if a['name'] == name); out = {}
        for c in an['channels']:
            s = an['samplers'][c['sampler']]
            out.setdefault(c['target']['node'], {})[c['target']['path']] = (self.acc(s['input'])[:, 0], self.acc(s['output']))
        return out

def qmat(q):
    x, y, z, w = q / np.linalg.norm(q)
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])

def matq(m):
    t = np.trace(m)
    if t > 0:
        s = np.sqrt(t + 1) * 2; w = s / 4; x = (m[2, 1] - m[1, 2]) / s; y = (m[0, 2] - m[2, 0]) / s; z = (m[1, 0] - m[0, 1]) / s
    elif m[0, 0] > m[1, 1] and m[0, 0] > m[2, 2]:
        s = np.sqrt(1 + m[0, 0] - m[1, 1] - m[2, 2]) * 2; w = (m[2, 1] - m[1, 2]) / s; x = s / 4; y = (m[0, 1] + m[1, 0]) / s; z = (m[0, 2] + m[2, 0]) / s
    elif m[1, 1] > m[2, 2]:
        s = np.sqrt(1 + m[1, 1] - m[0, 0] - m[2, 2]) * 2; w = (m[0, 2] - m[2, 0]) / s; x = (m[0, 1] + m[1, 0]) / s; y = s / 4; z = (m[1, 2] + m[2, 1]) / s
    else:
        s = np.sqrt(1 + m[2, 2] - m[0, 0] - m[1, 1]) * 2; w = (m[1, 0] - m[0, 1]) / s; x = (m[0, 2] + m[2, 0]) / s; y = (m[1, 2] + m[2, 1]) / s; z = s / 4
    q = np.array([x, y, z, w]); return q / np.linalg.norm(q)

def trs(t, q, s):
    M = np.eye(4); M[:3, :3] = qmat(q) * s; M[:3, 3] = t; return M

def slerp(q0, q1, u):
    d = np.dot(q0, q1)
    if d < 0: q1 = -q1; d = -d
    if d > 0.9995: q = q0 + u * (q1 - q0); return q / np.linalg.norm(q)
    th = np.arccos(d); return (np.sin((1 - u) * th) * q0 + np.sin(u * th) * q1) / np.sin(th)

def sample(ch, t):
    """value of a channel (times, values) at time t, linear / slerp"""
    ts, vs = ch
    if len(ts) == 1 or t <= ts[0]: return vs[0]
    if t >= ts[-1]: return vs[-1]
    k = int(np.searchsorted(ts, t) - 1); u = (t - ts[k]) / (ts[k + 1] - ts[k])
    if vs.shape[1] == 4: return slerp(vs[k], vs[k + 1], u)
    return vs[k] * (1 - u) + vs[k + 1] * u

def world(g, over=None, clip=None, t=0.0):
    """world matrices of every node; over = {node: {'translation'|'rotation': value}} beats the clip, the clip beats the rest"""
    loc = {}
    for i in range(len(g.j['nodes'])):
        T, R, S = g.rest(i)
        if clip and i in clip:
            if 'translation' in clip[i]: T = sample(clip[i]['translation'], t)
            if 'rotation' in clip[i]: R = sample(clip[i]['rotation'], t)
        if over and i in over:
            T = over[i].get('translation', T); R = over[i].get('rotation', R)
        loc[i] = trs(T, R, S)
    W = {}
    def w(i):
        if i in W: return W[i]
        p = g.parent.get(i); W[i] = loc[i] if p is None else w(p) @ loc[i]; return W[i]
    for i in range(len(g.j['nodes'])): w(i)
    return W
