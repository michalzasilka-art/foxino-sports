import bpy, math, sys
from mathutils import Vector
T = r"C:/Users/micha/Pictures/Claude Folder/Blender Lanes/work/a-tmp"
blend, prefix = sys.argv[sys.argv.index('--')+1:][:2]
bpy.ops.wm.open_mainfile(filepath=blend)
sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE'
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (0.8, 0.85, 0.9, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.8
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sc.collection.objects.link(sun); sun.rotation_euler = (0.8, 0.2, -0.5); sun.data.energy = 3
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
def shot(loc, tgt, lens, fn, rx=700, ry=700):
    cam.location = loc; cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = lens
    sc.render.resolution_x = rx; sc.render.resolution_y = ry; sc.render.filepath = T + '/' + fn; bpy.ops.render.render(write_still=True)
shot((0.9, -2.2, 0.7), (0, 0, 0.49), 50, prefix + '_full.png', 600, 900)
shot((0.25, -0.75, 0.9), (0, 0, 0.86), 60, prefix + '_head.png')
shot((-1.5, 1.6, 0.8), (0, 0, 0.49), 50, prefix + '_back.png', 600, 900)
