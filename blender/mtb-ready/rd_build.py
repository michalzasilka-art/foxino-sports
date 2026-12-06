# rd_build.py: bake the MTB "ready" clip for one rider to glTF node-local keys (lane C).
#   blender -b --factory-startup -P rd_build.py -- <decoded.glb> <params.json> <rider> <out.json>
# Imports the decoded ride GLB at 30 fps, poses `ready` with rd_pose (base = stand t=0, hands/feet pinned),
# and converts each Blender pose bone back to its glTF node's local TRS:
#   C_b = (A W_n)^-1 B_b at stand t=0 (constant per bone, checked), then W_n = A^-1 B_b C_b^-1, L_n = W_parent^-1 W_n.
import bpy, sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rd_lib, rd_pose
from rd_lib import Gltf, world, A
from mathutils import Matrix, Quaternion

FPS = 30
DUR = 2.0


def corrections(g, R):
    clip = g.clip('stand'); cache = {}
    C = {}
    for pb in R.arm.pose.bones:
        i = g.node(pb.name)
        W = world(g, clip, i, 0.0, cache)
        B = R.stand_world[pb.name]
        C[pb.name] = (A @ W).inverted() @ B
    return C


def channel_layout(g):
    a = g.anim('stand')
    return [(g.names[c['target']['node']], c['target']['path']) for c in a['channels']]


def bake(g, R, params, nframes=int(FPS * DUR) + 1):
    C = corrections(g, R)
    Cinv = {k: v.inverted() for k, v in C.items()}
    stand = g.clip('stand')
    layout = channel_layout(g)
    bones = [n for n, p in layout if n.startswith('mixamorig:')]
    keys = {f'{n}|{p}': [] for n, p in layout if n.startswith('mixamorig:')}
    errs = []; hip_rot_dev = 0.0
    for k in range(nframes):
        ph = (k % (nframes - 1)) / (nframes - 1)
        errs.append(R.pose(params, ph))
        Wn = {}
        for pb in R.arm.pose.bones:
            Wn[pb.name] = A.inverted() @ (R.arm.matrix_world @ pb.matrix) @ Cinv[pb.name]
        cache = {}
        for n, p in layout:
            if not n.startswith('mixamorig:'):
                continue
            i = g.node(n); par = g.parent[i]
            Wp = Wn[g.names[par]] if g.names[par] in Wn else world(g, stand, par, 0.0, cache)
            L = Wp.inverted() @ Wn[n]
            t, q, s = L.decompose()
            if p == 'translation':
                keys[f'{n}|{p}'].append([t.x, t.y, t.z])
                rr = g.rest(i)[1]
                hip_rot_dev = max(hip_rot_dev, q.rotation_difference(Quaternion((rr[3], rr[0], rr[1], rr[2]))).angle)
            else:
                keys[f'{n}|{p}'].append([q.x, q.y, q.z, q.w])
    # quaternion sign: continuous, and the first key on stand's t=0 hemisphere
    for key, vals in keys.items():
        n, p = key.split('|')
        if p != 'rotation':
            continue
        ref = stand[(g.node(n), 'rotation')][1][0]
        prev = ref
        for v in vals:
            if sum(a * b for a, b in zip(v, prev)) < 0:
                for j in range(4):
                    v[j] = -v[j]
            prev = v
    times = [k / FPS for k in range(nframes)]
    return {'times': times, 'layout': layout, 'keys': keys, 'ik_err_max': max(errs), 'hip_rot_dev_deg': math.degrees(hip_rot_dev)}


def selftest(g, R):
    """reproduce stand at t=0 through the same conversion: max abs error of the local quats/translations."""
    C = corrections(g, R); Cinv = {k: v.inverted() for k, v in C.items()}
    R.reset()
    stand = g.clip('stand'); cache = {}
    Wn = {pb.name: A.inverted() @ (R.arm.matrix_world @ pb.matrix) @ Cinv[pb.name] for pb in R.arm.pose.bones}
    worst = 0.0
    for n, p in channel_layout(g):
        if not n.startswith('mixamorig:'):
            continue
        i = g.node(n); par = g.parent[i]
        Wp = Wn[g.names[par]] if g.names[par] in Wn else world(g, stand, par, 0.0, cache)
        t, q, s = (Wp.inverted() @ Wn[n]).decompose()
        ref = stand[(i, p)][1][0]
        if p == 'translation':
            worst = max(worst, max(abs(a - b) for a, b in zip(t, ref)))
        else:
            v = [q.x, q.y, q.z, q.w]
            if sum(a * b for a, b in zip(v, ref)) < 0:
                v = [-x for x in v]
            worst = max(worst, max(abs(a - b) for a, b in zip(v, ref)))
    return worst


if __name__ == '__main__' and '--' in sys.argv:
    glb, pjson, rider, outp = sys.argv[sys.argv.index('--') + 1:][:4]
    params = json.load(open(pjson))[rider]
    for k in ('spine', 'head_up', 'ab_spine'):
        params[k] = math.radians(params[k + '_deg'])
    bpy.context.scene.render.fps = FPS
    bpy.ops.import_scene.gltf(filepath=glb)
    sc = bpy.context.scene
    g = Gltf(glb)
    R = rd_pose.Rider(sc)
    st = selftest(g, R)
    res = bake(g, R, params)
    res['selftest_stand_t0'] = st
    res['rider'] = rider; res['params'] = params
    json.dump(res, open(outp, 'w'))
    print('RD_BAKE', rider, 'selftest', st, 'ik', res['ik_err_max'], 'hiprot', res['hip_rot_dev_deg'])
