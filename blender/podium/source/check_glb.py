"""Read a podium GLB back (glTF axes) and check the contract: tris, bounds, block sizes, Stand_*, Face_*, Medal_*.

Run with Blender's Python:  python.exe check_glb.py <model.glb>   -> prints JSON
"""
import json
import struct
import sys

import numpy as np

path = sys.argv[1]
with open(path, "rb") as f:
    data = f.read()
magic, ver, total = struct.unpack_from("<III", data, 0)
off, chunks = 12, {}
while off < total:
    ln, typ = struct.unpack_from("<II", data, off)
    chunks[typ] = data[off + 8: off + 8 + ln]
    off += 8 + ln
G = json.loads(chunks[0x4E4F534A])
BIN = chunks.get(0x004E4942, b"")
NC = {5126: ("f", 4), 5123: ("H", 2), 5125: ("I", 4), 5121: ("B", 1)}
NCOMP = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}


def acc(i):
    a = G["accessors"][i]
    bv = G["bufferViews"][a["bufferView"]]
    fmt, sz = NC[a["componentType"]]
    n = NCOMP[a["type"]]
    start = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    stride = bv.get("byteStride", sz * n)
    out = np.empty((a["count"], n), dtype=np.float64)
    for k in range(a["count"]):
        out[k] = struct.unpack_from("<" + fmt * n, BIN, start + k * stride)
    return out


def trs(node):
    m = np.eye(4)
    if "matrix" in node:
        return np.array(node["matrix"]).reshape(4, 4).T
    t = node.get("translation", [0, 0, 0])
    r = node.get("rotation", [0, 0, 0, 1])
    s = node.get("scale", [1, 1, 1])
    x, y, z, w = r
    R = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                  [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                  [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
    m[:3, :3] = R * np.array(s)
    m[:3, 3] = t
    return m


world = {}


def walk(i, parent):
    n = G["nodes"][i]
    w = parent @ trs(n)
    world[i] = w
    for c in n.get("children", []):
        walk(c, w)


for r in G["scenes"][G.get("scene", 0)]["nodes"]:
    walk(r, np.eye(4))

res = {"file_bytes": len(data), "nodes": {}, "tris": {}, "materials": [m["name"] for m in G.get("materials", [])],
       "extensionsUsed": G.get("extensionsUsed", []), "images": [im.get("mimeType") for im in G.get("images", [])]}
allpts = []
meshes = {}
for i, n in enumerate(G["nodes"]):
    name = n.get("name", f"node{i}")
    w = world.get(i)
    res["nodes"][name] = {"pos": [round(v, 4) for v in w[:3, 3]], "mesh": "mesh" in n}
    if "mesh" not in n:
        continue
    t = 0
    pts_all, info = [], []
    for p in G["meshes"][n["mesh"]]["primitives"]:
        P = acc(p["attributes"]["POSITION"])
        idx = acc(p["indices"]).astype(int).ravel() if "indices" in p else np.arange(len(P))
        t += len(idx) // 3
        Pw = (w @ np.c_[P, np.ones(len(P))].T).T[:, :3]
        pts_all.append(Pw)
        info.append((p, P, Pw, idx))
    res["tris"][name] = t
    pts = np.vstack(pts_all)
    allpts.append(pts)
    meshes[name] = (pts, info)
res["tris_total"] = sum(res["tris"].values())
A = np.vstack(allpts)
res["bounds"] = {"min": [round(v, 4) for v in A.min(0)], "max": [round(v, 4) for v in A.max(0)]}


def bb(name):
    p = meshes[name][0]
    return [round(v, 4) for v in p.min(0)], [round(v, 4) for v in p.max(0)]


blocks = {}
for k in (1, 2):
    pl, bd = bb(f"Plate_{k}"), bb(f"Block_{k}")
    blocks[k] = {"plate_min": pl[0], "plate_max": pl[1], "body_min": bd[0], "body_max": bd[1],
                 "width": round(pl[1][0] - pl[0][0], 4), "height": pl[1][1], "depth": round(pl[1][2] - pl[0][2], 4)}
    st = res["nodes"].get(f"Stand_{k}")
    cx, cz = (pl[0][0] + pl[1][0]) / 2, (pl[0][2] + pl[1][2]) / 2
    blocks[k]["stand"] = st and st["pos"]
    blocks[k]["stand_err"] = st and round(max(abs(st["pos"][0] - cx), abs(st["pos"][1] - pl[1][1]), abs(st["pos"][2] - cz)), 5)
    # Face quad
    fn = f"Face_{k}"
    pts, info = meshes[fn]
    p, P, Pw, idx = info[0]
    uv = acc(p["attributes"]["TEXCOORD_0"])
    nrm = acc(p["attributes"]["NORMAL"])
    tri = Pw[idx[:3]]
    gn = np.cross(tri[1] - tri[0], tri[2] - tri[0])
    gn = gn / np.linalg.norm(gn)
    # UV orientation: u grows with +X, v (glTF top-left origin) grows downward (-Y)
    cu = np.corrcoef(uv[:, 0], Pw[:, 0])[0, 1]
    cv = np.corrcoef(uv[:, 1], Pw[:, 1])[0, 1]
    mat = G["materials"][p["material"]]["name"]
    blocks[k]["face"] = {"size": [round(float(np.ptp(pts[:, 0])), 4), round(float(np.ptp(pts[:, 1])), 4)], "z": round(pts[:, 2].mean(), 4),
                         "y_range": [round(pts[:, 1].min(), 4), round(pts[:, 1].max(), 4)],
                         "geo_normal": [round(v, 4) for v in gn], "vertex_normals": [[round(v, 3) for v in r] for r in nrm],
                         "uv_min": [round(v, 4) for v in uv.min(0)], "uv_max": [round(v, 4) for v in uv.max(0)],
                         "u_vs_x": round(cu, 3), "v_vs_y": round(cv, 3), "material": mat,
                         "texture": "baseColorTexture" in G["materials"][p["material"]].get("pbrMetallicRoughness", {})}
    mb = bb(f"Medal_{k}")
    blocks[k]["medal"] = {"min": mb[0], "max": mb[1]}
res["blocks"] = blocks
res["names"] = sorted(res["nodes"])
print(json.dumps(res, indent=1))
