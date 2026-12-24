"""python check_ocean.py <ocean.glb, full> [names]     triangles of one piece in the same plane that look the same way and overlap (they would flicker); the ground pieces fit edge to edge"""
import sys, json, struct, numpy as np
b = open(sys.argv[1], "rb").read(); n = struct.unpack("<I", b[12:16])[0]; J = json.loads(b[20:20 + n]); B = b[28 + n:]; NAME = {q["name"]: q for q in J["nodes"] if "name" in q}; top = [J["nodes"][i]["name"] for i in J["scenes"][0]["nodes"]]
def arr(i): a = J["accessors"][i]; v = J["bufferViews"][a["bufferView"]]; k = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]; t = {5126: "<f4", 5125: "<u4", 5123: "<u2", 5121: "u1", 5120: "i1"}[a["componentType"]]; return np.frombuffer(B, t, a["count"] * k, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, k)
def rot(q): x, y, z, w = q; return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
def prims(name):
    out = []
    def walk(q, M, t, root=False):
        if not root: t = t + M @ np.array(q.get("translation", [0, 0, 0]), float); M = M @ rot(q.get("rotation", [0, 0, 0, 1])) @ np.diag(q.get("scale", [1, 1, 1]))
        if "mesh" in q:
            for p in J["meshes"][q["mesh"]]["primitives"]: out.append((J["materials"][p["material"]]["name"], arr(p["attributes"]["POSITION"]).astype(float) @ M.T + t, arr(p["indices"]).reshape(-1, 3), q["name"]))
        for c in q.get("children", []): walk(J["nodes"][c], M, t)
    walk(NAME[name], np.eye(3), np.zeros(3), True); return out
def clip(P, Q):
    for i in range(3):
        a, b = Q[i], Q[(i + 1) % 3]; n = np.array([a[1] - b[1], b[0] - a[0]]); d = [(p - a) @ n for p in P]; R = []
        for k in range(len(P)):
            p, q, u, v = P[k], P[(k + 1) % len(P)], d[k], d[(k + 1) % len(P)]
            if u >= 0: R.append(p)
            if (u > 0) != (v > 0) and u != v: R.append(p + (q - p) * u / (u - v))
        P = R
        if len(P) < 3: return 0.0
    P = np.array(P); x, y = P.T; return abs(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1))) / 2
tot = 0; small = 0
for t in sys.argv[2:] or top:
    L = [(m, nm, P[i]) for m, P, I, nm in prims(t) for i in I]; T = np.array([x[2] for x in L]); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); w = np.linalg.norm(n, axis=1); small += int((w < 1e-8).sum()); n = n / np.maximum(w, 1e-12)[:, None]; d = (n * T[:, 0]).sum(1); lo, hi = T.min(1), T.max(1); K = {}
    for i in range(len(L)):
        for j in np.where((n @ n[i] > 0.9998) & (abs(T @ n[i] - d[i]).max(1) < 0.0012) & (lo < hi[i] + 1e-6).all(1) & (hi > lo[i] - 1e-6).all(1))[0]:
            if j <= i: continue
            u = np.cross(n[i], [1, 0, 0] if abs(n[i][0]) < 0.9 else [0, 1, 0]); u /= np.linalg.norm(u); v = np.cross(n[i], u); f = lambda X: [np.array([p @ u, p @ v]) for p in X]; a = clip(f(T[i]), f(T[j]))
            if a > 2e-5: k = (L[i][:2], L[j][:2]); K[k] = K.get(k, 0) + a
    for k, a in K.items(): tot += 1; print("SAME PLANE", t, *k, "area", round(a, 5))
print("SAME PLANE", tot, "| triangles without an area", small)
def edge(name, ax, val): P = np.concatenate([p for _, p, _, _ in prims(name)]); P = P[abs(P[:, ax] - val) < 1e-3]; return P
for s in ("", "-far", "-low"):
    for a, b_, ax, x, y in (("seabed-flat", "seabed-rise", 0, 8, 0), ("seabed", "seabed-flat", 0, 8, -8), ("sand-way", "sand-way", 2, 4, -4), ("seabed-rise", "seabed-rise", 2, 8, -8), ("seabed", "seabed", 0, 8, -8), ("seabed", "seabed", 2, 8, -8)):
        if a + s not in NAME or b_ + s not in NAME: continue
        P, Q = edge(a + s, ax, x), edge(b_ + s, ax, y); o = 2 - ax; g = np.linspace(max(P[:, o].min(), Q[:, o].min()), min(P[:, o].max(), Q[:, o].max()), 60); h = lambda P: np.interp(g, *[np.array(v) for v in zip(*sorted({round(p[o], 4): p[1] for p in P[np.argsort(P[:, 1])]}.items()))]); print("FIT", a + s, "|", b_ + s, f"{abs(h(P) - h(Q)).max() * 1000:.1f} mm")
