# bake.py <lo.blend> <out.blend> <outdir> <colres> <norres>: UV-unwrap PandaLo, bake colour + tangent normal from PandaHi (Cycles GPU)
import bpy, sys, bmesh, math, os, time
import numpy as np
args = sys.argv[sys.argv.index('--')+1:]
out, od, CR, NR = args[0], args[1], int(args[2]), int(args[3])
sc = bpy.context.scene
hi = bpy.data.objects['PandaHi']; lo = bpy.data.objects['PandaLo']
for nm in [o.name for o in bpy.data.objects if o.name not in ('PandaHi','PandaLo')]: bpy.data.objects.remove(bpy.data.objects[nm])
hi.hide_set(False); hi.hide_render=False; lo.hide_set(False); lo.hide_render=False
# small islands report
bm = bmesh.new(); bm.from_mesh(lo.data); bm.verts.ensure_lookup_table()
seen=set(); isl=[]
for v in bm.verts:
    if v.index in seen: continue
    st=[v]; seen.add(v.index); grp=[]
    while st:
        x=st.pop(); grp.append(x.index)
        for e in x.link_edges:
            y=e.other_vert(x)
            if y.index not in seen: seen.add(y.index); st.append(y)
    isl.append(grp)
for g in isl:
    if len(g) < 500:
        c = np.array([bm.verts[i].co for i in g]); print('SMALLISLAND', len(g), c.min(0).round(3), c.max(0).round(3))
bm.free()
# --- UVs: new layer, smart project, head islands x1.6 texel density, pack
me = lo.data
for u in list(me.uv_layers): me.uv_layers.remove(u)
uv = me.uv_layers.new(name='UVMap'); me.uv_layers.active = uv
for o in sc.objects: o.select_set(False)
bpy.context.view_layer.objects.active = lo; lo.select_set(True)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.004, area_weight=0.0, scale_to_bounds=False)
bm = bmesh.from_edit_mesh(me); ul = bm.loops.layers.uv.active
# scale face/head islands: faces with centroid in the head region get uv scaled about their island centre
co_head = lambda f: (f.calc_center_median().z > 0.70 and abs(f.calc_center_median().y) < 0.2)
face_front = lambda f: (f.calc_center_median().z > 0.69 and f.calc_center_median().z < 0.84 and f.calc_center_median().x > 0.02 and abs(f.calc_center_median().y) < 0.13)
# islands by uv connectivity
bm.faces.ensure_lookup_table()
from collections import defaultdict
key = lambda l: (round(l[ul].uv.x, 6), round(l[ul].uv.y, 6), l.vert.index)
parent = list(range(len(bm.faces)))
def find(a):
    while parent[a]!=a: parent[a]=parent[parent[a]]; a=parent[a]
    return a
owner = {}
for f in bm.faces:
    for l in f.loops:
        k = key(l)
        if k in owner: parent[find(f.index)] = find(owner[k])
        else: owner[k] = f.index
groups = defaultdict(list)
for f in bm.faces: groups[find(f.index)].append(f)
ns = 0
for g in groups.values():
    k = 1.0
    if sum(face_front(f) for f in g) > len(g)*0.3: k = 2.0
    elif sum(co_head(f) for f in g) > len(g)*0.5: k = 1.5
    if k == 1.0: continue
    ns += 1
    pts = [l[ul].uv.copy() for f in g for l in f.loops]; c = sum(pts, pts[0]*0) / len(pts)
    for f in g:
        for l in f.loops: l[ul].uv = c + (l[ul].uv - c) * k
bmesh.update_edit_mesh(me)
print('UVISLANDS', len(groups), 'scaled', ns)
bpy.ops.uv.select_all(action='SELECT')
bpy.ops.uv.pack_islands(rotate=True, scale=True, margin=0.004)
bpy.ops.object.mode_set(mode='OBJECT')
# --- material on lo
mat = bpy.data.materials.new('PandaBody'); mat.use_nodes=True; nt = mat.node_tree
bsdf = nt.nodes['Principled BSDF']
me.materials.clear(); me.materials.append(mat)
def img(name, res, noncolor):
    im = bpy.data.images.new(name, res, res, alpha=False, float_buffer=False)
    if noncolor: im.colorspace_settings.name = 'Non-Color'
    return im
# --- hi material: metallic 0 for the bake
for m in hi.data.materials:
    b = m.node_tree.nodes.get('Principled BSDF')
    for lk in list(m.node_tree.links):
        if lk.to_node == b and lk.to_socket.name == 'Metallic': m.node_tree.links.remove(lk)
    b.inputs['Metallic'].default_value = 0.0
# --- cycles GPU
sc.render.engine='CYCLES'
pr = bpy.context.preferences.addons['cycles'].preferences
for dt in ('OPTIX','CUDA'):
    try:
        pr.compute_device_type = dt; pr.get_devices(); [setattr(d,'use',True) for d in pr.devices]; break
    except Exception as e: print('nodev', dt, e)
sc.cycles.device='GPU'; sc.cycles.samples=8; sc.cycles.use_denoising=False
bk = sc.render.bake; bk.use_selected_to_active=True; bk.cage_extrusion=0.012; bk.max_ray_distance=0.04; bk.margin=16; bk.margin_type='EXTEND'
for o in sc.objects: o.select_set(False)
hi.select_set(True); lo.select_set(True); bpy.context.view_layer.objects.active = lo
def bake(name, res, typ, noncolor, **kw):
    im = img(name, res, noncolor); n = nt.nodes.new('ShaderNodeTexImage'); n.image = im; nt.nodes.active = n
    t0 = time.time(); bpy.ops.object.bake(type=typ, **kw); print('BAKED', name, time.time()-t0)
    return n, im
nc, imc = bake('panda_color', CR, 'DIFFUSE', False, pass_filter={'COLOR'})
nn, imn = bake('panda_normal', NR, 'NORMAL', True, normal_space='TANGENT')
nt.links.new(nc.outputs['Color'], bsdf.inputs['Base Color'])
nm_ = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(nn.outputs['Color'], nm_.inputs['Color']); nt.links.new(nm_.outputs['Normal'], bsdf.inputs['Normal'])
bsdf.inputs['Roughness'].default_value = 0.7; bsdf.inputs['Metallic'].default_value = 0.0
sc.render.image_settings.file_format='PNG'
for im in (imc, imn):
    im.filepath_raw = os.path.join(od, im.name + '.png'); im.file_format='PNG'; im.save()
    im.filepath = im.filepath_raw; im.source='FILE'
bpy.data.objects.remove(hi)
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
print('DONE')
