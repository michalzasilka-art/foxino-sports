"""python check_hc.py <hotcold.glb, full>   do the zip pieces join, has every pair the same outline, are all triangles sound?"""
import sys, json, struct, numpy as np
b = open(sys.argv[1], "rb").read(); n = struct.unpack("<I", b[12:16])[0]; J = json.loads(b[20:20 + n]); B = b[28 + n:]; bad = 0
def acc(i):
    a = J["accessors"][i]; v = J["bufferViews"][a["bufferView"]]; o = v.get("byteOffset", 0) + a.get("byteOffset", 0); k = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]; t = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}[a["componentType"]]
    return np.frombuffer(B, t, a["count"] * k, o).reshape(-1, k).astype(float)
NAME = {q["name"]: q for q in J["nodes"]}; top = [J["nodes"][i]["name"] for i in J["scenes"][0]["nodes"]]
def prims(name):
    out = []
    def walk(q, o):
        o = o + np.array(q.get("translation", [0, 0, 0]))
        if "mesh" in q:
            for p in J["meshes"][q["mesh"]]["primitives"]: out.append((J["materials"][p["material"]]["name"], acc(p["attributes"]["POSITION"]) + o, acc(p["attributes"]["NORMAL"]), acc(p["indices"]).astype(int).reshape(-1, 3), q["name"]))
        for c in q.get("children", []): walk(J["nodes"][c], o)
    walk({**NAME[name], "translation": [0, 0, 0]}, np.zeros(3)); return out
# 1. the zip: the points on the common plane of two neighbours are the same
def on(name, dx, z, zc):
    P = np.concatenate([p for *_, p, _, _, _ in [(m, p, a, i, s) for m, p, a, i, s in prims(name)]]); P = P + [dx, 0, zc]; P = P[abs(P[:, 2] - z) < 3e-4]; return np.unique(np.round(P, 3), axis=0)
def joint(a, b, dx=0.0, la=2.0, lb=2.0, one=0):       # one = 1 / -1: only the points of a / of b have to be there in the other piece too
    global bad
    for f in ("", "-far"):
        A, C = on(a + f, 0, la, 0), on(b + f, dx, la, la + lb); d = max(max(np.linalg.norm(C - p, axis=1).min() for p in A) if one >= 0 else 0, max(np.linalg.norm(A - p, axis=1).min() for p in C) if one <= 0 else 0) if len(A) and len(C) else 9; ok = d < 0.0015; bad += not ok; print("FIT", "ok " if ok else "BAD", a + f, "|", b + f, len(A), len(C), f"{d * 1000:.1f} mm")
joint("zip-closed", "zip-closed"); joint("zip-open", "zip-open"); joint("zip-closed", "zip-half", 0, 2, 4); joint("zip-half", "zip-open", 0, 4, 2); joint("zip-start", "zip-closed", one=-1); joint("zip-closed", "zip-end", one=1)
def hem(name, dx, z, zc): P = on(name, dx, z, zc); return P
for k, s in (("left", 4.0), ("right", -4.0)):                                   # the ground of a bend is wider: only the zip itself (up to 5.5 m from its line) has to fit
    for f in ("", "-far"):
        for a, da, za, line, t in ((f"zip-closed{f}", 0, -4, 0, "into"), (f"zip-closed{f}", s, 4, s, "out of")):
            A = on(a, da, za, za - 2 if za < 0 else za + 2); C = on(f"zip-bend-{k}{f}", 0, za, 0); A, C = [q[abs(q[:, 0] - line) < 5.5] for q in (A, C)]; d = max(max(np.linalg.norm(C - p, axis=1).min() for p in A), max(np.linalg.norm(A - p, axis=1).min() for p in C)); ok = d < 0.0015; bad += not ok; print("FIT", "ok " if ok else "BAD", t, f"bend-{k}{f}", len(A), len(C), f"{d * 1000:.1f} mm")
# 2. opposites: the same outline. Land: the same points; halves of the planet: the mirror image
for t in top:
    if not (t.startswith("hot-") or t.startswith("planet-hot")): continue
    u = t.replace("hot", "cold"); A, C = [np.unique(np.round(np.concatenate([p for _, p, *_ in prims(x)]), 3), axis=0) for x in (t, u)]; mir = t.startswith("planet") or "shore" in t or "hills" in t
    if mir: C = np.unique(np.round(C * [-1, 1, 1], 3), axis=0)
    d = max(abs(A.min(0) - C.min(0)).max(), abs(A.max(0) - C.max(0)).max()); ok = d < 0.002; bad += not ok
    if not ok or len(A) != len(C): print("PAIR", "ok " if ok else "BAD", t, f"{d * 1000:.0f} mm", len(A), len(C), "points")
print("PAIR", sum(t.startswith(("hot-", "planet-hot")) for t in top), "pairs looked at")
# 3. triangles: none flat, all look the way their light says
flat = wrong = 0
for t in top:
    for m, p, a, i, s in prims(t):
        e = np.cross(p[i[:, 1]] - p[i[:, 0]], p[i[:, 2]] - p[i[:, 0]]); l = np.linalg.norm(e, axis=1); f = l < 1e-7; w = (np.einsum("ij,ij->i", e, a[i].sum(1)) < 0) & ~f; flat += f.sum(); wrong += w.sum()
        if f.sum() or w.sum(): print("TRIANGLES", t, s, m, "flat", f.sum(), "wrong way", w.sum(), np.round(p[i[np.argmax(f | w), 0]], 2))
print("CHECK flat", flat, "wrong way", wrong, "joints and pairs wrong", bad)
# 4. the teeth: in every place across the zip the hot and the cold ones have air between them
for nm in ("zip-closed", "zip-half", "zip-bend-left", "zip-bend-right", "zip-closed-far"):
    T = {}
    for sd in ("hot", "cold"):
        P = [q for q in prims(f"{nm}-{sd}") if q[0] in ("F_Shell-17", "F_Shell-22")]; L = []
        for m, p, a, i, s in P: L += [p[k] for k in i if p[k][:, 1].max() < 0.051 and p[k][:, 1].min() > -0.30 and abs(p[k][:, 2].max() - p[k][:, 2].min()) < 0.8]
        T[sd] = L
    z = lambda t: (t[:, 2].min(), t[:, 2].max()); H, K = [sorted({tuple(np.round(z(t), 2)) for t in T[s]}) for s in ("hot", "cold")]; cut = sum(1 for a in H for c in K if min(a[1], c[1]) - max(a[0], c[0]) > 0.005); print("TEETH", nm, "cut into each other:", cut)
