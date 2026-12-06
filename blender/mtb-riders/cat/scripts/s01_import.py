import bpy, sys, os, math
from mathutils import Vector
T = r"C:/Users/micha/Pictures/Claude Folder/Blender Lanes/work/a-tmp"
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
bpy.ops.import_scene.gltf(filepath=T + "/cat_dec.glb")
o = [o for o in bpy.data.objects if o.type == 'MESH'][0]
o.name = 'cat_hi'
bpy.context.view_layer.update()
bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
mn = Vector([min(v[i] for v in bb) for i in range(3)]); mx = Vector([max(v[i] for v in bb) for i in range(3)])
print('BBOX', tuple(round(x,4) for x in mn), tuple(round(x,4) for x in mx), 'parent', o.parent, 'rot', tuple(o.rotation_euler), 'scale', tuple(o.scale))
# apply transform
bpy.context.view_layer.objects.active = o; o.select_set(True)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
for p in o.data.polygons: p.use_smooth = True
bpy.ops.wm.save_as_mainfile(filepath=T + "/cat_hi.blend")
# ortho shots
sc = bpy.context.scene; sc.render.engine = 'BLENDER_WORKBENCH'
sc.display.shading.light = 'FLAT'; sc.display.shading.color_type = 'TEXTURE'
sc.render.resolution_x = 1000; sc.render.resolution_y = 1000
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'; cam.data.ortho_scale = 1.0
c = (mn + mx) / 2
for nm, loc, rot in (('front', (c.x, mn.y - 2, c.z), (math.pi/2, 0, 0)), ('back', (c.x, mx.y + 2, c.z), (math.pi/2, 0, math.pi)), ('right', (mx.x + 2, c.y, c.z), (math.pi/2, 0, math.pi/2)), ('left', (mn.x - 2, c.y, c.z), (math.pi/2, 0, -math.pi/2))):
    cam.location = loc; cam.rotation_euler = rot
    sc.render.filepath = T + f"/hi_{nm}.png"; bpy.ops.render.render(write_still=True)
print('CENTER', tuple(c))
