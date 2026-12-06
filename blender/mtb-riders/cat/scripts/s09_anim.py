# s09_anim.py: retarget hare's 20 clips onto the cat, IK hands / feet / pelvis to the bike, bake glTF local keys.
#   blender -b --factory-startup -P s09_anim.py -- <hare_dec.glb> <hare_points.json> <cat_rig.json> <cat_mesh.json> <params.json> <out.json>
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..', '..', '..', 'mtb-ready'))
import numpy as np
from ridelib import *
from mathutils import Matrix, Vector, Quaternion

hare_glb, pts_json, rig_json, mesh_json, par_json, out_json = sys.argv[sys.argv.index('--') + 1:][:6]
PAR = json.load(open(par_json))
s = PAR['bike_scale']
H = Ride(hare_glb, pts_json); H.attach()
C = Ride(hare_glb, pts_json)
hb = H.g.rest(H.g.node('mtb_bike'))
GROUND_Y = -0.28919378263362416
C.override['mtb_bike'] = {'t': [0, hb[0][1] + (-GROUND_Y) * (s - hb[2][0]), 0], 's': [s, s, s]}
C.attach()
rig = json.load(open(rig_json)); order = rig['order']
Lr = {j: (Vector(rig['local_rest'][j]['t']), Quaternion((rig['local_rest'][j]['r'][3], *rig['local_rest'][j]['r'][:3]))) for j in order}
from catlib import PARENT
cm = json.load(open(mesh_json))
CW0 = {j: Matrix(rig['world_rest'][j]) for j in order}
off_c, _ = sit_offset_w(np.array(cm['pos']), np.array(cm['joints']), np.array(cm['weights']), CW0['Hips'])
HW0 = H.worlds(None, 0)
hp, hj, hw = hare_mesh(H.g)
off_h, _ = sit_offset_w(hp, hj, hw, HW0[P + 'Hips'])
# saddle surface (bike-local) from the frame mesh
g = H.g; fn = [i for i, n in enumerate(g.j['nodes']) if n.get('mesh') is not None and g.parent.get(i) == g.node('frame')][0]
nd = g.j['nodes'][fn]; q = g.acc(g.j['meshes'][nd['mesh']]['primitives'][0]['attributes']['POSITION'])
fv = np.array(nd.get('translation', [0, 0, 0])) + np.array(nd.get('scale', [1, 1, 1])) * q
cz = H.pts['crankAxle'][2]; ymax = fv[fv[:, 2] > cz - 0.02, 1].max()
SAD = fv[(fv[:, 2] > cz - 0.02) & (fv[:, 1] > ymax - 0.06)]
from mathutils.bvhtree import BVHTree
_fi = g.acc(g.j['meshes'][nd['mesh']]['primitives'][0]['indices']).astype(int).reshape(-1, 3)
_SB = BVHTree.FromPolygons([Vector(v) for v in fv], [tuple(t) for t in _fi])
SZ0, SZ1 = float(SAD[:, 2].min()), float(SAD[:, 2].max())
def surface(x, z):
    """top of the saddle (bike-local y) under (x, z), by a ray down onto the frame mesh; clamped to the saddle's length."""
    z = min(max(z, SZ0 + 0.005), SZ1 - 0.005)
    hit = _SB.ray_cast(Vector((x, ymax + 0.05, z)), Vector((0, -1, 0)), 0.12)
    return float(hit[0].y) if hit[0] is not None else float(ymax)

SX0, SX1 = float(SAD[:, 0].min()), float(SAD[:, 0].max())
def surface_hit(x, z):
    """saddle top under (x, z) or None when (x, z) is off the saddle."""
    if not (SZ0 < z < SZ1 and SX0 < x < SX1): return None
    hit = _SB.ray_cast(Vector((x, ymax + 0.05, z)), Vector((0, -1, 0)), 0.12)
    return float(hit[0].y) if hit[0] is not None else None
_cp = np.array(cm['pos']); _cj = np.array(cm['joints']).astype(int); _cw = np.array(cm['weights'])
_dom = _cj[np.arange(len(_cj)), np.argmax(_cw, axis=1)]
_hz = np.array(CW0[order[0]].translation)
# pelvis + thigh skin below the hip joints (what can touch the saddle)
SEAT_V = np.where(np.isin(_dom, [order.index(j) for j in ('Hips', 'LeftUpLeg', 'RightUpLeg')]) & (_cp[:, 1] < _hz[1] + 0.02))[0]
IBM = {j: CW0[j].inverted() for j in order}

ANIM = ['Hips', 'LeftUpLeg', 'LeftLeg', 'LeftFoot', 'RightUpLeg', 'RightLeg', 'RightFoot', 'Spine', 'Spine1', 'Spine2',
        'LeftArm', 'LeftForeArm', 'LeftHand', 'Neck', 'Head', 'RightArm', 'RightForeArm', 'RightHand']
legH = (HW0[P + 'LeftUpLeg'].translation - HW0[P + 'LeftLeg'].translation).length + (HW0[P + 'LeftLeg'].translation - HW0[P + 'LeftFoot'].translation).length
armH = (HW0[P + 'LeftArm'].translation - HW0[P + 'LeftForeArm'].translation).length + (HW0[P + 'LeftForeArm'].translation - HW0[P + 'LeftHand'].translation).length
legC = Lr['LeftLeg'][0].length + Lr['LeftFoot'][0].length
armC = Lr['LeftForeArm'][0].length + Lr['LeftHand'][0].length
kL, kA = legC / legH, armC / armH
def sstep(x, a, b):
    u = min(max((x - a) / (b - a), 0.0), 1.0); return u * u * (3 - 2 * u)


class Pose:
    def __init__(self, W_arm):
        self.R = {}; self.T = {}; self.Warm = W_arm

    def fk(self, j, rotW=None, posW=None):
        p = PARENT[j]
        if p is None: PR = self.Warm.to_quaternion(); PT = self.Warm
        else: PR = self.R[p]; PT = Matrix.Translation(self.T[p]) @ PR.to_matrix().to_4x4()
        self.R[j] = rotW if rotW is not None else PR @ Lr[j][1]
        self.T[j] = posW if posW is not None else PT @ Lr[j][0]

    def rebuild_below(self, j, keep):
        """recompute children positions (and non-animated rotations) below j after j changed."""
        for c in order:
            if c == j: continue
            a = PARENT[c]; chain = []
            while a is not None and a != j: a = PARENT[a]
            if a == j:
                rot = self.R[c] if c in keep else None
                self.fk(c, rot)

    def W(self, j): return Matrix.Translation(self.T[j]) @ self.R[j].to_matrix().to_4x4()


SUB = {}
def subtree(j):
    if j not in SUB:
        out = [j]
        for c in order:
            a = PARENT[c]
            while a is not None and a != j: a = PARENT[a]
            if a == j and c != j: out.append(c)
        SUB[j] = out
    return SUB[j]


def rot_subtree(Pz, root, q):
    pv = Pz.T[root].copy()
    for c in subtree(root):
        Pz.R[c] = q @ Pz.R[c]; Pz.T[c] = pv + q @ (Pz.T[c] - pv)


def two_bone(Pz, up, lo, end, target_end, hint, reach=0.9995):
    S = Pz.T[up]; a = Lr[lo][0].length; b = Lr[end][0].length
    d = (target_end - S).length; dd = min(max(d, abs(a - b) + 1e-4), (a + b) * reach)
    u = (target_end - S).normalized()
    x = (a * a - b * b + dd * dd) / (2 * dd); hh = math.sqrt(max(a * a - x * x, 0.0))
    n = hint - hint.dot(u) * u
    if n.length < 1e-6: n = Vector((0, 0, 1)) - u.z * u
    n.normalize()
    E = S + u * x + n * hh
    q1 = (Pz.T[lo] - S).rotation_difference(E - S)
    Pz.R[up] = q1 @ Pz.R[up]; Pz.T[lo] = E.copy()
    Pz.R[lo] = q1 @ Pz.R[lo]
    if PAR.get('hinge_twist') is not None:
        # elbow / knee as a hinge: no twist of its own (hare's forearm / shin roll made the skin spin), just the swing
        # from the parent's rest-relative frame to the solved direction; part of the hand / foot roll goes back on it
        Pz.R[lo] = Pz.R[up] @ Lr[lo][1]
    cur = Pz.R[lo] @ Lr[end][0]
    q2 = cur.rotation_difference(target_end - E)
    Pz.R[lo] = q2 @ Pz.R[lo]
    Pz.T[end] = E + Pz.R[lo] @ Lr[end][0]
    return d / (a + b), (Pz.T[end] - target_end).length


UPPER = ('Spine', 'Spine1', 'Spine2', 'Neck', 'Head', 'LeftShoulder', 'RightShoulder')
def smooth_upper(clip, t, r, WH):
    f = int(round(t * 30)); n = int(round(H.dur[clip] * 30)); w = [math.comb(2 * r, k) for k in range(2 * r + 1)]
    acc = {j: None for j in UPPER}
    for k in range(-r, r + 1):
        fk = min(max(f + k, 0), n)
        if (clip, fk) not in HWC:
            if len(HWC) > 400: HWC.clear()
            HWC[(clip, fk)] = H.worlds(clip, fk / 30.0)
        Wk = HWC[(clip, fk)]; bi = Wk['mtb_bike'].to_quaternion().inverted()
        for j in UPPER:
            q = bi @ Wk[P + j].to_quaternion(); v = np.array([q.w, q.x, q.y, q.z]) * w[k + r]
            if acc[j] is not None and np.dot(acc[j], v) < 0: v = -v
            acc[j] = v if acc[j] is None else acc[j] + v
    bq = WH['mtb_bike'].to_quaternion(); out = {}
    for j in UPPER:
        a = acc[j] / np.linalg.norm(acc[j]); out[j] = bq @ Quaternion((a[0], a[1], a[2], a[3]))
    return out


HWC = {}
def hare_hint(clip, t, a, b, Bc):
    """hare's knee / elbow offset from its hip / shoulder in the bike frame, averaged over +-hint_win frames (so a quick
    hare move can't swing the cat's bent knee / elbow plane in one frame), put in the cat's bike frame at t."""
    W_ = int(PAR.get('hint_win', 0)); f = int(round(t * 30)); n = int(round(H.dur[clip] * 30)); acc = Vector()
    for k in range(-W_, W_ + 1):
        fk = min(max(f + k, 0), n)
        if (clip, fk) not in HWC:
            if len(HWC) > 400: HWC.clear()
            HWC[(clip, fk)] = H.worlds(clip, fk / 30.0)
        Wk = HWC[(clip, fk)]
        acc += (Wk['mtb_bike'].to_quaternion().inverted() @ (Wk[P + b].translation - Wk[P + a].translation)).normalized()
    return Bc.to_quaternion() @ acc.normalized()


# --- surface measures (surf.py): the cat's skinned mesh against the bike, per frame
from surf import Body, Bike, Meter, xf
BODY = Body(cm['pos'], cm['joints'], cm['weights'], cm['idx'], order, world_rest=rig['world_rest'])
BIKE = Bike(C.g, C.pts); MT = Meter(BODY, BIKE); MT.setup_frame(C.worlds(None, 0))
PALM = {}
for _sd in ('Left', 'Right'):
    _m = (BODY.cls == 'hand') & (BODY.side == _sd[0])
    PALM[_sd] = CW0[_sd + 'Hand'].inverted() @ Vector(BODY.p[_m, :3].mean(axis=0))   # hand-skin centroid, Hand frame


REF = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), PAR['contact_ref']))) if PAR.get('contact_ref') else None


def palm_off(side):
    return PALM[side] if PAR.get('palm_mesh') else Lr[side + 'HandMiddle1'][0] * 0.5


def grip_w(WC, grip):
    """grip target: the grip rubber's centre (PCA of the fork_bars mesh) with palm_mesh, else measure.mjs' point."""
    if not PAR.get('palm_mesh'): return C.point(WC, grip)
    Bn, Bi, s_ = BIKE.frame_of(WC); return Bn @ Vector(MT.grip[grip[-1]][0])


CMIN = {}
NEUT = []
def clip_min_clear(clip):
    if clip not in CMIN:
        n = int(round(H.dur[clip] * 30)) + 1; v = []
        for k in range(n):
            W = H.worlds(clip, k / 30.0); sb = W['mtb_bike'].inverted() @ (W[P + 'Hips'] @ off_h)
            v.append((sb.y - surface(sb.x, sb.z)) * hb[2][0])
        CMIN[clip] = min(v)
    return CMIN[clip]


ARM0 = {}
def solve(clip, t, diag, fixed=None, lean_fix=None):
    WH = H.worlds(clip, t); WC = C.worlds(clip, t)
    HR = {j: WH[P + j].to_quaternion() for j in order}
    rb = PAR.get('body_smooth_clip', {}).get(clip) if fixed is not None else None
    if rb:   # pass 2 in the snappy tricks: hare's chest / neck / shoulder turns (bike frame) smoothed over +-rb frames
        HR.update(smooth_upper(clip, t, int(rb), WH))
    Pz = Pose(WC['Armature'])
    # --- pelvis: hare's sit point relative to the saddle (bike-local), cat on the saddle surface
    Sh = WH[P + 'Hips'] @ off_h
    Bh = WH['mtb_bike']; Bc = WC['mtb_bike']
    sh_b = Bh.inverted() @ Sh                     # bike-local units (unscaled)
    surf_h = surface(sh_b.x, sh_b.z)
    clear_h = (sh_b.y - surf_h) * hb[2][0]       # metres above hare's saddle surface (negative: sunk in)
    lift = PAR.get('lift', {}).get(clip)
    if lift is None:   # seated clips: on the saddle, hare's rises above it scaled to the legs
        on = max(0.0, clear_h - PAR['sit_clear_hare']) * kL * PAR.get('rise_k', 1.0) + PAR['sit_clear_cat']
    else:              # standing clips: a base lift plus hare's own up-down in the clip
        on = lift + (clear_h - clip_min_clear(clip)) * kL
    wl = 1.0 - sstep(abs(sh_b.x), 0.035, 0.07)  # off the saddle sideways (tabletop): hare's height relative to it, scaled
    clear_c = wl * on + (1 - wl) * clear_h * kL
    x_b, z_b = sh_b.x, sh_b.z + PAR.get('sit_dz', 0.0)
    sc_b = Vector((x_b, surface(x_b, z_b) + clear_c / s, z_b))
    Sc = Bc @ sc_b
    hipsR = Pz.Warm.to_quaternion() @ Lr['Hips'][1]
    hips_pos = Sc - hipsR @ off_c
    Pz.fk('Hips', hipsR, hips_pos)
    for j in order[1:]:
        Pz.fk(j, HR[j] if j in ANIM else None)
    # extra spine pitch about the bike's lateral axis (+ = chest forward / down), the whole upper body turns rigidly;
    # the head turns back by head_keep of it so the gaze stays down the trail
    lat = (Bc.to_quaternion() @ Vector((1, 0, 0))).normalized()
    ang = math.radians(PAR.get('spine_pitch_deg', 0.0))
    if ang:
        for b_, w_ in zip(('Spine', 'Spine1', 'Spine2'), PAR.get('spine_w', (0.4, 0.35, 0.25))):
            rot_subtree(Pz, b_, Quaternion(lat, ang * w_))
        hk = PAR.get('head_keep', 0.8)
        rot_subtree(Pz, 'Neck', Quaternion(lat, -ang * hk * 0.5)); rot_subtree(Pz, 'Head', Quaternion(lat, -ang * hk * 0.5))
    res = {}
    # --- legs
    up = (Bc.to_quaternion() @ Vector((0, 1, 0))).normalized()
    FC = {'Left': 0.0, 'Right': 0.0}; FV = {'Left': Vector((0, 0, 0)), 'Right': Vector((0, 0, 0))}
    fwd = (Bc.to_quaternion() @ Vector((0, 0, -1))).normalized()
    LEG0 = {j: Pz.R[j].copy() for sd in ('Left', 'Right') for j in subtree(sd + 'UpLeg')}
    def do_legs():
        for side, ped in (('Left', 'pedL'), ('Right', 'pedR')):
            # every solve starts from the FK leg (repeated minimal-arc IK would wind the thigh's twist up frame by frame)
            for j in subtree(side + 'UpLeg'): Pz.R[j] = LEG0[j].copy()
            Pz.rebuild_below(side + 'UpLeg', keep=set(subtree(side + 'UpLeg')))
            th = WH[P + side + 'ToeBase'].translation; ph = H.point(WH, ped)
            e = (th - ph).length
            gF = sstep(e, PAR['foot_on'], PAR['foot_off'])
            tgt_on = C.point(WC, ped) + up * (PAR['foot_up'] + FC[side])
            # off the pedal: hare's toe offset from its pedal (scaled) near the pedal, hare's toe from its hip (scaled) far away
            tgt_far = Pz.T[side + 'UpLeg'] + (th - WH[P + side + 'UpLeg'].translation) * kL
            tgt_near = C.point(WC, ped) + (th - ph) * kL
            tgt_off = tgt_near.lerp(tgt_far, sstep(e, PAR['foot_off'], PAR.get('foot_far', 0.25)))
            tgt = tgt_on.lerp(tgt_off, gF) + FV[side] * gF
            Rf = Pz.R[side + 'Foot']
            # sole flat on the pedal (pedals stay level with the bike) while the foot is on it
            nsole = Rf @ (CW0[side + 'Foot'].to_quaternion().inverted() @ Vector((0, 1, 0)))
            Rf = Quaternion().slerp(nsole.rotation_difference(up), (1 - gF) * PAR.get('foot_flat', 1.0)) @ Rf
            if PAR.get('foot_yaw'):   # on the pedal the shoe points down the bike (heel clear of the crank arm)
                td = Rf @ Lr[side + 'ToeBase'][0]; td = td - up * td.dot(up)
                if td.length > 1e-6:
                    Rf = Quaternion().slerp(td.normalized().rotation_difference(fwd), (1 - gF) * PAR['foot_yaw']) @ Rf
            ankle = tgt - Rf @ Lr[side + 'ToeBase'][0]
            hint = (hare_hint(clip, t, side + 'UpLeg', side + 'Leg', Bc) if PAR.get('hint_win_legs') else (Pz.T[side + 'Leg'] - Pz.T[side + 'UpLeg']).normalized()) * 0.18 + (Bc.to_quaternion() @ Vector((-1 if side == 'Left' else 1, 0, 0))) * PAR.get('knee_out', 0.0)
            kf = PAR.get('knee_fix_clip', {}).get(clip, PAR.get('knee_fix', 0.0))
            if kf and (side + 'Knee') in ARM0:   # on the pedal the knee keeps the cat's stand knee direction (bike frame)
                hint = hint.normalized().lerp(Bc.to_quaternion() @ ARM0[side + 'Knee'], (1 - gF) * kf)
            ext, err = two_bone(Pz, side + 'UpLeg', side + 'Leg', side + 'Foot', ankle, hint)
            Pz.R[side + 'Foot'] = Rf
            Pz.rebuild_below(side + 'Foot', keep=set())
            res['leg' + side[0]] = ext; res['ikF' + side[0]] = err; res['onF' + side[0]] = 1 - gF
    do_legs()
    # --- surface fit: skin the mesh, the shorts' lowest point over the saddle top to seat_t (seated frames: hare on its
    # saddle) or no deeper than seat_sink_max (other frames), the soles on the pedal tops (foot_t); move, re-solve, repeat
    res['seat_lift'] = 0.0; res['seat_s'] = res['footL_s'] = res['footR_s'] = None
    Bm = BIKE.frame_of(WC)[0]; Rb = Bm.to_quaternion()
    if fixed is not None:   # pass 2: the hips where pass 1 put them, smoothed over time; then only corrections outside the bands
        mv = Bm @ Vector(fixed) - Pz.T['Hips']
        for j in order: Pz.T[j] = Pz.T[j] + mv
        do_legs(); res['seat_lift'] = (Rb.inverted() @ mv).y
    if REF and clip in REF:   # hare's seat contact as the surface report counts it (s19 / hare_contacts.json)
        _r = REF[clip]['seat']; seated = lift is None and bool(_r[min(int(round(t * 30)), len(_r) - 1)])
    else:
        seated = lift is None and wl > 0.999 and clear_h <= PAR.get('seat_on', 0.02)
    res['seated'] = seated
    if PAR.get('surf'):
        for _it in range(PAR.get('surf_it', 6)):
            V = BODY.skin({j: Pz.W(j) for j in order}); m = MT.measure(V, WC, want=('seat', 'foot'))
            res['seat_s'] = m['seat']; res['footL_s'] = m['footL']; res['footR_s'] = m['footR']
            moved = False; sv = m['seat']
            if sv is not None:
                dlt = (PAR['seat_t'] - sv) if seated else max(0.0, -PAR['seat_sink_max'] - sv)
                if fixed is not None:
                    if seated: dlt = min(max(sv, PAR['seat_t'] - PAR.get('band_sink', 0.004)), PAR['seat_t'] + PAR.get('band_gap', 0.006)) - sv
                else:
                    dlt = min(dlt, PAR.get('seat_lift_max', 0.015) * (1 if seated else PAR.get('seat_lift_k_off', 3.0)) - res['seat_lift'])
                if abs(dlt) > 0.0006:
                    save = (dict(Pz.R), dict(Pz.T), dict(res))
                    for j in order: Pz.T[j] = Pz.T[j] + up * dlt
                    do_legs()
                    if dlt > 0 and max(res['legL'] * res['onFL'], res['legR'] * res['onFR']) > PAR.get('leg_max', 0.97):
                        Pz.R, Pz.T = save[0], save[1]; res.update(save[2]); res['seat_capped'] = 1
                    else:
                        res['seat_lift'] += dlt; moved = True
            for sd in ('Left', 'Right'):
                fv = m['foot' + sd[0]]
                if fv is not None and res['onF' + sd[0]] > 0.999 and abs(fv - PAR['foot_t']) > 0.0006:
                    FC[sd] -= fv - PAR['foot_t']; moved = True
            if not moved: break
            do_legs()
    # --- clearance: the deepest overlap of the frame with the body (legs / hips / tail, not hands or shoes) above
    # clear_thr: move the whole body out along it (legs re-solved to the pedals), a few steps, leg reach guarded
    res['clear_push'] = 0.0
    if PAR.get('clear_thr'):
        for _it in range(PAR.get('clear_it', 6)):
            V = BODY.skin({j: Pz.W(j) for j in order})
            dp = MT.deepest(V, WC, thr=PAR['clear_thr'])
            if dp is None: break
            mv = Rb @ Vector(dp[1] * (dp[0] - PAR.get('clear_to', 0.006) + 0.001))
            save = (dict(Pz.R), dict(Pz.T), dict(res))
            for j in order: Pz.T[j] = Pz.T[j] + mv
            do_legs()
            if max(res['legL'] * res['onFL'], res['legR'] * res['onFR']) > PAR.get('clear_leg_max', PAR.get('leg_max', 0.97)):
                Pz.R, Pz.T = save[0], save[1]; res.update(save[2]); res['clear_capped'] = dp[0]; break
            res['clear_push'] += mv.length
    # a free foot (superman kick) inside a wheel or the frame: its target moves out along the overlap
    if PAR.get('clear_thr'):
        for sd in ('Left', 'Right'):
            if res['onF' + sd[0]] > 0.5: continue
            for _it in range(PAR.get('clear_it', 6)):
                V = BODY.skin({j: Pz.W(j) for j in order})
                dp = MT.deepest(V, WC, parts=('wheel_rear', 'wheel_front', 'frame', 'crank', 'pedal_L', 'pedal_R'), thr=PAR['clear_thr'],
                                only=(sd + 'Foot', sd + 'Toe', sd + 'Leg'))
                if dp is None: break
                u = dp[1]
                if dp[3].startswith('wheel'): u = wheel_out(Bm, Pz.T[sd + 'ToeBase'], dp)
                FV[sd] = FV[sd] + Rb @ Vector(u * (dp[0] - PAR.get('clear_to', 0.006) + 0.001)); do_legs()
                res['foot_push' + sd[0]] = FV[sd].length
    res['hipsb'] = Bm.inverted() @ Pz.T['Hips']   # bike metric frame
    # --- arms: targets first; if a gripping hand is out of reach, lean the upper body toward the bars until it reaches
    tg = {}
    for side, grip in (('Left', 'gripL'), ('Right', 'gripR')):
        palm_h = (WH[P + side + 'Hand'].translation + WH[P + side + 'HandMiddle1'].translation) * 0.5
        gh = H.point(WH, grip); e = (palm_h - gh).length
        tg[side] = (palm_h, sstep(e, PAR['hand_on'], PAR['hand_off']), grip)
    def need():
        r = 0.0
        for side, (palm_h, gH, grip) in tg.items():
            wrist = grip_w(WC, grip) - Pz.R[side + 'Hand'] @ palm_off(side)
            r = max(r, (1 - gH) * (wrist - Pz.T[side + 'Arm']).length / (Lr[side + 'ForeArm'][0].length + Lr[side + 'Hand'][0].length))
        return r
    lean = 0.0; RMAX = PAR.get('reach_max', 0.96)
    if NEUT and (need() > RMAX or (lean_fix or 0) > 1e-4):
        # turn the upper body (rigidly, about the Spine joint) part of the way back toward the cat's own `stand` chest
        # orientation (bike frame) until both gripping hands are in reach (minimal fraction, bisection); pass 2 takes
        # the larger of that and pass 1's lean smoothed over time (lean_fix)
        Bq = Bc.to_quaternion()
        qn = Bq @ NEUT[0] @ (Bq.inverted() @ Pz.R['Spine2']).inverted() @ Bq.inverted()
        save = (dict(Pz.R), dict(Pz.T)); lo_, hi_ = 0.0, 1.0
        if need() > RMAX:
            for _ in range(14):
                mid = 0.5 * (lo_ + hi_)
                Pz.R, Pz.T = dict(save[0]), dict(save[1]); rot_subtree(Pz, 'Spine', Quaternion().slerp(qn, mid))
                if need() > RMAX: lo_ = mid
                else: hi_ = mid
        else: hi_ = 0.0
        lean = max(hi_, lean_fix or 0.0)
        Pz.R, Pz.T = dict(save[0]), dict(save[1]); rot_subtree(Pz, 'Spine', Quaternion().slerp(qn, lean))
    res['lean'] = lean * 100
    # --- head clear of the bars: when the bars come up to the face (takeoff wheelie, air), turn the upper body back
    # about the Spine joint (bisection on the smallest angle that gives head_clear between the head centre and the bar)
    gl, gr = C.point(WC, 'gripL'), C.point(WC, 'gripR')
    def headd():
        hc = Pz.T['Head'] + (Pz.T['HeadTop_End'] - Pz.T['Head']) * PAR.get('head_c', 0.45)
        d = gr - gl; u = max(0.0, min(1.0, (hc - gl).dot(d) / d.length_squared))
        return (hc - (gl + d * u)).length
    res['headd'] = headd(); back = 0.0; HC = PAR.get('head_clear', 0.0)
    if HC and res['headd'] < HC:
        save = (dict(Pz.R), dict(Pz.T)); amax = math.radians(PAR.get('head_back_max', 40))
        def at(a):
            Pz.R, Pz.T = dict(save[0]), dict(save[1]); rot_subtree(Pz, 'Spine', Quaternion(lat, a)); return headd()
        sg = 1.0 if at(math.radians(5)) > at(-math.radians(5)) else -1.0
        lo_, hi_ = 0.0, amax
        if at(sg * amax) >= HC:
            for _ in range(14):
                mid = 0.5 * (lo_ + hi_)
                if at(sg * mid) >= HC: hi_ = mid
                else: lo_ = mid
        back = sg * hi_; at(back)
    res['back'] = math.degrees(abs(back))
    for side, grip in (('Left', 'gripL'), ('Right', 'gripR')):
        palm_h, gH, _ = tg[side]
        tgt_on = grip_w(WC, grip)
        e = (palm_h - H.point(WH, grip)).length
        far = Pz.T[side + 'Arm'] + (palm_h - WH[P + side + 'Arm'].translation) * kA
        near = grip_w(WC, grip) + (palm_h - H.point(WH, grip)) * kA
        tgt_off = near.lerp(far, sstep(e, PAR['hand_off'], PAR.get('hand_far', 0.2)))
        tgt = tgt_on.lerp(tgt_off, gH)
        Rh = Pz.R[side + 'Hand']
        if ARM0 and PAR.get('hand_ref'):
            # holding the grip the paw keeps the cat's stand grip turn (bike frame): hare's quick wrist turns moved the
            # wrist round the palm and flicked the forearm; letting go blends back to hare's hand turn
            ref = Bc.to_quaternion() @ ARM0[side + 'Hand']
            if Rh.dot(ref) < 0: ref = -ref
            Rh = Rh.slerp(ref, (1 - gH) * PAR['hand_ref'])
        aref = PAR.get('arm_ref_clip', {}).get(clip, PAR.get('arm_ref'))
        if ARM0 and aref:
            # on the grips the upper arm / forearm start from the cat's own stand arm (bike frame), so the IK's
            # minimal turn gives the same arm roll every frame (hare's quick shoulder rolls spun the forearm)
            wr = (1 - gH) * aref; Bq_ = Bc.to_quaternion()
            for b_ in (side + 'Arm', side + 'ForeArm'):
                ref = Bq_ @ ARM0[b_]
                if Pz.R[b_].dot(ref) < 0: ref = -ref
                Pz.R[b_] = Pz.R[b_].slerp(ref, wr)
            Pz.rebuild_below(side + 'Arm', keep=set(subtree(side + 'Arm')))
            Pz.R[side + 'Hand'] = Rh
        wrist = tgt - Rh @ palm_off(side)
        hint = hare_hint(clip, t, side + 'Arm', side + 'ForeArm', Bc) if PAR.get('hint_win') else (Pz.T[side + 'ForeArm'] - Pz.T[side + 'Arm']).normalized()
        # on the grips the elbow plane is fixed in the bike frame (elbows out and up, as in the cat's stand pose), so
        # hare's quick shoulder moves don't swing the bent elbow around; let go -> hare's own elbow direction
        ef = PAR.get('elbow_fix'); wfix = (1 - gH) * (ef or 0.0)
        if wfix: hint = hint.lerp((Bc.to_quaternion() @ Vector((-1 if side == 'Left' else 1, 0, 0)) * PAR.get('elbow_dir', [0.09, 0.08, -0.03])[0] + Vector((0, PAR.get('elbow_dir', [0.09, 0.08, -0.03])[1], PAR.get('elbow_dir', [0.09, 0.08, -0.03])[2]))).normalized(), wfix)
        hint = hint + up * PAR.get('elbow_up', 0.0) + (Bc.to_quaternion() @ Vector((-1 if side == 'Left' else 1, 0, 0))) * PAR.get('elbow_out', 0.0)
        ext, err = two_bone(Pz, side + 'Arm', side + 'ForeArm', side + 'Hand', wrist, hint, PAR.get('arm_reach', 0.99))
        Pz.R[side + 'Hand'] = Rh
        Pz.rebuild_below(side + 'Hand', keep=set())
        res['arm' + side[0]] = ext; res['ikH' + side[0]] = err; res['onH' + side[0]] = 1 - gH
    res['clear_c'] = clear_c; res['clear_h'] = clear_h
    return keys_of(Pz), res, Pz


def keys_of(Pz):
    """glTF local keys of the animated joints from a solved pose."""
    keys = {}
    for j in ANIM:
        p = PARENT[j]
        PR = Pz.Warm.to_quaternion() if p is None else Pz.R[p]
        L = PR.inverted() @ Pz.R[j]
        keys[P + j + '|rotation'] = [L.x, L.y, L.z, L.w]
    hl = Pz.Warm.inverted() @ Pz.T['Hips']
    keys[P + 'Hips|translation'] = [hl.x, hl.y, hl.z]
    return keys


CHAINS = (('L', 'hand', ('LeftArm', 'LeftForeArm', 'LeftHand')), ('R', 'hand', ('RightArm', 'RightForeArm', 'RightHand')),
          ('L', 'foot', ('LeftUpLeg', 'LeftLeg', 'LeftFoot')), ('R', 'foot', ('RightUpLeg', 'RightLeg', 'RightFoot')))


def qstep(a, b, lim):
    """from a toward b by at most lim radians (shortest way)."""
    if a.dot(b) < 0: b = -b
    ang = a.rotation_difference(b).angle
    return b.copy() if ang <= lim else a.slerp(b, lim / ang)


def speed_cap(clip, times, K, PZ, D):
    """let-go speed: while a hand / foot is off its grip / pedal (hare's contact flags), each limb bone's turn per
    frame (world, relative to the bike) is held to hare's own turn there (the most of hare's turn within +-speed_win
    frames, + speed_tol deg); root to tip, contact frames and the clip's first / last frame pinned, a forward and a
    backward pass. Writes the capped chain back into the frame poses (children keep their local turn)."""
    n = len(times); win = int(PAR.get('speed_win', 2)); tol = math.radians(PAR.get('speed_tol', 0.3))
    HQ = []
    for t in times:
        W_ = H.worlds(clip, t); bq = W_['mtb_bike'].to_quaternion().inverted()
        HQ.append({b: bq @ W_[P + b].to_quaternion() for _, _, ch in CHAINS for b in ch})
    worst = 0.0
    for sd, kind, ch in CHAINS:
        fl = REF[clip][kind + sd]; free = [not fl[min(f, len(fl) - 1)] for f in range(n)]
        free[0] = free[-1] = False
        if not any(free): continue
        newW = {}
        for b in ch:
            # cat's bone world (bike-relative) per frame with the parents already capped
            p = PARENT[b]; Q = []
            for f in range(n):
                Pz_, Bq = PZ[f]; bi = Bq.inverted()
                if b == ch[0]: Q.append(bi @ Pz_.R[b])
                else:
                    loc = Pz_.R[p].inverted() @ Pz_.R[b]          # keep the local turn, ride on the capped parent
                    Q.append(newW[p][f] @ loc)
            hs = [0.0] + [HQ[f - 1][b].rotation_difference(HQ[f][b]).angle for f in range(1, n)]
            hs = [min(a, 2 * math.pi - a) for a in hs]
            lim = [max(hs[max(1, f - win):min(n, f + win + 1)]) + tol for f in range(n)]
            Q2 = [q.copy() for q in Q]
            f = 1
            while f < n:
                if not free[f]: f += 1; continue
                a = f
                while f < n and free[f]: f += 1
                bnd = f   # pinned frames a-1 and bnd
                for k in range(a, bnd): Q2[k] = qstep(Q2[k - 1], Q[k], lim[k])
                for k in range(bnd - 1, a - 1, -1): Q2[k] = qstep(Q2[k + 1], Q2[k], lim[k + 1])
            for k in range(1, n):
                if free[k] or free[k - 1]:
                    a_ = Q2[k - 1].rotation_difference(Q2[k]).angle; worst = max(worst, math.degrees(min(a_, 2 * math.pi - a_) - lim[k]))
            newW[b] = Q2
        # the capped chain back into the poses (children keep their local turn, so they follow)
        for f in range(n):
            Pz_, Bq = PZ[f]
            set_chain(Pz_, ch, [Bq @ newW[b][f] for b in ch])
    D[0]['speed_over'] = round(worst, 2)


def set_chain(Pz, ch, Rs):
    sub = subtree(ch[0]); loc = {c: Pz.R[PARENT[c]].inverted() @ Pz.R[c] for c in sub if c not in ch}
    for b, r in zip(ch, Rs): Pz.R[b] = r
    for c in order:
        if c in loc: Pz.R[c] = Pz.R[PARENT[c]] @ loc[c]
    Pz.rebuild_below(ch[0], keep=set(sub))


WR = {}
def wheel_out(Bm, toe, dp):
    """the way out of a wheel for a free foot: beside the wheel (inside the tyre radius) -> sideways away from its plane;
    over the tyre -> radially out from the axle (bike side plane)."""
    p = dp[3]
    if p not in WR:
        v = BIKE.parts[p][0]; WR[p] = float(np.max(np.linalg.norm(v[:, 1:], axis=1)))
    fb = np.array(Bm.inverted() @ toe) - dp[4]; rad = np.linalg.norm(fb[1:])
    if rad < 0.95 * WR[p] * BIKE.frame_of(C.worlds(None, 0))[2]:
        return np.array([1.0 if fb[0] >= 0 else -1.0, 0.0, 0.0])
    fb[0] = 0.0; return fb / (np.linalg.norm(fb) or 1)


HANDV = {sd: np.where((BODY.cls == 'hand') & (BODY.side == sd))[0] for sd in 'LR'}
GHL = {}
def grip_len(sd):
    """the grip rubber's extent along its axis (fork_bars verts at the rubber radius)."""
    if sd not in GHL:
        W0 = C.worlds(None, 0); Bn0, Bi0, s0 = BIKE.frame_of(W0); Vf0 = BIKE.part(W0, 'fork_bars', Bi0)[0]
        c, ax, r, gp = MT.grip[sd]; d = Vf0 - c; al = d @ ax; rad = np.linalg.norm(d - np.outer(al, ax), axis=1)
        on = (np.abs(rad - r) < 0.004) & (np.abs(al) < 0.08); GHL[sd] = (al[on].min(), al[on].max())
    return GHL[sd]


def cleanup(clip, k, Pz, WC):
    """last fixes on the final (smoothed, speed-capped) pose of one frame: a hand deeper in its grip rubber than
    grip_lim_on (holding) / grip_lim_off (letting go) moves out radially (arm IK, the hand keeps its turn); a free foot
    in a wheel, the frame, the crank or a pedal moves out along the overlap (leg IK). Returns the moves (m)."""
    Bm = BIKE.frame_of(WC)[0]; Rb = Bm.to_quaternion(); Bi = np.array(Bm.inverted()); fl = REF[clip]; out = {}
    for sd, S_ in (('L', 'Left'), ('R', 'Right')):
        hold = fl['hand' + sd][min(k, len(fl['hand' + sd]) - 1)]
        lim = PAR.get('grip_lim_on', 0.004) if hold else PAR.get('grip_lim_off', 0.008)
        c, ax, r, gp = MT.grip[sd]; a0, a1 = grip_len(sd); tot = 0.0
        for _ in range(4):
            Vb = xf(Bi, BODY.skin({j: Pz.W(j) for j in order})[HANDV[sd]])
            d = Vb - c; al = d @ ax; pp = d - np.outer(al, ax); rad = np.linalg.norm(pp, axis=1)
            ex = 0.005 if hold else 0.025   # letting go: the rubber and the bar / lever next to it too
            m = (al > a0 - ex) & (al < a1 + ex)
            if not m.any(): break
            dep = np.where(m, r - rad, -1); i = int(np.argmax(dep))
            if dep[i] <= lim: break
            cen = pp[m].mean(axis=0)
            u = cen / np.linalg.norm(cen) if np.linalg.norm(cen) > 0.004 else pp[i] / max(rad[i], 1e-4)
            mv = Rb @ Vector(u * (dep[i] - lim + 0.001)); tot += mv.length
            Rh = Pz.R[S_ + 'Hand']
            two_bone(Pz, S_ + 'Arm', S_ + 'ForeArm', S_ + 'Hand', Pz.T[S_ + 'Hand'] + mv, (Pz.T[S_ + 'ForeArm'] - Pz.T[S_ + 'Arm']).normalized(), PAR.get('arm_reach', 0.99))
            Pz.R[S_ + 'Hand'] = Rh; Pz.rebuild_below(S_ + 'Hand', keep=set(subtree(S_ + 'Hand')))
        if tot: out['hand' + sd] = round(tot, 4)
        if not fl['foot' + sd][min(k, len(fl['foot' + sd]) - 1)]:
            tot = 0.0
            for _ in range(8):
                V = BODY.skin({j: Pz.W(j) for j in order})
                dp = MT.deepest(V, WC, parts=('wheel_rear', 'wheel_front', 'frame', 'crank', 'pedal_L', 'pedal_R'),
                                thr=PAR.get('foot_lim_off', 0.008), only=(S_ + 'Foot', S_ + 'Toe', S_ + 'Leg'))
                if dp is None: break
                u = dp[1]
                if dp[3].startswith('wheel'): u = wheel_out(Bm, Pz.T[S_ + 'ToeBase'], dp)
                mv = Rb @ Vector(u * (dp[0] - PAR.get('clear_to', 0.006) + 0.001)); tot += mv.length
                Rf = Pz.R[S_ + 'Foot']
                two_bone(Pz, S_ + 'UpLeg', S_ + 'Leg', S_ + 'Foot', Pz.T[S_ + 'Foot'] + mv, (Pz.T[S_ + 'Leg'] - Pz.T[S_ + 'UpLeg']).normalized())
                Pz.R[S_ + 'Foot'] = Rf; Pz.rebuild_below(S_ + 'Foot', keep=set(subtree(S_ + 'Foot')))
            if tot: out['foot' + sd] = round(tot, 4)
    return out


def init_neutral():
    """the cat's stand f0 pose: chest (for the reach lean) and arms (on-grip arm roll), bike frame."""
    _k, _r, _pz = solve('stand', 0.0, None)
    bq = C.worlds('stand', 0.0)['mtb_bike'].to_quaternion().inverted()
    NEUT.append(bq @ _pz.R['Spine2'])
    for b_ in ('LeftArm', 'LeftForeArm', 'LeftHand', 'RightArm', 'RightForeArm', 'RightHand'): ARM0[b_] = bq @ _pz.R[b_]
    for sd in ('Left', 'Right'): ARM0[sd + 'Knee'] = bq @ (_pz.T[sd + 'Leg'] - _pz.T[sd + 'UpLeg']).normalized()


def smooth_off(offs, r=None):
    """binomial smoothing of the per-frame hips position (bike frame) over +-off_smooth frames (ends clamped): hare's
    one-frame hip snaps (superman, tabletop) and the seat / clearance fits' frame-to-frame jitter."""
    r = int(r if r is not None else PAR.get('off_smooth', 2)); w = [math.comb(2 * r, k) for k in range(2 * r + 1)]; n = len(offs); out = []
    for f in range(n):
        acc = Vector((0, 0, 0)); sw = 0
        for k in range(-r, r + 1):
            acc += offs[min(max(f + k, 0), n - 1)] * w[k + r]; sw += w[k + r]
        out.append(acc / sw)
    return out


def cap_hips(P_, R1, clip):
    """the smoothed hips path, with the seated frames pinned where pass 1 sat them (on the saddle) and the step per
    frame elsewhere held to hips_step (forward then backward pass), so hare's one-frame pelvis snaps off the saddle
    (superman, tabletop) are spread over a few frames instead of flicking the arms on the grips."""
    vm = PAR.get('hips_step_clip', {}).get(clip)
    if not vm: return P_
    n = len(P_); pin = [bool(R1[f].get('seated')) or f in (0, n - 1) for f in range(n)]
    Q = [R1[f]['hipsb'].copy() if pin[f] else P_[f].copy() for f in range(n)]
    def step(a, b):
        d = b - a; return b.copy() if d.length <= vm else a + d * (vm / d.length)
    for f in range(1, n):
        if not pin[f]: Q[f] = step(Q[f - 1], Q[f])
    for f in range(n - 2, -1, -1):
        if not pin[f]: Q[f] = step(Q[f + 1], Q[f])
    return Q


if __name__ == '__main__':
    init_neutral()
    out = {'bike_scale': s, 'bike_t': C.override['mtb_bike']['t'], 'kL': kL, 'kA': kA, 'clips': {}}
    for a in H.g.j['animations']:
        clip = a['name']; n = int(round(H.dur[clip] * 30)) + 1
        if PAR.get('only') and clip not in PAR['only']: continue
        times = [k / 30.0 for k in range(n)]
        K = {}; D = []; PZ = []
        FIX = [None] * len(times)
        if PAR.get('off_smooth'):
            R1 = [solve(clip, t, None)[1] for t in times]; rc = PAR.get('off_smooth_clip', {}).get(clip)
            FIX = list(zip(cap_hips(smooth_off([r_['hipsb'] for r_ in R1], rc), R1, clip), [v_.x for v_ in smooth_off([Vector((r_['lean'] / 100, 0, 0)) for r_ in R1], rc)]))
        for t, fx in zip(times, FIX):
            keys, res, Pz_ = solve(clip, t, None, fx[0] if fx else None, fx[1] if fx else None)
            for k, v in keys.items(): K.setdefault(k, []).append(v)
            D.append(res); PZ.append((Pz_, C.worlds(clip, t)['mtb_bike'].to_quaternion()))
        if PAR.get('speed_cap') and REF and clip in REF:
            speed_cap(clip, times, K, PZ, D)
        if PAR.get('cleanup') and REF and clip in REF:
            for f, t in enumerate(times):
                D[f]['clean'] = cleanup(clip, f, PZ[f][0], C.worlds(clip, t))
        K = {}
        for Pz_, _ in PZ:
            for k, v in keys_of(Pz_).items(): K.setdefault(k, []).append(v)
        # quaternion continuity
        for k, vals in K.items():
            if k.endswith('rotation'):
                for i in range(1, len(vals)):
                    if sum(x * y for x, y in zip(vals[i], vals[i - 1])) < 0: vals[i] = [-x for x in vals[i]]
        out['clips'][clip] = {'times': times, 'keys': K}
        def mx(k, on=None):
            v = [d[k] for d in D if on is None or d[on] > 0.999]
            return round(max(v), 3) if v else None
        print('AN', clip, 'spd_over', D[0].get('speed_over'), 'clean', {k_: max(d.get('clean', {}).get(k_, 0) for d in D) for k_ in ('handL', 'handR', 'footL', 'footR')}, 'clear', round(max(d.get('clear_push', 0) for d in D), 3), [round(d['clear_capped'], 3) for d in D if d.get('clear_capped')][:3], 'legext', mx('legL'), mx('legR'), 'armext', mx('armL'), mx('armR'),
              'ikF(on)', mx('ikFL', 'onFL'), mx('ikFR', 'onFR'), 'ikH(on)', mx('ikHL', 'onHL'), mx('ikHR', 'onHR'),
              'lean', round(max(d['lean'] for d in D), 1), 'seat_s(seated) min/max', (lambda v: (round(min(v), 4), round(max(v), 4)) if v else None)([d['seat_s'] for d in D if d['seated'] and d['seat_s'] is not None]), 'seat_s(other) min', (lambda v: round(min(v), 4) if v else None)([d['seat_s'] for d in D if not d['seated'] and d['seat_s'] is not None]), 'foot_s', (lambda v: (round(min(v), 4), round(max(v), 4)) if v else None)([d[k] for d in D for k in ('footL_s', 'footR_s') if d[k] is not None]), 'lift', round(min(d['seat_lift'] for d in D), 3), round(max(d['seat_lift'] for d in D), 3), 'headd', round(min(d['headd'] for d in D), 3), 'back', round(max(d['back'] for d in D), 1), 'clear c/h', round(min(d['clear_c'] for d in D), 3), round(max(d['clear_c'] for d in D), 3), round(min(d['clear_h'] for d in D), 3), round(max(d['clear_h'] for d in D), 3))
    json.dump(out, open(out_json, 'w'))
    print('ANIM_DONE')
