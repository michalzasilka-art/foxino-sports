"""python check_fit.py <kit.glb, full>   do the pieces join? For every joint: the points of both pieces on the common plane must be the same (0.5 mm). Also: closed bodies (every edge used twice), no flat triangles, triangles facing out."""
import sys, json, struct, numpy as np
b = open(sys.argv[1], "rb").read(); n = struct.unpack("<I", b[12:16])[0]; J = json.loads(b[20:20 + n]); B = b[28 + n:]
def acc(i):
    a = J["accessors"][i]; v = J["bufferViews"][a["bufferView"]]; o = v.get("byteOffset", 0) + a.get("byteOffset", 0); k = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]; t = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}[a["componentType"]]
    return np.frombuffer(B, t, a["count"] * k, o).reshape(-1, k).astype(float)
NAME = {q["name"]: q for q in J["nodes"]}
def prims(name, kids=True, mat=None):
    out = []
    def walk(q, o):
        o = o + np.array(q.get("translation", [0, 0, 0]))
        if "mesh" in q:
            for p in J["meshes"][q["mesh"]]["primitives"]: out.append((J["materials"][p["material"]]["name"], acc(p["attributes"]["POSITION"]) + o, acc(p["attributes"]["NORMAL"]), acc(p["indices"]).astype(int).reshape(-1, 3), q["name"]))
        if kids:
            for c in q.get("children", []): walk(J["nodes"][c], o)
    walk({**NAME[name], "translation": [0, 0, 0]}, np.zeros(3)); return out
def turn(P, deg): a = np.radians(deg); c, s = np.cos(a), np.sin(a); return np.stack([P[:, 0] * c + P[:, 2] * s, P[:, 1], -P[:, 0] * s + P[:, 2] * c], 1)
def on(name, at, deg, axis, val, skip=("F_Way",)):
    P = np.concatenate([turn(p, deg) + at for m, p, _, _, nm in prims(name) if not nm.endswith(("-way",))]); P = P[abs(P[:, axis] - val) < 3e-4]; return np.unique(np.round(P, 3), axis=0)
bad = 0
def joint(text, a, b, axis, val, near=None):      # near = which points count (the outer profile, the outer ring of a pipe)
    global bad; A, C = on(*a, axis, val), on(*b, axis, val)
    if not len(A) or not len(C): bad += 1; print("FIT nothing on the plane", text, len(A), len(C)); return
    if near: A, C = A[near(A)], C[near(C)]
    d = max(max(np.linalg.norm(C - p, axis=1).min() for p in A), max(np.linalg.norm(A - p, axis=1).min() for p in C)); ok = d < (0.012 if text.startswith("pipe") and text.endswith("-far") else 0.0015); bad += not ok; print("FIT", "ok " if ok else "BAD", text, len(A), len(C), f"{d * 1000:.1f} mm")
O = lambda x=0, y=0, z=0: np.array([x, y, z], float)
for f in ("", "-far"):
    for w in (4, 2):
        h = w / 2; e, c, i = f"floor-edge-{w}{f}", f"floor-corner-{w}{f}", f"floor-inner-{w}{f}"
        joint(f"{w} m edge | edge {f}", (e, O(), 0), (e, O(w), 0), 0, h); joint(f"{w} m corner | edge along x {f}", (c, O(), 0), (e, O(w), 0), 0, h); joint(f"{w} m corner | edge along z {f}", (c, O(), 0), (e, O(0, 0, w), 90), 2, h)
        joint(f"{w} m edge | corner turned -90 {f}", (e, O(), 0), (c, O(w), -90), 0, h)
        joint(f"{w} m inner | edge at -z {f}", (i, O(), 0), (e, O(-w * 0, 0, -w), 90), 2, -h); joint(f"{w} m inner | edge at -x {f}", (i, O(), 0), (e, O(-w), 0), 0, -h)
    joint(f"edge 4 | edge 2 {f}", ("floor-edge-4" + f, O(), 0), ("floor-edge-2" + f, O(3, 0, -1), 0), 0, 2, lambda P: P[:, 2] < -1.35)
    for w in (2, 4):
        joint(f"path-{w} | path {f}", (f"path-{w}{f}", O(), 0), (f"path-{w}{f}", O(0, 0, 4), 0), 2, 2); joint(f"path-{w} | ramp {f}", (f"path-{w}{f}", O(), 0), (f"ramp-{w}{f}", O(0, 0, 4), 0), 2, 2); joint(f"ramp-{w} | path up {f}", (f"ramp-{w}{f}", O(), 0), (f"path-{w}{f}", O(0, 1.3, 4), 0), 2, 2); joint(f"ramp-{w} | ramp {f}", (f"ramp-{w}{f}", O(), 0), (f"ramp-{w}{f}", O(0, 1.3, 4), 0), 2, 2)
    S = lambda n: "slide" + n + f
    for a, dy in (("", 0), ("-down", 1.3), ("-top", 0.65), ("-slope", 1.3), ("-bottom", 0.65)): joint(f"slide{a} | slide {f}", (S(a), O(), 0), (S(""), O(0, -dy, 4), 0), 2, 2)
    for a, dy in (("-left", 0), ("-down-left", 1.3)): joint(f"slide{a} | slide {f}", (S(a), O(), 0), (S(""), O(6, -dy, 2), 90), 0, 4)
    for a, dy in (("-right", 0), ("-down-right", 1.3)): joint(f"slide{a} | slide {f}", (S(a), O(), 0), (S(""), O(-6, -dy, 2), -90), 0, -4)
    RING = lambda P: (lambda r: r > r.max() - 0.03)(np.hypot(P[:, 0] + P[:, 2] * 0, P[:, 1]) if np.ptp(P[:, 2]) < 1e-6 else np.hypot(P[:, 2], P[:, 1]))
    for a, l in ((1, 1), (2, 2), (4, 4)): joint(f"rail-{a} | rail-1 {f}", (f"rail-{a}{f}", O(), 0), ("rail-1" + f, O(l / 2 + 0.5), 0), 0, l / 2); joint(f"pipe-{a} | pipe-1 {f}", (f"pipe-{a}{f}", O(), 0), ("pipe-1" + f, O(0, 0, l / 2 + 0.5), 0), 2, l / 2)
    joint("rail-bend | rail x" + f, ("rail-bend" + f, O(), 0), ("rail-1" + f, O(1), 0), 0, 0.5); joint("rail-bend | rail z" + f, ("rail-bend" + f, O(), 0), ("rail-1" + f, O(0, 0, 1), 90), 2, 0.5); joint("rail | rail-end" + f, ("rail-1" + f, O(-0.5), 0), ("rail-end" + f, O(), 0), 0, 0)
    joint("pipe | bend" + f, ("pipe-1" + f, O(0, 0, -1), 0), ("pipe-bend" + f, O(), 0), 2, -0.5, RING); joint("bend | pipe" + f, ("pipe-bend" + f, O(), 0), ("pipe-1" + f, O(1), 90), 0, 0.5, RING); joint("pipe | end" + f, ("pipe-1" + f, O(0, 0, -0.5), 0), ("pipe-end" + f, O(), 0), 2, 0, RING); joint("pipe | mouth" + f, ("pipe-1" + f, O(0, 0, -1), 0), ("pipe-mouth" + f, O(), 0), 2, -0.5, RING); joint("pipe | valve" + f, ("pipe-1" + f, O(0, 0, -1), 0), ("pipe-valve" + f, O(), 0), 2, -0.5, RING)
# all pieces: flat triangles, wrong way round (against their own normals), open edges
top = [q["name"] for q in (J["nodes"][i] for i in J["scenes"][0]["nodes"])]; print("pieces", len(top), "near", sum(not t.endswith("-far") for t in top), "far", sum(t.endswith("-far") for t in top)); flat = wrong = 0; opens = {}
for q in J["nodes"]:
    if "mesh" not in q: continue
    E = {}; E2 = {}
    for m, P, Nn, I, _ in prims(q["name"], False):
        T = P[I]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); a = np.linalg.norm(n, axis=1) / 2; k = int((a < 1e-7).sum()); w = int(((n * Nn[I].mean(1)).sum(1) < 0)[a >= 1e-7].sum()); flat += k; wrong += w
        if k or w: print("SURFACE", q["name"], m, "flat", k, "against normal", w)
        R = [tuple(x) for x in np.round(P, 4)]
        for t in I:
            for s, e in ((0, 1), (1, 2), (2, 0)):
                e_ = (R[t[s]], R[t[e]]); E[e_] = E.get(e_, 0) + 1
    o = sum(1 for (a, b), k in E.items() if (b, a) not in E and a != b)
    if o: opens[q["name"]] = o
print("FLAT", flat, "WRONG", wrong, "| open edges:", opens); print("FIT wrong:", bad)
