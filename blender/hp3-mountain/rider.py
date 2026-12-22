"""The stand-in rider for the picture: today's Foxino on his board, one pose of one clip, as plain triangles with his own picture.
    blender -b --factory-startup -P rider.py -- <foxino-snowrider.glb> <out folder> <clip:time[:name]> ...
writes <name>.bin (see mesh_io.py) and rider-tex.bin (w, h, rgb)"""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mesh_io import write_bin  # noqa: E402

src, out, *jobs = sys.argv[sys.argv.index("--") + 1:]
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
bpy.ops.import_scene.gltf(filepath=src)
sc = bpy.context.scene
arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
meshes = [o for o in bpy.data.objects if o.type == "MESH" and o.find_armature()]
img = max((i for i in bpy.data.images if i.size[0]), key=lambda i: i.size[0])
W, H = img.size
px = np.empty(W * H * 4, np.float32)
img.pixels.foreach_get(px)
rgb = (px.reshape(H, W, 4)[::-1, :, :3] * 255 + 0.5).astype(np.uint8)
with open(os.path.join(out, "rider-tex.bin"), "wb") as f:
    f.write(np.array([W, H], np.uint32).tobytes() + rgb.tobytes())
mp = next((n for m in bpy.data.materials if m.use_nodes for n in m.node_tree.nodes if n.type == "MAPPING"), None)
UVT = (np.array(mp.inputs["Location"].default_value[:2]), np.array(mp.inputs["Scale"].default_value[:2])) if mp else (np.zeros(2), np.ones(2))    # (gltfpack scales the picture's coordinates)
print("UV", UVT)


def smooth(P, I, limit=62):
    """normals over the welded body: faces that meet at less than limit degrees shade as one"""
    key = np.unique((P * 20000).round().astype(np.int64), axis=0, return_inverse=True)[1].ravel()
    T = I.reshape(-1, 3)
    fn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
    ar = np.linalg.norm(fn, axis=1, keepdims=True) + 1e-12
    un = fn / ar
    N = np.zeros_like(P)
    from collections import defaultdict
    at = defaultdict(list)
    for t, tri in enumerate(T):
        for k in tri:
            at[key[k]].append(t)
    c = np.cos(np.radians(limit))
    for t, tri in enumerate(T):
        for k in tri:
            q = at[key[k]]
            m = (un[q] @ un[t]) > c
            N[k] += (fn[q] * m[:, None]).sum(0)
    return N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-12)


acts = {a.name: a for a in bpy.data.actions}
print("ACTIONS", sorted(acts), "tex", W, H, "meshes", [(m.name, len(m.data.polygons)) for m in meshes])
for t in list(arm.animation_data.nla_tracks):
    arm.animation_data.nla_tracks.remove(t)
fps = sc.render.fps
for job in jobs:
    clip, t, *nm = job.split(":")
    act = next(a for n, a in acts.items() if n == clip or n.startswith(clip + "_") or n.startswith(clip + "."))
    arm.animation_data.action = act
    if act.slots:
        arm.animation_data.action_slot = act.slots[0]
    fr = act.frame_range[0] + float(t) * fps
    sc.frame_set(int(fr), subframe=fr % 1)
    dg = bpy.context.evaluated_depsgraph_get()
    P, N, C, U, I, k = [], [], [], [], [], 0
    for ob in meshes:
        e = ob.evaluated_get(dg)
        me = e.to_mesh()
        me.calc_loop_triangles()
        L = len(me.loops)
        co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co)
        vi = np.empty(L, np.int32); me.loops.foreach_get("vertex_index", vi)
        no = np.empty(L * 3, np.float32); me.corner_normals.foreach_get("vector", no)
        uv = np.empty(L * 2, np.float32); me.uv_layers.active.data.foreach_get("uv", uv)
        tri = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("loops", tri)
        M = np.array(e.matrix_world, np.float32)
        p = co.reshape(-1, 3)[vi] @ M[:3, :3].T + M[:3, 3]
        n = no.reshape(-1, 3) @ np.linalg.inv(M[:3, :3])
        n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
        P.append(p); N.append(n); U.append(uv.reshape(-1, 2)); I.append(tri + k)
        k += L
        e.to_mesh_clear()
    P, N, U, I = np.concatenate(P), np.concatenate(N), np.concatenate(U), np.concatenate(I)
    P, N = P[:, [0, 2, 1]] * [1, 1, -1], N[:, [0, 2, 1]] * [1, 1, -1]      # Blender -> glTF axes
    U = U * UVT[1] + UVT[0]
    U = np.stack([U[:, 0], 1 - U[:, 1]], 1)
    N = smooth(P, I)
    write_bin(os.path.join(out, (nm[0] if nm else clip) + ".bin"), P, N, np.ones_like(P), I, U)
    print("RIDER", job, "size", (P.max(0) - P.min(0)).round(3), "min", P.min(0).round(3), "tris", len(I) // 3)
