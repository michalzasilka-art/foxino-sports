# rd_qa_run.py: QA + previews for an MTB ride GLB with the `ready` clip (lane C).
#   blender -b --factory-startup -P rd_qa_run.py -- <decoded_final.glb> <rider> <out_dir> [shots=1]
# Imports the decoded final file (so it checks what ships), then for every clip and frame:
#   hand (mid-palm) to grip centre, ball of foot to pedal axle (metres);
#   for ready / stand / all clips: bike vertices inside the body (ray-parity confirmed), per bike part.
# Writes <out_dir>/<rider>-qa.json and the preview renders.
import bpy, sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rd_pose, rd_qa
from mathutils import Vector
from mathutils.bvhtree import BVHTree

args = sys.argv[sys.argv.index('--') + 1:]
glb, rider, outd = args[:3]
do_shots = len(args) < 4 or args[3] != '0'
os.makedirs(outd, exist_ok=True)
sc = bpy.context.scene
for o in list(sc.objects):
    bpy.data.objects.remove(o)
sc.render.fps = 30
bpy.ops.import_scene.gltf(filepath=glb)
for o in sc.objects:
    if o.name.startswith('Icosphere'):
        o.hide_render = True; o.hide_viewport = True
rd_pose.set_action(sc, 'stand'); sc.frame_set(0); bpy.context.view_layer.update()
Q = rd_qa.Probe(sc)
body = rd_qa.body_obj(sc)
parts = {o.parent.name if o.parent else o.name: o for o in rd_qa.bike_meshes(sc)}


def inside(depth_tol=0.003):
    dg = bpy.context.evaluated_depsgraph_get()
    bvs, bps = rd_qa.world_mesh(body, dg); tree = BVHTree.FromPolygons(bvs, bps)
    res = {}
    dirs = [Vector(d).normalized() for d in ((0.0013, 0.0007, 1), (0.001, 0.002, -1), (1, 0.002, 0.001))]
    groups = []
    for name, o in parts.items():
        vs, _ = rd_qa.world_mesh(o, dg)
        if name == 'frame':
            cy = sc.objects['crank'].matrix_world.translation.y
            top = max(v.z for v in vs if v.y > cy)
            sad = [v for v in vs if v.y > cy - 0.02 and v.z > top - 0.06]
            groups.append(('saddle', sad)); groups.append(('frame_other', [v for v in vs if not (v.y > cy - 0.02 and v.z > top - 0.06)]))
        else:
            groups.append((name, vs))
    for name, vs in groups:
        n = 0; dmax = 0.0
        for v in vs:
            loc, nor, idx, dist = tree.find_nearest(v, 0.08)
            if loc is None or (v - loc).dot(nor) >= 0 or dist <= depth_tol:
                continue
            odd = 0
            for d in dirs:
                o2 = v.copy(); hits = 0
                for _ in range(24):
                    h = tree.ray_cast(o2, d, 3.0)
                    if h[0] is None:
                        break
                    hits += 1; o2 = h[0] + d * 1e-5
                odd += hits % 2
            if odd >= 2:
                n += 1; dmax = max(dmax, dist)
        res[name] = [n, round(dmax, 4)]
    return res


VG = {g.index: g.name for g in body.vertex_groups}
BARS = [o for o in sc.objects['fork_bars'].children if o.type == 'MESH'][0]


def bars_nonhand():
    """bars/stem vertices inside the body where the body there is NOT hand/forearm skin (head or chest through the bars)."""
    dg = bpy.context.evaluated_depsgraph_get()
    bvs, bps = rd_qa.world_mesh(body, dg); tree = BVHTree.FromPolygons(bvs, bps)
    vs, _ = rd_qa.world_mesh(BARS, dg); n = 0; dm = 0.0
    for v in vs:
        loc, nor, idx, dist = tree.find_nearest(v, 0.1)
        if loc is None or (v - loc).dot(nor) >= 0 or dist < 0.003:
            continue
        pv = body.data.polygons[idx].vertices[0]
        gs = sorted(body.data.vertices[pv].groups, key=lambda g: -g.weight)
        if gs and any(k in VG[gs[0].group] for k in ('Hand', 'ForeArm')):
            continue
        n += 1; dm = max(dm, dist)
    return [n, round(dm, 4)]


acts = [a.name for a in bpy.data.actions]
report = {'rider': rider, 'file': glb, 'clips': {}}
for an in acts:
    rd_pose.set_action(sc, an)
    a = bpy.data.actions[an]
    f0, f1 = int(a.frame_range[0]), int(math.ceil(a.frame_range[1]))
    cmax = {}; imax = {}
    for f in range(f0, f1 + 1):
        sc.frame_set(f)
        for k, v in Q.contacts().items():
            cmax[k] = max(cmax.get(k, 0), v)
        if an == 'ready' or (f - f0) % 6 == 0:
            bn = bars_nonhand(); pn, pd = imax.get('bars_by_head_or_chest', [0, 0])
            imax['bars_by_head_or_chest'] = [max(pn, bn[0]), max(pd, bn[1])]
            for k, (n, d) in inside().items():
                pn, pd = imax.get(k, [0, 0])
                imax[k] = [max(pn, n), max(pd, d)]
    report['clips'][an] = {'frames': f1 - f0 + 1, 'contact_max': {k: round(v, 4) for k, v in cmax.items()}, 'inside_max': imax}
    print('QA', an, report['clips'][an])

# loop seam: ready first vs last frame (pose bones)
rd_pose.set_action(sc, 'ready')
arm = sc.objects['Armature']
sc.frame_set(0); m0 = {b.name: b.matrix.copy() for b in arm.pose.bones}
a = bpy.data.actions['ready']; sc.frame_set(int(round(a.frame_range[1])))
seam = max(max(abs(x - y) for c0, c1 in zip(m0[b.name], b.matrix) for x, y in zip(c0, c1)) for b in arm.pose.bones)
report['ready_loop_seam'] = seam
# the absorb: hips height range over the loop
hz = []
for f in range(0, 61):
    sc.frame_set(f); hz.append((arm.matrix_world @ arm.pose.bones['mixamorig:Hips'].head).z)
report['ready_hips_z_range'] = [min(hz), max(hz)]
hz2 = []
for f in range(0, 61):
    sc.frame_set(f); hz2.append((arm.matrix_world @ arm.pose.bones['mixamorig:Head'].head).copy())
report['ready_head_travel'] = max((p - q).length for p in hz2 for q in hz2)
json.dump(report, open(os.path.join(outd, f'{rider}-qa.json'), 'w'), indent=1)

if do_shots:
    sc.render.engine = 'BLENDER_EEVEE'
    w = bpy.data.worlds.new('rdw'); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes.get('Background'); bg.inputs[0].default_value = (0.78, 0.84, 0.9, 1); bg.inputs[1].default_value = 1.0
    sun = bpy.data.objects.new('rd_sun', bpy.data.lights.new('rd_sun', 'SUN')); sc.collection.objects.link(sun)
    sun.rotation_euler = (0.75, 0.15, 0.6); sun.data.energy = 3.0
    # ground for the chase views
    bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, 0))
    gp = bpy.context.object; mat = bpy.data.materials.new('rd_ground'); mat.use_nodes = True
    mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.42, 0.5, 0.33, 1)
    gp.data.materials.append(mat)
    cam = bpy.data.objects.new('rd_cam', bpy.data.cameras.new('rd_cam')); sc.collection.objects.link(cam); sc.camera = cam

    def look(loc, tgt, lens, rx, ry):
        cam.location = loc; cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        cam.data.lens = lens; sc.render.resolution_x = rx; sc.render.resolution_y = ry

    def shot(fn):
        sc.render.filepath = os.path.join(outd, fn); bpy.ops.render.render(write_still=True)

    rd_pose.set_action(sc, 'stand'); sc.frame_set(0)
    H = max(v.z for v in rd_qa.world_mesh(body, bpy.context.evaluated_depsgraph_get())[0]); tz = H * 0.5; k = H / 0.75
    for clip in ('stand', 'ready'):
        rd_pose.set_action(sc, clip); sc.frame_set(0)
        look((2.2 * k, -0.05, tz + 0.02), (0, -0.05, tz), 75, 600, 600); shot(f'_{rider}_{clip}_side.png')
        look((0, 4.0, 1.9), (0, -0.2, tz), 50, 540, 960); shot(f'_{rider}_{clip}_chase.png')
        look((0, 2.3 * k, 1.15 * k), (0, -0.1, tz), 85, 600, 600); shot(f'_{rider}_{clip}_chaseclose.png')
    rd_pose.set_action(sc, 'ready')
    for i, f in enumerate(range(0, 60, 10)):
        sc.frame_set(f)
        look((2.2 * k, -0.05, tz + 0.02), (0, -0.05, tz), 75, 400, 400); shot(f'_{rider}_loop_{i}.png')
print('RD_QA_DONE', rider)
