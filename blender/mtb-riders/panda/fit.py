# fit.py: retarget hare-ride.glb's 20 clips onto Penny the panda and fit her to the (scaled) bike, frame by frame.
#   blender -b --factory-startup -P fit.py -- <hare_decoded.glb> <hare_points.json> <rig.json> <params.json> <out anim.json>
# Retarget: every joint's LOCAL rotation is hare's (the rig's rest frames are hare's frames turned onto Penny's bone
# directions, so equal local rotations give equal bone directions in the world, whatever the two rest poses are).
# Fit (glTF ride_root space, metres of the file):
#  - pelvis: hare's Hips relative to the saddle top, in the bike's own frame, mapped to Penny's bike (seated stays seated,
#    standing on the pedals stays above the saddle), with a vertical calibration (params seat_dy, seat_ky);
#  - hands: palm (half way wrist -> middle knuckle, as contact.mjs) on the grip centre + a small offset wherever hare's palm is
#    on its grip; elsewhere hare's palm path relative to the shoulder, scaled by the arm-length ratio; smooth blend between;
#  - feet: ToeBase over the pedal top centre at the sole height, sole turned flat on the pedal, wherever hare's foot is on its
#    pedal; elsewhere hare's path relative to the hip, scaled by the leg-length ratio;
#  - two-bone IK (law of cosines) with the elbow / knee bending the way hare's does (hare's own bend plane), wrist and ankle keep
#    their world rotation; spine pitch is adjusted (small) where the grips are out of reach.
import bpy, sys, os, json, math
import numpy as np
from mathutils import Matrix, Vector, Quaternion
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'mtb-ready'))
from rd_lib import Gltf, trs_matrix, local_trs, world, sample

args = sys.argv[sys.argv.index('--') + 1:]
HARE, PTS, RIG, PAR, OUT = args[:5]
g = Gltf(HARE); pts = json.load(open(PTS)); rig = json.load(open(RIG)); prm = json.load(open(PAR))
P = 'mixamorig:'
J = rig['joints']; PARENT = rig['parent']
NAMES = [n for n in g.names if n.startswith(P)]          # file order: parents come before children? not guaranteed -> topo sort
order = []
def visit(n):
    if n in order: return
    if PARENT[n]: visit(PARENT[n])
    order.append(n)
for n in NAMES: visit(n)
CH = [(g.names[c['target']['node']], c['target']['path']) for c in g.anim('stand')['channels']]
BONE_CH = [(n, p) for n, p in CH if n.startswith(P)]
S = prm['scale']
TY = 0.3 + 0.170341 * S                     # trick / Armature height (the four ride files follow this line exactly)
BIKE_T = Vector((0, -TY + 0.288 * S, 0))    # wheels on the ground (ground at bike-local y = -0.288 in the files' node TRS)

def V(a): return Vector(a)
def Q(r): return Quaternion((r[3], r[0], r[1], r[2]))
P_ = pts['points']
GRIP = {'L': V(P_['gripL']), 'R': V(P_['gripR'])}
SADDLE = V(P_['saddleTop'])
PED_TOP = {}
for s in ('pedal_L', 'pedal_R'):
    c = P_[s]['meshCentre']; PED_TOP[s] = V((c[0], P_[s]['top'], c[2]))
REST = {n: trs_matrix(*g.rest(g.node(n))) for n in ('fork_bars', 'crank', 'pedal_L', 'pedal_R')}
# contact points in their node's local space (bike-local -> node-local at rest)
def bike_to_node(node, p):
    if node == 'fork_bars': M = REST['fork_bars']
    elif node == 'crank': M = REST['crank']
    else: M = REST['crank'] @ REST[node]
    return M.inverted() @ p
GRIP_L = {k: bike_to_node('fork_bars', v) for k, v in GRIP.items()}
# lower bars (fork_bars' own geometry, applied in build_glb.mjs): everything above the riser slides down the steering axis by bar_drop
AXIS = Vector((0, 0.941, 0.337)).normalized()
BAR_DROP = prm.get('bar_drop', 0.0)
GRIP_H = dict(GRIP_L)                                         # hare's grips (its own bars)
GRIP_L = {k: v - AXIS * BAR_DROP for k, v in GRIP_L.items()}  # Penny's grips
PED_L = {k: bike_to_node(k, v) for k, v in PED_TOP.items()}

# ---------------- my rig
Tloc = {n: V(J[n]['t']) for n in NAMES}
Rrest = {n: Q(J[n]['r']) for n in NAMES}
BIND = {n: Matrix(J[n]['world']) for n in NAMES}
def blen(a, b): return (BIND[P + a].translation - BIND[P + b].translation).length
ARM_LEN = blen('LeftArm', 'LeftForeArm') + blen('LeftForeArm', 'LeftHand')
LEG_LEN = blen('LeftUpLeg', 'LeftLeg') + blen('LeftLeg', 'LeftFoot')
# hare's lengths from its rest
HW = {}
def hrest(n):
    if n in HW: return HW[n]
    m = trs_matrix(*g.rest(g.node(n))); pn = g.names[g.parent[g.node(n)]]
    if pn.startswith(P): m = hrest(pn) @ m
    HW[n] = m; return m
def hlen(a, b): return (hrest(P + a).translation - hrest(P + b).translation).length
H_ARM = hlen('LeftArm', 'LeftForeArm') + hlen('LeftForeArm', 'LeftHand')
H_LEG = hlen('LeftUpLeg', 'LeftLeg') + hlen('LeftLeg', 'LeftFoot')
K_ARM, K_LEG = ARM_LEN / H_ARM, LEG_LEN / H_LEG
# palm offset (Hand -> half way to Middle1) and ToeBase offset from the foot, in the hand / foot local frame (my rig)
PALM_LOC = {s: (BIND[P + s + 'Hand'].inverted() @ BIND[P + s + 'HandMiddle1'].translation) * 0.5 for s in ('Left', 'Right')}
TOE_LOC = {s: Tloc[P + s + 'ToeBase'] for s in ('Left', 'Right')}     # ToeBase's translation in Foot's frame
TOE_ROT = {s: Rrest[P + s + 'ToeBase'] for s in ('Left', 'Right')}
# the sole: the ground plane at bind; its normal (+Y) in the foot's bind frame, and the ToeBase height above the sole bottom
SOLE_N = {s: (BIND[P + s + 'Foot'].to_quaternion().inverted() @ Vector((0, 1, 0))) for s in ('Left', 'Right')}
SOLE_H = prm.get('sole_h', BIND[P + 'LeftToeBase'].translation.y)
print('LENGTHS arm %.4f hare %.4f k %.3f | leg %.4f hare %.4f k %.3f | sole_h %.4f' % (ARM_LEN, H_ARM, K_ARM, LEG_LEN, H_LEG, K_LEG, SOLE_H))

# head / chest as spheres (Blender bind coords: centre, radius) in their bone's bind frame, for the bars clearance
def b2g(v): return Vector((v[0], v[2], -v[1]))
SPH = []
for bone, c, r in (('Head', (-0.005, 0, 0.870), 0.135), ('Head', (0.035, 0, 0.765), 0.095), ('Head', (0.118, 0, 0.752), 0.03),
                   ('Spine2', (0.005, 0, 0.615), 0.065), ('Spine1', (0.0, 0, 0.545), 0.06), ('Neck', (0.0, 0, 0.70), 0.045)):
    SPH.append((P + bone, BIND[P + bone].inverted() @ b2g(c), r))
# the bars as they are in Penny's file: fork_bars' own vertices (hare's mesh, the part above the riser bottom lowered by
# bar_drop as build_glb.mjs does), plus the riser as a segment on the steering axis. Distances in fork_bars-local units.
_fb = g.j['nodes'][g.node('fork_bars')]
_mn = [c for c in _fb.get('children', []) if g.j['nodes'][c].get('mesh') is not None and g.names[c] != 'wheel_front']
_mnode = g.j['nodes'][_mn[0]] if _mn else _fb
_pos = np.array(g.acc(g.j['meshes'][_mnode['mesh']]['primitives'][0]['attributes']['POSITION']), dtype=np.float64)
_pos = _pos * np.array(_mnode.get('scale', [1, 1, 1])) + np.array(_mnode.get('translation', [0, 0, 0]))
_ax = np.array(AXIS[:]); _h = _pos @ _ax
BARV = _pos[_h > 0.04].copy(); BARV[(BARV @ _ax) > 0.15] -= _ax * BAR_DROP
print('BARS verts', len(BARV), 'h range', round(float(_h.min()), 3), round(float(_h.max()), 3), 'x max', round(float(np.abs(_pos[:, 0]).max()), 3))
RISER = (AXIS * 0.04, AXIS * (0.23 - BAR_DROP)); RISER_R = 0.022
def seg_dist(p, a, b):
    ab = b - a; u = max(0.0, min(1.0, (p - a).dot(ab) / ab.length_squared)); return (a + ab * u - p).length
def clearance(W, M):
    fb = M['fork_bars']; fbi = fb.inverted(); best = 9.0
    for bone, c, r in SPH:
        pl = fbi @ (W[bone] @ c)                       # sphere centre in fork_bars-local units (the bike scale S divides out)
        d = float(np.sqrt(((BARV - np.array(pl[:])) ** 2).sum(1)).min()) * S
        d2 = (seg_dist(pl, *RISER) - RISER_R) * S
        best = min(best, d - r, d2 - r)
    return best

def my_nodes(clipd, t):
    """ride_root-space matrices of my trick, Armature, mtb_bike and bike parts at time t (hare's channels)."""
    def ch(name, path, default):
        k = (g.node(name), path)
        if clipd is not None and k in clipd: return sample(*clipd[k], t, path)
        return default
    tr = Q(ch('trick', 'rotation', g.rest(g.node('trick'))[1]))
    trick = Matrix.Translation((0, TY, 0)) @ tr.to_matrix().to_4x4()
    arm = trick @ trs_matrix([0, -TY, 0], g.rest(g.node('Armature'))[1], [1, 1, 1])
    br = ch('mtb_bike', 'rotation', g.rest(g.node('mtb_bike'))[1])
    bike = trick @ trs_matrix(list(BIKE_T), br, [S, S, S])
    out = {'trick': trick, 'Armature': arm, 'mtb_bike': bike}
    cache = {}
    hb = world(g, clipd, g.node('mtb_bike'), t, cache).inverted()
    for n in ('fork_bars', 'crank', 'pedal_L', 'pedal_R'):
        out[n] = bike @ (hb @ world(g, clipd, g.node(n), t, cache))
    return out

def fk(armW, locR, hipsT):
    W = {}
    for n in order:
        p = PARENT[n]
        t = hipsT if n == P + 'Hips' else Tloc[n]
        L = Matrix.Translation(t) @ locR[n].to_matrix().to_4x4()
        W[n] = (W[p] if p else armW) @ L
    return W

def set_world_rot(W, locR, n, q):
    p = PARENT[n]
    locR[n] = (W[p].to_quaternion().inverted() @ q).normalized()

def smooth(x, a, b):   # 1 at x<=a, 0 at x>=b
    u = min(1.0, max(0.0, (x - a) / (b - a))); return 1.0 - u * u * (3 - 2 * u)

def two_bone(armW, locR, hipsT, up, mid, end, target, hint):
    W = fk(armW, locR, hipsT)
    Sp = W[up].translation; E0 = W[mid].translation; T0 = W[end].translation
    a = (E0 - Sp).length; b = (T0 - E0).length
    d = (target - Sp).length; dd = min(max(d, abs(a - b) + 1e-4), (a + b) * 0.9995)
    u = (target - Sp).normalized()
    x = (a * a - b * b + dd * dd) / (2 * dd); hh = math.sqrt(max(a * a - x * x, 0.0))
    n = hint - hint.dot(u) * u
    n = n.normalized() if n.length > 1e-6 else Vector((0, 1, 0))
    E = Sp + u * x + n * hh
    q = (E0 - Sp).rotation_difference(E - Sp)
    set_world_rot(W, locR, up, q @ W[up].to_quaternion())
    W = fk(armW, locR, hipsT)
    E1 = W[mid].translation; T1 = W[end].translation
    q = (T1 - E1).rotation_difference(target - E1)
    set_world_rot(W, locR, mid, q @ W[mid].to_quaternion())
    return d / (a + b)

def foot_targets(W, M, bike, htoe, hped, hw):
    out = {}
    for s, pk in (('Left', prm['pedal_of']['Left']), ('Right', prm['pedal_of']['Right'])):
        df = (htoe[s] - hped[pk]).length
        wc = smooth(df, prm['foot_on'][0], prm['foot_on'][1])
        pw = M[pk] @ PED_L[pk]; up = (M[pk].to_3x3() @ Vector((0, 1, 0))).normalized()
        Rf = W[P + s + 'Foot'].to_quaternion()
        n_now = Rf @ SOLE_N[s]                      # sole flat on the pedal (blended by contact)
        Rf2 = Rf.slerp(n_now.rotation_difference(up) @ Rf, wc)
        contact = pw + up * SOLE_H + (bike.to_3x3().normalized() @ Vector(prm.get('toe_off', (0, 0, 0))))
        free = W[P + s + 'UpLeg'].translation + (htoe[s] - hw(P + s + 'UpLeg').translation) * K_LEG
        toe_t = contact * wc + free * (1 - wc)
        out[s] = (toe_t - Rf2 @ TOE_LOC[s], wc, Rf2, pw, df)
    return out

def pose_frame(clipd, t, stats, lean=0.0):
    # --- hare at t (ride_root space)
    cache = {}
    hw = lambda n: world(g, clipd, g.node(n), t, cache)
    hbike = hw('mtb_bike'); hbi = hbike.inverted()
    hfork = hw('fork_bars')
    hpal = {s: (hw(P + s + 'Hand').translation + hw(P + s + 'HandMiddle1').translation) * 0.5 for s in ('Left', 'Right')}
    hgrip = {k: hfork @ GRIP_H[k] for k in 'LR'}
    hped = {k: hw(k) @ PED_L[k] for k in ('pedal_L', 'pedal_R')}
    htoe = {s: hw(P + s + 'ToeBase').translation for s in ('Left', 'Right')}
    hhips = hw(P + 'Hips').translation
    # --- my nodes
    M = my_nodes(clipd, t); armW = M['Armature']; bike = M['mtb_bike']
    locR = {}
    for n in NAMES:
        k = (g.node(n), 'rotation')
        locR[n] = Q(sample(*clipd[k], t, 'rotation')) if k in clipd else Rrest[n]
    # pelvis: hare hips relative to the saddle top in hare's bike frame -> my bike frame
    rel = hbi @ hhips - SADDLE
    rel_p = Vector((rel.x * prm.get('seat_kx', 1.0), rel.y * prm['seat_ky'] + prm['seat_dy'], rel.z * prm.get('seat_kz', 1.0) + prm.get('seat_dz', 0.0)))
    hips_w = bike @ (SADDLE + rel_p)
    # spine pitch tweak (constant per rider, about the bike's lateral axis = armature-space Z)
    hipsT = armW.inverted() @ hips_w
    # legs too short for the pedals there (hare's hips far off the saddle, e.g. tabletop): bring the hips toward the pedals
    for _ in range(3):
        W = fk(armW, locR, hipsT); FT = foot_targets(W, M, bike, htoe, hped, hw); shift = Vector()
        for s_ in ('Left', 'Right'):
            ank, wc = FT[s_][0], FT[s_][1]
            d = ank - W[P + s_ + 'UpLeg'].translation; ex = d.length - LEG_LEN * prm.get('leg_cap', 0.95)
            if ex > 0 and wc > 0: shift = shift + d.normalized() * ex * wc
        if shift.length < 1e-4: break
        hipsT = hipsT + armW.to_3x3().inverted() @ (shift * 0.6)
    if prm.get('spine_pitch_deg', 0):
        ax = Vector((0, 0, 1)); W0 = fk(armW, locR, hipsT)
        for bn, w in zip(('Spine', 'Spine1', 'Spine2'), (0.3, 0.35, 0.35)):
            W0 = fk(armW, locR, hipsT)
            axw = (armW.to_quaternion() @ ax)
            q = Quaternion(axw, math.radians(prm['spine_pitch_deg'] * w))
            set_world_rot(W0, locR, P + bn, q @ W0[P + bn].to_quaternion())
    if lean:
        axw = armW.to_quaternion() @ Vector((0, 0, 1))
        for bn, w in (('Spine', 0.25), ('Spine1', 0.35), ('Spine2', 0.4), ('Neck', -prm.get('neck_comp', 0.6))):
            W0 = fk(armW, locR, hipsT)
            set_world_rot(W0, locR, P + bn, Quaternion(axw, math.radians(lean * w)) @ W0[P + bn].to_quaternion())
    def hand_targets(W):
        out = {}
        for s, gk in (('Left', prm['grip_of']['Left']), ('Right', prm['grip_of']['Right'])):
            dh = (hpal[s] - hgrip[gk]).length
            wc = smooth(dh, prm['hand_on'][0], prm['hand_on'][1])
            gw = M['fork_bars'] @ GRIP_L[gk]
            # offset: hare's palm-grip direction in fork_bars space, set to palm_off metres
            offd = (hfork.inverted().to_3x3() @ (hpal[s] - hgrip[gk]))
            offd = (M['fork_bars'].to_3x3() @ offd).normalized() * prm['palm_off']
            contact = gw + offd
            free = W[P + s + 'Arm'].translation + (hpal[s] - hw(P + s + 'Arm').translation) * K_ARM
            palm_t = contact * wc + free * (1 - wc)
            Rh = W[P + s + 'Hand'].to_quaternion()
            out[s] = (palm_t - Rh @ PALM_LOC[s], wc, Rh, gw, dh)
        return out
    # arms too short for the grips there (hare at full stretch with a twisted torso, e.g. 360): bring the body toward the bars
    tot = Vector(); MAXS = prm.get('arm_shift_max', 0.10)
    for _ in range(5):
        W = fk(armW, locR, hipsT); HT = hand_targets(W); shift = Vector()
        for s_ in ('Left', 'Right'):
            wt, wc = HT[s_][0], HT[s_][1]
            d = wt - W[P + s_ + 'Arm'].translation; ex = d.length - ARM_LEN * prm.get('arm_cap', 0.97)
            if ex > 0 and wc > 0: shift = shift + d.normalized() * ex * wc * 0.55
        if prm.get("arm_shift_flat", 0):     # option: along the bike only (tried: the pelvis-to-saddle numbers hardly change)
            upb = (bike.to_3x3() @ Vector((0, 1, 0))).normalized(); shift = shift - upb * shift.dot(upb)
        if shift.length < 1e-4: break
        if (tot + shift).length > MAXS: shift = (tot + shift).normalized() * MAXS - tot
        tot = tot + shift
        hipsT = hipsT + armW.to_3x3().inverted() @ shift
        if tot.length >= MAXS - 1e-6: break
    W = fk(armW, locR, hipsT)
    res = {}
    res['clear'] = clearance(W, M)
    res['shift'] = tot.length
    # --- hands
    HT = hand_targets(W)
    for s in ('Left', 'Right'):
        wrist_t, wc, Rh, gw, dh = HT[s]
        hint = W[P + s + 'ForeArm'].translation - (W[P + s + 'Arm'].translation + W[P + s + 'Hand'].translation) * 0.5
        # a steady elbow direction (out to the side and back, in the armature's frame: +X forward, -Z the rider's left) so a
        # nearly straight arm cannot flip its bend plane from one frame to the next
        A3 = armW.to_3x3().normalized(); outw = A3 @ Vector((0, 0, -1 if s == 'Left' else 1)); back = A3 @ Vector((-1, 0, 0))
        hint = (hint.normalized() if hint.length > 1e-6 else Vector()) + (outw * 0.7 + back * 0.5) * prm.get('elbow_bias', 0.6)
        r = two_bone(armW, locR, hipsT, P + s + 'Arm', P + s + 'ForeArm', P + s + 'Hand', wrist_t, hint)
        W = fk(armW, locR, hipsT); set_world_rot(W, locR, P + s + 'Hand', Rh); W = fk(armW, locR, hipsT)
        palm = (W[P + s + 'Hand'].translation + W[P + s + 'HandMiddle1'].translation) * 0.5
        hr_ = (hw(P + s + 'Hand').translation - hw(P + s + 'Arm').translation).length / H_ARM
        res['hand' + s[0]] = ((palm - gw).length, wc, r, dh, hr_)
    # --- feet
    FT = foot_targets(W, M, bike, htoe, hped, hw)
    for s in ('Left', 'Right'):
        ank_t, wc, Rf2, pw, df = FT[s]
        hint = W[P + s + 'Leg'].translation - (W[P + s + 'UpLeg'].translation + W[P + s + 'Foot'].translation) * 0.5
        r = two_bone(armW, locR, hipsT, P + s + 'UpLeg', P + s + 'Leg', P + s + 'Foot', ank_t, hint)
        W = fk(armW, locR, hipsT); set_world_rot(W, locR, P + s + 'Foot', Rf2); W = fk(armW, locR, hipsT)
        hr_ = (hw(P + s + 'Foot').translation - hw(P + s + 'UpLeg').translation).length / H_LEG
        res['foot' + s[0]] = ((W[P + s + 'ToeBase'].translation - pw).length, wc, r, df, hr_)
    res['seat'] = ((W[P + 'Hips'].translation - bike @ SADDLE).length, 0, 0, (hhips - hbike @ SADDLE).length, 0)
    return locR, hipsT, res

# which grip / pedal each hand / foot uses: the nearer one in hare's stand t=0
_c = g.clip('stand'); _cache = {}
_hw = lambda n: world(g, _c, g.node(n), 0.0, _cache)
prm['grip_of'] = {}; prm['pedal_of'] = {}
for s_ in ('Left', 'Right'):
    pal = (_hw(P + s_ + 'Hand').translation + _hw(P + s_ + 'HandMiddle1').translation) * 0.5
    prm['grip_of'][s_] = min('LR', key=lambda k: (pal - _hw('fork_bars') @ GRIP_H[k]).length)
    toe = _hw(P + s_ + 'ToeBase').translation
    prm['pedal_of'][s_] = min(('pedal_L', 'pedal_R'), key=lambda k: (toe - _hw(k) @ PED_L[k]).length)
print('MAP', prm['grip_of'], prm['pedal_of'])
ONCE = {'takeoff', 'land', 'trick_tabletop', 'trick_nohander', 'trick_superman', 'trick_360', 'trick_backflip', 'wobble', 'bush_land', 'cheer', 'spot_left', 'spot_right', 'look_back'}
out = {'scale': S, 'trick_y': TY, 'bike_t': list(BIKE_T), 'bar_drop': BAR_DROP, 'clips': {}}
summary = {}
ONLY = [c for c in os.environ.get('FIT_ONLY', '').split(',') if c]; DBG = bool(os.environ.get('FIT_DBG'))
for a in g.j['animations']:
    name = a['name']
    if ONLY and name not in ONLY: continue
    clipd = g.clip(name)
    tin = max((a['samplers'][c['sampler']]['input'] for c in a['channels']), key=lambda k: g.j['accessors'][k]['count'])
    times = [float(x) for x in g.acc(tin)[:, 0]]
    keys = {f'{n}|{p}': [] for n, p in BONE_CH}
    worst = {}
    # pass 1: the least extra lean-back (deg) per frame that keeps head / chest clear of the bars, arms within reach
    need = []
    CL = prm.get('clear_mm', 10) / 1000; CAP = prm.get('reach_cap', 0.97)
    def ev(L):
        _, _, res = pose_frame(clipd, t, None, L)
        reach = max(res['handL'][2] * (res['handL'][1] > 0.5), res['handR'][2] * (res['handR'][1] > 0.5))
        return res['clear'], reach
    for t in times:
        c0, r0 = ev(0.0); L = 0.0
        if c0 < CL:                       # lean back until the head clears the bars (the body shift keeps the grips in reach)
            bestL, bestc = 0.0, c0
            while L < prm.get('lean_max', 50):
                L += 1.0; c, r = ev(L)
                if c > bestc + 1e-4: bestL, bestc = L, c
                if c >= CL: break
                if c < bestc - 0.03: break        # clearly getting worse: stop
            if bestc < CL: L = bestL
        elif r0 > CAP:                    # lean forward until the grips are in reach (while the head stays clear)
            while L > -prm.get('lean_fwd_max', 25):
                c, r = ev(L - 1.0)
                if c < CL: break
                L -= 1.0
                if r <= CAP: break
        need.append(L)
        if DBG:
            _, _, r0_ = pose_frame(clipd, t, None, 0.0); _, _, rL_ = pose_frame(clipd, t, None, L)
            print('DBG %s t=%.3f lean %.0f | L0 clear %.1f shift %.0f rL %.2f rR %.2f wc %.2f/%.2f seat %.0f | L clear %.1f shift %.0f seat %.0f' % (name, t, L,
                  r0_['clear'] * 1000, r0_['shift'] * 1000, r0_['handL'][2], r0_['handR'][2], r0_['handL'][1], r0_['handR'][1], r0_['seat'][0] * 1000,
                  rL_['clear'] * 1000, rL_['shift'] * 1000, rL_['seat'][0] * 1000))
    n_ = len(need); loop = name not in ONCE and n_ > 2
    def at(i): return need[i % (n_ - 1)] if loop else need[min(max(i, 0), n_ - 1)]
    R_ = prm.get('lean_win', 4)
    mx = [max(max(at(i + k), 0) for k in range(-R_, R_ + 1)) + min(min(at(i + k), 0) for k in range(-R_, R_ + 1)) for i in range(n_)]
    def at2(i): return mx[i % (n_ - 1)] if loop else mx[min(max(i, 0), n_ - 1)]
    leans = [sum(at2(i + k) for k in range(-R_, R_ + 1)) / (2 * R_ + 1) for i in range(n_)]
    if loop: leans[-1] = leans[0]
    for t, lean in zip(times, leans):
        locR, hipsT, res = pose_frame(clipd, t, None, lean)
        for n, p in BONE_CH:
            if p == 'translation': keys[f'{n}|{p}'].append([hipsT.x, hipsT.y, hipsT.z])
            else:
                q = locR[n]; keys[f'{n}|{p}'].append([q.x, q.y, q.z, q.w])
        for k, v in res.items():
            if k == 'clear':
                w = worst.setdefault('clear', {'min_mm': 999.0}); w['min_mm'] = min(w['min_mm'], v * 1000); continue
            if k == 'shift':
                w = worst.setdefault('shift', {'max_mm': 0.0}); w['max_mm'] = max(w['max_mm'], v * 1000); continue
            d, wc, r, dh, hr_ = v
            w = worst.setdefault(k, {'contact_max': 0.0, 'reach_max': 0.0, 'hare_contact_max': 0.0, 'hare_reach_max': 0.0})
            w['hare_reach_max'] = max(w['hare_reach_max'], hr_)
            if wc > 0.999:
                w['contact_max'] = max(w['contact_max'], d); w['hare_contact_max'] = max(w['hare_contact_max'], dh)
            if k == 'seat':
                w['contact_max'] = max(w['contact_max'], d); w['hare_contact_max'] = max(w['hare_contact_max'], dh)
            w['reach_max'] = max(w['reach_max'], r)
    for key, vals in keys.items():   # quaternion sign continuity
        if key.endswith('rotation'):
            prev = vals[0]
            for v in vals:
                if sum(x * y for x, y in zip(v, prev)) < 0:
                    for j in range(4): v[j] = -v[j]
                prev = v
    out['clips'][name] = {'times': times, 'keys': keys}
    summary[name] = {k: {kk: round(vv * (1000 if 'contact' in kk else 1), 1 if ('contact' in kk or 'mm' in kk) else 3) for kk, vv in w.items()} for k, w in worst.items()}
    summary[name]['lean_max'] = round(max(leans, key=abs), 1)
    print('FIT', name, json.dumps(summary[name]))
out['layout'] = BONE_CH
out['summary'] = summary
json.dump(out, open(OUT, 'w'))
print('FIT_DONE')
