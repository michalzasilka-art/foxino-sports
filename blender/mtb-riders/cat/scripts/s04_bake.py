import bpy, bmesh, math, sys, time
from mathutils import Vector
T = r"C:/Users/micha/Pictures/Claude Folder/Blender Lanes/work/a-tmp"
RES = 2048
bpy.ops.wm.open_mainfile(filepath=T + "/cat_hi_t.blend")
sc = bpy.context.scene
hi = bpy.data.objects['cat_hi']
with bpy.data.libraries.load(T + "/cat_lo_qf.blend", link=False) as (src, dst):
    dst.objects = ['cat_lo']
lo = dst.objects[0]; sc.collection.objects.link(lo)
# ---- UVs
for ob in sc.objects: ob.select_set(False)
bpy.context.view_layer.objects.active = lo; lo.select_set(True)
while lo.data.uv_layers: lo.data.uv_layers.remove(lo.data.uv_layers[0])
lo.data.uv_layers.new(name='UVMap')
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.0, area_weight=0.0, scale_to_bounds=False)
bpy.ops.uv.average_islands_scale()
# scale the head islands up (face crisp)
bm = bmesh.from_edit_mesh(lo.data); uv = bm.loops.layers.uv.active
bm.faces.ensure_lookup_table()
# islands by uv connectivity: use face groups via seams of smart project -> flood over shared uv coords
from collections import defaultdict
def key(l): return (round(l[uv].uv.x, 6), round(l[uv].uv.y, 6), l.vert.index)
parent = list(range(len(bm.faces)))
def find(a):
    while parent[a] != a: parent[a] = parent[parent[a]]; a = parent[a]
    return a
owner = {}
for f in bm.faces:
    for l in f.loops:
        k = key(l)
        if k in owner: parent[find(f.index)] = find(owner[k])
        else: owner[k] = f.index
isl = defaultdict(list)
for f in bm.faces: isl[find(f.index)].append(f)
nhead = 0
for r, fs in isl.items():
    zc = sum(f.calc_center_median().z for f in fs) / len(fs)
    if zc > 0.765:
        nhead += 1
        cen = Vector((0, 0))
        n = 0
        for f in fs:
            for l in f.loops: cen += l[uv].uv; n += 1
        cen /= n
        for f in fs:
            for l in f.loops: l[uv].uv = cen + (l[uv].uv - cen) * 1.7
bmesh.update_edit_mesh(lo.data)
bpy.ops.uv.select_all(action='SELECT')
bpy.ops.uv.pack_islands(udim_source='CLOSEST_UDIM', rotate=True, scale=True, margin_method='FRACTION', margin=0.006, shape_method='CONCAVE')
bpy.ops.object.mode_set(mode='OBJECT')
print('UV islands', len(isl), 'head islands', nhead)
# ---- bake material on lo
mat = bpy.data.materials.new('cat_body'); mat.use_nodes = True
nt = mat.node_tree
img_c = bpy.data.images.new('cat_color', RES, RES, alpha=False)
img_n = bpy.data.images.new('cat_normal', RES, RES, alpha=False); img_n.colorspace_settings.name = 'Non-Color'
tn = nt.nodes.new('ShaderNodeTexImage'); tn.image = img_c
lo.data.materials.clear(); lo.data.materials.append(mat)
sc.render.engine = 'CYCLES'
try:
    prefs = bpy.context.preferences.addons['cycles'].preferences
    for dt in ('OPTIX', 'CUDA'):
        try:
            prefs.compute_device_type = dt; prefs.get_devices()
            if any(d.type == dt for d in prefs.devices):
                for d in prefs.devices: d.use = (d.type == dt)
                sc.cycles.device = 'GPU'; print('DEVICE', dt); break
        except Exception as e: pass
except Exception as e: print('no gpu', e)
sc.cycles.samples = 16
bk = sc.render.bake
bk.use_selected_to_active = True; bk.cage_extrusion = 0.01; bk.max_ray_distance = 0.025; bk.margin = 16; bk.margin_type = 'EXTEND'
for ob in sc.objects: ob.select_set(False)
hi.select_set(True); lo.select_set(True); bpy.context.view_layer.objects.active = lo
nt.nodes.active = tn
t0 = time.time()
bk.use_pass_direct = False; bk.use_pass_indirect = False; bk.use_pass_color = True
bpy.ops.object.bake(type='DIFFUSE', pass_filter={'COLOR'})
print('BAKE color', time.time()-t0)
tn.image = img_n; nt.nodes.active = tn
bk.normal_space = 'TANGENT'
bpy.ops.object.bake(type='NORMAL')
print('BAKE normal', time.time()-t0)
for img, nm in ((img_c, 'cat_color'), (img_n, 'cat_normal')):
    img.filepath_raw = T + f"/{nm}.png"; img.file_format = 'PNG'; img.save()
# wire material for preview
tn.image = img_c
bsdf = nt.nodes['Principled BSDF']; nt.links.new(tn.outputs['Color'], bsdf.inputs['Base Color'])
tnn = nt.nodes.new('ShaderNodeTexImage'); tnn.image = img_n
nm_ = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(tnn.outputs['Color'], nm_.inputs['Color']); nt.links.new(nm_.outputs['Normal'], bsdf.inputs['Normal'])
bsdf.inputs['Roughness'].default_value = 0.8
bpy.data.objects.remove(hi)
bpy.ops.outliner.orphans_purge(do_recursive=True)
img_c.pack(); img_n.pack()
bpy.ops.wm.save_as_mainfile(filepath=T + "/cat_lo_baked.blend")
print('DONE')
