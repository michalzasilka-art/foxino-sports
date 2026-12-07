# qa_ride.py: body-in-bike, seat gap and elbow / knee flip check of a decoded ride GLB, every frame of every clip.
#   blender -b --factory-startup -P qa_ride.py -- <decoded ride.glb> <points.json from measure.mjs> <out.json> [step=1]
# body-in-bike: bike vertices inside the skinned body (nearest-surface normal, confirmed by ray parity in 3 directions),
#   per bike part. Each hit is put in a class by the bone that owns the body skin there:
#     grip  = bars inside a hand or wrist (the hand closed round the grip: expected),
#     pedal = pedal inside a foot / toe (sole on the pedal: expected),
#     seat  = saddle inside hips / thigh skin (sitting on it; reported with its depth),
#     clash = everything else (head / chest / arms / legs through the bike: must be 0).
# seat gap: signed distance from the saddle top point to the body surface (negative = the saddle top is inside the body).
# flips: the bend-plane normal of each elbow / knee from one frame to the next turning by more than 60 degrees while the
#   joint is bent more than 15 degrees; knees pointing backwards (against the bike's forward axis).
import bpy, sys, os, json, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree

a = sys.argv[sys.argv.index('--') + 1:]
GLB, PTS, OUT = a[0], a[1], a[2]; STEP = int(a[3]) if len(a) > 3 else 1
P = 'mixamorig:'
sc = bpy.context.scene
for o in list(sc.objects): bpy.data.objects.remove(o)
sc.render.fps = 30
bpy.ops.import_scene.gltf(filepath=GLB)
pts = json.load(open(PTS))
pts = pts.get('points', pts)
body = [o for o in sc.objects if o.type == 'MESH' and any(m.type == 'ARMATURE' for m in o.modifiers)][0]
arm = [o for o in sc.objects if o.type == 'ARMATURE'][0]
bikeN = sc.objects['mtb_bike']
PARTS = ('frame', 'fork_bars', 'wheel_front', 'wheel_rear', 'crank', 'pedal_L', 'pedal_R')
part_mesh = {}
for n in PARTS:
    node = sc.objects[n]
    ms = [o for o in node.children if o.type == 'MESH' and not o.name.startswith('Icosphere')]
    part_mesh[n] = ms[0] if node.type != 'MESH' else node
VG = {g.index: g.name for g in body.vertex_groups}
me0 = body.data
top_bone = []
for v in me0.vertices:
    gs = sorted(v.groups, key=lambda g: -g.weight)
    top_bone.append(VG[gs[0].group].replace(P, '') if gs else '')

def g2b(p): return Vector((p[0], -p[2], p[1]))   # glTF (bike-local) -> Blender axes
_sd = float(os.environ.get('QA_SDROP', 0) or 0)     # a saddle lowered along the seat tube (0, 0.912, 0.41) by this much (bike units)
_sa = Vector((0, 0.912, 0.41)).normalized()
S_TOP = g2b([pts['saddleTop'][k] - _sa[k] * _sd for k in range(3)])

def setclip(name):
    act = bpy.data.actions[name]
    for o in sc.objects:
        ad = o.animation_data
        if not ad: continue
        sl = [s for s in act.slots if s.identifier == 'OB' + o.name]
        ad.action = act if sl else None
        if sl: ad.action_slot = sl[0]

def world_mesh(o, dg):
    e = o.evaluated_get(dg); me = e.to_mesh(); mw = o.matrix_world
    vs = [mw @ v.co for v in me.vertices]; polys = [tuple(p.vertices) for p in me.polygons]
    e.to_mesh_clear(); return vs, polys

DIRS = [Vector(d).normalized() for d in ((0.0013, 0.0007, 1), (0.001, 0.002, -1), (1, 0.002, 0.001))]
def inside(tree, v):
    odd = 0
    for d in DIRS:
        o2 = v.copy(); hits = 0
        for _ in range(24):
            h = tree.ray_cast(o2, d, 3.0)
            if h[0] is None: break
            hits += 1; o2 = h[0] + d * 1e-5
        odd += hits % 2
    return odd >= 2

def classify(part, bone, v_local_saddle):
    if part == 'fork_bars' and ('Hand' in bone or 'ForeArm' in bone): return 'grip'   # bar end in the closed hand / wrist
    if part in ('pedal_L', 'pedal_R') and ('Foot' in bone or 'Toe' in bone): return 'pedal'
    if part == 'frame' and v_local_saddle and (bone in ('Hips', 'LeftUpLeg', 'RightUpLeg', 'Spine')): return 'seat'
    return 'clash'

def frame_check(dg):
    bvs, bps = world_mesh(body, dg); tree = BVHTree.FromPolygons(bvs, bps)
    res = {}
    binv = bikeN.matrix_world.inverted()
    for part, o in part_mesh.items():
        vs, _ = world_mesh(o, dg)
        for v in vs:
            loc, nor, idx, dist = tree.find_nearest(v, 0.08)
            if loc is None or (v - loc).dot(nor) >= 0 or dist <= 0.002: continue
            if not inside(tree, v): continue
            bone = top_bone[bps[idx][0]]
            vl = binv @ v
            sad = part == 'frame' and abs(vl.x - S_TOP.x) < 0.07 and abs(vl.y - S_TOP.y) < 0.14 and vl.z > S_TOP.z - 0.06   # the saddle
            c = classify(part, bone, sad)
            r = res.setdefault(c, {}).setdefault(part, [0, 0.0, {}])
            r[0] += 1; r[1] = max(r[1], dist); r[2][bone] = r[2].get(bone, 0) + 1
    # seat gap
    sw = bikeN.matrix_world @ S_TOP
    loc, nor, idx, dist = tree.find_nearest(sw, 0.5)
    gap = None
    if loc is not None:
        gap = dist if (sw - loc).dot(nor) >= 0 else -dist
        if gap < 0 and not inside(tree, sw): gap = -gap
    return res, gap

def bend(pb, up, mid, end):
    A = arm.matrix_world @ pb[P + up].head; B = arm.matrix_world @ pb[P + mid].head; C = arm.matrix_world @ pb[P + end].head
    u, w = (B - A), (C - B)
    ang = math.degrees(u.angle(w)) if u.length > 1e-6 and w.length > 1e-6 else 0.0
    n = u.cross(w); n = n.normalized() if n.length > 1e-9 else None
    return ang, n, A, B, C

LIMBS = {'elbowL': ('LeftArm', 'LeftForeArm', 'LeftHand'), 'elbowR': ('RightArm', 'RightForeArm', 'RightHand'),
         'kneeL': ('LeftUpLeg', 'LeftLeg', 'LeftFoot'), 'kneeR': ('RightUpLeg', 'RightLeg', 'RightFoot')}
report = {'file': GLB, 'clips': {}}
tot = {'clash': 0, 'clash_depth_mm': 0.0, 'flips': 0, 'knee_back': 0, 'seat_sink_mm': 0.0}
for act in bpy.data.actions:
    name = act.name
    if os.environ.get('QA_ONLY') and name not in os.environ['QA_ONLY'].split(','): continue
    setclip(name)
    f0, f1 = int(act.frame_range[0]), int(math.ceil(act.frame_range[1]))
    R = {'frames': 0, 'clash': {}, 'grip_max_mm': 0.0, 'pedal_max_mm': 0.0, 'seat_sink_mm': 0.0, 'seat_gap_mm': [None, None], 'flips': [], 'knee_back': []}
    prev = {}
    for f in range(f0, f1 + 1, STEP):
        sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
        res, gap = frame_check(dg); R['frames'] += 1
        if os.environ.get('QA_FRAMES'): print('QAF', name, f, round(f / sc.render.fps, 3), {c: {p: (v[0], round(v[1] * 1000, 1), v[2]) for p, v in ps.items()} for c, ps in res.items() if c in ('clash', 'seat')})
        for c, parts in res.items():
            for part, (n, d, bones) in parts.items():
                if c == 'clash':
                    e = R['clash'].setdefault(part, {'n': 0, 'depth_mm': 0.0, 'frames': [], 'bones': {}})
                    e['n'] = max(e['n'], n); e['depth_mm'] = max(e['depth_mm'], round(d * 1000, 1)); e['frames'].append(f)
                    for b, k in bones.items(): e['bones'][b] = e['bones'].get(b, 0) + k
                elif c == 'grip': R['grip_max_mm'] = max(R['grip_max_mm'], round(d * 1000, 1))
                elif c == 'pedal': R['pedal_max_mm'] = max(R['pedal_max_mm'], round(d * 1000, 1))
                elif c == 'seat': R['seat_sink_mm'] = max(R['seat_sink_mm'], round(d * 1000, 1))
        if gap is not None:
            g_ = round(gap * 1000, 1); lo, hi = R['seat_gap_mm']
            R['seat_gap_mm'] = [g_ if lo is None else min(lo, g_), g_ if hi is None else max(hi, g_)]
        pb = arm.pose.bones
        fwd = (bikeN.matrix_world.to_3x3() @ Vector((0, 1, 0))).normalized()   # the front wheel is at bike-local -Z (glTF) = Blender +Y
        for k, (u, m, e) in LIMBS.items():
            ang, n, A, B, C = bend(pb, u, m, e)
            if os.environ.get('QA_DBG') and k == 'elbowR': print('QADBG', name, f, round(ang, 1), n)
            if n is not None and ang > 15 and k in prev and prev[k] is not None and math.degrees(n.angle(prev[k])) > 60:
                R['flips'].append((k, f, round(math.degrees(n.angle(prev[k])))))
            prev[k] = n if ang > 15 else None          # a straight arm / leg has no bend plane: start again
            if k.startswith('knee') and ang > 15:
                mid = A + (C - A) * ((B - A).dot(C - A) / max((C - A).length_squared, 1e-9))
                if (B - mid).dot(fwd) < -0.01: R['knee_back'].append((k, f))
    for e in R['clash'].values():
        fr = e['frames']; e['frames'] = f'{len(fr)} frames, {fr[0]}..{fr[-1]}'
    report['clips'][name] = R
    tot['clash'] += sum(e['n'] for e in R['clash'].values())
    tot['clash_depth_mm'] = max([tot['clash_depth_mm']] + [e['depth_mm'] for e in R['clash'].values()])
    tot['flips'] += len(R['flips']); tot['knee_back'] += len(R['knee_back']); tot['seat_sink_mm'] = max(tot['seat_sink_mm'], R['seat_sink_mm'])
    print('QA', name, json.dumps(R))
report['total'] = tot
json.dump(report, open(OUT, 'w'), indent=1)
print('QA_TOTAL', json.dumps(tot))
