"""Rewrite a GLB in place: vertex colours (COLOR_n) as normalized unsigned bytes (VEC4, a quarter of float VEC4) and
normals as normalized signed bytes (KHR_mesh_quantization, which three.js's GLTFLoader and Blender read; a third).
Everything else is copied byte for byte. Usage: python glb_bytecolors.py a.glb [b.glb ...]  (numpy needed)"""
import json
import struct
import sys

import numpy as np


def pad(b, c):
    return b + c * ((4 - len(b) % 4) % 4)


def convert(path):
    raw = open(path, "rb").read()
    magic, ver, total = struct.unpack_from("<III", raw, 0)
    assert magic == 0x46546C67 and ver == 2
    jl, jt = struct.unpack_from("<II", raw, 12)
    js = json.loads(raw[20:20 + jl])
    off = 20 + jl
    bl, bt = struct.unpack_from("<II", raw, off)
    binb = raw[off + 8:off + 8 + bl]
    col_acc, nrm_acc = set(), set()
    for m in js.get("meshes", []):
        for pr in m["primitives"]:
            for k, a in pr["attributes"].items():
                if k.startswith("COLOR_"):
                    col_acc.add(a)
                elif k == "NORMAL":
                    nrm_acc.add(a)
    views = js["bufferViews"]
    users = {}
    for i, a in enumerate(js["accessors"]):
        if "bufferView" in a:
            users.setdefault(a["bufferView"], []).append(i)
    newdata = {}
    for ai in sorted(col_acc):
        a = js["accessors"][ai]
        if a["componentType"] != 5126:
            continue
        vi = a["bufferView"]
        assert users[vi] == [ai], "colour view shared"
        v = views[vi]
        nc = {"VEC3": 3, "VEC4": 4}[a["type"]]
        stride = v.get("byteStride", 4 * nc)
        base = v.get("byteOffset", 0) + a.get("byteOffset", 0)
        arr = np.zeros((a["count"], 4), np.float32)
        arr[:, 3] = 1.0
        for c in range(nc):
            arr[:, c] = np.frombuffer(binb, np.float32, a["count"], base + 4 * c) if stride == 4 * nc and c == 0 and False else \
                np.ndarray((a["count"],), np.float32, binb, base + 4 * c, (stride,))
        newdata[vi] = np.round(np.clip(arr, 0, 1) * 255).astype(np.uint8).tobytes()
        a.update({"componentType": 5121, "normalized": True, "type": "VEC4", "byteOffset": 0})
        a.pop("min", None)
        a.pop("max", None)
    for ai in sorted(nrm_acc):
        a = js["accessors"][ai]
        if a["componentType"] != 5126:
            continue
        vi = a["bufferView"]
        assert users[vi] == [ai], "normal view shared"
        v = views[vi]
        stride = v.get("byteStride", 12)
        base = v.get("byteOffset", 0) + a.get("byteOffset", 0)
        arr = np.zeros((a["count"], 4), np.float32)
        for c in range(3):
            arr[:, c] = np.ndarray((a["count"],), np.float32, binb, base + 4 * c, (stride,))
        arr[:, :3] /= np.maximum(np.linalg.norm(arr[:, :3], axis=1, keepdims=True), 1e-9)
        newdata[vi] = np.round(np.clip(arr, -1, 1) * 127).astype(np.int8).tobytes()
        a.update({"componentType": 5120, "normalized": True, "type": "VEC3", "byteOffset": 0})
        a.pop("min", None)
        a.pop("max", None)
        v["_stride4"] = True
        for key in ("extensionsUsed", "extensionsRequired"):
            if "KHR_mesh_quantization" not in js.setdefault(key, []):
                js[key].append("KHR_mesh_quantization")
    out = b""
    for vi, v in enumerate(views):
        if vi in newdata:
            data = newdata[vi]
            v.pop("byteStride", None)
            if v.pop("_stride4", False):
                v["byteStride"] = 4                   # (VEC3 bytes padded to 4: vertex attributes align to 4)
        else:
            s0 = v.get("byteOffset", 0)
            data = binb[s0:s0 + v["byteLength"]]
        out = pad(out, b"\0")
        v["byteOffset"] = len(out)
        v["byteLength"] = len(data)
        v["buffer"] = 0
        out += data
    out = pad(out, b"\0")
    js["buffers"] = [{"byteLength": len(out)}]
    jb = pad(json.dumps(js, separators=(",", ":")).encode(), b" ")
    glb = struct.pack("<III", 0x46546C67, 2, 12 + 8 + len(jb) + 8 + len(out)) + struct.pack("<II", len(jb), 0x4E4F534A) + jb \
        + struct.pack("<II", len(out), 0x004E4942) + out
    open(path, "wb").write(glb)
    return len(raw), len(glb), len(newdata)


if __name__ == "__main__":
    for f in sys.argv[1:]:
        print("BYTECOLORS", f, convert(f))
