# closeup.py: close-up renders of a decoded ride GLB, the camera beside a given point of a bike part (the worst body-in-bike spot
# from qa_p3.py), looking at it from the bike's side the point is on (or from above / the front).
#   blender -b --factory-startup -P closeup.py -- <decoded.glb> <jobs.json>
#   jobs.json: [{"clip": "trick_tabletop", "frame": 6, "part": "frame", "at": [x, y, z] (part-local, glTF axes), "out": "x.png",
#                "view": "side" | "low" | "top" | "front", "dist": 0.45}, ...]
import bpy, sys, json, math
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]
GLB, JOBS = a[0], json.load(open(a[1]))
sc = bpy.context.scene
for o in list(sc.objects): bpy.data.objects.remove(o)
sc.render.fps = 30
bpy.ops.import_scene.gltf(filepath=GLB)
for o in sc.objects:
    if o.name.startswith('Icosphere'): o.hide_render = True


def setclip(name, f):
    act = bpy.data.actions[name]
    for o in sc.objects:
        ad = o.animation_data
        if not ad: continue
        sl = [s for s in act.slots if s.identifier == 'OB' + o.name]
        ad.action = act if sl else None
        if sl: ad.action_slot = sl[0]
    sc.frame_set(int(round(act.frame_range[0] + f))); bpy.context.view_layer.update()     # f: the clip's 30 fps frame index


sc.render.engine = 'BLENDER_EEVEE'; sc.view_settings.view_transform = 'Standard'
w = bpy.data.worlds.new('pw'); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (0.80, 0.86, 0.92, 1); bg.inputs[1].default_value = 0.9
sun = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); sc.collection.objects.link(sun); sun.rotation_euler = (0.7, 0.1, 0.9); sun.data.energy = 3
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.lens = 35; cam.data.clip_start = 0.01
sc.render.resolution_x = 720; sc.render.resolution_y = 720
bike = bpy.data.objects['mtb_bike']
for j in JOBS:
    setclip(j['clip'], j['frame'])
    part = bpy.data.objects[j['part']]
    x, y, z = j['at']
    P = part.matrix_world @ Vector((x, -z, y))              # glTF (x, y, z) -> Blender local (x, -z, y)
    bm = bike.matrix_world; bi = bm.inverted()
    lat = (bm.to_3x3() @ Vector((1, 0, 0))).normalized(); up = (bm.to_3x3() @ Vector((0, 0, 1))).normalized()
    fwd = (bm.to_3x3() @ Vector((0, -1, 0))).normalized()     # glTF -z (the bike's front) -> Blender +y ... sign only matters for 'front'
    side = 1.0 if (bi @ P).x >= 0 else -1.0
    d = j.get('dist', 0.45)
    v = j.get('view', 'side')
    if v == 'top': off = up * d + lat * side * 0.10
    elif v == 'low': off = lat * side * d * 0.8 - up * d * 0.35 + fwd * d * 0.35     # from below the leg, a little to the front
    elif v == 'front': off = fwd * d + up * 0.12
    else: off = lat * side * d + up * 0.12
    cam.location = P + off
    cam.rotation_euler = (P - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = j['out']
    bpy.ops.render.render(write_still=True)
    print('CLOSEUP', j['out'])
print('CLOSEUP_DONE')
