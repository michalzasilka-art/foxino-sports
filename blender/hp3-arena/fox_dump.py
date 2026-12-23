"""Today's Foxino on his board (foxino-snowrider.glb), posed by his own clips -> fox.npz. Only a stand-in for my pictures.
blender -b --factory-startup -P fox_dump.py -- <glb> <out.npz> clip:share clip:share ..."""
import json
import sys

import bpy
import numpy as np

glb, out, *want = sys.argv[sys.argv.index('--') + 1:]
raw = open(glb, 'rb').read()
TT = json.loads(raw[20:20 + int.from_bytes(raw[12:16], 'little')])['materials'][0]['pbrMetallicRoughness']['baseColorTexture']['extensions']['KHR_texture_transform']
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb)
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
parts = [o for o in bpy.data.objects if o.type == 'MESH' and o.data.materials]
im = next(i for i in bpy.data.images if i.size[0] > 8)
w, h = im.size
px = np.empty(w * h * 4, 'f4')
im.pixels.foreach_get(px)
d = {'tex': (np.clip(px.reshape(h, w, 4)[::-1, :, :3], 0, 1) * 255 + .5).astype('u1')}
print('IMAGE', im.name, w, h, im.colorspace_settings.name, 'PARTS', [(o.name, len(o.data.polygons)) for o in parts])
for a in bpy.data.actions:
    print('CLIP', a.name, tuple(round(x, 1) for x in a.frame_range))
arm.animation_data_create()
for t in arm.animation_data.nla_tracks:
    t.mute = True
for q in want:
    clip, s = q.split(':')
    act = next(a for a in bpy.data.actions if a.name.split('_Armature')[0] == clip or a.name == clip or a.name.startswith(clip + '_'))
    arm.animation_data.action = act
    if hasattr(arm.animation_data, 'action_slot') and act.slots:
        arm.animation_data.action_slot = act.slots[0]
    f0, f1 = act.frame_range
    bpy.context.scene.frame_set(int(f0 + (f1 - f0) * float(s)), subframe=0)
    dg = bpy.context.evaluated_depsgraph_get()
    V, N, U, F, k = [], [], [], [], 0
    for o in parts:
        e = o.evaluated_get(dg)
        me = e.to_mesh()
        me.calc_loop_triangles()
        M = np.array(e.matrix_world)
        co = np.empty(len(me.vertices) * 3, 'f4')
        me.vertices.foreach_get('co', co)
        co = co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
        ln = np.empty(len(me.loops) * 3, 'f4')
        me.corner_normals.foreach_get('vector', ln)
        ln = ln.reshape(-1, 3) @ np.linalg.inv(M[:3, :3])
        ln /= np.maximum(np.linalg.norm(ln, axis=1, keepdims=True), 1e-9)
        uv = np.empty(len(me.loops) * 2, 'f4')
        me.uv_layers[0].data.foreach_get('uv', uv)
        lv = np.empty(len(me.loops), 'i4')
        me.loops.foreach_get('vertex_index', lv)
        tl = np.empty(len(me.loop_triangles) * 3, 'i4')
        me.loop_triangles.foreach_get('loops', tl)
        V.append(co[lv]), N.append(ln), U.append((uv.reshape(-1, 2) * [1, -1] + [0, 1]) * TT['scale'] + TT['offset']), F.append(tl.reshape(-1, 3) + k)
        k += len(lv)
        e.to_mesh_clear()
    V = np.concatenate(V)
    d[q + '|V'], d[q + '|N'], d[q + '|U'], d[q + '|F'] = V, np.concatenate(N), np.concatenate(U), np.concatenate(F)
    print('POSE', q, 'min', V.min(0).round(2), 'max', V.max(0).round(2), 'tris', len(d[q + '|F']))
np.savez(out, **d)
