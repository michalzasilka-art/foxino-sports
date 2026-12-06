# rd_tune.py: quick look at a ready parameter set (lane C).
#   blender -b --factory-startup -P rd_tune.py -- <decoded.glb> <params.json> <rider> <out_dir>
import bpy, sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rd_pose, rd_qa
from mathutils import Vector
from mathutils.bvhtree import BVHTree

glb, pj, rider, outd = sys.argv[sys.argv.index('--') + 1:][:4]
os.makedirs(outd, exist_ok=True)
params = json.load(open(pj))[rider]
for k in ('spine', 'head_up', 'ab_spine'):
    params[k] = math.radians(params[k + '_deg'])
sc = bpy.context.scene
for o in list(sc.objects):
    bpy.data.objects.remove(o)
sc.render.fps = 30
bpy.ops.import_scene.gltf(filepath=glb)
for o in sc.objects:
    if o.name.startswith('Icosphere'):
        o.hide_render = True
R = rd_pose.Rider(sc)
body = rd_qa.body_obj(sc)
frame = sc.objects['frame']; fm = [o for o in frame.children if o.type == 'MESH']
fm = [o for o in fm if o.data.polygons and len(o.data.vertices) > 300][0]


def saddle_inside():
    dg = bpy.context.evaluated_depsgraph_get()
    bvs, bps = rd_qa.world_mesh(body, dg); tree = BVHTree.FromPolygons(bvs, bps)
    vs, _ = rd_qa.world_mesh(fm, dg)
    cy = sc.objects['crank'].matrix_world.translation.y
    top = max(v.z for v in vs if v.y > cy)
    n = 0; dm = 0.0
    dirs = [Vector(d).normalized() for d in ((0.0013, 0.0007, 1), (0.001, 0.002, -1), (1, 0.002, 0.001))]
    for v in vs:
        if not (v.y > cy - 0.02 and v.z > top - 0.06):
            continue
        loc, nor, idx, dist = tree.find_nearest(v, 0.2)
        if loc is None or (v - loc).dot(nor) >= 0 or dist < 0.002:
            continue
        odd = 0
        for d in dirs:
            o2 = v.copy(); h_ = 0
            for _ in range(24):
                h = tree.ray_cast(o2, d, 3.0)
                if h[0] is None:
                    break
                h_ += 1; o2 = h[0] + d * 1e-5
            odd += h_ % 2
        if odd >= 2:
            n += 1; dm = max(dm, dist)
    return n, round(dm, 4), round(top, 3)


def torso_in_bars():
    """bars/stem vertices inside the body where the body part is NOT a hand/forearm (chest/head through the bars)."""
    dg = bpy.context.evaluated_depsgraph_get()
    bvs, bps = rd_qa.world_mesh(body, dg); tree = BVHTree.FromPolygons(bvs, bps)
    vg = {g.index: g.name for g in body.vertex_groups}
    bars = [o for o in sc.objects['fork_bars'].children if o.type == 'MESH'][0]
    vs, _ = rd_qa.world_mesh(bars, dg); n = 0; dm = 0.0
    for v in vs:
        loc, nor, idx, dist = tree.find_nearest(v, 0.1)
        if loc is None or (v - loc).dot(nor) >= 0 or dist < 0.003:
            continue
        pv = body.data.polygons[idx].vertices[0]
        gs = sorted(body.data.vertices[pv].groups, key=lambda g: -g.weight)
        if gs and any(k in vg[gs[0].group] for k in ('Hand', 'ForeArm')):
            continue
        n += 1; dm = max(dm, dist)
    return n, round(dm, 4)


def ka(side):
    a = R.W(side + 'UpLeg').translation; b = R.W(side + 'Leg').translation; c = R.W(side + 'Foot').translation
    return round(math.degrees((a - b).angle(c - b)), 1)


def ea(side):
    a = R.W(side + 'Arm').translation; b = R.W(side + 'ForeArm').translation; c = R.W(side + 'Hand').translation
    return round(math.degrees((a - b).angle(c - b)), 1)


R.reset()
out = {'stand': {'bars': torso_in_bars(), 'saddle': saddle_inside(), 'knee': [ka('Left'), ka('Right')], 'elbow': [ea('Left'), ea('Right')]}}
for ph in (0, 0.25, 0.5, 0.75):
    e = R.pose(params, ph)
    out[f'ph{ph}'] = {'ik': round(e, 5), 'bars': torso_in_bars(), 'saddle': saddle_inside(), 'knee': [ka('Left'), ka('Right')], 'elbow': [ea('Left'), ea('Right')],
                      'hips': [round(x, 3) for x in R.W('Hips').translation], 'head': [round(x, 3) for x in R.W('Head').translation]}
print('RD_TUNE', rider, json.dumps(out))

sc.render.engine = 'BLENDER_EEVEE'
w = bpy.data.worlds.new('rdw'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (0.78, 0.84, 0.9, 1)
sun = bpy.data.objects.new('rd_sun', bpy.data.lights.new('rd_sun', 'SUN')); sc.collection.objects.link(sun)
sun.rotation_euler = (0.75, 0.15, 0.6); sun.data.energy = 3.0
cam = bpy.data.objects.new('rd_cam', bpy.data.cameras.new('rd_cam')); sc.collection.objects.link(cam); sc.camera = cam
sc.render.resolution_x = 500; sc.render.resolution_y = 500
R.reset(); _dg = bpy.context.evaluated_depsgraph_get(); H = max(v.z for v in rd_qa.world_mesh(body, _dg)[0]); tz = H * 0.5; k = H / 0.75


def look(loc, tgt, lens, fn):
    cam.location = loc; cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = lens
    sc.render.filepath = os.path.join(outd, fn); bpy.ops.render.render(write_still=True)


look((2.2 * k, -0.05, tz + 0.02), (0, -0.05, tz), 75, f'{rider}_stand_side.png')
look((0, 2.3 * k, 1.15 * k), (0, -0.1, tz), 85, f'{rider}_stand_chase.png')
R.pose(params, 0)
look((2.2 * k, -0.05, tz + 0.02), (0, -0.05, tz), 75, f'{rider}_ready_side.png')
look((0, 2.3 * k, 1.15 * k), (0, -0.1, tz), 85, f'{rider}_ready_chase.png')
look((0, 1.2 * k, tz * 0.8), (0, 0.12, tz * 0.8), 60, f'{rider}_ready_rearlow.png')
