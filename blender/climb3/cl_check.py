# cl_check.py - plays the clips on the SHIPPED rig (cl_build.py's verify file) and checks them:
# played = planned; planted hands and feet stay put on the wall; elbows and knees bend the right way round (hinge as at rest, angles positive); ankles twist under 35 degrees; planted feet do not turn; no joint flips between
# samples; the chain climb_L -> climb_R -> climb_L and climb -> hang have no jump; hang loops; hand/arm against the head.
#   blender -b --factory-startup -P cl_check.py -- <verify.glb> <tag> <skills_dir>
import sys, os, json, math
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
SKIN = [o for o in bpy.data.objects if o.type == "MESH" and any(m.type == "ARMATURE" for m in o.modifiers)]      # body, jacket...
dom, FACES = [], []
for o in SKIN:
    gn = [g.name[len(P):] if g.name.startswith(P) else g.name for g in o.vertex_groups]
    FACES += [[len(dom) + i for i in p.vertices] for p in o.data.polygons]
    dom += [gn[max(v.groups, key=lambda g: g.weight).group] if v.groups else "" for v in o.data.vertices]
polys = lambda f: [p for p in FACES if all(f(dom[i]) for i in p)]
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


PIN = {n: [({"L": "Left", "R": "Right"}[k.rstrip("23")[-1]] + k.rstrip("23")[:-1].capitalize(), k, *v) for k, v in c.items()] for n, c in M.CONTACTS.items()}
rep, ends = {}, {}


def held(name, s, t):                  # a hand on a hold or on the rope (its own cap: ARMCAP's second number)
    w = {**M.CONTACTS.get(name, {}), **getattr(M, "MARKS", {}).get(name, {})}
    return any(a - 1e-6 <= t <= b + 1e-6 for k, v in w.items() if (k.startswith("hand" + s) or k.startswith("rope" + s)) and isinstance(v, (list, tuple)) and len(v) == 2 for a, b in [v])


for name, ex in EXP.items():
    use(name)
    err, pins, prev, spin, bend, touch, thigh, jerk, ankle, turn0, turned = 0.0, {}, None, (0, "", 0), {}, 0, 0, {}, {}, {}, {}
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
            r0 = [mw @ arm.data.bones[P + S + x].head_local for x in ("Leg", "Foot")]
            rq = {x: mw.to_quaternion() @ arm.data.bones[P + S + x].matrix_local.to_quaternion() for x in ("Leg", "Foot")}
            dl, df = ((mw.to_quaternion() @ ps[S + x][0]) @ rq[x].inverted() for x in ("Leg", "Foot"))
            q = dl.inverted() @ df
            ay = 2 * math.degrees(math.atan2(Vector((q.x, q.y, q.z)).dot((r0[1] - r0[0]).normalized()), q.w))
            ay = (ay + 180) % 360 - 180
            ankle[S] = max(ankle.get(S, 0), abs(ay))
            for b, k2, t0, t1 in PIN.get(name, []):
                if b == S + "Foot" and t0 - 1e-6 <= t <= t1 + 1e-6:
                    q0 = turn0.setdefault(k2, df)
                    x = math.degrees(q0.rotation_difference(df).angle)
                    turned[k2] = round(max(turned.get(k2, 0), min(x, 360 - x)), 1)
        loc = {b.name[len(P):]: b.matrix_basis.to_quaternion() for b in arm.pose.bones}
        if prev:
            for n in loc:
                a = prev[n].rotation_difference(loc[n]).angle          # rad/s of the joint, a move played in 0.5 s
                a = min(a, 2 * math.pi - a) / max(ex["times"][k] - ex["times"][k - 1], 1e-6) * (2 if "move" in name else 1)
                if a > spin[0]:
                    spin = (round(a, 1), n, round(t, 3))
        prev = loc
        dg = bpy.context.evaluated_depsgraph_get()
        V = []
        for o in SKIN:
            e = o.evaluated_get(dg)
            m = e.to_mesh()
            V += [e.matrix_world @ v.co for v in m.vertices]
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
                 "fastest_joint_rad_s": spin, "touch": jerk,
                 "ankle_twist_deg": {k: round(v) for k, v in ankle.items()}, "planted_foot_turns_deg": turned,
                 "arm_max": [max(ex.get("armL", [1])), max(ex.get("armR", [1]))], "arm_cap": ex.get("cap"),
                 "ok": (not ex.get("cap") or max(ex["armL"] + ex["armR"]) <= ex["cap"][1] + 1e-3 and all(
                     x <= ex["cap"][0] + 1e-3 for s in "LR" for k, x in enumerate(ex["arm" + s]) if not held(name, s, ex["times"][k]))) and err < 1e-4 and all((x - v[0]).length < 0.001 for v in pins.values() for x in v) and all(a > 0 for a, _ in bend.values()) and max(ankle.values()) < 35}


def gap(a, b, v=(0, 0, 0)):                 # v: the second clip is played this much further (the hang above a ledge)
    d = max(((a[n][1] - b[n][1] - Vector(v)).length * 1000, n) for n in a)
    q = max((min(x, 360 - x), n) for n in a for x in [math.degrees(a[n][0].rotation_difference(b[n][0]).angle)])
    s = max(abs(a[n][2] - b[n][2]) for n in a)
    return "%.3f mm %s / %.3f deg %s / scale %.4f" % (*d, *q, s)


for a, b in M.CHAINS:
    if a in ends and b in ends:
        rep["%s>%s" % (a, b)] = gap(ends[a][1], ends[b][0], getattr(M, "SHIFT", {}).get((a, b), (0, 0, 0)))
for n in EXP:
    if n[:-2] in ("climb_hang", "ice_hang") or n in ("ledge_stand", "climb_fall", "ice_fall"):
        lc = loop_check.run(object=arm.name, action=ACT[n].name, frames=(0, int(M.CLIPS[n][0] * FPS)))
        rep["loop_" + n] = {k: v for k, v in lc.items() if k in ("ok", "pops", "hitches", "max_pop_deg", "max_pop_m")} or str(lc)[:300]
# the delivered tracks: every joint turned as in the full version, hips at rest, no scale
if os.path.exists(SRC + ".clip.glb"):
    full = {}
    for name, ex in EXP.items():
        use(name)
        for t in ex["times"][::3]:
            at(t)
            full[name, t] = {b.name: b.matrix.to_quaternion() for b in arm.pose.bones}
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    for a in list(bpy.data.actions):
        bpy.data.actions.remove(a)
    bpy.ops.import_scene.gltf(filepath=SRC + ".clip.glb")
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    ACT = {n: next(a for a in bpy.data.actions if a.name.startswith(n)) for n in EXP}
    dq, dh, ds = 0.0, 0.0, 0.0
    for (name, t), f in full.items():
        use(name)
        at(t)
        for b in arm.pose.bones:
            a = math.degrees(f[b.name].rotation_difference(b.matrix.to_quaternion()).angle)
            dq = max(dq, min(a, 360 - a))
            ds = max(ds, abs(b.matrix.to_scale().x - 1))
        dh = max(dh, arm.pose.bones[P + "Hips"].location.length)
    rep["delivered"] = {"turns_differ_deg": round(dq, 3), "hips_off_rest_m": round(dh, 6), "scale_off_1": round(ds, 5)}
for k, v in rep.items():
    print("@@", TAG, k, json.dumps(v))
