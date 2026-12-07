# ot_bake.py - Ollie (otter) step 2: UVs on OT_low and the Cycles bakes from OT_high (Blender 5.2, headless).
#   blender -b <work_dir>/ot_mesh.blend -P ot_bake.py -- <work_dir> [size=2048]
# UVs: Smart UV Project; the face (muzzle + cheeks, found by a quick colour pre-bake) re-unwrapped as one island; then
# the face/helmet islands x1.8 and the hand islands x1.3 (texel density where the camera
# looks: the head close-up must stay crisp), packed with a 4 px margin.
# Bakes (selected to active, cage 12 mm): DIFFUSE colour only (the Tripo base colour, no light) and the tangent-space
# normal (the Tripo detail: helmet vents, shirt folds, the fused fingers' gaps). Writes otter_color.jpg (q92),
# otter_normal.jpg (q95), otter_color_1024.jpg (q90, for the -m file) and saves ot_baked.blend.
import bpy, bmesh, sys, os, math, time
import numpy as np
from bpy_extras import bmesh_utils

a = sys.argv[sys.argv.index('--') + 1:]
WD = a[0]; SIZE = int(a[1]) if len(a) > 1 else 2048
t0 = time.time()
sc = bpy.context.scene
hi = bpy.data.objects['OT_high']; lo = bpy.data.objects['OT_low']
hi.hide_render = False; hi.hide_set(False); lo.hide_set(False)
for p in lo.data.polygons: p.use_smooth = True
# ---- Cycles GPU ----
sc.render.engine = 'CYCLES'
try:
    pr = bpy.context.preferences.addons['cycles'].preferences
    for t in ('OPTIX', 'CUDA'):
        try:
            pr.compute_device_type = t; pr.get_devices()
            if any(d.type == t for d in pr.devices):
                for d in pr.devices: d.use = d.type == t
                sc.cycles.device = 'GPU'; print('OT bake device', t); break
        except Exception as e:
            print('OT no', t, e)
except Exception as e:
    print('OT gpu setup failed', e)

# ---- UVs ----
bpy.context.view_layer.objects.active = lo
for o in sc.objects: o.select_set(o == lo)
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.002, area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
bpy.ops.object.mode_set(mode='OBJECT')
# ---- the face as ONE island: Smart UV Project cuts the muzzle and cheeks into many small islands, and their bake seams
# showed as a faint line across the cheek in the head close-up. A quick low-res colour bake tells the helmet (cyan) from
# the face; the face = the faces reached from the nose tip over non-helmet faces above the neck; its boundary becomes
# the seam and it is unwrapped on its own (angle based). The pre-bake runs in its own Blender (OT_BAKE_PRE=1, writes
# ot_face.json and quits): a second bake in the same session after the UVs change came out scrambled.
import json
FJ = os.path.join(WD, 'ot_face.json')
if os.environ.get('OT_BAKE_PRE'):
    sc.cycles.samples = 4
    sc.render.bake.use_selected_to_active = True; sc.render.bake.cage_extrusion = 0.012; sc.render.bake.max_ray_distance = 0.03
    sc.render.bake.margin = 2
    pm = bpy.data.materials.new('ot_pre'); pm.use_nodes = True; lo.data.materials.clear(); lo.data.materials.append(pm)
    pim = bpy.data.images.new('ot_pre', 256, 256, alpha=False)
    ptn = pm.node_tree.nodes.new('ShaderNodeTexImage'); ptn.image = pim; pm.node_tree.nodes.active = ptn
    for o in sc.objects: o.select_set(o in (hi, lo))
    bpy.context.view_layer.objects.active = lo
    bpy.ops.object.bake(type='DIFFUSE', pass_filter={'COLOR'})
    ppx = np.array(pim.pixels[:]).reshape(256, 256, 4); puv = lo.data.uv_layers.active.data
    pcol = np.array([ppx[min(255, int(np.mean([puv[l].uv[1] for l in p.loop_indices]) * 256)), min(255, int(np.mean([puv[l].uv[0] for l in p.loop_indices]) * 256)), :3] for p in lo.data.polygons])
    helm = (pcol[:, 2] > pcol[:, 0] + 0.15) & (pcol[:, 1] > pcol[:, 0] + 0.15)
    PC = np.array([p.center[:] for p in lo.data.polygons])
    ok = (PC[:, 2] > 0.775) & (np.abs(PC[:, 0]) < 0.13) & ~helm
    cand = np.nonzero(ok & (PC[:, 2] < 0.9) & (np.abs(PC[:, 0]) < 0.03))[0]
    seed = int(cand[np.argmin(PC[cand, 1])])                     # the nose tip (the rider faces -y)
    adj = {}
    for p in lo.data.polygons:
        for k in p.edge_keys: adj.setdefault(k, []).append(p.index)
    face = {seed}; todo = [seed]
    while todo:
        f = todo.pop()
        for k in lo.data.polygons[f].edge_keys:
            for g in adj[k]:
                if g not in face and ok[g]: face.add(g); todo.append(g)
    json.dump({'faces': sorted(face), 'n_poly': len(lo.data.polygons)}, open(FJ, 'w'))
    print('OT face island faces', len(face), 'helmet faces', int(helm.sum()), '->', FJ)
    sys.exit(0)
face = set()
if os.path.exists(FJ):
    fj = json.load(open(FJ))
    if fj['n_poly'] == len(lo.data.polygons): face = set(fj['faces'])
    else: print('OT face json does not match the mesh: no face island')
adj = {}
for p in lo.data.polygons:
    for k in p.edge_keys: adj.setdefault(k, []).append(p.index)
bdry = {k for k, fs in adj.items() if len(fs) == 2 and ((fs[0] in face) != (fs[1] in face))}
for e in lo.data.edges: e.use_seam = e.key in bdry
print('OT face island faces', len(face), 'boundary edges', len(bdry))
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_mode(type='FACE')
bpy.ops.mesh.select_all(action='DESELECT')
# select in edit mode (polygon select flags set in object mode do not survive entering edit mode: the unwrap would
# then re-unwrap the whole mesh with only the face seams)
bm = bmesh.from_edit_mesh(lo.data); bm.faces.ensure_lookup_table()
for i in face: bm.faces[i].select_set(True)
bm.select_flush_mode(); bmesh.update_edit_mesh(lo.data)
print('OT face island selected', sum(f.select for f in bm.faces), 'of', len(bm.faces))
if face: bpy.ops.uv.unwrap(method='ANGLE_BASED', margin=0.002)
bpy.ops.mesh.select_all(action='SELECT')
bm = bmesh.from_edit_mesh(lo.data); uvl = bm.loops.layers.uv.active
# the unwrap fills the UV square with the face: bring it back to the texel density of the rest
def uv_area(f):
    u = [l[uvl].uv for l in f.loops]
    return abs(sum(u[i].x * u[(i + 1) % len(u)].y - u[(i + 1) % len(u)].x * u[i].y for i in range(len(u)))) / 2
bm.faces.ensure_lookup_table()
if face:
    fa = [bm.faces[i] for i in face]; ra = [f for f in bm.faces if f.index not in face]
    kf = math.sqrt((sum(uv_area(f) for f in ra) / sum(f.calc_area() for f in ra)) / (sum(uv_area(f) for f in fa) / sum(f.calc_area() for f in fa)))
    fl = [l[uvl].uv for f in fa for l in f.loops]
    for u in fl: u.x *= kf; u.y *= kf
    print('OT face island rescaled', round(kf, 4))
islands = bmesh_utils.bmesh_linked_uv_islands(bm, uvl)
nh = nhand = 0
for isl in islands:
    cz = np.mean([f.calc_center_median().z for f in isl]); cx = np.mean([abs(f.calc_center_median().x) for f in isl])
    k = 1.8 if cz > 0.765 else (1.3 if cx > 0.34 and cz > 0.65 else 1.0)
    if k == 1.0: continue
    if k > 1.5: nh += 1
    else: nhand += 1
    uvs = [l[uvl].uv for f in isl for l in f.loops]
    c = sum((u.copy() for u in uvs), uvs[0].copy() * 0) / len(uvs)
    for u in uvs:
        u.x = c.x + (u.x - c.x) * k; u.y = c.y + (u.y - c.y) * k
bmesh.update_edit_mesh(lo.data)
bpy.ops.uv.select_all(action='SELECT')
bpy.ops.uv.pack_islands(rotate=True, margin=4.0 / SIZE * 1.0, margin_method='FRACTION', shape_method='CONCAVE')
bpy.ops.object.mode_set(mode='OBJECT')
print('OT uv islands', len(islands), 'head', nh, 'hand', nhand, round(time.time() - t0), 's')

# ---- material + images ----
mat = bpy.data.materials.new('otter_body'); mat.use_nodes = True
nt = mat.node_tree; bsdf = nt.nodes['Principled BSDF']
lo.data.materials.clear(); lo.data.materials.append(mat)
def img(name, noncolor):
    im = bpy.data.images.new(name, SIZE, SIZE, alpha=False, float_buffer=False)
    if noncolor: im.colorspace_settings.name = 'Non-Color'
    return im
col = img('otter_color', False); nor = img('otter_normal', True)
tc = nt.nodes.new('ShaderNodeTexImage'); tc.image = col
tn = nt.nodes.new('ShaderNodeTexImage'); tn.image = nor
nm = nt.nodes.new('ShaderNodeNormalMap')
nt.links.new(tc.outputs['Color'], bsdf.inputs['Base Color'])
nt.links.new(tn.outputs['Color'], nm.inputs['Color']); nt.links.new(nm.outputs['Normal'], bsdf.inputs['Normal'])
bsdf.inputs['Roughness'].default_value = 0.75; bsdf.inputs['Metallic'].default_value = 0.0

sc.cycles.samples = 16
sc.render.bake.use_selected_to_active = True
sc.render.bake.cage_extrusion = 0.012
sc.render.bake.max_ray_distance = 0.03
sc.render.bake.margin = 16
for o in sc.objects: o.select_set(o in (hi, lo))
bpy.context.view_layer.objects.active = lo

def bake(node, **kw):
    for n in nt.nodes: n.select = False
    nt.nodes.active = node; node.select = True
    bpy.ops.object.bake(**kw)

bake(tc, type='DIFFUSE', pass_filter={'COLOR'})
print('OT baked colour', round(time.time() - t0), 's')
bake(tn, type='NORMAL', normal_space='TANGENT')
print('OT baked normal', round(time.time() - t0), 's')

def save(im, path, q):
    s = sc.render.image_settings
    s.file_format = 'JPEG'; s.quality = q; s.color_mode = 'RGB'
    im.save_render(filepath=path, scene=sc)
sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
sc.view_settings.exposure = 0; sc.view_settings.gamma = 1
save(col, os.path.join(WD, 'otter_color.jpg'), 92)
save(nor, os.path.join(WD, 'otter_normal.jpg'), 95)
small = bpy.data.images.load(os.path.join(WD, 'otter_color.jpg')); small.scale(1024, 1024)
save(small, os.path.join(WD, 'otter_color_1024.jpg'), 90)
# helmet colour: the baked colour (sRGB bytes) on the low's helmet top (faces above z 0.88)
px = np.array(col.pixels[:]).reshape(SIZE, SIZE, 4)
uvl = lo.data.uv_layers.active.data; samp = []
for p in lo.data.polygons:
    if p.center.z > 0.885:
        u = np.mean([uvl[li].uv[:] for li in p.loop_indices], axis=0)
        samp.append(px[min(SIZE - 1, int(u[1] * SIZE)), min(SIZE - 1, int(u[0] * SIZE)), :3])
med = np.median(np.array(samp), axis=0)
print('OT helmet raw', med.round(4), 'n', len(samp))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(WD, 'ot_baked.blend'))
print('OT_BAKE_DONE', round(time.time() - t0), 's')
