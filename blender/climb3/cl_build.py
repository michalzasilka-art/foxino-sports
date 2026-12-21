# cl_build.py - writes the climbing clips for one climber.
#   blender -b --factory-startup -P cl_build.py -- <rig.glb> <tag> <clips_out.glb> <verify_out.glb> [clip,clip..]
# clips_out (C3's CLIP-SPEC): the Armature and its 65 joints, no mesh, no skin, no scale keys. In place: rotations on every
# joint, the hips' translation stays at rest. The way of the hips (up, side = to his left, out = off the wall; GAME metres) is
# in each clip's extras and in <clips_out>.json, with the contacts: with that path the planted hands and feet stand still,
# once the game lengthens each arm evenly so that its wrist is on the hold.
# verify_out: the shipped rig with path and stretch played in, for cl_check.py and cl_sheet.py; <verify_out>.clip.glb: the
# shipped rig with exactly the delivered tracks.
import sys, os, json, struct, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector, Matrix, Quaternion
import cl_rig, cl_cap, cl_moves as M

A = sys.argv[sys.argv.index("--") + 1:]
SRC, TAG, OUT, VERIFY = A[:4]
WANT = A[4].split(",") if len(A) > 4 else list(M.CLIPS)
P = cl_rig.P
r = cl_rig.Rig(SRC)
A4 = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1)))


def glb_read(path):
    b = open(path, "rb").read()
    n = struct.unpack_from("<I", b, 12)[0]
    js = json.loads(b[20:20 + n])
    o = 20 + n
    return js, bytearray(b[o + 8:o + 8 + struct.unpack_from("<I", b, o)[0]])


JS, BIN = glb_read(SRC)
NODES, NPAR = JS["nodes"], {}
for i, nd in enumerate(NODES):
    for c in nd.get("children", []):
        NPAR[c] = i


def node_local(nd):
    if "matrix" in nd:
        m = nd["matrix"]
        return Matrix([m[0:4], m[4:8], m[8:12], m[12:16]]).transposed()
    q = nd.get("rotation", [0, 0, 0, 1])
    return Matrix.LocRotScale(Vector(nd.get("translation", [0, 0, 0])), Quaternion((q[3], q[0], q[1], q[2])), Vector(nd.get("scale", [1, 1, 1])))


def nworld(i):
    m = node_local(NODES[i])
    while i in NPAR:
        i = NPAR[i]
        m = node_local(NODES[i]) @ m
    return m


JOINTS = JS["skins"][0]["joints"]
JN = [NODES[j]["name"][len(P):] for j in JOINTS]
JSET = set(JOINTS)
C, worst = {}, 0.0
for n, j in zip(JN, JOINTS):
    C[n] = (A4 @ r.M0[n]).inverted() @ nworld(j)       # the joint's own frame in the file against Blender's bone frame
    worst = max(worst, C[n].translation.length)
STATIC = {j: nworld(j) for j in {NPAR.get(j) for j in JOINTS} if j is not None and j not in JSET}
print("@@RIG", TAG, "joints", len(JOINTS), "frame offset %.6f" % worst)
R0 = {n: m.to_3x3() for n, m in r.M0.items()}


def locals_of(G, Hp, S):
    W = {j: A4 @ Matrix.Translation(Hp[n]) @ (G[n] @ R0[n] * S[n]).to_4x4() @ C[n] for n, j in zip(JN, JOINTS)}
    out = {}
    for j in JOINTS:
        p = NPAR.get(j)
        out[j] = ((W[p] if p in W else STATIC[p]).inverted() @ W[j]).decompose()
    return out


TR = {"Hips", "LeftArm", "RightArm"}
SC = {a + b for a in ("Left", "Right") for b in ("Arm", "Hand")}
CL, EXPECT, RK = [], {}, 1.69
for name in WANT:
    dur, fps, fn = M.CLIPS[name]
    n = int(math.ceil(dur * fps - 1e-6))
    times = [min(k / fps, dur) for k in range(n + 1)]
    tracks, rises, ex = {j: [] for j in JOINTS}, [], []
    plain = {j: [] for j in JOINTS}
    path = {"fps": fps, "up": [], "side": [], "out": [], "armL": [], "armR": [], **{k: [round(x, 4) for x in v] for k, v in M.CONTACTS.get(name, {}).items()}, **getattr(M, "MARKS", {}).get(name, {})}
    cap = getattr(M, "ARMCAP", None)
    cap = cap(name) if cap else None
    for t in times:
        p, rise = fn(t)
        if cap:
            p = cl_cap.capped(r, M, name, t, p, rise, cap)
        D, G, Hp, S, off, info = r.solve(p, rise)
        for j, v in locals_of(G, Hp, S).items():
            tracks[j].append(v)
        G1, H1, S1 = r.fk({k: v for k, v in D.items() if isinstance(k, str)}, Vector(), {})
        for j, v in locals_of(G1, H1, S1).items():
            plain[j].append(v)
        path["up"].append(round((rise + p["hz"]) * RK, 4))
        path["side"].append(round(p["hx"] * RK, 4))
        path["out"].append(round(p["hy"] * RK, 4))
        if name.startswith("ledge_"):                    # LEDGE-SPEC: the hips bone from the ledge's top and the wall's plane, not from its rest
            path["up"][-1], path["side"][-1], path["out"][-1] = (round(v * RK, 4) for v in (Hp["Hips"].z - M.LEDGE["top"], Hp["Hips"].x, Hp["Hips"].y - M.LEDGE["wall"]))
        if name in getattr(M, "WAY", {}):
            path["up"][-1], path["side"][-1], path["out"][-1] = (round(v, 4) for v in M.WAY[name](t, Hp["Hips"], rise))
        for k in ("L", "R"):
            path["arm" + k].append(round(info["reach" + k] / 0.985 if info["reach" + k] > 0.985 else 1.0, 3))
        rises.append(rise)
        ex.append({k: list(Hp[k]) for k in ("Hips", "Head", "LeftHand", "RightHand", "LeftForeArm", "RightForeArm", "LeftFoot", "RightFoot", "LeftLeg", "RightLeg")})
    EXPECT[name] = {"times": times, "rise": rises, "heads": ex, "armL": path["armL"], "armR": path["armR"], "cap": cap}
    CL.append((name, times, tracks, plain, path))


def pack(js, data, items, comps, typ, minmax=False):
    while len(data) % 4:
        data.append(0)
    off = len(data)
    flat = [c for it in items for c in it]
    data += struct.pack("<%df" % len(flat), *flat)
    js["bufferViews"].append({"buffer": 0, "byteOffset": off, "byteLength": len(data) - off})
    a = {"bufferView": len(js["bufferViews"]) - 1, "componentType": 5126, "count": len(items), "type": typ}
    if minmax:
        a["min"] = [struct.unpack("<f", struct.pack("<f", min(it[i] for it in items)))[0] for i in range(comps)]
        a["max"] = [struct.unpack("<f", struct.pack("<f", max(it[i] for it in items)))[0] for i in range(comps)]
    js["accessors"].append(a)
    return len(js["accessors"]) - 1


def add(js, data, nodemap, full):
    anims = []
    for name, times, tracks, plain, path in CL:
        tracks = tracks if full else plain
        tf = pack(js, data, [(t,) for t in times], 1, "SCALAR", True)
        t2 = pack(js, data, [(times[0],), (times[-1],)], 1, "SCALAR", True)
        an = {"name": name, "channels": [], "samplers": []}
        an["extras"] = path

        def track(j, path, vals, comps):
            const = all(max(abs(a - b) for a, b in zip(v, vals[0])) < 1e-5 for v in vals)
            an["samplers"].append({"input": t2 if const else tf, "interpolation": "LINEAR",
                                   "output": pack(js, data, vals[:1] * 2 if const else vals, comps, "VEC4" if comps == 4 else "VEC3")})
            an["channels"].append({"sampler": len(an["samplers"]) - 1, "target": {"node": nodemap[j], "path": path}})
        for n, j in zip(JN, JOINTS):
            qs, prev = [], None
            for loc, q, s in tracks[j]:
                if prev is not None and prev.dot(q) < 0:
                    q = -q
                qs.append((q.x, q.y, q.z, q.w))
                prev = q
            track(j, "rotation", qs, 4)
            if n in (TR if full else {"Hips"}):
                track(j, "translation", [tuple(v[0]) for v in tracks[j]], 3)
            if n in SC and full:
                track(j, "scale", [tuple(v[2]) for v in tracks[j]], 3)
        anims.append(an)
    return anims


def glb_write(js, data, path):
    while len(data) % 4:
        data.append(0)
    js["buffers"] = [{"byteLength": len(data)}]
    jb = json.dumps(js, separators=(",", ":")).encode()
    jb += b" " * ((4 - len(jb) % 4) % 4)
    open(path, "wb").write(struct.pack("<III", 0x46546C67, 2, 20 + len(jb) + 8 + len(data)) + struct.pack("<II", len(jb), 0x4E4F534A) + jb
                           + struct.pack("<II", len(data), 0x004E4942) + bytes(data))


root = next(i for i in range(len(NODES)) if i not in NPAR and any(c in JSET for c in NODES[i].get("children", [])))
keep = [root] + JOINTS
nmap = {o: k for k, o in enumerate(keep)}
nodes = []
for o in keep:
    nd = {k: v for k, v in NODES[o].items() if k in ("name", "translation", "rotation", "scale", "matrix")}
    ch = [nmap[c] for c in NODES[o].get("children", []) if c in nmap]
    if ch:
        nd["children"] = ch
    nodes.append(nd)
cj = {"asset": {"version": "2.0", "generator": "FoxSports B1 cl_build.py"}, "scene": 0, "scenes": [{"nodes": [0]}],
      "nodes": nodes, "bufferViews": [], "accessors": []}
data = bytearray()
cj["animations"] = add(cj, data, nmap, False)
glb_write(cj, data, OUT)
json.dump({c[0]: c[4] for c in CL}, open(OUT[:-4] + ".json", "w"), separators=(",", ":"))
for full, path in ((True, VERIFY), (False, VERIFY + ".clip.glb")):
    vj = json.loads(json.dumps(JS))
    vd = bytearray(BIN)
    vj["animations"] = add(vj, vd, {j: j for j in JOINTS}, full)
    glb_write(vj, vd, path)
json.dump(EXPECT, open(VERIFY + ".json", "w"))
print("@@DONE", TAG, "bytes", os.path.getsize(OUT), {c[0]: len(c[1]) for c in CL})
