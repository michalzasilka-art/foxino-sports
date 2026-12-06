# s15b_pop.py: per-frame turn of limb bones in a decoded ride GLB (pose-bone world rotations relative to the bike),
# worst per clip with frame: knee / elbow pops show as a big jump in one frame.
import bpy, sys, json, math
sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..', '..', '..', 'mtb-ready'))
import rd_pose
a = sys.argv[sys.argv.index('--') + 1:]; glb, outp = a[0], a[1]
sc = bpy.context.scene
for o in list(sc.objects): bpy.data.objects.remove(o)
sc.render.fps = 30; bpy.ops.import_scene.gltf(filepath=glb)
arm = [o for o in sc.objects if o.type == 'ARMATURE'][0]; bike = bpy.data.objects['mtb_bike']
BN = ['LeftUpLeg', 'LeftLeg', 'LeftFoot', 'RightUpLeg', 'RightLeg', 'RightFoot', 'LeftArm', 'LeftForeArm', 'LeftHand', 'RightArm', 'RightForeArm', 'RightHand']
rep = {}
for act in bpy.data.actions:
    rd_pose.set_action(sc, act.name); f0, f1 = int(act.frame_range[0]), int(math.ceil(act.frame_range[1]))
    prev = None; worst = {}
    for f in range(f0, f1 + 1):
        sc.frame_set(f); bq = bike.matrix_world.to_quaternion().inverted()
        cur = {b: bq @ (arm.matrix_world @ arm.pose.bones['mixamorig:' + b].matrix).to_quaternion() for b in BN}
        if prev:
            for b in BN:
                d = math.degrees(prev[b].rotation_difference(cur[b]).angle); d = min(d, 360 - d)
                if d > worst.get(b, (0, 0))[0]: worst[b] = (round(d, 1), f)
        prev = cur
    rep[act.name] = worst
    top = sorted(worst.items(), key=lambda kv: -kv[1][0])[:3]
    print('PB', act.name, top)
json.dump(rep, open(outp, 'w'))
