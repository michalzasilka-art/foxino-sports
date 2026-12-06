# rd_lib.py: glTF <-> Blender helpers for the MTB "ready" clip (lane C).
# Reads a DECODED (no meshopt) GLB, gives the node tree, rest TRS and the clip samples,
# and converts Blender pose-bone matrices back to glTF node-local TRS.
import json, struct
import numpy as np
from mathutils import Matrix, Quaternion, Vector

CT = {5126: ('f', 4), 5122: ('h', 2), 5123: ('H', 2), 5120: ('b', 1), 5121: ('B', 1), 5125: ('I', 4)}
NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}
DT = {5126: np.float32, 5122: np.int16, 5123: np.uint16, 5120: np.int8, 5121: np.uint8, 5125: np.uint32}


class Gltf:
    def __init__(self, path):
        b = open(path, 'rb').read()
        jl = struct.unpack_from('<I', b, 12)[0]
        self.j = json.loads(b[20:20 + jl])
        bl = struct.unpack_from('<I', b, 20 + jl)[0]
        self.bin = b[28 + jl:28 + jl + bl]
        self.names = [n.get('name', '') for n in self.j['nodes']]
        self.parent = {}
        for i, n in enumerate(self.j['nodes']):
            for c in n.get('children', []):
                self.parent[c] = i

    def acc(self, k):
        a = self.j['accessors'][k]
        bv = self.j['bufferViews'][a['bufferView']]
        nc = NC[a['type']]
        dt = np.dtype(DT[a['componentType']])
        stride = bv.get('byteStride', 0) or dt.itemsize * nc
        off = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
        raw = np.frombuffer(self.bin, dtype=np.uint8, count=stride * (a['count'] - 1) + dt.itemsize * nc, offset=off)
        out = np.zeros((a['count'], nc), dtype=np.float64)
        for i in range(a['count']):
            out[i] = np.frombuffer(raw[i * stride:i * stride + dt.itemsize * nc].tobytes(), dtype=dt)
        if a.get('normalized'):
            mx = {5122: 32767.0, 5120: 127.0, 5123: 65535.0, 5121: 255.0}[a['componentType']]
            out = np.maximum(out / mx, -1.0)
        return out

    def node(self, name):
        return self.names.index(name)

    def rest(self, i):
        n = self.j['nodes'][i]
        t = n.get('translation', [0, 0, 0]); r = n.get('rotation', [0, 0, 0, 1]); s = n.get('scale', [1, 1, 1])
        return list(t), list(r), list(s)

    def anim(self, name):
        for a in self.j['animations']:
            if a['name'] == name:
                return a
        return None

    def clip(self, name):
        """{(node_index, path): (times, values)}"""
        a = self.anim(name)
        out = {}
        for c in a['channels']:
            s = a['samplers'][c['sampler']]
            out[(c['target']['node'], c['target']['path'])] = (self.acc(s['input'])[:, 0], self.acc(s['output']))
        return out


def trs_matrix(t, r, s):
    q = Quaternion((r[3], r[0], r[1], r[2]))
    m = q.to_matrix().to_4x4()
    for k in range(3):
        m.col[k] *= s[k]
    m.translation = Vector(t)
    return m


def sample(times, vals, t, path):
    if len(times) == 1 or t <= times[0]:
        return list(vals[0])
    if t >= times[-1]:
        return list(vals[-1])
    k = int(np.searchsorted(times, t)) - 1
    u = (t - times[k]) / (times[k + 1] - times[k])
    a, b = vals[k], vals[k + 1]
    if path == 'rotation':
        qa = Quaternion((a[3], a[0], a[1], a[2])); qb = Quaternion((b[3], b[0], b[1], b[2]))
        q = qa.slerp(qb, u)
        return [q.x, q.y, q.z, q.w]
    return list(a * (1 - u) + b * u)


def local_trs(g, clip, i, t):
    tr, ro, sc = g.rest(i)
    for p in ('translation', 'rotation', 'scale'):
        if clip is not None and (i, p) in clip:
            v = sample(*clip[(i, p)], t, p)
            if p == 'translation': tr = v
            elif p == 'rotation': ro = v
            else: sc = v
    return tr, ro, sc


def world(g, clip, i, t, cache=None):
    if cache is not None and i in cache:
        return cache[i]
    m = trs_matrix(*local_trs(g, clip, i, t))
    if i in g.parent:
        m = world(g, clip, g.parent[i], t, cache) @ m
    if cache is not None:
        cache[i] = m
    return m


# glTF (Y up) -> Blender (Z up): x->x, y->z, z->-y
A = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
