"""Today's Foxino on his board (foxino-snowrider.glb) in a few poses of his clips -> fox.npz (points, normals, triangles, uv, picture), a stand-in for pictures only.
  blender -b --factory-startup -P hv_fox.py -- <foxino-snowrider.glb> <out.npz> clip:t clip:t ...
"""
import sys

import bpy
import numpy as np

glb, out, *want = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb)
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
sc = bpy.context.scene
print("ACTIONS", [a.name for a in bpy.data.actions], "fps", sc.render.fps)
print("OBJ", [(o.name, o.type, o.parent and o.parent.name, len(o.data.polygons) if o.type == 'MESH' else '') for o in bpy.data.objects])
img = next(i for i in bpy.data.images if i.size[0] > 8)
w, h = img.size
px = np.array(img.pixels[:], 'f4').reshape(h, w, img.channels)[..., :3]
d = {"T": (np.clip(px, 0, 1) * 255).astype('u1')}
if arm.animation_data is None:
    arm.animation_data_create()
for t in list(arm.animation_data.nla_tracks):
    t.mute = True
for q in want:
    name, t = q.split(":")
    act = next(a for a in bpy.data.actions if a.name.split("_Foxino")[0].split("_Armature")[0] == name or a.name.startswith(name))
    arm.animation_data.action = act
    if act.slots:
        arm.animation_data.action_slot = act.slots[0]
    f = float(t) * sc.render.fps + act.frame_range[0]
    sc.frame_set(int(f), subframe=f % 1)
    dg = bpy.context.evaluated_depsgraph_get()
    V, N, F, U, k = [], [], [], [], 0
    for o in bpy.data.objects:
        if o.type != 'MESH' or o.name.startswith("Icosphere"):
            continue
        e = o.evaluated_get(dg)
        me = e.to_mesh()
        me.calc_loop_triangles()
        M = np.array(e.matrix_world)
        n = len(me.loops)
        vi = np.zeros(n, int)
        me.loops.foreach_get("vertex_index", vi)
        co = np.zeros(len(me.vertices) * 3)
        me.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
        nn = np.array([c.vector[:] for c in me.corner_normals]) @ np.linalg.inv(M[:3, :3])
        uv = np.zeros(n * 2)
        me.uv_layers[0].data.foreach_get("uv", uv)
        tr = np.array([t.loops[:] for t in me.loop_triangles])
        V.append(co[vi]), N.append(nn), F.append(tr + k), U.append(uv.reshape(-1, 2))
        k += n
        e.to_mesh_clear()
    V, N, F, U = (np.concatenate(x) for x in (V, N, F, U))
    N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
    d[q + "|V"], d[q + "|N"], d[q + "|F"], d[q + "|U"] = V.astype('f4'), N.astype('f4'), F.astype('i4'), U.astype('f4')
    print("POSE", q, act.name, "min", V.min(0).round(2), "max", V.max(0).round(2), "tris", len(F))
np.savez(out, **d)
