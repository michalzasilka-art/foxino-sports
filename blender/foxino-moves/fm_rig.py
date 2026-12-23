"""Jet ski riders: read a rider GLB with numpy only, pose it like three.js does, mix clips like AnimationMixer does,
write new clips behind the old data (every old byte stays where it is) and bake still poses for the pictures.
Frame: glTF, +Y up, the ski travels +Z, the rider's left is +X. Quaternions are x, y, z, w.
"""
import json, struct
import numpy as np

CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}
MX = "mixamorig:"


# ---------------------------------------------------------------- quaternions (last axis = x y z w, any batch shape)
def qmul(a, b):
    ax, ay, az, aw = np.moveaxis(np.asarray(a), -1, 0); bx, by, bz, bw = np.moveaxis(np.asarray(b), -1, 0)
    return np.stack([aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx,
                     aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz], -1)


def qinv(q):
    return np.asarray(q) * np.array([-1, -1, -1, 1.0])


def qrot(q, v):
    q = np.asarray(q); v = np.asarray(v); u = q[..., :3]; w = q[..., 3:]
    t = 2 * np.cross(u, v)
    return v + w * t + np.cross(u, t)


def qexp(r):
    """rotation vector (radians) -> quaternion"""
    r = np.asarray(r, float); a = np.linalg.norm(r, axis=-1, keepdims=True); h = a / 2
    s = np.where(a < 1e-8, 0.5, np.sin(h) / np.where(a < 1e-8, 1, a))
    return np.concatenate([r * s, np.cos(h)], -1)


def qlog(q):
    q = np.asarray(q, float); q = np.where(q[..., 3:] < 0, -q, q)
    n = np.linalg.norm(q[..., :3], axis=-1, keepdims=True); a = 2 * np.arctan2(n, q[..., 3:])
    return q[..., :3] * np.where(n < 1e-9, 2.0, a / np.where(n < 1e-9, 1, n))


def slerp(a, b, w):
    b = np.where((a * b).sum(-1, keepdims=True) < 0, -b, b)
    return qmul(a, qexp(qlog(qmul(qinv(a), b)) * w))


def axis(ax, deg):
    return qexp(np.asarray(ax, float) * np.radians(deg))


def qmat(q):
    x, y, z, w = np.moveaxis(np.asarray(q), -1, 0)
    return np.stack([np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], -1),
                     np.stack([2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], -1),
                     np.stack([2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], -1)], -2)


# ---------------------------------------------------------------- the file
class Rider:
    def __init__(s, path):
        s.raw = open(path, "rb").read()
        n = struct.unpack("<I", s.raw[12:16])[0]
        s.j = json.loads(s.raw[20:20 + n]); s.bin = s.raw[20 + n + 8:]
        s.N = s.j["nodes"]; s.name = [x.get("name", "") for x in s.N]
        s.ix = {k.replace(MX, ""): i for i, k in enumerate(s.name)}
        s.par = [-1] * len(s.N)
        for i, x in enumerate(s.N):
            for c in x.get("children", []):
                s.par[c] = i
        s.order = []; st = list(s.j["scenes"][0]["nodes"])
        while st:
            i = st.pop(0); s.order.append(i); st += s.N[i].get("children", [])
        s.S0 = np.array([np.mean(x.get("scale", [1, 1, 1])) for x in s.N], float); s.SW = s.S0.copy()     # (the ski of a rival is scaled as a whole)
        for i in s.order:
            if s.par[i] >= 0:
                s.SW[i] = s.SW[s.par[i]] * s.S0[i]
        s.T0 = np.array([x.get("translation", [0, 0, 0]) for x in s.N], float)
        s.R0 = np.array([x.get("rotation", [0, 0, 0, 1]) for x in s.N], float)
        s.clips = {a["name"]: a for a in s.j.get("animations", [])}
        s._c = {}

    def acc(s, i):
        a = s.j["accessors"][i]; v = s.j["bufferViews"][a["bufferView"]]; o = v.get("byteOffset", 0) + a.get("byteOffset", 0)
        dt = np.dtype(CT[a["componentType"]]); c = NC[a["type"]]; st = v.get("byteStride", 0)
        if st and st != dt.itemsize * c:
            r = np.ndarray((a["count"], c), dt, s.bin, o, (st, dt.itemsize)).copy()
        else:
            r = np.frombuffer(s.bin, dt, a["count"] * c, o).reshape(-1, c).copy()
        return r / np.iinfo(dt).max if a.get("normalized") else r

    def dur(s, clip):
        return max(s.j["accessors"][x["input"]]["max"][0] for x in s.clips[clip]["samplers"])

    def start(s, clip):
        return min(s.j["accessors"][x["input"]]["min"][0] for x in s.clips[clip]["samplers"])

    def channels(s, clip):
        if clip not in s._c:
            a = s.clips[clip]
            s._c[clip] = [(c["target"]["node"], c["target"]["path"], s.acc(a["samplers"][c["sampler"]]["input"])[:, 0].astype(float),
                           s.acc(a["samplers"][c["sampler"]]["output"]).astype(float), a["samplers"][c["sampler"]].get("interpolation", "LINEAR")) for c in a["channels"]]
        return s._c[clip]

    def sample(s, clip, t):
        """local translations and rotations of every node at time t"""
        T, R = s.T0.copy(), s.R0.copy()
        for n, p, k, v, ip in s.channels(clip):
            i = int(np.clip(np.searchsorted(k, t, "right") - 1, 0, len(k) - 1)); b = min(i + 1, len(k) - 1)
            w = 0.0 if b == i or t <= k[i] or ip == "STEP" else min((t - k[i]) / (k[b] - k[i]), 1.0)
            if p == "translation":
                T[n] = v[i] * (1 - w) + v[b] * w
            elif p == "rotation":
                q = slerp(v[i] / np.linalg.norm(v[i]), v[b] / np.linalg.norm(v[b]), w); R[n] = q / np.linalg.norm(q)
        return T, R

    def fk(s, T, R, order=None):
        """world positions and rotations; T, R may carry batch axes in front: (..., nodes, 3/4)"""
        P = np.zeros(T.shape); Q = np.zeros(R.shape)
        for i in order or s.order:
            p = s.par[i]
            if p < 0:
                P[..., i, :], Q[..., i, :] = T[..., i, :], R[..., i, :]
            else:
                Q[..., i, :] = qmul(Q[..., p, :], R[..., i, :]); P[..., i, :] = P[..., p, :] + qrot(Q[..., p, :], T[..., i, :] * s.SW[p])
        return P, Q

    def skins(s):
        """[(node, primitive, positions, normals, joints, weights, triangles)] of the skinned meshes, loaded once"""
        if not hasattr(s, "_s"):
            s._s = []
            for i, x in enumerate(s.N):
                if "mesh" not in x:
                    continue
                for k, p in enumerate(s.j["meshes"][x["mesh"]]["primitives"]):
                    at = p["attributes"]; P = s.acc(at["POSITION"]).astype(float); Nn = s.acc(at["NORMAL"]).astype(float) if "NORMAL" in at else None
                    F = s.acc(p["indices"])[:, 0].astype(int).reshape(-1, 3)
                    if "skin" in x:
                        W = s.acc(at["WEIGHTS_0"]).astype(float); W /= W.sum(1, keepdims=True); J = s.acc(at["JOINTS_0"]).astype(int)
                        s._s.append((i, k, P, Nn, J, W, F))
                    else:
                        s._s.append((i, k, P, Nn, None, None, F))
            sk = s.j["skins"][0]; s.J = np.array(sk["joints"]); s.IBM = s.acc(sk["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float)
        return s._s

    def skin(s, T, R, only=None):
        """posed vertices in the ride_root frame: [(node, prim, positions, normals, triangles)]"""
        P, Q = s.fk(T, R); out = []; sk = s.skins(); M = np.zeros((len(s.N), 4, 4)); M[:, :3, :3] = qmat(Q) * s.SW[:, None, None]; M[:, :3, 3] = P; M[:, 3, 3] = 1
        A = M[s.J] @ s.IBM
        for i, k, X, Nn, J, W, F in sk:
            if only and not only(s.name[i]):
                continue
            if J is None:
                V = X @ M[i, :3, :3].T + M[i, :3, 3]; NN = None if Nn is None else Nn @ M[i, :3, :3].T
            else:
                B = np.einsum("vk,vkab->vab", W, A[J]); V = np.einsum("vab,vb->va", B[:, :3, :3], X) + B[:, :3, 3]; NN = None if Nn is None else np.einsum("vab,vb->va", B[:, :3, :3], Nn)
            if NN is not None:
                NN = NN / np.maximum(np.linalg.norm(NN, axis=1, keepdims=True), 1e-9)
            out.append((i, k, V, NN, F))
        return out


def mix(a, b, w):
    """AnimationMixer with weights 1-w on pose a and w on pose b"""
    return a[0] * (1 - w) + b[0] * w, slerp(a[1], b[1], w)


# ---------------------------------------------------------------- writing
def glb(j, B):
    js = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode(); js += b" " * (-len(js) % 4); B = bytes(B); B += b"\0" * (-len(B) % 4)
    return struct.pack("<III", 0x46546C67, 2, 28 + len(js) + len(B)) + struct.pack("<II", len(js), 0x4E4F534A) + js + struct.pack("<II", len(B), 0x4E4942) + B


def add_clips(r, clips, path, one=False):
    """clips = {name: [(node, 'rotation' | 'translation', times, values)]}. The old buffer stays byte for byte, new data goes behind it.
    one: all new keys share three buffer views (much less text in the file)."""
    j = json.loads(json.dumps(r.j)); B = bytearray(r.bin[:j["buffers"][0]["byteLength"]]); B += b"\0" * (-len(B) % 4); seen, share = {}, {}

    def put(a, typ, mm=False):
        a = np.round(np.clip(a, -1, 1) * 32767).astype(np.int16) if typ == "VEC4" else np.asarray(a, np.float32); key = (a.tobytes(), typ)     # (rotations as in the old clips: 16 bit)
        if key in seen:
            return seen[key]
        if one:
            s = share.setdefault(typ, [len(j["bufferViews"]) + len(share), bytearray()]); d = {"bufferView": s[0], "byteOffset": len(s[1]), "componentType": 5122 if typ == "VEC4" else 5126, "count": len(a), "type": typ}; s[1].extend(a.tobytes())
        else:
            j["bufferViews"].append({"buffer": 0, "byteOffset": len(B), "byteLength": a.nbytes}); B.extend(a.tobytes())
            d = {"bufferView": len(j["bufferViews"]) - 1, "componentType": 5122 if typ == "VEC4" else 5126, "count": len(a), "type": typ}
        if typ == "VEC4":
            d["normalized"] = True
        if mm:
            d["min"], d["max"] = [round(float(a.min()), 9)], [round(float(a.max()), 9)]
        j["accessors"].append(d); seen[key] = len(j["accessors"]) - 1
        return seen[key]
    for name, tr in clips.items():
        assert name not in r.clips, name
        A = {"name": name, "channels": [], "samplers": []}
        for node, p, t, v in tr:
            v = np.asarray(v, float)
            if p == "weights":                         # (face keys: all keys of one moment, then the next moment)
                v = v.reshape(-1, 1)
            elif np.abs(v - v[0]).max() < 1e-6:        # (it does not move: two keys)
                t, v = [t[0], t[-1]], v[[0, -1]]
            A["samplers"].append({"input": put(t, "SCALAR", True), "output": put(v, "VEC4" if p == "rotation" else "SCALAR" if p == "weights" else "VEC3"), "interpolation": "LINEAR"})
            A["channels"].append({"sampler": len(A["samplers"]) - 1, "target": {"node": int(node), "path": p}})
        j["animations"].append(A)
    for _, b in sorted(share.values(), key=lambda q: q[0]):
        j["bufferViews"].append({"buffer": 0, "byteOffset": len(B), "byteLength": len(b)}); B.extend(b)
    j["buffers"][0]["byteLength"] = len(B)
    open(path, "wb").write(glb(j, B))


def still(r, pose, path):
    """the posed rider and ski as plain meshes (for the pictures)"""
    j = json.loads(json.dumps(r.j)); B = bytearray(r.bin); B += b"\0" * (-len(B) % 4); nodes = []

    def put(a, typ, ct=5126):
        a = np.asarray(a, np.float32 if ct == 5126 else np.uint32); j["bufferViews"].append({"buffer": 0, "byteOffset": len(B), "byteLength": a.nbytes}); B.extend(a.tobytes())
        d = {"bufferView": len(j["bufferViews"]) - 1, "componentType": ct, "count": len(a), "type": typ}
        if typ == "VEC3":
            d["min"], d["max"] = a.min(0).tolist(), a.max(0).tolist()
        j["accessors"].append(d); return len(j["accessors"]) - 1
    done = {}
    for i, k, V, Nn, F in r.skin(*pose):
        p = dict(j["meshes"][r.N[i]["mesh"]]["primitives"][k]); at = {a: v for a, v in p["attributes"].items() if a.startswith(("TEXCOORD", "COLOR"))}
        at["POSITION"] = put(V, "VEC3")
        if Nn is not None:
            at["NORMAL"] = put(Nn, "VEC3")
        p["attributes"] = at; p.pop("targets", None); done.setdefault(i, []).append(p)
    ms = []
    for i, ps in done.items():
        ms.append({"name": r.name[i], "primitives": ps}); nodes.append({"name": r.name[i], "mesh": len(ms) - 1})
    j["meshes"], j["nodes"] = ms, nodes; j["scenes"] = [{"nodes": list(range(len(nodes)))}]; j["scene"] = 0
    j.pop("skins", None); j.pop("animations", None); j["buffers"][0]["byteLength"] = len(B)
    open(path, "wb").write(glb(j, B))
