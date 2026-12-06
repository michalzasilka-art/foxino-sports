# ready.py: the "ready" clip (the attack position) for foxino-ride.glb, solved in glTF space from the stand clip's contacts
# python ready.py dec.glb ready.json   (Blender's Python; numpy only)
#  - every frame starts from stand frame 0 (cranks level, hands on the grips, feet on the pedals)
#  - hips back and low over the rear of the saddle (Hips translation; the Hips bone never rotates in these clips)
#  - chest low toward the bars (Spine, Spine1, Spine2 pitch), head kept level (looking down the trail)
#  - arms and legs: analytic two-bone IK back onto stand's hand and ankle points, elbows and knees pushed out by hint vectors;
#    hands and feet keep stand's world rotation
#  - a slow absorb: one cycle in 2 s (61 samples at 30 fps, frame 60 = frame 0): hips down/up, chest dips, a little bar push
import sys, os, json, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gltflib import GLB, world, qmat, matq
E = lambda k, d: float(os.environ.get(k, d))
g = GLB(sys.argv[1]); out = sys.argv[2]
N = g.name2node; mx = lambda n: N['mixamorig:' + n]
st = g.clip('stand')
BONES = ['LeftUpLeg', 'LeftLeg', 'LeftFoot', 'RightUpLeg', 'RightLeg', 'RightFoot', 'Spine', 'Spine1', 'Spine2', 'LeftArm', 'LeftForeArm', 'LeftHand',
         'Neck', 'Head', 'RightArm', 'RightForeArm', 'RightHand']
# stand frame 0: the local values of every animated node
base = {}
for i, ch in st.items():
    base[i] = {p: v[1][0].copy() for p, v in ch.items()}
W0 = world(g, base)
R = lambda M: M[:3, :3] / np.linalg.norm(M[:3, :3], axis=0)
P = lambda M: M[:3, 3].copy()
tgt = {k: (P(W0[mx(k)]), R(W0[mx(k)])) for k in ('LeftHand', 'RightHand', 'LeftFoot', 'RightFoot', 'Head', 'Neck', 'Spine', 'Spine1', 'Spine2')}
def rx(a):
    c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def rot_between(a, b):
    a = a / np.linalg.norm(a); b = b / np.linalg.norm(b); v = np.cross(a, b); c = float(np.dot(a, b)); s = np.linalg.norm(v)
    if s < 1e-9: return np.eye(3)
    k = v / s; K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]]); ang = math.atan2(s, c)
    return np.eye(3) + math.sin(ang) * K + (1 - math.cos(ang)) * K @ K
def set_world_rot(over, node, Rw):
    W = world(g, over); p = g.parent[node]; Rl = R(W[p]).T @ Rw
    over.setdefault(node, {})['rotation'] = matq(Rl)
def two_bone(over, upper, lower, end, target, hint):
    W = world(g, over)
    S = P(W[mx(upper)]); l1 = np.linalg.norm(g.rest(mx(lower))[0]); l2 = np.linalg.norm(g.rest(mx(end))[0])
    d = target - S; dl = np.linalg.norm(d); u = d / dl; dl = min(dl, (l1 + l2) * 0.9995)
    ca = np.clip((l1 * l1 + dl * dl - l2 * l2) / (2 * l1 * dl), -1, 1); sa = math.sqrt(1 - ca * ca)
    v = hint - u * np.dot(hint, u); v /= np.linalg.norm(v)
    Ep = S + l1 * (ca * u + sa * v)
    EXT[upper] = round(float(np.linalg.norm(target - S) / (l1 + l2)), 3)
    # upper: turn its child direction onto S->E
    Ru = R(W[mx(upper)]); du = Ru @ (g.rest(mx(lower))[0] / l1)
    set_world_rot(over, mx(upper), rot_between(du, Ep - S) @ Ru)
    W = world(g, over); Rl_ = R(W[mx(lower)]); dlw = Rl_ @ (g.rest(mx(end))[0] / l2)
    set_world_rot(over, mx(lower), rot_between(dlw, target - P(W[mx(lower)])) @ Rl_)
    return Ep
# ---- the pose ------------------------------------------------------------------------------------------------------
BACK, LOW = E('R_BACK', '0.065'), E('R_LOW', '-0.004')          # hips: back (toward the rear wheel) and down, metres
LEAN = [math.radians(E('R_L0', '14')), math.radians(E('R_L1', '12')), math.radians(E('R_L2', '10'))]   # extra pitch per spine bone
HEADUP = math.radians(E('R_HEAD', '4'))                         # the head turns up a little past stand's (looks down the trail)
AMP, AMPB, AMPL = E('R_AMP', '0.012'), E('R_AMPB', '0.006'), math.radians(E('R_AMPL', '2.5'))
ELB = np.array([float(x) for x in os.environ.get('R_ELB', '1.0,0.35,-0.45').split(',')])   # elbow hint (left arm): out, up, back
KNE = np.array([float(x) for x in os.environ.get('R_KNE', '0.45,0.1,1.0').split(',')])     # knee hint (left leg): out, up, forward
hipsN = mx('Hips'); par = g.parent[hipsN]; Rp = R(W0[par])
fwd = np.array([0, 0, 1.0]); up = np.array([0, 1.0, 0])                              # glTF world: the bike rides toward +Z
frames = []
EXT = {}
NF = 61
for f in range(NF):
    ph = 2 * math.pi * f / (NF - 1)
    s = math.sin(ph); c1 = (1 - math.cos(ph)) / 2                                     # s: absorb wave; frame 0 = frame 60
    over = {i: dict(v) for i, v in base.items()}
    # hips (world offset -> the Hips node's local translation)
    dw = -fwd * (BACK + AMPB * s) + up * (LOW - AMP * s)
    over[hipsN]['translation'] = base[hipsN]['translation'] + (Rp.T @ dw) / np.linalg.norm(W0[par][:3, 0])
    # spine: each bone's world rotation = extra pitch about the rider's side axis on top of stand's
    acc = 0.0
    for k, nm in enumerate(('Spine', 'Spine1', 'Spine2')):
        acc += LEAN[k] + AMPL / 3 * s
        set_world_rot(over, mx(nm), rx(acc) @ tgt[nm][1])
    set_world_rot(over, mx('Neck'), rx(acc * 0.35 - HEADUP * 0.5) @ tgt['Neck'][1])
    set_world_rot(over, mx('Head'), rx(-HEADUP) @ tgt['Head'][1])
    # arms back onto the grips, elbows out; legs back onto the pedals, knees forward and a little out
    for side, sx in (('Left', 1), ('Right', -1)):
        two_bone(over, side + 'Arm', side + 'ForeArm', side + 'Hand', tgt[side + 'Hand'][0], ELB * [sx, 1, 1])
        set_world_rot(over, mx(side + 'Hand'), tgt[side + 'Hand'][1])
        two_bone(over, side + 'UpLeg', side + 'Leg', side + 'Foot', tgt[side + 'Foot'][0], KNE * [sx, 1, 1])
        set_world_rot(over, mx(side + 'Foot'), tgt[side + 'Foot'][1])
    W = world(g, over)
    err = {k: float(np.linalg.norm(P(W[mx(k)]) - tgt[k][0])) for k in ('LeftHand', 'RightHand', 'LeftFoot', 'RightFoot')}
    frames.append({'hips_t': over[hipsN]['translation'].tolist(), 'rot': {b: over[mx(b)]['rotation'].tolist() for b in BONES}, 'err': err,
                   'hips_w': P(W[hipsN]).tolist(), 'head_w': P(W[mx('Head')]).tolist(), 'spine2_w': P(W[mx('Spine2')]).tolist(),
                   'elbL_w': P(W[mx('LeftForeArm')]).tolist(), 'kneeL_w': P(W[mx('LeftLeg')]).tolist()})
# quaternion sign continuity per bone
for b in BONES:
    for f in range(1, NF):
        if np.dot(frames[f]['rot'][b], frames[f - 1]['rot'][b]) < 0: frames[f]['rot'][b] = (-np.array(frames[f]['rot'][b])).tolist()
json.dump({'fps': 30, 'frames': frames, 'bones': BONES}, open(out, 'w'))
we = max(max(fr['err'].values()) for fr in frames)
f0 = frames[0]; fh = frames[15]
print('READY reach (1 = straight)', EXT)
print('READY frames', NF, 'worst contact err mm', round(we * 1000, 3))
print('READY f0 hips', np.round(f0['hips_w'], 3), 'spine2', np.round(f0['spine2_w'], 3), 'head', np.round(f0['head_w'], 3), 'elbL', np.round(f0['elbL_w'], 3), 'kneeL', np.round(f0['kneeL_w'], 3))
print('READY f15 hips', np.round(fh['hips_w'], 3), 'head', np.round(fh['head_w'], 3))
print('STAND f0 hips', np.round(P(W0[hipsN]), 3), 'spine2', np.round(P(W0[mx('Spine2')]), 3), 'head', np.round(P(W0[mx('Head')]), 3), 'elbL', np.round(P(W0[mx('LeftForeArm')]), 3), 'kneeL', np.round(P(W0[mx('LeftLeg')]), 3))
