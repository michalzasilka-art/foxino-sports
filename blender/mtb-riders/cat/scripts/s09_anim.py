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


def palm_off(side): return Lr[side + 'HandMiddle1'][0] * 0.5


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


def solve(clip, t, diag):
    WH = H.worlds(clip, t); WC = C.worlds(clip, t)
    HR = {j: WH[P + j].to_quaternion() for j in order}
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
    def do_legs():
        for side, ped in (('Left', 'pedL'), ('Right', 'pedR')):
            th = WH[P + side + 'ToeBase'].translation; ph = H.point(WH, ped)
            e = (th - ph).length
            gF = sstep(e, PAR['foot_on'], PAR['foot_off'])
            tgt_on = C.point(WC, ped) + up * PAR['foot_up']
            # off the pedal: hare's toe offset from its pedal (scaled) near the pedal, hare's toe from its hip (scaled) far away
            tgt_far = Pz.T[side + 'UpLeg'] + (th - WH[P + side + 'UpLeg'].translation) * kL
            tgt_near = C.point(WC, ped) + (th - ph) * kL
            tgt_off = tgt_near.lerp(tgt_far, sstep(e, PAR['foot_off'], PAR.get('foot_far', 0.25)))
            tgt = tgt_on.lerp(tgt_off, gF)
            Rf = Pz.R[side + 'Foot']
            # sole flat on the pedal (pedals stay level with the bike) while the foot is on it
            nsole = Rf @ (CW0[side + 'Foot'].to_quaternion().inverted() @ Vector((0, 1, 0)))
            Rf = Quaternion().slerp(nsole.rotation_difference(up), (1 - gF) * PAR.get('foot_flat', 1.0)) @ Rf
            ankle = tgt - Rf @ Lr[side + 'ToeBase'][0]
            hint = (hare_hint(clip, t, side + 'UpLeg', side + 'Leg', Bc) if PAR.get('hint_win_legs') else (Pz.T[side + 'Leg'] - Pz.T[side + 'UpLeg']).normalized()) * 0.18 + (Bc.to_quaternion() @ Vector((-1 if side == 'Left' else 1, 0, 0))) * PAR.get('knee_out', 0.0)
            ext, err = two_bone(Pz, side + 'UpLeg', side + 'Leg', side + 'Foot', ankle, hint)
            Pz.R[side + 'Foot'] = Rf
            Pz.rebuild_below(side + 'Foot', keep=set())
            res['leg' + side[0]] = ext; res['ikF' + side[0]] = err; res['onF' + side[0]] = 1 - gF
    do_legs()
    # --- no pelvis / thigh skin inside the saddle: skin the seat vertices (linear blend), find the deepest one under the
    # saddle top (bike-local), lift the whole body along the bike's up by that + seat_gap, re-solve the legs
    res['seat_lift'] = 0.0
    if PAR.get('seat_gap') is not None:
        Bi = Bc.inverted()
        for _it in range(3):
            M = {j: np.array(Bi @ Pz.W(j) @ IBM[j]) for j in order}
            v4 = np.c_[_cp[SEAT_V], np.ones(len(SEAT_V))]
            acc = np.zeros((len(SEAT_V), 3))
            for c in range(4):
                jj = _cj[SEAT_V, c]; ww = _cw[SEAT_V, c]
                for jid in np.unique(jj[ww > 0]):
                    m = (jj == jid) & (ww > 0)
                    acc[m] += ww[m, None] * (v4[m] @ M[order[jid]].T)[:, :3]
            pen = 0.0; res['seat_n'] = 0
            for x, y, z in acc:
                if y < ymax - 0.07 or y > ymax + 0.02 or not (SZ0 - 0.01 < z < SZ1 + 0.01 and SX0 - 0.01 < x < SX1 + 0.01): continue
                o_ = Vector((x, y, z)); n_ = 0; last = None
                for _ in range(8):   # parity of hits straight up: odd = inside the saddle / frame
                    h_ = _SB.ray_cast(o_, Vector((0, 1, 0)), 0.15)
                    if h_[0] is None: break
                    n_ += 1; last = h_[0].y; o_ = h_[0] + Vector((0, 1e-5, 0))
                if n_ % 2 == 0: continue
                nd_ = _SB.find_nearest(Vector((x, y, z)))[3] * s
                if nd_ < 0.002: continue
                res['seat_n'] += 1
                if nd_ > pen: deep = (round(x, 3), round(y, 3), round(z, 3), round(last, 3), round(nd_, 4))
                pen = max(pen, nd_)
            if PAR.get('dbg') and pen > 0: print('DBG', clip, round(t, 3), _it, round(pen, 4), res['seat_n'], deep, 'hips', tuple(round(v, 3) for v in Bi @ Pz.T['Hips']))
            res.setdefault('seat_pen0', pen); pen -= PAR.get('seat_tol', 0.0)
            if pen <= 1e-4: break
            step = min(pen + PAR['seat_gap'], PAR.get('seat_lift_max', 0.02) - res['seat_lift'])
            if step <= 1e-4: break
            d = up * step
            for j in order: Pz.T[j] = Pz.T[j] + d
            res['seat_lift'] += step
            do_legs()
    # --- arms: targets first; if a gripping hand is out of reach, lean the upper body toward the bars until it reaches
    tg = {}
    for side, grip in (('Left', 'gripL'), ('Right', 'gripR')):
        palm_h = (WH[P + side + 'Hand'].translation + WH[P + side + 'HandMiddle1'].translation) * 0.5
        gh = H.point(WH, grip); e = (palm_h - gh).length
        tg[side] = (palm_h, sstep(e, PAR['hand_on'], PAR['hand_off']), grip)
    def need():
        r = 0.0
        for side, (palm_h, gH, grip) in tg.items():
            wrist = C.point(WC, grip) - Pz.R[side + 'Hand'] @ palm_off(side)
            r = max(r, (1 - gH) * (wrist - Pz.T[side + 'Arm']).length / (Lr[side + 'ForeArm'][0].length + Lr[side + 'Hand'][0].length))
        return r
    lean = 0.0; RMAX = PAR.get('reach_max', 0.96)
    if need() > RMAX and NEUT:
        # turn the upper body (rigidly, about the Spine joint) part of the way back toward the cat's own `stand` chest
        # orientation (bike frame) until both gripping hands are in reach (minimal fraction, bisection)
        Bq = Bc.to_quaternion()
        qn = Bq @ NEUT[0] @ (Bq.inverted() @ Pz.R['Spine2']).inverted() @ Bq.inverted()
        save = (dict(Pz.R), dict(Pz.T)); lo_, hi_ = 0.0, 1.0
        for _ in range(14):
            mid = 0.5 * (lo_ + hi_)
            Pz.R, Pz.T = dict(save[0]), dict(save[1]); rot_subtree(Pz, 'Spine', Quaternion().slerp(qn, mid))
            if need() > RMAX: lo_ = mid
            else: hi_ = mid
        lean = hi_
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
        tgt_on = C.point(WC, grip)
        e = (palm_h - H.point(WH, grip)).length
        far = Pz.T[side + 'Arm'] + (palm_h - WH[P + side + 'Arm'].translation) * kA
        near = C.point(WC, grip) + (palm_h - H.point(WH, grip)) * kA
        tgt_off = near.lerp(far, sstep(e, PAR['hand_off'], PAR.get('hand_far', 0.2)))
        tgt = tgt_on.lerp(tgt_off, gH)
        Rh = Pz.R[side + 'Hand']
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
    # --- local keys
    keys = {}
    for j in ANIM:
        p = PARENT[j]
        PR = Pz.Warm.to_quaternion() if p is None else Pz.R[p]
        L = PR.inverted() @ Pz.R[j]
        keys[P + j + '|rotation'] = [L.x, L.y, L.z, L.w]
    hl = Pz.Warm.inverted() @ Pz.T['Hips']
    keys[P + 'Hips|translation'] = [hl.x, hl.y, hl.z]
    return keys, res, Pz


if __name__ == '__main__':
    _k, _r, _pz = solve('stand', 0.0, None)
    NEUT.append(C.worlds('stand', 0.0)['mtb_bike'].to_quaternion().inverted() @ _pz.R['Spine2'])
    out = {'bike_scale': s, 'bike_t': C.override['mtb_bike']['t'], 'kL': kL, 'kA': kA, 'clips': {}}
    for a in H.g.j['animations']:
        clip = a['name']; n = int(round(H.dur[clip] * 30)) + 1
        if PAR.get('only') and clip not in PAR['only']: continue
        times = [k / 30.0 for k in range(n)]
        K = {}; D = []
        for t in times:
            keys, res, _ = solve(clip, t, None)
            for k, v in keys.items(): K.setdefault(k, []).append(v)
            D.append(res)
        # quaternion continuity
        for k, vals in K.items():
            if k.endswith('rotation'):
                for i in range(1, len(vals)):
                    if sum(x * y for x, y in zip(vals[i], vals[i - 1])) < 0: vals[i] = [-x for x in vals[i]]
        out['clips'][clip] = {'times': times, 'keys': K}
        def mx(k, on=None):
            v = [d[k] for d in D if on is None or d[on] > 0.999]
            return round(max(v), 3) if v else None
        print('AN', clip, 'legext', mx('legL'), mx('legR'), 'armext', mx('armL'), mx('armR'),
              'ikF(on)', mx('ikFL', 'onFL'), mx('ikFR', 'onFR'), 'ikH(on)', mx('ikHL', 'onHL'), mx('ikHR', 'onHR'),
              'lean', round(max(d['lean'] for d in D), 1), 'seatlift', round(max(d['seat_lift'] for d in D), 3), 'pen0', round(min(d.get('seat_pen0', 0) for d in D), 3), round(max(d.get('seat_pen0', 0) for d in D), 3), 'headd', round(min(d['headd'] for d in D), 3), 'back', round(max(d['back'] for d in D), 1), 'clear c/h', round(min(d['clear_c'] for d in D), 3), round(max(d['clear_c'] for d in D), 3), round(min(d['clear_h'] for d in D), 3), round(max(d['clear_h'] for d in D), 3))
    json.dump(out, open(out_json, 'w'))
    print('ANIM_DONE')
