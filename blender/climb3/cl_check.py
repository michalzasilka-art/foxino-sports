# cl_check.py - plays the clips on the SHIPPED rig (cl_build.py's verify file) and checks them:
# played = planned; planted hands and feet stay put on the wall; elbows and knees bend one way; no joint flips between
# samples; the chain climb_L -> climb_R -> climb_L and climb -> hang have no jump; hang loops; hand/arm against the head.
#   blender -b --factory-startup -P cl_check.py -- <verify.glb> <tag> <skills_dir> [clips.glb]
import sys, os, json, math, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import cl_moves as M
A = sys.argv[sys.argv.index("--") + 1:]
SRC, TAG = A[0], A[1]
sys.path.insert(0, os.path.join(A[2], "blender-animation", "scripts"))
import loop_check  # noqa: E402
P = "mixamorig:"
FPS = 60
sc = bpy.context.scene
sc.render.fps = FPS
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
bpy.ops.import_scene.gltf(filepath=SRC)
arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
EXP = json.load(open(SRC + ".json"))
ACT = {n: next(a for a in bpy.data.actions if a.name.split("_Armature")[0] == n or a.name.startswith(n)) for n in EXP}
body = max((o for o in bpy.data.objects if o.type == "MESH" and any(m.type == "ARMATURE" for m in o.modifiers)), key=lambda o: len(o.data.vertices))
gn = [g.name[len(P):] if g.name.startswith(P) else g.name for g in body.vertex_groups]
dom = [gn[max(v.groups, key=lambda g: g.weight).group] if v.groups else "" for v in body.data.vertices]
polys = lambda f: [list(p.vertices) for p in body.data.polygons if all(f(dom[i]) for i in p.vertices)]
PH = polys(lambda d: d in ("Head", "HeadTop_End"))
PX = {s: polys(lambda d, s=s: d.startswith(s + "Hand") or d == s + "ForeArm") for s in ("Left", "Right")}
PT = polys(lambda d: d in ("LeftUpLeg", "RightUpLeg", "Hips"))
mw = arm.matrix_world


def use(n):
    arm.animation_data.action = ACT[n]
    if arm.animation_data.action_slot is None:
        arm.animation_data.action_slot = ACT[n].slots[0]


def at(t):
    f = t * FPS
    sc.frame_set(int(math.floor(f + 1e-6)), subframe=max(0.0, f - math.floor(f + 1e-6)))


def pose():
    return {b.name[len(P):]: (b.matrix.to_quaternion(), mw @ b.head, b.matrix.to_scale().x) for b in arm.pose.bones}


def hinge(ps, S, a, b, c):
    """how far the joint bends, and the sign of its bend about the hinge it had at rest"""
    A_, B_, C_ = (ps[S + x][1] for x in (a, b, c))
    r0 = [mw @ arm.data.bones[P + S + x].head_local for x in (a, b, c)]
    ax0 = (r0[1] - r0[0]).cross(r0[2] - r0[1]).normalized()
    rest = arm.data.bones[P + S + a].matrix_local.to_quaternion()
    q = (mw.to_quaternion() @ ps[S + a][0]) @ (mw.to_quaternion() @ rest).inverted()
    u, v = B_ - A_, C_ - B_
    return math.degrees(u.angle(v)) * (1 if u.cross(v).dot(q @ ax0) > 0 else -1)


PIN = {n: [({"L": "Left", "R": "Right"}[k.rstrip("2")[-1]] + k.rstrip("2")[:-1].capitalize(), k, *v) for k, v in c.items()] for n, c in M.CONTACTS.items()}
rep, ends = {}, {}
for name, ex in EXP.items():
    use(name)
    err, pins, prev, spin, bend, touch, thigh, jerk = 0.0, {}, None, (0, "", 0), {}, 0, 0, {}
    for k, t in enumerate(ex["times"]):
        at(t)
        ps = pose()
        up = Vector((0, 0, ex["rise"][k]))
        for n, v in ex["heads"][k].items():
            err = max(err, (ps[n][1] - Vector(v)).length)
        for b, k2, t0, t1 in PIN.get(name, []):
            if t0 - 1e-6 <= t <= t1 + 1e-6:
                pins.setdefault(k2, []).append(ps[b][1] + up)
        for S in ("Left", "Right"):
            for j, tr in (("elbow", ("Arm", "ForeArm", "Hand")), ("knee", ("UpLeg", "Leg", "Foot"))):
                a = hinge(ps, S, *tr)
                lo, hi = bend.get(S + j, (999, -999))
                bend[S + j] = (min(lo, a), max(hi, a))
        loc = {b.name[len(P):]: b.matrix_basis.to_quaternion() for b in arm.pose.bones}
        if prev:
            for n in loc:
                a = prev[n].rotation_difference(loc[n]).angle          # rad/s of the joint, a move played in 0.5 s
                a = min(a, 2 * math.pi - a) / max(ex["times"][k] - ex["times"][k - 1], 1e-6) * (1.7 if name.startswith("climb") else 1)
                if a > spin[0]:
                    spin = (round(a, 1), n, round(t, 3))
        prev = loc
        dg = bpy.context.evaluated_depsgraph_get()
        e = body.evaluated_get(dg)
        m = e.to_mesh()
        V = [e.matrix_world @ v.co for v in m.vertices]
        e.to_mesh_clear()
        hb, tb = BVHTree.FromPolygons(V, PH), BVHTree.FromPolygons(V, PT)
        for s in PX:
            xb = BVHTree.FromPolygons(V, PX[s])
            c1, c2 = len(hb.overlap(xb)), len(tb.overlap(xb))
            if c1:
                touch += 1
                jerk.setdefault("head_" + s, []).append(round(t, 2))
            if c2:
                thigh += 1
                jerk.setdefault("leg_" + s, []).append(round(t, 2))
    at(0)
    first = pose()
    at(ex["times"][-1])
    ends[name] = (first, pose())
    rep[name] = {"played_vs_planned_mm": round(err * 1000, 3),
                 "slide_mm": {b: round(1000 * max((x - v[0]).length for x in v), 2) for b, v in pins.items()},
                 "bend_deg": {k: (round(a), round(b)) for k, (a, b) in bend.items()},
                 "fastest_joint_rad_s": spin, "touch": jerk}


def gap(a, b):
    d = max(((a[n][1] - b[n][1]).length * 1000, n) for n in a)
    q = max((min(x, 360 - x), n) for n in a for x in [math.degrees(a[n][0].rotation_difference(b[n][0]).angle)])
    s = max(abs(a[n][2] - b[n][2]) for n in a)
    return "%.3f mm %s / %.3f deg %s / scale %.4f" % (*d, *q, s)


for a, b in M.CHAINS:
    if a in ends and b in ends:
        rep["%s>%s" % (a, b)] = gap(ends[a][1], ends[b][0])
for n in ("hang_L", "hang_R"):
    if n in EXP:
        lc = loop_check.run(object=arm.name, action=ACT[n].name, frames=(0, int(M.HANG_T * FPS)))
        rep["loop_" + n] = {k: v for k, v in lc.items() if k in ("ok", "pops", "hitches", "max_pop_deg", "max_pop_m")} or str(lc)[:300]
# the delivered file holds the very same tracks as the version played here
if len(A) > 3:
    def tracks(path):
        b = open(path, "rb").read()
        n = struct.unpack_from("<I", b, 12)[0]
        js, d, out = json.loads(b[20:20 + n]), b[28 + n:], {}
        for an in js["animations"]:
            for c in an["channels"]:
                sm = an["samplers"][c["sampler"]]
                raw = []
                for k in (sm["input"], sm["output"]):
                    a = js["accessors"][k]
                    o = js["bufferViews"][a["bufferView"]]["byteOffset"]
                    raw.append(d[o:o + 4 * a["count"] * {"SCALAR": 1, "VEC3": 3, "VEC4": 4}[a["type"]]])
                out[an["name"], js["nodes"][c["target"]["node"]]["name"], c["target"]["path"]] = raw
        return out
    a, b = tracks(SRC), tracks(A[3])
    rep["delivered"] = {"tracks": len(b), "same_as_checked": a == b}
for k, v in rep.items():
    print("@@", TAG, k, json.dumps(v))
