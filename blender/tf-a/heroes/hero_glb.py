"""The finished file of the heroes: soft shade in the corners, three distances, the skeleton of sports/models/rob2, ONE GLB (numpy only):  python hero_glb.py <out.glb>
Skinned nodes (each corner belongs to one joint): Body, Lines, Jets, Fins, FinsLines, Halo, HaloLines; further away the same with _LOD1 and _LOD2. Eyes: Face_<name>, children of the joint Head, their own middle = their pivot (squash them in y = he blinks).
Materials (the first word is the kind of future.js): shell_white, dark_joint, shell_visor, glow_eyes, glow_jet have their colour; glow_line and colour_paint are WHITE: they take the colour of the hero."""
import struct, json; import heroes as H; from hero_lib import *
COLOR = dict(shell=0xf6f1ec, dark=0x3a3f5c, visor=0xd28c5c, eyes=0xfff4dc, jet=0xffd9a0, line=0xffffff, paint=0xffffff); NAME = dict(shell="shell_white", dark="dark_joint", visor="shell_visor", eyes="glow_eyes", jet="glow_jet", line="glow_line", paint="colour_paint"); ROUGH = dict(shell=.32, dark=.45, visor=.12, paint=.4)
lin = lambda h: np.array([(c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in (((h >> s) & 255) / 255 for s in (16, 8, 0))]); DEEP = lin(0x7a3c36) / lin(COLOR["visor"])
UP = {b["name"]: b["parent"] for b in H.BIND}; NEXT = {"Chest": ["Head", "ShoulderL", "ShoulderR", "Hips"], "Spine": ["Hips"], "Neck": ["Head"], "Hand": ["Fingers", "Thumb"], "Head": ["Chest"], "Hips": ["Chest", "ThighL", "ThighR"], "Arm": ["Chest"], "Tips": ["Hand"]}


def finished(lod):
    """{node: [(material, V, N, C, F, joint)]}"""
    L = H.build(lod); T = {}
    for node, j, m in L:
        if node not in ("Lines", "FinsLines", "HaloLines") and (node != "Halo" or j != "Head"): T.setdefault(j, []).append(m.V[m.F])          # (the halo throws no shade on VOLT)
    out = {}
    for node, j, m in L:
        s = j[-1] if j[-1] in "LR" else ""; q = {j, UP[j]} | {x for x in NEXT.get(j[:-1] if s else j, [])} | {x + s for x in NEXT.get(j[:-1], []) if s}; q |= {"Fore" + s} if j[:4] == "Hand" else set(); t = np.concatenate([x for k in q if k in T for x in T[k]] + ([m.V[m.F]] if node.startswith("Halo") else [])); l = shadow(m.V, m.N, (t[:, 0], t[:, 1], t[:, 2])) if node not in ("Lines", "Jets", "FinsLines", "HaloLines") else np.ones(len(m.V))
        for mat in dict.fromkeys(m.m):
            u, F = np.unique(m.F[m.m == mat], return_inverse=True); V, N = m.V[u], unit(m.N[u]); c = np.ones((len(u), 3)); k = np.clip(.44 + .62 * l[u], 0, 1)[:, None]
            if mat == "visor": w = (V - H.HC) / H.HK + H.HC - H.SK.c; w = unit(w); x, y = np.degrees(np.arctan2(w[:, 0], w[:, 2])) / 47, (np.degrees(np.arcsin(w[:, 1])) + 5) / 38; r = (np.abs(x) ** 2.2 + np.abs(y + .13 * x * x) ** 2.2) ** (1 / 2.2); r = np.clip((r - .74) / .26, 0, 1)[:, None] * (1 if lod < 2 else .45); c = DEEP * (1 - r) + r; k = k * 0 + 1; k = np.where(r > .5, .92, 1.)
            if mat == "jet": k = k * 0 + 1
            c = c * k ** (A(1.12, 1.0, .82) if mat == "shell" else 1.0) if mat not in ("line",) else c          # the shade on white is a little blue, never grey
            out.setdefault(node, []).append((mat, V, N, np.clip(c, 0, 1), F.reshape(-1, 3), j))
    return out
def finished_faces():
    out = {}; warm = lin(0xffcf8e) / lin(COLOR["eyes"])
    for k, m in H.faces().items(): g = H.grow(m); c = np.clip(m.C, 0, 1)[:, None]; out[k] = ("eyes", g.V, g.N, np.clip(warm * (1 - c) + c, 0, 1), g.F, "Head")
    return out


class Glb:
    def __init__(s): s.j = dict(asset=dict(version="2.0", generator="hero_glb.py"), scene=0, scenes=[dict(nodes=[], name="heroes")], nodes=[], meshes=[], materials=[], accessors=[], bufferViews=[], buffers=[], skins=[]); s.d = []; s.mat = {}
    def put(s, a, typ, target=None, mm=False, norm=False):
        a = np.ascontiguousarray(a); s.j["bufferViews"].append({"buffer": 0, "byteLength": a.nbytes, **({"target": target} if target else {})}); s.d.append(a.tobytes()); q = dict(bufferView=len(s.d) - 1, componentType={"uint8": 5121, "uint16": 5123, "float32": 5126}[a.dtype.name], count=len(a), type=typ, **({"normalized": True} if norm else {}))
        if mm: q["min"], q["max"] = a.min(0).tolist(), a.max(0).tolist()
        s.j["accessors"].append(q); return len(s.j["accessors"]) - 1
    def material(s, k):
        if k not in s.mat: s.mat[k] = len(s.mat); c = lin(COLOR[k]).tolist(); s.j["materials"].append({"name": NAME[k], "pbrMetallicRoughness": dict(baseColorFactor=c + [1.], metallicFactor=0., roughnessFactor=ROUGH.get(k, .5)), **({"emissiveFactor": c} if k in ("line", "eyes", "jet") else {})})
        return s.mat[k]
    def prim(s, k, V, N, Co, F, J=None):
        c = np.round(np.clip(np.c_[Co, np.ones(len(Co))], 0, 1) * 255).astype("u1"); at = dict(POSITION=s.put(V.astype("f4"), "VEC3", 34962, True), NORMAL=s.put(unit(N).astype("f4"), "VEC3", 34962), COLOR_0=s.put(c, "VEC4", 34962, norm=True))
        if J is not None: q = np.zeros((len(V), 4), "u1"); q[:, 0] = J; w = np.zeros((len(V), 4), "u1"); w[:, 0] = 255; at.update(JOINTS_0=s.put(q, "VEC4", 34962), WEIGHTS_0=s.put(w, "VEC4", 34962, norm=True))
        return dict(attributes=at, indices=s.put(F.reshape(-1).astype("u2"), "SCALAR", 34963), material=s.material(k))
    def node(s, **q): s.j["nodes"].append(q); return len(s.j["nodes"]) - 1
    def mesh(s, name, prims): s.j["meshes"].append(dict(name=name, primitives=prims)); return len(s.j["meshes"]) - 1
    def save(s, f):
        b = b""
        for v, d in zip(s.j["bufferViews"], s.d): v["byteOffset"] = len(b); b += d + b"\0" * (-len(d) % 4)
        s.j["buffers"] = [dict(byteLength=len(b))]; t = json.dumps(s.j, separators=(",", ":")).encode(); t += b" " * (-len(t) % 4); open(f, "wb").write(struct.pack("<4sII", b"glTF", 2, 28 + len(t) + len(b)) + struct.pack("<I4s", len(t), b"JSON") + t + struct.pack("<I4s", len(b), b"BIN\0") + b); return 28 + len(t) + len(b)


if __name__ == "__main__":
    g = Glb(); ID = {}; info = {}
    for b in H.BIND: p = b["parent"] if b["parent"] in ID else None; ID[b["name"]] = g.node(name=b["name"], translation=(H.JOINT[b["name"]] - (H.JOINT[p] if p else 0)).round(6).tolist()); (g.j["nodes"][ID[p]].setdefault("children", []) if p else g.j["scenes"][0]["nodes"]).append(ID[b["name"]])
    names = [b["name"] for b in H.BIND][:30]; g.j["skins"] = [dict(name="rob2", joints=[ID[n] for n in names], inverseBindMatrices=g.put(np.array([b["ibm"] for b in H.BIND[:30]], "f4"), "MAT4"), skeleton=ID["Root"])]
    for lod in range(3):
        for node, P in finished(lod).items():
            pr = []
            for mat in dict.fromkeys(p[0] for p in P): q = [p for p in P if p[0] == mat]; o = np.cumsum([0] + [len(p[1]) for p in q]); pr.append(g.prim(mat, *[np.concatenate([p[i] for p in q]) for i in (1, 2, 3)], np.concatenate([p[4] + a for p, a in zip(q, o)]), np.concatenate([np.full(len(p[1]), names.index(p[5])) for p in q])))
            n = node + ("_LOD%d" % lod if lod else ""); g.j["scenes"][0]["nodes"].append(g.node(name=n, mesh=g.mesh("m-" + n, pr), skin=0)); info[n] = sum(len(p[4]) for p in P)
    F = finished_faces(); c = H.grow(Mesh(H.SK.at(H.way(A(0.), -6.)), Z3[None], [[0, 0, 0]], "x")).V[0]; c[2] *= .97
    for k, (m, V, N, Co, f, _) in F.items(): g.j["nodes"][ID["Head"]].setdefault("children", []).append(g.node(name="Face_" + k, translation=(c - H.JOINT["Head"]).round(5).tolist(), mesh=g.mesh("m-Face-" + k, [g.prim(m, V - c, N, Co, f)]))); info["Face_" + k] = len(f)
    print(sys.argv[1], g.save(sys.argv[1]) // 1024, "KB", len(g.j["nodes"]), "nodes", [m["name"] for m in g.j["materials"]]); print(info)
