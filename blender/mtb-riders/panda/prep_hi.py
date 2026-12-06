# import Tripo panda, put feet on z=0, save hi blend, render ortho views (+X, -X, +Y) textured
import bpy, sys, math
from mathutils import Vector
src, out = sys.argv[-2], sys.argv[-1]
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
bpy.ops.import_scene.gltf(filepath=src)
o = [x for x in bpy.context.scene.objects if x.type=='MESH'][0]
o.name = 'PandaHi'
import numpy as np
me=o.data; co=np.zeros(len(me.vertices)*3); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)
zmin = co[:,2].min(); co[:,2]-=zmin; me.vertices.foreach_set('co', co.ravel()); me.update()
print('HEIGHT', co[:,2].max())
sc=bpy.context.scene
sc.render.engine='BLENDER_WORKBENCH'; sc.display.shading.light='FLAT'; sc.display.shading.color_type='TEXTURE'
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera=cam
cam.data.type='ORTHO'; cam.data.ortho_scale=1.0
sc.render.resolution_x=1000; sc.render.resolution_y=1000
for nm,loc in (('px',(3,0,0.5)),('nx',(-3,0,0.5)),('ny',(0,-3,0.5))):
    cam.location=loc; cam.rotation_euler=(Vector((0,0,0.5))-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    sc.render.filepath=out+'_'+nm+'.png'; bpy.ops.render.render(write_still=True)
bpy.data.objects.remove(cam)
bpy.ops.wm.save_as_mainfile(filepath=out+'.blend', compress=False)
