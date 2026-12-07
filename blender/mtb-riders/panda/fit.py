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
# Penny's saddle can sit lower on its seat post (saddle geometry only, build_glb.mjs moves it): saddle_drop along the seat tube
SDROP = prm.get('saddle_drop', 0.0)
SADDLE_P = SADDLE - Vector((0, 0.912, 0.41)).normalized() * SDROP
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
SURF_HAND = prm.get('surf_hand', 0); SURF_SEAT = prm.get('surf_seat', 0)
GRIP_H = dict(GRIP_L)                                         # hare's grips (its own bars)
GRIP_L = {k: v - AXIS * BAR_DROP for k, v in GRIP_L.items()}  # Penny's grips
PED_L = {k: bike_to_node(k, v) for k, v in PED_TOP.items()}
PED_SGN = {k: (1.0 if P_[k]["meshCentre"][0] > 0 else -1.0) for k in ("pedal_L", "pedal_R")}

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
# skinned surfaces (surf.py): Penny's body from the rig's data folder, hare's from its file; the bikes' parts (Penny's with the lower bars)
sys.path.insert(0, HERE)
import surf
PB = surf.Body.from_data(os.path.dirname(os.path.abspath(RIG)), rig)
GB = surf.BikeGeo(g, pts, prm.get('bar_drop', 0.0), prm.get('saddle_drop', 0.0))
HB = surf.Body.from_gltf(g); GH = surf.BikeGeo(g, pts, 0.0)
HS = g.j['nodes'][g.node('mtb_bike')].get('scale', [1])[0]
# fist centre (every vertex whose main bone is the hand or a finger) in the hand's bind frame
CEN_LOC = {}
for s_ in ('Left', 'Right'):
    c_ = PB.Vh[PB.r_hand[s_], :3].mean(0); CEN_LOC[s_] = BIND[P + s_ + 'Hand'].inverted() @ Vector(c_)
def np_w(W): return {n: surf.np4(W[n]) for n in PB.joints}
CRANK_L = GB.local['crank']
_fl = GB.local['frame']; _lo, _hi = GB.saddle_lo, GB.saddle_hi
FRAME_NS = _fl[~((_fl[:, 0] > _lo[0] - 0.01) & (_fl[:, 0] < _hi[0] + 0.01) & (_fl[:, 2] > _lo[2] - 0.01) & (_fl[:, 2] < _hi[2] + 0.01) & (_fl[:, 1] > _lo[1] - 0.03))]
PB.r_shin = np.array([t_.startswith(('LeftLeg', 'RightLeg')) for t_ in PB.top])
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

THROW = {}      # refine.py: {'clipd': <the clip's channels>, 'k': 0.85, 'q0': mtb_bike rotation (glTF x,y,z,w) at the first key}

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
    if THROW.get('clipd') is not None and THROW['clipd'] is clipd and THROW.get('k', 1.0) != 1.0:
        # the brief's last resort (trick_tabletop): the bike's throw under the rider cut to k of hare's, about its first key
        q_ = Q(THROW['q0']).slerp(Q(br), THROW['k']); br = [q_.x, q_.y, q_.z, q_.w]
    bike = trick @ trs_matrix(list(BIKE_T), br, [S, S, S])
    out = {'trick': trick, 'Armature': arm, 'mtb_bike': bike}
    cache = {}
    hb = world(g, clipd, g.node('mtb_bike'), t, cache).inverted()
    for n in ('fork_bars', 'crank', 'pedal_L', 'pedal_R', 'wheel_front', 'wheel_rear', 'frame'):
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

def foot_targets(W, M, bike, htoe, hped, hw, wcf=None):
    out = {}
    for s, pk in (('Left', prm['pedal_of']['Left']), ('Right', prm['pedal_of']['Right'])):
        df = (htoe[s] - hped[pk]).length
        wc = smooth(df, prm['foot_on'][0], prm['foot_on'][1]) if wcf is None else wcf[s]
        pw = M[pk] @ PED_L[pk]; up = (M[pk].to_3x3() @ Vector((0, 1, 0))).normalized()
        Rf = W[P + s + 'Foot'].to_quaternion()
        n_now = Rf @ SOLE_N[s]                      # sole flat on the pedal (blended by contact)
        Rf2 = Rf.slerp(n_now.rotation_difference(up) @ Rf, wc)
        contact = pw + up * SOLE_H + (bike.to_3x3().normalized() @ Vector(prm.get('toe_off', (0, 0, 0))))
        free = W[P + s + 'UpLeg'].translation + (htoe[s] - hw(P + s + 'UpLeg').translation) * K_LEG
        toe_t = contact * wc + free * (1 - wc)
        if prm.get('foot_lift', 0): toe_t = toe_t + up * (prm['foot_lift'] * 4 * wc * (1 - wc))   # a foot steps off / onto its pedal from above
        out[s] = (toe_t - Rf2 @ TOE_LOC[s], wc, Rf2, pw, df)
    return out

def pose_frame(clipd, t, stats, lean=0.0, dz=0.0, dx=0.0, hp=0.0, fc=False, dl=0.0, ks=0.0, wch=None, wcf=None, lite=False, hu=None, hcorr=None, hint_ov=None):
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
    hips_w = bike @ (SADDLE_P + rel_p)
    if dz: hips_w = hips_w + (bike.to_3x3() @ Vector((0, 1, 0))).normalized() * dz      # seat height solved on the surface (seat_solve)
    if dx: hips_w = hips_w + (bike.to_3x3() @ Vector((0, 0, -1))).normalized() * dx     # + toward the bars, - back along the saddle
    if dl: hips_w = hips_w + (bike.to_3x3() @ Vector((1, 0, 0))).normalized() * dl      # sideways (bike-local x), off-seat frames only
    # spine pitch tweak (constant per rider, about the bike's lateral axis = armature-space Z)
    hipsT = armW.inverted() @ hips_w
    # legs too short for the pedals there (hare's hips far off the saddle, e.g. tabletop): bring the hips toward the pedals
    for _ in range(3):
        W = fk(armW, locR, hipsT); FT = foot_targets(W, M, bike, htoe, hped, hw, wcf); shift = Vector()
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
    if hp:      # head tipped back (neck + head, half each) where leaning back alone would take the grips out of reach
        axw = armW.to_quaternion() @ Vector((0, 0, 1))
        for bn in ('Neck', 'Head'):
            W0 = fk(armW, locR, hipsT)
            set_world_rot(W0, locR, P + bn, Quaternion(axw, math.radians(hp * 0.5)) @ W0[P + bn].to_quaternion())
    def hand_targets(W):
        out = {}
        for s in ('Left', 'Right'):
            gk = min('LR', key=lambda k: (hpal[s] - hgrip[k]).length)   # the grip hare's hand is nearer to (the 360 swaps them round)
            dh = (hpal[s] - hgrip[gk]).length
            wc = smooth(dh, prm['hand_on'][0], prm['hand_on'][1]) if wch is None else wch[s]
            gw = M['fork_bars'] @ (GRIP_L[gk] + Vector(GB.grip[gk][1]) * prm.get('fist_out', 0.0))   # fist a little out along the grip (thumb off the lever)
            # offset: hare's palm-grip direction in fork_bars space, set to palm_off metres
            offd = (hfork.inverted().to_3x3() @ (hpal[s] - hgrip[gk]))
            offd = (M['fork_bars'].to_3x3() @ offd).normalized() * prm['palm_off']
            contact = gw + offd
            free = W[P + s + 'Arm'].translation + (hpal[s] - hw(P + s + 'Arm').translation) * K_ARM
            if hu: free = free + (bike.to_3x3() @ Vector((0, 1, 0))).normalized() * hu[s]   # a free hand lifted off the bars (refine)
            Rh = W[P + s + 'Hand'].to_quaternion()
            if SURF_HAND:       # contact: the fist centre on the grip centre; free: hare's palm path (joint palm point)
                wt = (gw - Rh @ CEN_LOC[s]) * wc + (free - Rh @ PALM_LOC[s]) * (1 - wc)
                if prm.get('grab_lift', 0):    # a grab / release goes over the grip, not through it: a bump up, 0 at both ends of the blend
                    gl = prm['grab_lift']; gl = Vector(gl) if isinstance(gl, (list, tuple)) else Vector((0, gl, 0))     # bike-local offset (m)
                    wt = wt + (bike.to_3x3().normalized() @ gl) * (4 * wc * (1 - wc))
            else:
                palm_t = contact * wc + free * (1 - wc); wt = palm_t - Rh @ PALM_LOC[s]
            out[s] = (wt, wc, Rh, gw, dh)
        return out
    # arms too short for the grips there (hare at full stretch with a twisted torso, e.g. 360): bring the body toward the bars
    tot = Vector(); MAXS = prm.get('arm_shift_max', 0.10)
    for _ in range(5):
        W = fk(armW, locR, hipsT); HT = hand_targets(W); shift = Vector()
        for s_ in ('Left', 'Right'):
            wt, wc = HT[s_][0], HT[s_][1]
            d = wt - W[P + s_ + 'Arm'].translation; ex = d.length - ARM_LEN * prm.get('arm_cap', 0.97)
            if ex > 0 and wc > prm.get('arm_shift_wc', 0.0): shift = shift + d.normalized() * ex * wc * 0.55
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
    res['shift'] = tot.length; res['shiftv'] = list(bike.to_3x3().normalized().inverted() @ tot)   # bike space (refine.py's pre-pass)
    # --- hands
    HT = hand_targets(W)
    for s in ('Left', 'Right'):
        wrist_t, wc, Rh, gw, dh = HT[s]
        Ffk = W[P + s + 'ForeArm'].to_quaternion()      # the forearm as hare's local rotations put it (its roll matches the hand's)
        hint = W[P + s + 'ForeArm'].translation - (W[P + s + 'Arm'].translation + W[P + s + 'Hand'].translation) * 0.5
        # a steady elbow direction (out to the side and back, in the armature's frame: +X forward, -Z the rider's left) so a
        # nearly straight arm cannot flip its bend plane from one frame to the next; hare's own bend plane counts in proportion
        # to how bent hare's arm is (a straight arm has no bend plane: that is where the flips came from)
        A3 = armW.to_3x3().normalized(); outw = A3 @ Vector((0, 0, -1 if s == 'Left' else 1)); back = A3 @ Vector((-1, 0, 0))
        hk = min(1.0, hint.length / (prm.get('hint_bend', 0.15) * ARM_LEN)) if prm.get('hint_bend', 0) else 1.0
        hint = (hint.normalized() * hk if hint.length > 1e-6 else Vector()) + (outw * 0.7 + back * 0.5) * prm.get('elbow_bias', 0.6)
        B3 = bike.to_3x3().normalized()
        uu = (wrist_t - W[P + s + 'Arm'].translation).normalized(); hn = hint - hint.dot(uu) * uu
        res['hn' + s[0]] = list(B3.inverted() @ (hn.normalized() if hn.length > 1e-6 else hn))   # the elbow's pole, bike space (refine.py eases it)
        if hint_ov is not None and hint_ov.get(s) is not None: hint = B3 @ Vector(hint_ov[s])
        tgt = wrist_t
        if prm.get('fk_free', 0) and wc < 0.999:     # hare's own arm (forward kinematics) for a free hand, lifted by hu; kept to blend below
            fkA = locR[P + s + 'Arm'].copy(); fkF = locR[P + s + 'ForeArm'].copy()
            if hu and hu.get(s):
                sh_ = W[P + s + 'Arm'].translation; hd_ = W[P + s + 'Hand'].translation; upb_ = (B3 @ Vector((0, 1, 0))).normalized()
                ax_ = (hd_ - sh_).cross(upb_)
                if ax_.length > 1e-6:
                    q_ = Quaternion(ax_.normalized(), hu[s] / max((hd_ - sh_).length, 1e-3))
                    fkA = (W[PARENT[P + s + 'Arm']].to_quaternion().inverted() @ (q_ @ W[P + s + 'Arm'].to_quaternion())).normalized()
            # the IK's bend plane: hare's own (as far as hare's arm is bent) on the free side of the blend, the steady one on the grip
            hf = W[P + s + 'ForeArm'].translation - (W[P + s + 'Arm'].translation + W[P + s + 'Hand'].translation) * 0.5
            kf = min(1.0, hf.length / (0.15 * ARM_LEN))
            if kf > 1e-3:
                hint = (hint.normalized() * wc + hf.normalized() * kf * (1 - wc)) if hint.length > 1e-6 else hf
        else:
            fkA = None
        if hcorr is not None: tgt = tgt + Rh @ Vector(hcorr[s])     # refine.py: the fist correction, eased over the frames (no per-frame loop)
        for it_ in range(4 if (SURF_HAND and wc > 0.01 and hcorr is None) else 1):
            used = tgt
            r = two_bone(armW, locR, hipsT, P + s + 'Arm', P + s + 'ForeArm', P + s + 'Hand', tgt, hint)
            W = fk(armW, locR, hipsT); set_world_rot(W, locR, P + s + 'Hand', Rh); W = fk(armW, locR, hipsT)
            if not (SURF_HAND and wc > 0.01 and hcorr is None): break
            if r >= 0.999: break          # out of reach: pushing the target further only skews the arm
            cen = Vector(PB.skin(np_w(W), PB.r_hand[s]).mean(0))
            err = (gw - cen) * wc        # what the blend wants of the fist centre, minus where the skin puts it
            if err.length < 0.0007: break
            tgt = tgt + err
        res['hc' + s[0]] = list(Rh.inverted() @ (used - wrist_t))
        if prm.get('hinge_roll'):     # the upper arm's roll from the elbow's hinge (the pole), not inherited from hare's arm: when
            # hare's shoulder sweeps past its grip (tabletop) hare's own upper-arm roll turns ~110 deg in one frame, and the IK's
            # shortest swing on top of it carried that roll into a still arm. Arm-local hinge axis h0 (bent: hinge = pole x reach)
            h0 = Vector(prm['hinge_roll'][s]).normalized()
            sh_ = W[P + s + 'Arm'].translation; el_ = W[P + s + 'ForeArm'].translation; hd_ = W[P + s + 'Hand'].translation
            u_ = (el_ - sh_).normalized(); n_ = hint.cross(hd_ - sh_)
            n_ = n_ - n_.dot(u_) * u_
            if n_.length > 1e-6 and hint.length > 1e-6:
                n_.normalize(); yl = Vector((0, 1, 0)); hl = (h0 - h0.dot(yl) * yl).normalized()
                Mw = Matrix((u_, n_, u_.cross(n_))).transposed(); Ml = Matrix((yl, hl, yl.cross(hl))).transposed()
                qa_ = (Mw @ Ml.transposed()).to_quaternion()
                qf_ = W[P + s + 'ForeArm'].to_quaternion()
                set_world_rot(W, locR, P + s + 'Arm', qa_); W = fk(armW, locR, hipsT)
                set_world_rot(W, locR, P + s + 'ForeArm', qf_); W = fk(armW, locR, hipsT)
                set_world_rot(W, locR, P + s + 'Hand', Rh); W = fk(armW, locR, hipsT)
        if prm.get('fa_twist', 0):    # the IK swings the forearm the shortest way, which drags its roll around: give it hare's roll back
            Fq = W[P + s + 'ForeArm'].to_quaternion(); axf = (Fq @ Vector((0, 1, 0))).normalized()
            dq = Ffk @ Fq.inverted(); v_ = Vector((dq.x, dq.y, dq.z)); pr_ = axf * v_.dot(axf)
            tq = Quaternion((dq.w, pr_.x, pr_.y, pr_.z))
            if tq.magnitude > 1e-6:
                set_world_rot(W, locR, P + s + 'ForeArm', tq.normalized() @ Fq)
                W = fk(armW, locR, hipsT); set_world_rot(W, locR, P + s + 'Hand', Rh); W = fk(armW, locR, hipsT)
        if fkA is not None:      # contact weight wc: 1 = the IK on the grip, 0 = hare's arm as it is (its speed, its bend plane)
            locR[P + s + 'Arm'] = fkA.slerp(locR[P + s + 'Arm'], wc); locR[P + s + 'ForeArm'] = fkF.slerp(locR[P + s + 'ForeArm'], wc)
            W = fk(armW, locR, hipsT); set_world_rot(W, locR, P + s + 'Hand', Rh); W = fk(armW, locR, hipsT)
        if SURF_HAND and wc > 0.999:
            Wf = surf.np4(M['fork_bars']); cen = PB.skin(np_w(W), PB.r_hand[s])
            res['palm' + s[0]] = min(surf.palm_metric(GB, cen, Wf, k)[0] for k in 'LR')
        palm = (W[P + s + 'Hand'].translation + W[P + s + 'HandMiddle1'].translation) * 0.5
        hr_ = (hw(P + s + 'Hand').translation - hw(P + s + 'Arm').translation).length / H_ARM
        res['hand' + s[0]] = ((palm - gw).length, wc, r, dh, hr_)
    # --- feet
    FT = foot_targets(W, M, bike, htoe, hped, hw, wcf)
    for s in ('Left', 'Right'):
        ank_t, wc, Rf2, pw, df = FT[s]
        hint = W[P + s + 'Leg'].translation - (W[P + s + 'UpLeg'].translation + W[P + s + 'Foot'].translation) * 0.5
        ks_ = ks if not isinstance(ks, (tuple, list)) else ks[0 if s == 'Left' else 1]
        if ks_:   # knee splay: swing the knee away from the bike's middle plane (off-seat frames where a thigh crosses the frame)
            latw = (bike.to_3x3() @ Vector((1, 0, 0))).normalized(); kx = (bike.inverted() @ W[P + s + 'Leg'].translation).x
            hint = (hint.normalized() if hint.length > 1e-6 else Vector()) + latw * (ks_ * PED_SGN[prm['pedal_of'][s]])   # each knee to its own side
            if wc < 0.5: ank_t = ank_t + latw * (ks_ * PED_SGN[prm['pedal_of'][s]] * 0.02)   # a free foot (off its pedal) goes 2 cm per step wider too
        r = two_bone(armW, locR, hipsT, P + s + 'UpLeg', P + s + 'Leg', P + s + 'Foot', ank_t, hint)
        W = fk(armW, locR, hipsT); set_world_rot(W, locR, P + s + 'Foot', Rf2); W = fk(armW, locR, hipsT)
        if fc and wc > 0.5:     # the crank arm inside the shoe (a turned-in foot in the sideways tricks): slide the foot out along the axle
            pk = prm['pedal_of'][s]; cw = surf.tf(surf.np4(M['crank']), CRANK_L)
            for _ in range(2):
                Wall_ = PB.skin(np_w(W)); d_, _ = surf.bike_in_body(PB, surf.body_tree(PB, Wall_), cw, PB.r_foot[s], Wall_[PB.r_foot[s]].min(0) - 0.01, Wall_[PB.r_foot[s]].max(0) + 0.01)
                res['crank' + s[0]] = d_
                if d_ <= prm.get('crank_mm', 5) / 1000: break
                outw = (M[pk].to_3x3() @ Vector((PED_SGN[pk], 0, 0))).normalized()
                ank_t = ank_t + outw * (d_ + 0.003)
                two_bone(armW, locR, hipsT, P + s + 'UpLeg', P + s + 'Leg', P + s + 'Foot', ank_t, hint)
                W = fk(armW, locR, hipsT); set_world_rot(W, locR, P + s + 'Foot', Rf2); W = fk(armW, locR, hipsT)
            res['crank' + s[0]] = d_ if d_ <= prm.get('crank_mm', 5) / 1000 else surf.bike_in_body(PB, surf.body_tree(PB, PB.skin(np_w(W))), cw, PB.r_foot[s])[0]
        hr_ = (hw(P + s + 'Foot').translation - hw(P + s + 'UpLeg').translation).length / H_LEG
        res['foot' + s[0]] = ((W[P + s + 'ToeBase'].translation - pw).length, wc, r, df, hr_)
    res['seat'] = ((W[P + 'Hips'].translation - bike @ SADDLE_P).length, 0, 0, (hhips - hbike @ SADDLE).length, 0)
    if not lite and (stats is not None or SURF_SEAT):
        Wv_ = PB.skin(np_w(W), PB.r_seat); bw_ = surf.np4(bike)
        res['seat_c'] = surf.seat_metric(PB, GB, Wv_, bw_, S)[0]
        L_ = surf.tf(np.linalg.inv(bw_), Wv_); lo_, hi_ = GB.saddle_lo, GB.saddle_hi
        sad_ = (L_[:, 0] > lo_[0] - 0.01) & (L_[:, 0] < hi_[0] + 0.01) & (L_[:, 2] > lo_[2] - 0.01) & (L_[:, 2] < hi_[2] + 0.01) & (L_[:, 1] > lo_[1] - 0.03)
        res['fclash'] = surf.part_depth(GB, 'frame', Wv_[~sad_], bw_, S, conf=True)[0]
        if fc:   # and the other way round: frame vertices (the saddle left out) inside the hips / thighs / shins
            Wall = PB.skin(np_w(W)); fw = surf.tf(bw_, FRAME_NS if fc != 2 else _fl)
            rg_ = PB.r_seat | PB.r_shin if fc != 2 else np.ones(len(PB.r_seat), bool)   # 2: off the seat, the saddle too and the whole body (as qa_ride.py)
            d_, _ = surf.bike_in_body(PB, surf.body_tree(PB, Wall), fw, rg_, Wall[rg_].min(0) - 0.01, Wall[rg_].max(0) + 0.01)
            res['fclash'] = max(res['fclash'], d_)
            if fc == 2:   # off the seat the legs swing wide: the wheels too, both ways
                trw_ = surf.body_tree(PB, Wall)
                for wn_ in ('wheel_rear', 'wheel_front'):
                    Mw_ = surf.np4(M[wn_])
                    d_ = surf.part_depth(GB, wn_, Wall, Mw_, S, conf=True)[0]
                    d2_, _ = surf.bike_in_body(PB, trw_, surf.tf(Mw_, GB.local[wn_]), np.ones(len(PB.r_seat), bool), Wall.min(0) - 0.01, Wall.max(0) + 0.01)
                    res['fclash'] = max(res['fclash'], d_, d2_)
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
out = {'scale': S, 'trick_y': TY, 'bike_t': list(BIKE_T), 'bar_drop': BAR_DROP, 'saddle_drop': SDROP, 'clips': {}}
summary = {}
ONLY = [c for c in os.environ.get('FIT_ONLY', '').split(',') if c]; DBG = bool(os.environ.get('FIT_DBG'))
def hare_seat(clipd, t):
    """hare's own surface seat clearance (m, None if no body over the saddle) and whether hare's Hips is on the seat (contact rule)"""
    cache = {}; hwm = lambda n: world(g, clipd, g.node(n), t, cache)
    Wv = HB.skin({n: surf.np4(hwm(n)) for n in HB.joints}, HB.r_seat)
    c, _ = surf.seat_metric(HB, GH, Wv, surf.np4(hwm('mtb_bike')), HS)
    return c, (hwm(P + 'Hips').translation - hwm('mtb_bike') @ SADDLE).length <= 0.115
C0 = prm.get('seat_c0', -0.002); HREF = prm.get('seat_href', -0.011)
def seat_target(hc, seated):
    # on the seat (hare's contact rule): the shorts rest on the saddle (C0); off it: rise as far as hare rises above its own resting
    # clearance (HREF, hare's value in stand / idle / nohander)
    if seated: return C0
    if hc is None: return None
    return C0 + max(0.0, hc - HREF)
def seat_solve(clipd, t, lean, tgt, dz, dx=0.0, hp=0.0):
    """hips offset along the bike's up axis (dz) that puts the body's surface clearance over the saddle at tgt: secant steps kept within
    +-dz_max, the best one kept (a stretched leg stops the hips rising: the clearance then stops following dz). Then, if the crotch /
    thighs are in the frame in front of the saddle (the top tube), the hips go back along the saddle (dx) and the height is solved again."""
    DZM = prm.get('dz_max', 0.08); DXM = prm.get('dx_max', 0.06); FCL = prm.get('fclash_mm', 4) / 1000
    def f(d, x):
        _, _, res = pose_frame(clipd, t, None, lean, d, x, hp, True); return res['seat_c'], res['fclash']
    def solve_z(dz, dx):
        dz = max(-DZM, min(DZM, dz)); c, fc = f(dz, dx)
        if c is None:
            c, fc = f(0.0, dx); dz = 0.0
            if c is None: return 0.0, None, fc
        best = (abs(c - tgt), dz, c, fc); slope = 1.0
        for _ in range(7):
            if best[0] < 0.0008: break
            d2 = max(-DZM, min(DZM, dz + (tgt - c) / slope))
            if abs(d2 - dz) < 1e-5: break
            c2, fc2 = f(d2, dx)
            if c2 is None: break
            if abs(d2 - dz) > 1e-6: slope = max(0.2, min(2.0, (c2 - c) / (d2 - dz)))
            dz, c, fc = d2, c2, fc2
            if abs(c - tgt) < best[0]: best = (abs(c - tgt), dz, c, fc)
        return best[1], best[2], best[3]
    dz, c, fc = solve_z(dz, dx)
    for _ in range(5):
        if fc <= FCL or dx <= -DXM + 1e-6: break
        dx = max(-DXM, dx - (fc - FCL * 0.5) * prm.get('dx_gain', 2.0))
        dz, c, fc = solve_z(dz, dx)
    return dz, c, dx
def fill(v, loop):
    """None -> linear between the nearest set values (held at the ends; wrapped when the clip loops)"""
    n = len(v); idx = [i for i in range(n) if v[i] is not None]
    if not idx: return [0.0] * n
    out = list(v)
    for i in range(n):
        if out[i] is not None: continue
        a = max([k for k in idx if k < i], default=None); b = min([k for k in idx if k > i], default=None)
        if a is None: out[i] = v[b]
        elif b is None: out[i] = v[a]
        else: u = (i - a) / (b - a); out[i] = v[a] * (1 - u) + v[b] * u
    return out
if os.environ.get('FIT_PROBE2'):
    cn, tt, dzp = os.environ['FIT_PROBE2'].split(','); tt = float(tt); dzp = float(dzp); cd = g.clip(cn)
    for Lp in range(-30, 45, 5):
        locR, hipsT, res = pose_frame(cd, tt, None, float(Lp), dzp)
        M_ = my_nodes(cd, tt); W_ = fk(M_['Armature'], locR, hipsT)
        worst = min(((S * float(np.sqrt(((BARV - np.array((M_['fork_bars'].inverted() @ (W_[b] @ c))[:])) ** 2).sum(1)).min()) - r, b) for b, c, r in SPH))
        print('PROBE2 lean %3d clear %6.1f (%s) handr %.2f %.2f wc %.2f %.2f palm %s %s' % (Lp, res['clear'] * 1000, worst[1][10:], res['handL'][2], res['handR'][2], res['handL'][1], res['handR'][1],
              round(res.get('palmL', -1) * 1000, 1), round(res.get('palmR', -1) * 1000, 1)))
    sys.exit(0)
if os.environ.get('FIT_PROBE3'):   # clip,t,lean,dz,dx,hp,dl: where the frame is inside the body (mode 2)
    a_ = os.environ['FIT_PROBE3'].split(','); cd = g.clip(a_[0]); tt, Lp, dzp, dxp, hpp, dlp = [float(x) for x in a_[1:]]
    locR, hipsT, res = pose_frame(cd, tt, None, Lp, dzp, dxp, hpp, 2, dlp)
    M_ = my_nodes(cd, tt); W_ = fk(M_['Armature'], locR, hipsT); Wall = PB.skin(np_w(W_)); tr_ = surf.body_tree(PB, Wall)
    bw_ = surf.np4(M_['mtb_bike']); fw = surf.tf(bw_, _fl)
    for k in range(4):
        m_, i_ = surf.bike_in_body(PB, tr_, fw, np.ones(len(PB.r_seat), bool))
        if i_ < 0: break
        loc, nor, idx, dist = tr_.find_nearest(Vector(fw[i_]), 0.08)
        print('PROBE3 depth %.1f bike-local %s bone %s' % (m_ * 1000, np.round(_fl[i_], 3), PB.top[PB.tris[idx][0]]))
        fw = np.delete(fw, np.where(np.linalg.norm(fw - fw[i_], axis=1) < 0.03)[0], 0); _fl_ = None
        globals()['_fl'] = np.delete(_fl, np.where(np.linalg.norm(surf.tf(bw_, _fl) - surf.tf(bw_, _fl)[i_], axis=1) < 0.03)[0], 0)
    hl = M_['mtb_bike'].inverted() @ W_[P + 'Hips'].translation
    print('PROBE3 hips bike-local', [round(x, 3) for x in hl], 'res fclash', res['fclash'], 'seat_c', res['seat_c'], 'foot r', res['footL'][2], res['footR'][2], 'wc', res['footL'][1], res['footR'][1])
    sys.exit(0)
if os.environ.get('FIT_PROBE'):
    cn, tt = os.environ['FIT_PROBE'].split(','); tt = float(tt); cd = g.clip(cn)
    print('PROBE hare', hare_seat(cd, tt))
    for dzp in (-0.05, 0.0, 0.05, 0.1, 0.2):
        locR, hipsT, res = pose_frame(cd, tt, None, 20.0, dzp)
        M_ = my_nodes(cd, tt); W_ = fk(M_['Armature'], locR, hipsT)
        Wv = PB.skin(np_w(W_), PB.r_seat); bl = surf.tf(np.linalg.inv(surf.np4(M_['mtb_bike'])), Wv)
        hl = M_['mtb_bike'].inverted() @ W_[P + 'Hips'].translation
        print('PROBE dz %.2f seat_c %s hips_bike %s footr %.3f %.3f' % (dzp, res['seat_c'], [round(x, 3) for x in hl], res['footL'][2], res['footR'][2]))
    sys.exit(0)
for a in g.j['animations']:
    name = a['name']
    if ONLY and name not in ONLY: continue
    clipd = g.clip(name)
    tin = max((a['samplers'][c['sampler']]['input'] for c in a['channels']), key=lambda k: g.j['accessors'][k]['count'])
    times = [float(x) for x in g.acc(tin)[:, 0]]
    keys = {f'{n}|{p}': [] for n, p in BONE_CH}
    worst = {}
    loop0 = name not in ONCE
    # pass 0: the seat height on the surface (hips moved along the bike's up axis until the body rests on the saddle)
    if SURF_SEAT:
        hs = [hare_seat(clipd, t) for t in times]; tg = [seat_target(*x) for x in hs]
        dzs = []; dxs = []; prev = 0.0; prevx = 0.0
        for t, tg_ in zip(times, tg):
            if tg_ is None: dzs.append(None); dxs.append(None); continue
            d_, _, x_ = seat_solve(clipd, t, 0.0, tg_, prev, 0.0); dzs.append(d_); dxs.append(x_); prev = d_
        dzs = fill(dzs, loop0); dxs = fill(dxs, loop0)
    else:
        tg = [None] * len(times); dzs = [0.0] * len(times); dxs = [0.0] * len(times)
    dls = [0.0] * len(times); kss = [0.0] * len(times)
    # pass 1: the least extra lean-back (deg) per frame that keeps head / chest clear of the bars; where that lean takes a held grip out
    # of the hand (fist centre more than palm_ok off the grip axis), the head also tips back (head_pitch steps) so less lean is needed;
    # ub: the most lean the held grips allow (the smoothing below may not go past it)
    need = []; needh = []; ub = []
    CL = prm.get('clear_mm', 10) / 1000; CAP = prm.get('reach_cap', 0.97); POK = prm.get('palm_ok', 6) / 1000
    HPS = prm.get('head_pitch', [0])
    def ev(L, hp=0.0):
        _, _, res = pose_frame(clipd, t, None, L, dz_t, dx_t, hp)
        reach = max(res['handL'][2] * (res['handL'][1] > 0.5), res['handR'][2] * (res['handR'][1] > 0.5))
        return res['clear'], reach, max(res.get('palmL', 0.0), res.get('palmR', 0.0)), ('palmL' in res or 'palmR' in res)
    def need_lean(hp):
        c0, r0, p0, held = ev(0.0, hp); L = 0.0
        if c0 < CL:
            bestL, bestc = 0.0, c0
            while L < prm.get('lean_max', 50):
                L += 1.0; c, r, p, _ = ev(L, hp)
                if c > bestc + 1e-4: bestL, bestc = L, c
                if c >= CL: break
                if c < bestc - 0.03: break
            if bestc < CL: L = bestL
        return L, held
    for t, dz_t, dx_t in zip(times, dzs, dxs):
        choice = None
        for hp in HPS:
            L, held = need_lean(hp)
            p = ev(L, hp)[2]
            if choice is None or p < choice[2] - 1e-4: choice = (L, hp, p)
            if not held or p <= POK: break
        L, hp, p = choice
        u = 999.0
        if held:
            u = L
            while u < prm.get('lean_max', 50) and ev(u + 1.0, hp)[2] <= max(POK, p): u += 1.0
        need.append(L); needh.append(hp); ub.append(u)
        if DBG: print('DBG %s t=%.3f need %.0f hp %.0f ub %.0f palm %.1f' % (name, t, L, hp, u, p * 1000))
    n_ = len(need); loop = name not in ONCE and n_ > 2
    def at(i): return need[i % (n_ - 1)] if loop else need[min(max(i, 0), n_ - 1)]
    R_ = prm.get('lean_win', 4)
    mx = [max(max(at(i + k), 0) for k in range(-R_, R_ + 1)) + min(min(at(i + k), 0) for k in range(-R_, R_ + 1)) for i in range(n_)]
    def at2(i): return mx[i % (n_ - 1)] if loop else mx[min(max(i, 0), n_ - 1)]
    leans = [sum(at2(i + k) for k in range(-R_, R_ + 1)) / (2 * R_ + 1) for i in range(n_)]
    if loop: leans[-1] = leans[0]
    leans = [max(nd, min(l_, u_)) for l_, nd, u_ in zip(leans, need, ub)]          # never past what a held grip allows
    def ath(i): return needh[i % (n_ - 1)] if loop else needh[min(max(i, 0), n_ - 1)]
    hmx = [max(ath(i + k) for k in range(-R_, R_ + 1)) for i in range(n_)]
    def ath2(i): return hmx[i % (n_ - 1)] if loop else hmx[min(max(i, 0), n_ - 1)]
    hps = [sum(ath2(i + k) for k in range(-R_, R_ + 1)) / (2 * R_ + 1) for i in range(n_)]
    if loop: hps[-1] = hps[0]
    # pass 2: the seat height again with the final lean, then a light smoothing (+-SW frames)
    if SURF_SEAT:
        d2 = []; x2 = []
        for t, lean, tg_, d0, x0, hp_ in zip(times, leans, tg, dzs, dxs, hps):
            if tg_ is None: d2.append(None); x2.append(None); continue
            r_ = seat_solve(clipd, t, lean, tg_, d0, 0.0, hp_); d2.append(r_[0]); x2.append(r_[2])
        free_ = [i for i, v in enumerate(d2) if v is None]
        d2 = fill(d2, loop); x2 = fill(x2, loop)
        FCL_ = prm.get('fclash_mm', 4) / 1000
        dls = [0.0] * n_; kss = [0.0] * n_
        def score_(r_):
            sc_ = max(r_['fclash'], r_.get('crankL', 0), r_.get('crankR', 0))
            pm_ = max(r_.get('palmL', 0), r_.get('palmR', 0))
            sk_ = -r_['seat_c'] if r_.get('seat_c') is not None else 0.0
            GC_ = prm.get('grid_clash_mm', 8) / 1000
            return max(sc_ - GC_, sk_ - 0.008, 0.002 - r_['clear'], pm_ - 0.008), (sc_ > GC_) or (pm_ > 0.008) or (sk_ > 0.008) or (r_['clear'] < 0.002)
        # legs out of the frame where hare is off its seat: the frames that need it (no seat target, or hare not seated and a clash left)
        # get ONE set of moves per run of such frames (hips sideways dl, higher up, without the back shift, knees swung out ks), the
        # cheapest that keeps every frame of the run clear, so the body moves smoothly; one frame on each side eases in and out
        need_ = []
        for i in range(n_):
            if i in free_: need_.append(i); continue
            if hare_seat(clipd, times[i])[1]: continue
            if score_(pose_frame(clipd, times[i], None, leans[i], d2[i], x2[i], hps[i], 2)[2])[1]: need_.append(i)
        runs_ = []
        for i in need_:
            if runs_ and i - runs_[-1][-1] <= 2: runs_[-1].extend(range(runs_[-1][-1] + 1, i + 1))
            else: runs_.append([i])
        combos_ = sorted(((abs(dl_) + up_ + ks_ * 0.01 + (0.03 if nx_ else 0.0), dl_, up_, ks_, nx_)
                          for dl_ in (0.0, -0.02, 0.02, -0.04, 0.04, -0.06, 0.06, -0.08, 0.08) for up_ in (0.0, 0.01, 0.02, 0.04)
                          for ks_ in (0.0, 0.5, 1.0, 2.0) for nx_ in (False, True)), key=lambda c: c[0])
        def run_eval(run, c, ord_, stop):
            worst = 0.0
            for i in ord_:
                dxo = 0.0 if c[4] else x2[i]
                r_ = pose_frame(clipd, times[i], None, leans[i], min(prm.get('dz_max', 0.08), d2[i] + c[2]), dxo, hps[i], 2, c[1], c[3])[2]
                m_, bad_ = score_(r_)
                worst = max(worst, m_ if bad_ else -1.0)
                if bad_ and stop is not None and m_ >= stop: return worst, i
            return worst, None
        VC_ = [(dl_, up_, ks_, nx_) for dl_ in (-0.08, -0.04, 0.0, 0.02, 0.04) for up_ in (0.0, 0.02, 0.04) for ks_ in (0.0, 1.0, 2.0) for nx_ in (False, True)]
        def vcost(c): return abs(c[0]) + c[1] + c[2] * 0.01 + (0.03 if c[3] else 0.0)
        DZM_ = prm.get('dz_max', 0.08); POP_ = prm.get('pop_m', 0.05)
        def veff(c, i): return (c[0], min(DZM_, d2[i] + c[1]), 0.0 if c[3] else x2[i])    # the hip moves a choice really makes on frame i
        def vtrans(a, ia, b, ib):
            ea, eb = veff(a, ia), veff(b, ib); d = sum(abs(p - q) for p, q in zip(ea, eb))
            return 2.0 * d + 0.01 * abs(a[2] - b[2]) + (3.0 if d > POP_ else 0.0)     # a pop (> 5 cm in one frame) costs more than a clash
        for run in runs_:
            # first the cheapest single set for the whole run; if none keeps every frame clear, a per-frame choice that pays for
            # every change between frames (Viterbi), so the hips only move as far and as fast as the clearance needs
            best = None; ord_ = list(run)
            for c in combos_:
                w_, fi = run_eval(run, c, ord_, best[0] if best else None)
                if fi is not None: ord_.remove(fi); ord_.insert(0, fi)
                if best is None or w_ < best[0]: best = (w_, c)
                if w_ < 0: break
            if best[0] < 0:
                c = best[1]; ch_ = {i: (c[1], c[2], c[3], c[4]) for i in run}
            else:
                cost_ = []
                for i in run:
                    row = []
                    for c in VC_:
                        r_ = pose_frame(clipd, times[i], None, leans[i], min(prm.get('dz_max', 0.08), d2[i] + c[1]), 0.0 if c[3] else x2[i], hps[i], 2, c[0], c[2])[2]
                        m_, bad_ = score_(r_)
                        row.append(vcost(c) + (1.0 + 100.0 * m_ if bad_ else 0.0))
                    cost_.append(row)
                for k, i in enumerate(run):    # a frame with no clear choice: try the hips higher still (as far as dz_max lets them)
                    if min(cost_[k]) < 1.0: continue
                    for c in [(dl_, up_, ks_, nx_) for dl_ in (-0.04, 0.0, 0.02, 0.04) for up_ in (0.06, 0.08) for ks_ in (0.0, 1.0, 2.0) for nx_ in (False, True)]:
                        r_ = pose_frame(clipd, times[i], None, leans[i], min(prm.get('dz_max', 0.08), d2[i] + c[1]), 0.0 if c[3] else x2[i], hps[i], 2, c[0], c[2])[2]
                        m_, bad_ = score_(r_)
                        if not bad_:
                            VC_.append(c)
                            for row in cost_: row.append(9.0)
                            cost_[k][-1] = vcost(c); break
                Z_ = (0.0, 0.0, 0.0, False); i0_, i1_ = run[0] - 1, run[-1] + 1     # the frames either side keep their moves
                acc = [[cost_[0][j] + (vtrans(Z_, i0_, c, run[0]) if i0_ >= 0 else 0.0) for j, c in enumerate(VC_)]]; bk = []
                for k in range(1, len(run)):
                    a_ = []; b_ = []
                    for j, c in enumerate(VC_):
                        m_ = min(range(len(VC_)), key=lambda q: acc[-1][q] + vtrans(VC_[q], run[k - 1], c, run[k]))
                        a_.append(acc[-1][m_] + vtrans(VC_[m_], run[k - 1], c, run[k]) + cost_[k][j]); b_.append(m_)
                    acc.append(a_); bk.append(b_)
                if i1_ < n_: acc[-1] = [v + vtrans(c, run[-1], Z_, i1_) for v, c in zip(acc[-1], VC_)]
                j = min(range(len(VC_)), key=lambda q: acc[-1][q]); path = [j]
                for b_ in reversed(bk): j = b_[j]; path.append(j)
                path.reverse(); ch_ = {i: VC_[j] for i, j in zip(run, path)}
                best = (max(cost_[k][path[k]] - vcost(VC_[path[k]]) for k in range(len(run))), None)
            for i in run:
                dl_, up_, ks_, nx_ = ch_[i]
                d2[i] = min(prm.get('dz_max', 0.08), d2[i] + up_); dls[i] = dl_; kss[i] = ks_
                if nx_: x2[i] = 0.0
                if os.environ.get('FIT_DBG2'): print('GRIDF %s t=%.3f dl %.0f up %.0f ks %.1f noback %s' % (name, times[i], dl_ * 1000, up_ * 1000, ks_, nx_))
            c = (0, ch_[run[0]][0], ch_[run[0]][1], ch_[run[0]][2], ch_[run[0]][3])
            for j, f_, e_ in ((run[0] - 1, 0.5, run[0]), (run[-1] + 1, 0.5, run[-1])):     # ease in / out if that frame stays clear
                if j < 0 or j >= n_ or j in need_ or hare_seat(clipd, times[j])[1]: continue    # never on a seated frame
                c = (0,) + ch_[e_]
                tr_ = (min(prm.get('dz_max', 0.08), d2[j] + c[2] * f_), (x2[j] * f_ if c[4] else x2[j]), c[1] * f_, c[3] * f_)
                if not score_(pose_frame(clipd, times[j], None, leans[j], tr_[0], tr_[1], hps[j], 2, tr_[2], tr_[3])[2])[1]:
                    d2[j], x2[j], dls[j], kss[j] = tr_
            if os.environ.get('FIT_DBG2'): print('GRID %s run t=%.3f..%.3f worst %.1f' % (name, times[run[0]], times[run[-1]], best[0] * 1000))
        SW = prm.get('seat_win', 1)
        def sm_(v):
            at3 = (lambda i: v[i % (n_ - 1)]) if loop else (lambda i: v[min(max(i, 0), n_ - 1)])
            o = [sum(at3(i + k) for k in range(-SW, SW + 1)) / (2 * SW + 1) for i in range(n_)]
            if loop: o[-1] = o[0]
            return o
        dzs = sm_(d2); dxs = sm_(x2); dls = sm_(dls); kss = sm_(kss)
        # despike: a frame whose hip moves stand out from both neighbours takes their average, if every check still passes there
        SPK = prm.get('spike_m', 0.02)
        for sweep in range(3):
            changed = 0
            for i in range(1, n_ - 1):
                av = [(v[i - 1] + v[i + 1]) * 0.5 for v in (dzs, dxs, dls, kss)]
                if max(abs(dzs[i] - av[0]), abs(dxs[i] - av[1]), abs(dls[i] - av[2])) < SPK: continue
                seated_ = hare_seat(clipd, times[i])[1]
                r_ = pose_frame(clipd, times[i], None, leans[i], av[0], av[1], hps[i], True if seated_ else 2, av[2], av[3])[2]
                if score_(r_)[1]: continue
                sc_ = r_.get('seat_c')
                if tg[i] is not None and (sc_ is None or (abs(sc_ - tg[i]) > 0.006 and not (seated_ and -0.008 <= sc_ <= 0.005))): continue
                dzs[i], dxs[i], dls[i], kss[i] = av; changed += 1
                if os.environ.get('FIT_DBG2'): print('DESPIKE %s t=%.3f' % (name, times[i]))
            if not changed: break
    for t, lean, dz_t, dx_t, hp_, dl_t, ks_t in zip(times, leans, dzs, dxs, hps, dls, kss):
        locR, hipsT, res = pose_frame(clipd, t, None, lean, dz_t, dx_t, hp_, True if hare_seat(clipd, t)[1] else 2, dl_t, ks_t)
        if os.environ.get('FIT_DBG2'):
            print('DBG2 %s t=%.3f hp %.0f dx %.0f lean %.0f dz %.1f tg %s seat_c %s | foot r %.3f %.3f | palm %s %s | hand r %.2f %.2f wc %.2f %.2f | clear %.1f' % (name, t, hp_, dx_t * 1000, lean, dz_t * 1000,
                  None if tg[times.index(t)] is None else round(tg[times.index(t)] * 1000, 1), None if res['seat_c'] is None else round(res['seat_c'] * 1000, 1),
                  res['footL'][2], res['footR'][2], round(res.get('palmL', -1) * 1000, 1), round(res.get('palmR', -1) * 1000, 1),
                  res['handL'][2], res['handR'][2], res['handL'][1], res['handR'][1], res['clear'] * 1000) + ' fc %.1f crank %.1f %.1f' % (res.get('fclash', 0) * 1000, res.get('crankL', 0) * 1000, res.get('crankR', 0) * 1000))
        for n, p in BONE_CH:
            if p == 'translation': keys[f'{n}|{p}'].append([hipsT.x, hipsT.y, hipsT.z])
            else:
                q = locR[n]; keys[f'{n}|{p}'].append([q.x, q.y, q.z, q.w])
        for k, v in res.items():
            if k == 'clear':
                w = worst.setdefault('clear', {'min_mm': 999.0}); w['min_mm'] = min(w['min_mm'], v * 1000); continue
            if k == 'seat_c':
                w = worst.setdefault('seat_c', {'min_mm': 999.0, 'max_mm': -999.0})
                if v is not None: w['min_mm'] = min(w['min_mm'], v * 1000); w['max_mm'] = max(w['max_mm'], v * 1000)
                continue
            if k in ('palmL', 'palmR'):
                w = worst.setdefault(k, {'max_mm': 0.0}); w['max_mm'] = max(w['max_mm'], v * 1000); continue
            if k in ('crankL', 'crankR'):
                w = worst.setdefault(k, {'max_mm': 0.0}); w['max_mm'] = max(w['max_mm'], v * 1000); continue
            if k == 'fclash':
                w = worst.setdefault('fclash', {'max_mm': 0.0}); w['max_mm'] = max(w['max_mm'], v * 1000); continue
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
    out['clips'][name] = {'times': times, 'keys': keys, 'prm': {'lean': list(leans), 'dz': list(dzs), 'dx': list(dxs), 'hp': list(hps), 'dl': list(dls), 'ks': list(kss)}}
    summary[name] = {k: {kk: round(vv * (1000 if 'contact' in kk else 1), 1 if ('contact' in kk or 'mm' in kk) else 3) for kk, vv in w.items()} for k, w in worst.items()}
    summary[name]['lean_max'] = round(max(leans, key=abs), 1); summary[name]['head_pitch_max'] = round(max(hps), 1)
    print('FIT', name, json.dumps(summary[name]))
out['layout'] = BONE_CH
out['summary'] = summary
json.dump(out, open(OUT, 'w'))
print('FIT_DONE')
