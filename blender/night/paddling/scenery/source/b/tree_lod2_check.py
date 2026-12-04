"""Summer lake lane B: check the patched tree GLBs against the originals (plain Python, no bpy).
python tree_lod2_check.py <orig_dir> <new_dir>
LOD0/LOD1 untouched (original BIN bytes are a prefix of the new BIN, every original JSON entry equal),
root nodes, materials/images/textures counts, tris per LOD, LOD2 bounds vs LOD0 (height, width x, depth z)."""
import json, struct, sys, os
import numpy as np
def read(p):
    b = open(p, "rb").read(); jl = struct.unpack("<I", b[12:16])[0]; js = json.loads(b[20:20 + jl])
    o = 20 + jl; bl = struct.unpack("<I", b[o:o + 4])[0]; return js, b[o + 8:o + 8 + bl], len(b)
def acc(js, binc, i):
    a = js["accessors"][i]; bv = js["bufferViews"][a["bufferView"]]
    n = {"SCALAR": 1, "VEC2": 2, "VEC3": 3}[a["type"]]; dt = {5126: np.float32, 5123: np.uint16, 5125: np.uint32}[a["componentType"]]
    return np.frombuffer(binc, dt, a["count"] * n, bv.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(a["count"], n)
out = {}
for name in ("SM_Tree_Leafy", "SM_Tree_PineSummer"):
    jo, bo, so = read(os.path.join(sys.argv[1], name + ".glb")); jn, bn, sn = read(os.path.join(sys.argv[2], name + ".glb"))
    r = {"bytes_old": so, "bytes_new": sn}
    r["bin_prefix_identical"] = bn[:len(bo)] == bo
    same = True
    for k, v in jo.items():
        if k == "buffers": continue  # only byteLength grows
        if k == "scenes":  # the scene gains the LOD2 root node at the end
            same &= jn[k][0]["nodes"][:len(v[0]["nodes"])] == v[0]["nodes"] and len(jn[k]) == len(v); continue
        if isinstance(v, list): same &= jn[k][:len(v)] == v
        else: same &= jn[k] == v
    r["orig_json_entries_identical"] = bool(same)
    r["root_nodes"] = [jn["nodes"][i]["name"] for i in jn["scenes"][0]["nodes"]]
    r["materials"] = len(jn["materials"]); r["images"] = len(jn["images"]); r["textures"] = len(jn["textures"])
    r["extensionsUsed"] = jn.get("extensionsUsed", [])
    tri, bb = {}, {}
    for nd in jn["nodes"]:
        pr = jn["meshes"][nd["mesh"]]["primitives"]
        tri[nd["name"]] = sum(jn["accessors"][p["indices"]]["count"] // 3 for p in pr)
        r.setdefault("node_has_transform", {})[nd["name"]] = any(k in nd for k in ("matrix", "translation", "rotation", "scale"))
        P = np.vstack([acc(jn, bn, p["attributes"]["POSITION"]) for p in pr]); bb[nd["name"]] = (P.min(0), P.max(0))
        r.setdefault("materials_used", {})[nd["name"]] = [p.get("material") for p in pr]
    r["tris"] = tri
    l0, l2 = bb[name], bb[name + "_LOD2"]
    d0, d2 = l0[1] - l0[0], l2[1] - l2[0]
    r["lod0_size_xyz"] = d0.round(3).tolist(); r["lod2_size_xyz"] = d2.round(3).tolist()
    r["lod2_vs_lod0_pct"] = dict(width_x=round(float(100 * (d2[0] / d0[0] - 1)), 2), height_y=round(float(100 * (d2[1] / d0[1] - 1)), 2), depth_z=round(float(100 * (d2[2] / d0[2] - 1)), 2))
    r["lod2_base_y"] = float(l2[0][1])
    a = jn["accessors"][jn["meshes"][-1]["primitives"][0]["attributes"]["TEXCOORD_0"]]
    uv = acc(jn, bn, jn["meshes"][-1]["primitives"][0]["attributes"]["TEXCOORD_0"])
    r["lod2_uv_range"] = [uv.min(0).round(3).tolist(), uv.max(0).round(3).tolist()]
    nrm = acc(jn, bn, jn["meshes"][-1]["primitives"][0]["attributes"]["NORMAL"])
    r["lod2_normals_unit"] = bool(np.allclose(np.linalg.norm(nrm, axis=1), 1, atol=1e-4))
    out[name] = r
print(json.dumps(out, indent=1))
