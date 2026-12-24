"""python check_cg.py <parcels.glb, full>   are all triangles sound, do the pieces of the sheet and the belt join, is there a gap in a hinge or in the closed carton, does anything flicker when it is folded?"""
import sys, os, json, struct, math, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..")); from same_plane import overlaps
b = open(sys.argv[1], "rb").read(); n = struct.unpack("<I", b[12:16])[0]; J = json.loads(b[20:20 + n]); B = b[28 + n:]; bad = 0
def acc(i):
    a = J["accessors"][i]; v = J["bufferViews"][a["bufferView"]]; o = v.get("byteOffset", 0) + a.get("byteOffset", 0); k = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]; t = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}[a["componentType"]]
    return np.frombuffer(B, t, a["count"] * k, o).reshape(-1, k).astype(float)
NAME = {q["name"]: q for q in J["nodes"]}; top = [J["nodes"][i]["name"] for i in J["scenes"][0]["nodes"]]; NAME["panel"], NAME["carton"]
def rot(ax, a): c, s = math.cos(a), math.sin(a); return np.array({"x": [[1, 0, 0], [0, c, -s], [0, s, c]], "y": [[c, 0, s], [0, 1, 0], [-s, 0, c]], "z": [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[ax])
def prims(name, pose={}):
    """pose = {node: (axis, turn)}"""
    out = []
    def walk(q, M, o):
        o = o + M @ np.array(q.get("translation", [0, 0, 0]), float)
        if q["name"] in pose: M = M @ rot(*pose[q["name"]])
        if "mesh" in q:
            for p in J["meshes"][q["mesh"]]["primitives"]: out.append((J["materials"][p["material"]]["name"], acc(p["attributes"]["POSITION"]) @ M.T + o, acc(p["attributes"]["NORMAL"]) @ M.T, acc(p["indices"]).astype(int).reshape(-1, 3), q["name"]))
        for c in q.get("children", []): walk(J["nodes"][c], M, o)
    walk({**NAME[name], "translation": [0, 0, 0]}, np.eye(3), np.zeros(3)); return out
def tris(name, pose={}, M=np.eye(3), t=(0, 0, 0)): return np.concatenate([p[i] for _, p, _, i, _ in prims(name, pose)]) @ np.asarray(M).T + np.array(t, float)
def hits(O, D, T):
    """how many triangles does each ray meet (both sides count)?"""
    e1, e2 = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; N = np.zeros(len(O), int)
    for k, (o, d) in enumerate(zip(O, D)):
        p = np.cross(d, e2); det = (e1 * p).sum(1); ok = abs(det) > 1e-12; q = np.where(ok, det, 1.0); s = o - T[:, 0]; u = (s * p).sum(1) / q; r = np.cross(s, e1); v = (r @ d) / q; t = (e2 * r).sum(1) / q; N[k] = (ok & (u >= -1e-7) & (v >= -1e-7) & (u + v <= 1 + 1e-7) & (t > 1e-6)).sum()
    return N
def say(ok, *a):
    global bad; bad += not ok; print("ok  " if ok else "BAD ", *a)
if __name__ == "__main__":
    # 1. triangles: none flat, all look the way their light says
    flat = wrong = 0
    for t in top:
        for m, p, a, i, s in prims(t):
            e = np.cross(p[i[:, 1]] - p[i[:, 0]], p[i[:, 2]] - p[i[:, 0]]); l = np.linalg.norm(e, axis=1); f = l < 1e-7; w = (np.einsum("ij,ij->i", e, a[i].sum(1)) < 0) & ~f; flat += f.sum(); wrong += w.sum()
            if f.sum() or w.sum(): print("TRIANGLES", t, s, m, "flat", f.sum(), "wrong way", w.sum(), np.round(p[i[np.argmax(f | w), 0]], 2))
    say(flat + wrong == 0, "triangles: flat", flat, "wrong way", wrong)
    # 2. two pieces one after the other: the same points on both ends
    for name, half in (("panel", 4), ("hinge", 4), ("tape", 2), ("tape-line", 2), ("rail", 4), ("belt", 2)):
        for f in ("", "-far"):
            if name + f not in NAME: continue
            P = tris(name + f).reshape(-1, 3); E = [np.unique(np.round(P[abs(P[:, 2] - z) < 1e-4][:, :2], 3), axis=0) for z in (-half, half)]; say(len(E[0]) > 1 and E[0].shape == E[1].shape and np.allclose(E[0], E[1], atol=0.0015), "joint", name + f, len(E[0]), "points")
    # 3. the hinges: rays from above into the fold and into the hinge of the flap. None may pass. mirror = the other half
    rng = np.random.default_rng(3); Y = rot("y", math.pi)
    for f in ("", "-far"):
        for k in (0, 0.25, 0.5, 0.75, 1, 2):                                      # 2 = the box is shut
            a = min(k, 1) * math.pi / 4; b_ = math.radians(6 + 24 * min(k, 1)) if k < 2 else math.pi / 2; T = [tris("hinge" + f)]
            for M in (rot("z", a), rot("z", -a) @ Y):
                T += [tris("panel", M=M), tris("hinge" + f, M=M, t=M @ [14, 0, 0]), tris("panel-flap" + f, M=M @ rot("z", b_), t=M @ [14, 0, 0])]
            T = np.concatenate(T); n_ = 900; Q = np.zeros((n_, 3)); Q[:, 2] = rng.uniform(-3, 3, n_); w = rng.integers(0, 3, n_); r = rng.uniform(-0.12, 0.12, n_); X = np.where(w == 0, r, 14 + r); M = [rot("z", a), rot("z", -a) @ Y]; Q[:, :2] = np.array([(M[0] if q != 2 else M[1]) @ [x, 0, 0] for q, x in zip(w, X)])[:, :2]
            up = np.array([0, 9.0, 0]); O = up + rng.uniform(-1, 1, (n_, 3)) * [2.5, 1.5, 2]; D = Q - O; h = hits(O, D, T); say((h == 0).sum() == 0, f"hinges{f or '-near'} at {k}:", (h == 0).sum(), "of", n_, "rays find a gap")
    # 4. the carton, closed: from its middle nobody looks out; nothing lies in the same plane; and half closed nothing flickers
    A = json.load(open(os.path.splitext(sys.argv[1])[0] + ".json", encoding="utf8")); half = {}
    for f in ("carton", "carton-far"):
        pose = {n.replace("carton", f, 1): (ax, to) for n, _, ax, _, to in A["carton"]["moves"]}; T = tris(f, pose); D = rng.normal(size=(6000, 3)); D /= np.linalg.norm(D, axis=1)[:, None]; h = hits(np.tile([0.03, 1.0, 0.02], (len(D), 1)), D, T); say((h == 0).sum() == 0, f, "closed:", (h == 0).sum(), "of 6000 rays find a gap;", "size", np.round(T.reshape(-1, 3).min(0), 3), np.round(T.reshape(-1, 3).max(0), 3))
        # (flat on the ground the corners of two neighbours cover each other on the underside: 8 small ones, the same colour, nobody sees them)
        for k in (0, 0.5, 1): T = tris(f, {n: (ax, to * k) for n, (ax, to) in pose.items()}); o = [x for x in overlaps(T) if k or T[x[0]][:, 1].max() > 0.001]; say(not o, f, "at", k, "in the same plane:", len(o), [np.round(T[i].mean(0), 2).tolist() for i, _, _ in o[:3]])
    # 5. the grips: where the hands go, there is rubber
    for k in "sml":
        g = A[f"parcel-{k}"]["grips"]; P = np.concatenate([p for m, p, *_ in prims(f"parcel-{k}") if m == "F_Matt-65"]); near = [np.linalg.norm(P[:, 1:] - np.array(q)[1:], axis=1).min() for q in g]; say(max(near) < 0.03, f"parcel-{k}: grips at", g, "rubber within", round(max(near), 3), "m; lift", A[f"parcel-{k}"]["lift"])
    print("CHECK wrong:", bad)
