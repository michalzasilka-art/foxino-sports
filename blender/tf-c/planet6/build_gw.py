"""python build_gw.py <out.glb> <out.json>   the sleeping giant and his workshop: all pieces, and the table for the levels (sizes, moving nodes, poses, surfaces to walk on, grips). Blender C"""
from gw_giant import *
import json
try: import gw_things as T_
except ImportError: T_ = None
GI = giant(); N = GI + (T_.pieces() if T_ else [])
# ---------- the poses: degrees, turned in the order x, y, z; hips = height of the hips over the ground in metres
SIT = {"thigh-1": (90, 0, 8), "thigh-2": (90, 0, -8), "boot-1": (0, 0, 5), "boot-2": (0, 0, -5)}
POSES = {"sleep": {"hips": 3.62 * U, "neck": (-15, 3, 2), "turn": {**SIT, "arm-1": (24, 0, 22), "fore-1": (50, -20, 0), "hand-1": (10, 0, 6), "arm-2": (20, 0, -26), "fore-2": (44, 26, 0), "hand-2": (18, 0, -8)}},
         "sit": {"hips": 3.62 * U, "neck": (-4, 0, 0), "turn": {**SIT, "arm-1": (24, 0, 22), "fore-1": (50, -20, 0), "hand-1": (10, 0, 6), "arm-2": (20, 0, -26), "fore-2": (44, 26, 0), "hand-2": (18, 0, -8)}},
         "stand": {"hips": 24.18 * U, "neck": (0, 0, 0), "turn": {"thigh-1": (0, 0, 4), "thigh-2": (0, 0, -4), "boot-1": (0, 0, -4), "boot-2": (0, 0, 4), "arm-1": (4, 0, 17), "fore-1": (22, 0, -5), "arm-2": (4, 0, -17), "fore-2": (22, 0, 5)}}}
def E(d): return rot("x", d[0]) @ rot("y", d[1]) @ rot("z", d[2])
def placed(pose, form=0):
    """{node: (matrix, place)} of the three things in a pose; form 0 near, 1 far, 2 low"""
    P = POSES[pose]; out = {}; H0 = np.array([0, P["hips"], 0]); ex = ("", "-far", "-low")[form]
    for t in ("giant-legs", "giant-body", "giant-head"):
        seat = np.array(SEAT.get(t, (0, 0, 0)), float) * U; M0 = E(P["neck"]) if t == "giant-head" else np.eye(3)
        def go(n, M, o):
            k = n.name[len(t + ex) + 1:]; o = o + M @ (np.array(n.at, float) if k != "hat" or pose != "sleep" else np.array([0, 6.62 * HU, -0.75 * HU])); M = M @ E(P["turn"].get(k, (0, 0, 0)) if k != "hat" or pose != "sleep" else (10, 0, 1.5)); out[k or t] = (M, o, n)
            for c in n.kids: go(c, M, o)
        root = next(n for n in GI if n.name == t + ex); go(root, M0, H0 + seat)
    return out
def soup(pose, form=0, skip=()):
    L_ = []
    for k, (M, o, n) in placed(pose, form).items():
        if k in skip: continue
        for p in n.parts:
            V_ = np.array(p.V) @ M.T + o
            for I, _, _ in p.F: L_ += [V_[[I[0], I[j], I[j + 1]]] for j in range(1, len(I) - 1)]
    return np.array(L_)
def table():
    PL = placed("sleep"); out = []
    for i, th, node, C_, say in W:
        M, o, n = PL[node]
        P = np.array([M @ c + o for c in C_]); up_ = np.cross(P[2] - P[1], P[0] - P[1]); up_ /= np.linalg.norm(up_); up_ *= np.sign(up_[1]) or 1; x, z = (P[0] - P[1] + P[3] - P[2]) / 2, (P[2] - P[1] + P[3] - P[0]) / 2
        out.append({"id": i, "thing": th, "node": node, "corners": [[round(float(v), 3) for v in c] for c in C_], "asleep": {"at": [round(float(v), 3) for v in P.mean(0)], "w": round(float(np.linalg.norm(x)), 2), "d": round(float(np.linalg.norm(z)), 2), "yaw": round(math.atan2(z[0], z[2]), 4), "tilt": round(math.degrees(math.acos(min(1, up_[1]))), 1)}, "what": say})
    return out
if __name__ == "__main__":
    names = [q.name for n in N for q in n.all()]; assert len(names) == len(set(names)), [x for x in names if names.count(x) > 1]
    for n in N:
        for q in n.all():
            for p in q.parts: lit_uv(p)
    J = {}
    for n in N:
        V = []; at_ = {}
        def go(q, o):
            o = np.array(o) + q.at; at_[q.name] = [round(float(x), 3) for x in o]
            for p in q.parts: V.append(np.array(p.V) + o)
            for k in q.kids: go(k, o)
        go(n, O); V = np.concatenate(V); mats = {m for q in n.all() for p in q.parts for _, m, _ in p.F}; J[n.name] = {"tris": n.count(), "min": [round(float(x), 3) for x in V.min(0)], "max": [round(float(x), 3) for x in V.max(0)], "tint": [w for w, m in (("color", "colour"), ("ground", "ground")) if m in mats]}
        if n.kids and not n.name.endswith(("-far", "-low")): J[n.name]["kids"] = {k.name: at_[k.name] for k in n.all()[1:]}
        if n.name in SEAT: J[n.name]["seat"] = [round(v * U, 4) for v in SEAT[n.name]]
        if T_: J[n.name].update(T_.INFO.get(n.name, {}))
    J["poses"] = {k: {"hips": round(p["hips"], 4), "neck": p["neck"], "turn": p["turn"]} for k, p in POSES.items()}; J["walk"] = table(); J["spots"] = [{"id": i, "thing": th, "node": n or th, "at": [round(float(v), 3) for v in p], "what": say} for i, th, n, p, say in SP]
    size = write_glb(sys.argv[1], N); line = lambda k, v: f' {json.dumps(k)}: ' + (json.dumps(v) if k not in ("walk", "spots") else "[\n  " + ",\n  ".join(json.dumps(x) for x in v) + "\n ]")
    open(sys.argv[2], "w", encoding="utf8", newline="\n").write("{\n" + ",\n".join(line(k, v) for k, v in J.items()) + "\n}\n"); print(size, "bytes,", len(N), "pieces,", len(names), "nodes"); print(" ".join(f"{k}:{v['tris']}" for k, v in J.items() if isinstance(v, dict) and "tris" in v))
