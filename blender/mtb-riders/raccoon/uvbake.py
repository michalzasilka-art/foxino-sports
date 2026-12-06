# uvbake.py <rig.blend> <hi.blend> <out_dir> <res> <head_scale> : UVs on RacLow (head islands enlarged), Cycles bake colour + normal from RacHi
import bpy, sys, os, bmesh, time
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]
HI, OUTD, RES, HS = a[0], a[1], int(a[2]), float(a[3])
t0 = time.time()
with bpy.data.libraries.load(HI) as (src, dst): dst.objects = ['RacHi']
hi = dst.objects[0]; bpy.context.scene.collection.objects.link(hi)
lo = bpy.data.objects['RacLow']
sc = bpy.context.scene
# ---- UVs: head (above the neck) and body unwrapped separately, head scaled up, packed together
me = lo.data
while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
me.uv_layers.new(name='UVMap')
for o in sc.objects: o.select_set(o == lo)
bpy.context.view_layer.objects.active = lo
NECK = 0.085
bpy.ops.object.mode_set(mode='EDIT')
bm = bmesh.from_edit_mesh(me)
for f in bm.faces: f.select = f.calc_center_median().z > NECK
bmesh.update_edit_mesh(me)
bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=0.002, scale_to_bounds=False)
bm = bmesh.from_edit_mesh(me)
for f in bm.faces: f.select = f.calc_center_median().z <= NECK
bmesh.update_edit_mesh(me)
bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=0.002, scale_to_bounds=False)
bm = bmesh.from_edit_mesh(me); uvl = bm.loops.layers.uv.active
# scale head UVs by HS (relative texel density), body by 1 (smart_project gives roughly equal density inside each pass)
import math
def area3(fs): return sum(f.calc_area() for f in fs)
def areauv(fs):
    s = 0
    for f in fs:
        l = f.loops; p = [l_[uvl].uv for l_ in l]
        for i in range(1, len(p) - 1): s += abs((p[i] - p[0]).cross(p[i + 1] - p[0])) / 2
    return s
head = [f for f in bm.faces if f.calc_center_median().z > NECK]; body = [f for f in bm.faces if f.calc_center_median().z <= NECK]
dh = math.sqrt(areauv(head) / area3(head)); db = math.sqrt(areauv(body) / area3(body))
for fs, k in ((head, HS / dh), (body, 1.0 / db)):
    for f in fs:
        for l_ in f.loops: l_[uvl].uv = l_[uvl].uv * k
for f in bm.faces: f.select = True
bmesh.update_edit_mesh(me)
bpy.ops.uv.select_all(action='SELECT')
bpy.ops.uv.pack_islands(rotate=True, scale=True, margin=0.006)
bpy.ops.object.mode_set(mode='OBJECT')
print('BAKE uv done', time.time() - t0)
# ---- material + images
mat = bpy.data.materials.new('RacBody'); mat.use_nodes = True
lo.data.materials.clear(); lo.data.materials.append(mat)
nt = mat.node_tree; bsdf = nt.nodes['Principled BSDF']
imc = bpy.data.images.new('rac_color', RES, RES, alpha=False); imc.colorspace_settings.name = 'sRGB'
imn = bpy.data.images.new('rac_normal', RES, RES, alpha=False, float_buffer=False); imn.colorspace_settings.name = 'Non-Color'
tc = nt.nodes.new('ShaderNodeTexImage'); tc.image = imc
tn = nt.nodes.new('ShaderNodeTexImage'); tn.image = imn
nm = nt.nodes.new('ShaderNodeNormalMap')
nt.links.new(tc.outputs['Color'], bsdf.inputs['Base Color'])
# (normal not linked while baking, linked after)
sc.render.engine = 'CYCLES'
try:
    pr = bpy.context.preferences.addons['cycles'].preferences
    for dt in ('OPTIX', 'CUDA'):
        try:
            pr.compute_device_type = dt; pr.get_devices(); [setattr(d, 'use', True) for d in pr.devices]; break
        except Exception: pass
    sc.cycles.device = 'GPU'
except Exception as e: print('BAKE gpu?', e)
sc.cycles.samples = 4
bk = sc.render.bake
bk.use_selected_to_active = True; bk.use_cage = False; bk.cage_extrusion = 0.012; bk.max_ray_distance = 0.05; bk.margin = 12
for o in sc.objects: o.select_set(o in (hi, lo))
bpy.context.view_layer.objects.active = lo
nt.nodes.active = tc
bpy.ops.object.bake(type='DIFFUSE', pass_filter={'COLOR'})
print('BAKE colour', time.time() - t0)
nt.nodes.active = tn
bpy.ops.object.bake(type='NORMAL', normal_space='TANGENT')
print('BAKE normal', time.time() - t0)
nt.links.new(tn.outputs['Color'], nm.inputs['Color']); nt.links.new(nm.outputs['Normal'], bsdf.inputs['Normal'])
bsdf.inputs['Roughness'].default_value = 0.7; bsdf.inputs['Metallic'].default_value = 0.0
sc.render.image_settings.file_format = 'PNG'
for im, nmn in ((imc, 'rac_color.png'), (imn, 'rac_normal.png')):
    im.filepath_raw = os.path.join(OUTD, nmn); im.file_format = 'PNG'; im.save()
    im.pack()
bpy.data.objects.remove(hi)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUTD, 'rac_baked.blend'))
print('BAKE ok', time.time() - t0)
