"""Numeric check of SM_Fence_Light.glb against SM_Fence.glb (reads the GLB files directly, no Blender).

  python fence_light_check.py <furniture_dir>

Reports per file: triangles, bounds (glTF axes: x, y up, z downhill), materials, alpha mode, images,
extensions, cameras/lights, and the tiling ends: the vertex cross-sections at x = -2.0 and x = +2.0
must match (y, z) so sections butt together every 4 m.
"""
import json
import os
import struct
import sys

import numpy as np

DIR = os.path.abspath(sys.argv[1])
CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}


def load(path):
    b = open(path, "rb").read()
    jl = struct.unpack_from("<I", b, 12)[0]
    js = json.loads(b[20:20 + jl])
    bin_ = b[20 + jl + 8:]
    return js, bin_, len(b)


def acc(js, bin_, i):
    a = js["accessors"][i]
    bv = js["bufferViews"][a["bufferView"]]
    n, k = a["count"], NC[a["type"]]
    dt = np.dtype(CT[a["componentType"]])
    off = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    stride = bv.get("byteStride", dt.itemsize * k)
    raw = np.frombuffer(bin_, np.uint8, count=stride * (n - 1) + dt.itemsize * k, offset=off)
    out = np.lib.stride_tricks.as_strided(raw, (n, dt.itemsize * k), (stride, 1)).copy().view(dt).reshape(n, k)
    return out


def info(name):
    js, bin_, size = load(os.path.join(DIR, name))
    pts, tris = [], 0
    for m in js["meshes"]:
        for p in m["primitives"]:
            P = acc(js, bin_, p["attributes"]["POSITION"])
            pts.append(P)
            tris += (len(acc(js, bin_, p["indices"])) if "indices" in p else len(P)) // 3
    P = np.concatenate(pts)
    ends = {}
    for s in (-2.0, 2.0):
        sel = P[np.abs(P[:, 0] - s) < 1e-4]
        ends[s] = sorted({(round(float(y), 4), round(float(z), 4)) for _, y, z in sel})
    mats = [dict(name=m.get("name"), alphaMode=m.get("alphaMode", "OPAQUE"), alphaCutoff=m.get("alphaCutoff"),
                 doubleSided=m.get("doubleSided", False)) for m in js.get("materials", [])]
    return dict(file=name, bytes=size, tris=tris, nodes=[n.get("name") for n in js["nodes"]],
                node_trs=[{k: n[k] for k in ("translation", "rotation", "scale") if k in n} for n in js["nodes"]],
                bounds_min=[round(float(v), 4) for v in P.min(0)], bounds_max=[round(float(v), 4) for v in P.max(0)],
                materials=mats, images=[i.get("mimeType") for i in js.get("images", [])],
                extensionsUsed=js.get("extensionsUsed", []), cameras=len(js.get("cameras", [])),
                lights=len(js.get("extensions", {}).get("KHR_lights_punctual", {}).get("lights", [])),
                end_minus=ends[-2.0], end_plus=ends[2.0])


old, new = info("SM_Fence.glb"), info("SM_Fence_Light.glb")
rep = {"old": {k: v for k, v in old.items() if not k.startswith("end_")},
       "new": {k: v for k, v in new.items() if not k.startswith("end_")}}
rep["bounds_delta_max_abs"] = round(max(abs(a - b) for a, b in zip(old["bounds_min"] + old["bounds_max"],
                                                                 new["bounds_min"] + new["bounds_max"])), 4)
rep["new_tiling"] = dict(points_at_x_minus2=len(new["end_minus"]), points_at_x_plus2=len(new["end_plus"]),
                         ends_match=new["end_minus"] == new["end_plus"])
rep["old_tiling"] = dict(points_at_x_minus2=len(old["end_minus"]), points_at_x_plus2=len(old["end_plus"]),
                         ends_match=old["end_minus"] == old["end_plus"])
# drift end profile (points below z 0.3 at x = -2): every new point is also an SM_Fence end point,
# so a mixed row (old next to new) also butts cleanly
drift_new = [p for p in new["end_minus"] if p[0] < 0.3]
rep["drift_end_points_new"] = len(drift_new)
rep["drift_end_profile_same_as_old"] = all(p in old["end_minus"] for p in drift_new)
rep["new_end_points"] = new["end_minus"]
rep["old_end_points"] = old["end_minus"]
rep["PASS"] = (new["tris"] <= 250 and rep["bounds_delta_max_abs"] < 1e-3 and rep["new_tiling"]["ends_match"]
               and len(new["materials"]) == 1 and not new["extensionsUsed"] and not new["cameras"] and not new["lights"])
print(json.dumps(rep, indent=1))
with open(os.path.join(DIR, "source", "fence_light_check_report.json"), "w") as f:
    json.dump(rep, f, indent=1)
