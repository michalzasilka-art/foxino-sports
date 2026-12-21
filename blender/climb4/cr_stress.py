# cr_stress.py - plays every clip of the crew's verify file and measures how far body parts sink into each other (on top of what they do at rest):
# the helmet/head against the shoulders and arms, the pack against the arms, armpits (upper arm into the chest), hips (thighs into each other
# and the belly), knees (shin into thigh).  Depth = how far the deepest vertex of A is inside B's closed surface.
#   blender -b --factory-startup -P cr_stress.py -- <verify.glb> [step s=1/30] [out.json]
import sys, json, math
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index("--") + 1:]
STEP = float(A[1]) if len(A) > 1 else 1 / 30
P = "mixamorig:"
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
bpy.ops.import_scene.gltf(filepath=A[0])
arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
body = next(o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("CrewBody"))
sc = bpy.context.scene
sc.render.fps = 60
EXP = json.load(open(A[0] + ".json"))
ACT = {n: next(a for a in bpy.data.actions if a.name.split("_Armature")[0] == n or a.name.startswith(n)) for n in EXP}
gn = [g.name[len(P):] if g.name.startswith(P) else g.name for g in body.vertex_groups]
dom = [gn[max(v.groups, key=lambda g: g.weight).group] if v.groups else "" for v in body.data.vertices]
# the body's closed parts (each piece is its own closed shell), by vertex islands
par = list(range(len(dom)))
def f(i):
    while par[i] != i:
        par[i] = par[par[i]]
        i = par[i]
    return i
def join(a, b):
    a, b = f(a), f(b)
    if a != b:
        par[a] = b
for e in body.data.edges:
    join(*e.vertices)
seen = {}                                     # the GLB splits flat-shaded corners: weld by position
for v in body.data.vertices:
    k = tuple(round(x, 5) for x in v.co)
    if k in seen:
        join(v.index, seen[k])
    else:
        seen[k] = v.index
isl = [f(i) for i in range(len(dom))]
parts = {}
for p in body.data.polygons:
    parts.setdefault(isl[p.vertices[0]], []).append(p.index)
def bones(k):
    c = {}
    for pi in parts[k]:
        for v in body.data.polygons[pi].vertices:
            c[dom[v]] = c.get(dom[v], 0) + 1
    return max(c, key=c.get)
# pieces by the bone that carries most of them; pick groups by bone and by height in the bone (pack = Spine2 behind the back)
PB = {k: bones(k) for k in parts}
def G(*names):
    return [k for k, b in PB.items() if b in names]
GROUPS = {"head": G("Head", "HeadTop_End"), "neck": G("Neck"), "upperarmL": G("LeftArm", "LeftShoulder"), "upperarmR": G("RightArm", "RightShoulder"),
          "forearmL": G("LeftForeArm", "LeftHand", "LeftHandIndex1", "LeftHandMiddle1", "LeftHandPinky1", "LeftHandThumb1"),
          "forearmR": G("RightForeArm", "RightHand", "RightHandIndex1", "RightHandMiddle1", "RightHandPinky1", "RightHandThumb1"),
          "chest": G("Spine2", "Spine1"), "hips": G("Hips", "Spine"), "thighL": G("LeftUpLeg"), "thighR": G("RightUpLeg"), "shinL": G("LeftLeg", "LeftFoot", "LeftToeBase"),
          "shinR": G("RightLeg", "RightFoot", "RightToeBase")}
PAIRS = [("head", "upperarmL"), ("head", "upperarmR"), ("upperarmL", "head"), ("upperarmR", "head"), ("neck", "upperarmL"), ("head", "forearmL"), ("head", "forearmR"), ("head", "chest"),
         ("upperarmL", "chest"), ("upperarmR", "chest"), ("forearmL", "chest"), ("forearmR", "chest"),
         ("thighL", "thighR"), ("thighL", "chest"), ("thighR", "chest"), ("shinL", "thighL"), ("shinR", "thighR"), ("forearmL", "thighL"), ("forearmR", "thighR")]


def verts():
    dg = bpy.context.evaluated_depsgraph_get()
    e = body.evaluated_get(dg)
    m = e.to_mesh()
    V = [e.matrix_world @ v.co for v in m.vertices]
    e.to_mesh_clear()
    return V


def depth(V, ga, gb):
    """deepest vertex of group a inside the closed pieces of group b (m)"""
    best = 0.0
    for kb in GROUPS[gb]:
        fb = [list(body.data.polygons[p].vertices) for p in parts[kb]]
        tb = BVHTree.FromPolygons(V, fb)
        vb = {i for f in fb for i in f}
        lo = Vector([min(V[i][j] for i in vb) for j in range(3)]); hi = Vector([max(V[i][j] for i in vb) for j in range(3)])
        for ka in GROUPS[ga]:
            if ka == kb:
                continue
            for pi in parts[ka]:
                for i in body.data.polygons[pi].vertices:
                    x = V[i]
                    if not all(lo[j] - 1e-4 < x[j] < hi[j] + 1e-4 for j in range(3)):
                        continue
                    loc, n, _, d = tb.find_nearest(x)
                    if loc is not None and (x - loc).dot(n) < 0 and d > best:
                        best = d
    return best


# at rest: what already touches (collar into hood etc.) is the baseline
arm.animation_data_create()
arm.animation_data.action = None
for b in arm.pose.bones:
    b.matrix_basis.identity()
bpy.context.view_layer.update()
V0 = verts()
BASE = {f"{a}~{b}": depth(V0, a, b) for a, b in PAIRS}
rep = {}
for name, ex in EXP.items():
    arm.animation_data.action = ACT[name]
    if arm.animation_data.action_slot is None:
        arm.animation_data.action_slot = ACT[name].slots[0]
    T = ex["times"][-1]
    t, clip = 0.0, {}
    while t <= T + 1e-6:
        fr = t * 60
        sc.frame_set(int(math.floor(fr + 1e-6)), subframe=max(0.0, fr - math.floor(fr + 1e-6)))
        V = verts()
        for a, b in PAIRS:
            k = f"{a}~{b}"
            d = depth(V, a, b) - BASE[k]
            if d > rep.get(k, {}).get("mm", 0) / 1000:
                rep[k] = {"mm": round(d * 1000, 1), "clip": name, "t": round(t, 3)}
            if d > clip.get(k, (0, 0))[0]:
                clip[k] = (d, t)
        t += STEP
    for k, (d, tt) in clip.items():
        if d > 0.008:
            print("@@CLIP", name, k, round(d * 1000, 1), "mm at", round(tt, 3))
print("@@BASE", json.dumps({k: round(v * 1000, 1) for k, v in BASE.items()}))
for k, v in sorted(rep.items(), key=lambda x: -x[1]["mm"]):
    print("@@SINK", k, json.dumps(v))
if len(A) > 2:
    json.dump(rep, open(A[2], "w"), indent=1)
