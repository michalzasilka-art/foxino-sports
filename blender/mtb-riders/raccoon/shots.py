# shots.py <blend obj> <outprefix> [views] : ortho workbench textured shots with a 5 cm grid overlay
import bpy, sys, os, math
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]
objname, outp = a[0], a[1]
views = a[2].split(',') if len(a) > 2 else ['px', 'nx', 'py', 'ny', 'top']
ortho = float(a[3]) if len(a) > 3 else 1.1
center = Vector([float(x) for x in a[4].split(',')]) if len(a) > 4 else Vector((0, 0, 0))
res = int(a[5]) if len(a) > 5 else 1100
sc = bpy.context.scene
for m in bpy.data.materials:
    if m.node_tree:
        for nd in m.node_tree.nodes:
            if nd.type == 'TEX_IMAGE' and nd.image and 'color' in nd.image.name.lower(): m.node_tree.nodes.active = nd
sc.render.engine = 'BLENDER_WORKBENCH'
import os
if os.environ.get('SOLID'):
    sc.display.shading.light = 'STUDIO'; sc.display.shading.color_type = 'SINGLE'; sc.display.shading.show_object_outline = False
else:
    sc.display.shading.light = 'FLAT'; sc.display.shading.color_type = 'TEXTURE'
sc.render.resolution_x = res; sc.render.resolution_y = res
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'; cam.data.ortho_scale = ortho
D = {'px': (1, 0, 0), 'nx': (-1, 0, 0), 'py': (0, 1, 0), 'ny': (0, -1, 0), 'top': (0, 0, 1)}
for v in views:
    d = Vector(D[v]); cam.location = center + d * 3
    cam.rotation_euler = (-d).to_track_quat('-Z', 'Y' if v != 'top' else 'Y').to_euler()
    sc.render.filepath = f'{outp}_{v}.png'; bpy.ops.render.render(write_still=True)
