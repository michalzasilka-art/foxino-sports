# p3_lib.py - Ollie (otter) pass 3: a numpy evaluator of the ride files (any rider: hare, otter, ...), the same maths as
# three.js: node TRS from the clip (LINEAR / STEP; quaternions slerped), world matrices down the tree, linear blend
# skinning with the inverse bind matrices; the bike parts' meshes in each part node's own space. Needs a float-decoded
# GLB (glbio.mjs decodeGLB + writeDoc, or ot_pack.mjs's .plain.tmp.glb). Runs in Blender's Python (numpy + mathutils).
import json, struct, math
import numpy as np

P_ = 'mixamorig:'
PARTS = ('frame', 'fork_bars', 'wheel_front', 'wheel_rear', 'crank', 'pedal_L', 'pedal_R')
ANIM17 = ['Hips', 'Spine', 'Spine1', 'Spine2', 'Neck', 'Head', 'LeftArm', 'LeftForeArm', 'LeftHand', 'RightArm', 'RightForeArm',
          'RightHand', 'LeftUpLeg', 'LeftLeg', 'LeftFoot', 'RightUpLeg', 'RightLeg', 'RightFoot']
GROUPS = {'arms': ['LeftArm', 'LeftForeArm', 'LeftHand', 'RightArm', 'RightForeArm', 'RightHand'],
          'legs': ['LeftUpLeg', 'LeftLeg', 'LeftFoot', 'RightUpLeg', 'RightLeg', 'RightFoot'],
          'spine': ['Hips', 'Spine', 'Spine1', 'Spine2', 'Neck', 'Head']}
CT = {5120: ('b', 1), 5121: ('B', 1), 5122: ('h', 2), 5123: ('H', 2), 5125: ('I', 4), 5126: ('f', 4)}
NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}
NP = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}


def q2m(q):
    x, y, z, w = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def m2q(m):
    t = m[0, 0] + m[1, 1] + m[2, 2]
    if t > 0:
        s = math.sqrt(t + 1) * 2; q = [(m[2, 1] - m[1, 2]) / s, (m[0, 2] - m[2, 0]) / s, (m[1, 0] - m[0, 1]) / s, 0.25 * s]
    elif m[0, 0] > m[1, 1] and m[0, 0] > m[2, 2]:
        s = math.sqrt(1 + m[0, 0] - m[1, 1] - m[2, 2]) * 2; q = [0.25 * s, (m[0, 1] + m[1, 0]) / s, (m[0, 2] + m[2, 0]) / s, (m[2, 1] - m[1, 2]) / s]
    elif m[1, 1] > m[2, 2]:
        s = math.sqrt(1 + m[1, 1] - m[0, 0] - m[2, 2]) * 2; q = [(m[0, 1] + m[1, 0]) / s, 0.25 * s, (m[1, 2] + m[2, 1]) / s, (m[0, 2] - m[2, 0]) / s]
    else:
        s = math.sqrt(1 + m[2, 2] - m[0, 0] - m[1, 1]) * 2; q = [(m[0, 2] + m[2, 0]) / s, (m[1, 2] + m[2, 1]) / s, 0.25 * s, (m[1, 0] - m[0, 1]) / s]
    q = np.array(q); return q / np.linalg.norm(q)


def qmul(a, b):
    ax, ay, az, aw = a; bx, by, bz, bw = b
    return np.array([aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx,
                     aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz])


def qslerp(a, b, t):
    a = np.asarray(a, float); b = np.asarray(b, float); d = float(a @ b)
    if d < 0: b = -b; d = -d
    if d > 0.9995:
        o = a + (b - a) * t; return o / np.linalg.norm(o)
    th = math.acos(min(1.0, d)); s = math.sin(th)
    return (math.sin((1 - t) * th) * a + math.sin(t * th) * b) / s


def rotvec(m):
    """rotation matrix -> axis * angle (rad)"""
    c = max(-1.0, min(1.0, (np.trace(m) - 1) / 2)); ang = math.acos(c)
    if ang < 1e-9: return np.zeros(3)
    v = np.array([m[2, 1] - m[1, 2], m[0, 2] - m[2, 0], m[1, 0] - m[0, 1]])
    n = np.linalg.norm(v)
    if n < 1e-9:   # ~180 deg
        w, V = np.linalg.eigh((m + np.eye(3)) / 2); return V[:, -1] * ang
    return v / n * ang


def trs(t, r, s):
    M = np.eye(4); M[:3, :3] = q2m(r) * np.asarray(s)[None, :]; M[:3, 3] = t; return M


class Ride:
    def __init__(self, path):
        b = open(path, 'rb').read()
        jl = struct.unpack_from('<I', b, 12)[0]
        self.j = J = json.loads(b[20:20 + jl])
        bl = struct.unpack_from('<I', b, 20 + jl)[0]
        self.bin = b[28 + jl:28 + jl + bl]
        self.names = [n.get('name', '') for n in J['nodes']]
        self.parent = [-1] * len(J['nodes'])
        for i, n in enumerate(J['nodes']):
            for c in n.get('children', []): self.parent[c] = i
        self.topo = []
        seen = set()
        def add(i):
            if i in seen: return
            if self.parent[i] >= 0: add(self.parent[i])
            seen.add(i); self.topo.append(i)
        for i in range(len(J['nodes'])): add(i)
        self.rest = []
        for n in J['nodes']:
            if 'matrix' in n: raise ValueError('matrix node')
            self.rest.append((np.array(n.get('translation', [0, 0, 0]), float), np.array(n.get('rotation', [0, 0, 0, 1]), float), np.array(n.get('scale', [1, 1, 1]), float)))
        self.idx = {nm: i for i, nm in enumerate(self.names) if nm}
        # body
        bi = [i for i, n in enumerate(J['nodes']) if 'skin' in n][0]
        self.body_node = bi
        sk = J['skins'][J['nodes'][bi]['skin']]
        self.jn = sk['joints']; self.jname = [self.names[k].replace(P_, '') for k in self.jn]
        self.ibm = self.acc(sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)   # column-major -> row
        pr = J['meshes'][J['nodes'][bi]['mesh']]['primitives'][0]
        self.V0 = self.acc(pr['attributes']['POSITION']).astype(float)
        self.JI = self.acc(pr['attributes']['JOINTS_0']).astype(int)
        W = self.acc(pr['attributes']['WEIGHTS_0']).astype(float); self.WT = W / W.sum(1, keepdims=True)
        self.F = self.acc(pr['indices']).astype(int).reshape(-1, 3)
        self.lead = [self.jname[self.JI[v, int(np.argmax(self.WT[v]))]] for v in range(len(self.V0))]
        # bike parts: every mesh node whose nearest named part (itself or up the tree) is that part
        self.part = {}
        for p in PARTS:
            pi = self.idx[p]; vs = []; fs = []; off = 0
            for i, n in enumerate(J['nodes']):
                if 'mesh' not in n or i == bi: continue
                k = i; chain = []
                while k >= 0 and self.names[k] not in PARTS: chain.append(k); k = self.parent[k]
                if k != pi: continue
                M = self._chain(i, pi)
                for prm in J['meshes'][n['mesh']]['primitives']:
                    v = self.acc(prm['attributes']['POSITION']).astype(float)
                    v = (M[:3, :3] @ v.T).T + M[:3, 3]
                    f = self.acc(prm['indices']).astype(int).reshape(-1, 3) if 'indices' in prm else np.arange(len(v)).reshape(-1, 3)
                    vs.append(v); fs.append(f + off); off += len(v)
            self.part[p] = (np.concatenate(vs), np.concatenate(fs))
        # clips
        self.clips = {}
        for a in J.get('animations', []):
            chs = []; dur = 0.0
            for c in a['channels']:
                s = a['samplers'][c['sampler']]
                tin = self.acc(s['input']).astype(float).ravel(); out = self.acc(s['output']).astype(float)
                path = c['target']['path']
                out = out.reshape(len(tin), -1)
                chs.append((c['target']['node'], path, tin, out, s.get('interpolation', 'LINEAR')))
                dur = max(dur, float(tin[-1]))
            self.clips[a['name']] = {'ch': chs, 'dur': dur}

    def _chain(self, i, top):
        """rest transform of node i in node top's space (i below top)"""
        M = np.eye(4); k = i
        while k != top and k >= 0:
            M = trs(*self.rest[k]) @ M; k = self.parent[k]
        return M

    def acc(self, k):
        J = self.j; a = J['accessors'][k]; n = NC[a['type']]; ct = a['componentType']
        bv = J['bufferViews'][a['bufferView']]; dt = np.dtype(NP[ct]).newbyteorder('<'); cs = dt.itemsize
        stride = bv.get('byteStride', n * cs); base = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
        if stride == n * cs:
            arr = np.frombuffer(self.bin, dt, a['count'] * n, base).reshape(a['count'], n)
        else:
            raw = np.frombuffer(self.bin, np.uint8, stride * (a['count'] - 1) + n * cs, base)
            arr = np.stack([np.frombuffer(raw[e * stride:e * stride + n * cs].tobytes(), dt) for e in range(a['count'])])
        if a.get('normalized'):
            arr = arr.astype(float)
            arr = {5120: np.maximum(arr / 127, -1), 5121: arr / 255, 5122: np.maximum(arr / 32767, -1), 5123: arr / 65535}[ct]
        return arr if n > 1 else arr.ravel()

    def frames(self, clip):
        return int(round(self.clips[clip]['dur'] * 30)) + 1

    def local(self, clip, t, override=None):
        """node -> (t, r, s) at time t; override: {node index: {'rotation': q, 'translation': v}}"""
        L = [list(x) for x in self.rest]
        for (ni, path, tin, out, interp) in self.clips[clip]['ch']:
            k = {'translation': 0, 'rotation': 1, 'scale': 2}.get(path)
            if k is None: continue
            if len(tin) == 1 or t <= tin[0]: v = out[0]
            elif t >= tin[-1]: v = out[-1]
            else:
                i = int(np.searchsorted(tin, t, side='right') - 1); i = min(i, len(tin) - 2)
                u = (t - tin[i]) / (tin[i + 1] - tin[i])
                if interp == 'STEP': v = out[i]
                elif path == 'rotation': v = qslerp(out[i], out[i + 1], u)
                else: v = out[i] + (out[i + 1] - out[i]) * u
            if path == 'rotation': v = np.asarray(v) / np.linalg.norm(v)
            L[ni][k] = np.asarray(v, float)
        if override:
            for ni, d in override.items():
                if 'rotation' in d: L[ni][1] = np.asarray(d['rotation'], float)
                if 'translation' in d: L[ni][0] = np.asarray(d['translation'], float)
        return L

    def worlds(self, L):
        Wm = [None] * len(L)
        for i in self.topo:
            M = trs(*L[i]); p = self.parent[i]
            Wm[i] = M if p < 0 else Wm[p] @ M
        return Wm

    def pose(self, clip, f, override=None):
        return self.worlds(self.local(clip, f / 30.0, override))

    def skin(self, Wm):
        Mj = np.stack([Wm[k] @ self.ibm[j] for j, k in enumerate(self.jn)])          # (nj,4,4)
        Vh = np.c_[self.V0, np.ones(len(self.V0))]
        out = np.zeros((len(self.V0), 3))
        for c in range(4):
            M = Mj[self.JI[:, c]]                                                     # (nv,4,4)
            out += self.WT[:, c:c + 1] * np.einsum('nij,nj->ni', M[:, :3, :], Vh)
        return out

    def jw(self, Wm, name):
        return Wm[self.idx[P_ + name]]
