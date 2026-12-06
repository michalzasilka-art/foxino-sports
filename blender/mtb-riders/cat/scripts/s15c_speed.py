# s15c_speed.py: limb angular speed per frame, cat vs hare (bone world rotation relative to the bike, degrees per frame
# at 30 fps). Per clip and bone: the peak speed of each, and the worst frame of cat minus hare.
#   blender -b --factory-startup -P s15c_speed.py -- <hare_dec.glb> <cat_dec.glb> <out.json>
import bpy, sys, json, math, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'mtb-ready'))
import rd_pose
a = sys.argv[sys.argv.index('--') + 1:]
BN = ['LeftUpLeg', 'LeftLeg', 'LeftFoot', 'RightUpLeg', 'RightLeg', 'RightFoot', 'LeftArm', 'LeftForeArm', 'LeftHand', 'RightArm', 'RightForeArm', 'RightHand']
sc = bpy.context.scene; sc.render.fps = 30


def speeds(glb):
    for o in list(sc.objects): bpy.data.objects.remove(o)
    for ac in list(bpy.data.actions): bpy.data.actions.remove(ac)
    bpy.ops.import_scene.gltf(filepath=glb)
    arm = [o for o in sc.objects if o.type == 'ARMATURE'][0]; bike = bpy.data.objects['mtb_bike']
    out = {}
    for act in list(bpy.data.actions):
        rd_pose.set_action(sc, act.name); f0, f1 = int(act.frame_range[0]), int(math.ceil(act.frame_range[1]))
        prev = None; sp = {b: [] for b in BN}
        for f in range(f0, f1 + 1):
            sc.frame_set(f); bq = bike.matrix_world.to_quaternion().inverted()
            cur = {b: bq @ (arm.matrix_world @ arm.pose.bones['mixamorig:' + b].matrix).to_quaternion() for b in BN}
            if prev:
                for b in BN:
                    d = math.degrees(prev[b].rotation_difference(cur[b]).angle); sp[b].append(min(d, 360 - d))
            prev = cur
        out[act.name] = sp
    return out


H = speeds(a[0]); C = speeds(a[1]); rep = {}
for clip in C:
    r = {}
    for b in BN:
        h, c = H[clip][b], C[clip][b]
        dif = [(round(c[i] - h[i], 2), i + 1) for i in range(min(len(h), len(c)))]
        w = max(dif) if dif else (0, 0)
        r[b] = {'cat_peak': round(max(c), 2), 'hare_peak': round(max(h), 2), 'worst_over': w}
    rep[clip] = {'bones': r, 'cat': C[clip], 'hare': H[clip]}
    top = sorted(r.items(), key=lambda kv: -(kv[1]['cat_peak'] / max(kv[1]['hare_peak'], 0.5)))[:3]
    print('SP', clip, [(b, v['cat_peak'], v['hare_peak'], v['worst_over']) for b, v in top])
json.dump(rep, open(a[2], 'w'))
print('SP_DONE')
