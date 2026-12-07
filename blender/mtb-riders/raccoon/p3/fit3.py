# fit3.py -- <params.json> <out anim.json> [clip,clip,...]
# Rico pass 3: retarget hare's 20 clips onto the raccoon on hare's bike (scale 0.902, saddle / bars lowered in geometry),
# then per frame (30/s = hare's keys): hips on the saddle by the skinned shorts, spine pitch, soles on the pedal tops (toe-down
# pitch where the short legs need the reach), fist centres on the grip axes; FK (hare's own rotations) where hare lets go,
# blended over ramps. Writes glTF node-local keys in hare's channel layout for assemble.mjs.
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rlib import *
a = sys.argv[sys.argv.index('--') + 1:]
PARJ, OUT = a[0], a[1]; ONLY = a[2].split(',') if len(a) > 2 and a[2] else None
T = r'C:/Users/micha/Pictures/Claude Folder/Blender Lanes/work/b-tmp/'
PR = json.load(open(PARJ)); PR0 = dict(PR)
g = Gltf(T + 'hare_dec.glb'); pts = json.load(open(T + 'hare_points.json'))
G = BikeGeo(g, pts, PR['saddle_drop'], PR.get('saddle_fwd', 0.0), PR['bar_drop'])
GH = BikeGeo(g, pts)
RD = Rider(T + 'rig.json', T + PR.get('mesh', 'mesh.json'))
S = g.j['nodes'][g.node('mtb_bike')]['scale'][0]
Br, lt, par, rest_lr = RD.Br, RD.lt, RD.par, RD.rest_lr
NAMES = ['mtb_bike'] + list(PARTS) + [P + n for n in ANIM + ['LeftHandMiddle1', 'RightHandMiddle1', 'LeftToeBase', 'RightToeBase']]
SIDES = ('Left', 'Right')
GK = {'Left': 'L', 'Right': 'R'}          # grip / pedal side per hand / foot (checked below against hare's stand)
def V3(x): return Vector([float(v) for v in x])
def rot(M): R = M[:3, :3]; return Matrix((R / np.linalg.norm(R[:, 0])).tolist()).to_quaternion()
def smooth01(e0, e1, x): t = min(1, max(0, (x - e0) / (e1 - e0))); return t * t * (3 - 2 * t)
# pedal rest rotations (A-space), for the foot-on-pedal frame
cache = {}; Ai0 = world(g, None, g.node('Armature'), 0, cache).inverted()
PED0 = {k: rot(np4(Ai0 @ world(g, None, g.node('pedal_' + k), 0, cache))) for k in 'LR'}
# rigid local geometry: foot skin in the Foot frame, hand skin in the Hand frame
FL = {s: RD.local_pts(RD.r_foot[s], s + 'Foot') for s in SIDES}
# fist centre: the hand skin centroid of the unpadded mesh (the grip / slot pad is built round this point on the grip axis)
_RD0 = Rider(T + 'rig.json', T + PR.get('hc_mesh', 'mesh.json'))
HC = {s: V3(_RD0.local_pts(_RD0.r_hand[s], s + 'Hand').mean(0)) for s in SIDES}
BALL = {}
for s in SIDES:
    tb = RD.p0[s + 'ToeBase']; ball = Vector((tb.x + PR.get('ball_fwd', 0.0), 0.0, tb.z))
    M = Matrix.Translation(RD.p0[s + 'Foot']) @ Br[s + 'Foot'].to_matrix().to_4x4()
    BALL[s] = M.inverted() @ ball
def foot_bvh(s):
    m = RD.r_foot[s]; Vl = np.zeros((len(RD.V), 3)); Vl[m] = FL[s]
    tr = [tuple(int(x) for x in t) for t in RD.tris if m[t].all()]
    return BVHTree.FromPolygons([Vector(v) for v in Vl], tr)
FBVH = {s: foot_bvh(s) for s in SIDES}
LA = {s: lt[s + 'ForeArm'].length for s in SIDES}; LB = {s: lt[s + 'Hand'].length for s in SIDES}
LU = {s: lt[s + 'Leg'].length for s in SIDES}; LL = {s: lt[s + 'Foot'].length for s in SIDES}

# ---- head proxy: star-shaped radial map of the head skin around its centre, in the Head bone frame
_hm = np.array([t in ('Head', 'HeadTop_End') for t in RD.top])
HLP = RD.local_pts(_hm, 'Head'); HCEN = HLP.mean(0)
_n = 500; _i = np.arange(_n) + 0.5; _ph = np.arccos(1 - 2 * _i / _n); _th = math.pi * (1 + 5 ** 0.5) * _i
HDIR = np.c_[np.cos(_th) * np.sin(_ph), np.sin(_th) * np.sin(_ph), np.cos(_ph)]
_rel = HLP - HCEN; _d = np.linalg.norm(_rel, axis=1); _u = _rel / _d[:, None]
_ca = _u @ HDIR.T
HRAD = np.array([(_d[_ca[:, k] > math.cos(math.radians(14))].max() if (_ca[:, k] > math.cos(math.radians(14))).any() else _d.max()) for k in range(_n)])
HBND = float(HRAD.max()) + 0.03
def _samples(part, sp=0.004):
    V = G.local[part]; Tt = G.tris[part]; A = V[Tt[:, 1]] - V[Tt[:, 0]]; B = V[Tt[:, 2]] - V[Tt[:, 0]]
    ar = 0.5 * np.linalg.norm(np.cross(A, B), axis=1); n = int(ar.sum() / sp ** 2) + 1
    rng = np.random.default_rng(0); ti = rng.choice(len(Tt), n, p=ar / ar.sum()); u = rng.random((n, 2))
    f = u.sum(1) > 1; u[f] = 1 - u[f]
    return np.concatenate([V, V[Tt[ti, 0]] + A[ti] * u[:, :1] + B[ti] * u[:, 1:]])
BSAMP = {pt: _samples(pt) for pt in ('fork_bars', 'frame')}


def head_clear(fr, W, p):
    """least clearance (m, < 0 = into the head) between the bike (bars, frame) and the head proxy; part name"""
    Hm = RD.mat(W['Head'], p['Head']); Hi = np.linalg.inv(Hm); cw = tf(Hm, HCEN[None])[0]
    best = (1.0, None)
    for pt, Q in BSAMP.items():
        Qw = tf(fr.m[pt], Q); m = np.linalg.norm(Qw - cw, axis=1) < HBND
        if not m.any(): continue
        L = tf(Hi, Qw[m]) - HCEN; dd = np.linalg.norm(L, axis=1); k = np.argmax((L / dd[:, None]) @ HDIR.T, axis=1)
        c = float((dd - HRAD[k]).min())
        if c < best[0]: best = (c, pt)
    return best


def two_bone(Sp, T_, a_, b_, pole):
    d0 = T_ - Sp; d = d0.length
    dd = min(max(d, abs(a_ - b_) + 1e-4), (a_ + b_) * 0.9999)
    u = d0.normalized()
    x = (a_ * a_ - b_ * b_ + dd * dd) / (2 * dd); h = math.sqrt(max(a_ * a_ - x * x, 0.0))
    n = pole - pole.dot(u) * u
    if n.length < 1e-6: n = Vector((0, 1, 0)) - u * u.y
    n.normalize()
    return Sp + u * x + n * h, d / (a_ + b_)


def chain(W, up, lo, end, Sp, E, Tw):
    """set upper / lower world rotations so the joints go through E and Tw (minimal swings, lower from the bind relation)"""
    W[up] = (W[up] @ lt[lo]).rotation_difference(E - Sp) @ W[up]
    wl = W[up] @ rest_lr[lo]
    W[lo] = (wl @ lt[end]).rotation_difference(Tw - E) @ wl


def twist_share(W, lo, end, k):
    """turn the lower bone about its own axis to take a share k of the end bone's twist relative to it"""
    L = W[lo].inverted() @ W[end]
    th = 2 * math.atan2(L.y, L.w); th = math.atan2(math.sin(th), math.cos(th))
    W[lo] = W[lo] @ Quaternion(Vector((0, 1, 0)), th * k)


class Frame:
    def __init__(self, F, t):
        self.t = t; m = F.mats(t, NAMES); self.m = m
        self.Bm = m['mtb_bike']; Rb = self.Bm[:3, :3] / S; self.Rb = Rb
        self.up = V3(Rb @ [0, 1, 0]); self.fwd = V3(Rb @ [0, 0, -1]); self.lat = V3(Rb @ [1, 0, 0])   # lat: rider's right
        self.Wh = {n: rot(m[P + n]) for n in ANIM}
        self.ph_h = V3(m[P + 'Hips'][:3, 3])
        self.qb = rot(self.Bm)
        # hare's contacts
        self.raw = {}
        for s in SIDES:
            k = GK[s]
            gc = tf(m['fork_bars'], GH.grip[k][0][None])[0]
            palm = (m[P + s + 'Hand'][:3, 3] + m[P + s + 'HandMiddle1'][:3, 3]) / 2
            self.raw['hand' + s] = 1 - smooth01(PR['hand_on'][0], PR['hand_on'][1], np.linalg.norm(palm - gc))
            if 'D0' in globals():
                self.hdisp = getattr(self, 'hdisp', {}); self.hpalm = getattr(self, 'hpalm', {}); self.hsh = getattr(self, 'hsh', {})
                self.hdisp[s] = V3((palm - gc) - np.array(rot(m['fork_bars']).to_matrix()) @ D0[s])
                self.hpalm[s] = V3(palm); self.hsh[s] = V3(m[P + s + 'Arm'][:3, 3])
            c, hs = GH.pedal['pedal_' + k]
            pc = tf(m['pedal_' + k], c[None])[0]
            self.raw['foot' + s] = 1 - smooth01(PR['foot_on'][0], PR['foot_on'][1], np.linalg.norm(m[P + s + 'ToeBase'][:3, 3] - pc))
        dh = tf(np.linalg.inv(self.Bm), self.ph_h[None] if False else np.array(self.ph_h)[None])[0]
        self.dh = (dh - np.array(pts['points']['saddleTop'])) * S        # hare's hips over its saddle top, bike axes, metres
        self.raw['seat'] = 1 - smooth01(PR['seat_on'][0], PR['seat_on'][1], self.dh[1])
        if PR.get('seat_lat'):   # the bike thrown out from under the hips (tabletop): not sitting on the saddle there
            self.raw['seat'] *= 1 - smooth01(PR['seat_lat'][0], PR['seat_lat'][1], abs(float(self.dh[0])))
        self.s_top = V3(tf(self.Bm, G.s_top[None])[0])


def bike_vec(fr, x, y, z):   # bike axes (x lateral right, y up, z forward), metres -> A-space
    return fr.lat * x + fr.up * y + fr.fwd * z


def place_foot(fr, s, alpha, sigma, fast=False):
    """foot frame on pedal k with a toe-down pitch alpha (rad) and the ball sigma (m) behind the pedal centre; the sole's lowest
    point over the pedal footprint lands foot_gap above the pedal top. -> (ankle, Wf)"""
    k = GK[s]; Pm = fr.m['pedal_' + k]; Rp = rot(Pm) @ PED0[k].inverted()
    upp = Rp @ Vector((0, 1, 0)); fwp = Rp @ Vector((1, 0, 0))
    Wf = Quaternion(upp.cross(fwp).normalized(), alpha) @ Rp @ Br[s + 'Foot']
    Wf = Quaternion(upp, PR.get('foot_yaw', 0.0) * (1 if s == 'Left' else -1)) @ Wf
    c, hs = G.pedal['pedal_' + k]
    ctr = V3(tf(Pm, c[None])[0])
    inward = -fr.lat if k == 'R' else fr.lat
    tgt = ctr - fwp * sigma + inward * PR.get('foot_in', 0.0)
    ank = tgt - Wf @ BALL[s]
    # lowest sole point over the pedal footprint (pedal local)
    Mf = Matrix.Translation(ank) @ Wf.to_matrix().to_4x4()
    Sw = tf(np4(Mf), FL[s]); L = tf(np.linalg.inv(Pm), Sw)
    msk = (np.abs(L[:, 0] - c[0]) < hs[0]) & (np.abs(L[:, 2] - c[2]) < hs[2])
    lift = -9.0
    if msk.any():
        lift = PR.get('foot_gap', 0.001) - (L[msk, 1] - c[1]).min() * S
    # pedal vertices inside the shoe: a ray down the foot from the vertex leaves through the sole -> raise by that much
    Pv = tf(Pm, G.local['pedal_' + k]); Mi = np.linalg.inv(np4(Mf)); Pl = tf(Mi, Pv)
    dn = Vector((0, -1, 0)); fdn = Wf.inverted() @ (-upp)
    for q in ([] if fast else Pl):
        h = FBVH[s].ray_cast(Vector(q), fdn, 0.08)
        if h[0] is not None and h[1].dot(fdn) > 0: lift = max(lift, h[3] - PR.get('pedal_in', 0.002))
    if lift > -9.0: ank = ank + upp * lift
    return ank, Wf


def pose(fr, st):
    """st: per-frame state {phi, hy, hz, hx, alpha:{s}, sigma:{s}, w:{...}, hoff:{s: Vector}} -> W, p, ph, info"""
    W = {n: fr.Wh[n].copy() for n in ANIM}
    W['Hips'] = fr.Wh['Hips'].copy()
    RD.own(W)
    # spine pitch (forward +) about the bike's lateral axis; the neck gives some back so the head keeps looking ahead
    phi = st['phi']; ax = -fr.lat
    acc = 0.0
    for nm, wgt in (('Spine', 0.4), ('Spine1', 0.35), ('Spine2', 0.25)):
        acc += wgt; W[nm] = Quaternion(ax, phi * acc) @ W[nm]
    W['Neck'] = Quaternion(ax, phi * (1 - PR['neck_keep']) + st.get('hp', 0.0) * 0.5) @ W['Neck']
    W['Head'] = Quaternion(ax, phi * (1 - PR['neck_keep']) + st.get('hp', 0.0)) @ W['Head']
    RD.own(W)
    ph = fr.s_top + bike_vec(fr, st['hx'], st['hy'], st['hz'])
    p = RD.fk(W, ph); info = {}
    Wfk = {n: W[n].copy() for n in W}
    # ---- legs
    for s in SIDES:
        w = st['w']['foot' + s]
        sg = -1 if s == 'Left' else 1
        up_, lo_ = s + 'UpLeg', s + 'Leg'
        if w > 0:
            ank, Wf = place_foot(fr, s, st['alpha'][s], st['sigma'][s])
            fsf = PR.get('foot_slide_frac', 0.0); uf = 1 - w
            if fsf > 0 and uf > 0:     # off the pedal: the shoe first lifts straight up off it, then blends to hare's free leg
                Rp_ = rot(fr.m['pedal_' + GK[s]]) @ PED0[GK[s]].inverted()
                ank = ank + (Rp_ @ Vector((0, 1, 0))) * (PR.get('foot_lift', 0.05) * smooth01(0, 1, min(uf / fsf, 1.0)))
                w = 1 - max(0.0, (uf - fsf) / (1 - fsf))
                w = 1 - ((lambda t: t * t * t * (t * (t * 6 - 15) + 10)) if PR.get('foot_ease5', 1) else (lambda t: t * t * (3 - 2 * t)))(1 - w)
            Hp = p[up_]
            pole = fr.fwd + fr.lat * (sg * PR['knee_out']) + fr.up * PR.get('knee_up', 0.0)
            if PR.get('pole_hips'):   # knees forward / out in the rider's own frame (the bike thrown under him)
                Rh = W['Hips'] @ Br['Hips'].inverted()
                ph_ = Rh @ Vector((1, 0, 0)) + Rh @ Vector((0, 0, 1)) * (sg * PR['knee_out']) + Rh @ Vector((0, 1, 0)) * PR.get('knee_up', 0.0)
                pole = pole.lerp(ph_, PR['pole_hips'])
            Wi = dict(W)
            E, r = two_bone(Hp, ank, LU[s], LL[s], pole)
            chain(Wi, up_, lo_, s + 'Foot', Hp, E, ank)
            Wi[s + 'Foot'] = Wf
            twist_share(Wi, lo_, s + 'Foot', PR.get('leg_twist', 0.3))
            for n in (up_, lo_, s + 'Foot'):
                q0 = Wfk[n]; q1 = Wi[n]
                if q0.dot(q1) < 0: q1 = -q1
                W[n] = q0.slerp(q1, w) if w < 1 else q1
            info['reach' + s] = r
        RD.own(W); p = RD.fk(W, ph)
    # ---- arms
    for s in SIDES:
        w = st['w']['hand' + s]
        sg = -1 if s == 'Left' else 1
        up_, lo_ = s + 'Arm', s + 'ForeArm'
        if w > 0:
            k = GK[s]; fb = fr.m['fork_bars']
            gc, gax, r_, a0, a1 = G.grip[k]
            gcw = V3(tf(fb, (gc + gax * PR.get('grip_along', 0.0))[None])[0]) + st['hoff'][s]
            Rf = rot(fb)
            Wh = Rf @ HREF[s]
            sf = PR.get('slide_frac', 0.5); u = 1 - w; ua = min(u / sf, 1.0); ub = max(0.0, (u - sf) / (1 - sf))
            # letting go / grabbing: the paw lifts straight out of its slot (spad.py), then blends to hare's free arm
            tgt = gcw + (Wh @ (-SLOT[s])) * (PR.get('slide_D', 0.075) * smooth01(0, 1, ua))
            wrist = tgt - Wh @ HC[s]
            Sp = p[up_]
            pole = fr.lat * (sg * PR['el_out']) - fr.fwd * PR['el_back'] - fr.up * PR['el_down']
            if PR.get('pole_chest'):   # elbows out / back in the rider's own chest frame (the bike thrown about under him)
                Rc = W['Spine2'] @ Br['Spine2'].inverted()
                pc_ = Rc @ Vector((0, 0, 1)) * (sg * PR['el_out']) - Rc @ Vector((1, 0, 0)) * PR['el_back'] - Rc @ Vector((0, 1, 0)) * PR['el_down']
                pole = pole.lerp(pc_, PR['pole_chest'])
            Wi = dict(W)
            E, r = two_bone(Sp, wrist, LA[s], LB[s], pole)
            chain(Wi, up_, lo_, s + 'Hand', Sp, E, wrist)
            Wi[s + 'Hand'] = Wh
            twist_share(Wi, lo_, s + 'Hand', PR.get('arm_twist', 0.5))
            for n in (up_, lo_, s + 'Hand'):
                q0 = Wfk[n]; q1 = Wi[n]
                if q0.dot(q1) < 0: q1 = -q1
                eb = ub * ub * ub * (ub * (ub * 6 - 15) + 10) if PR.get('ease5') else smooth01(0, 1, ub)
                W[n] = q1.slerp(q0, eb) if ub > 0 else q1
            info['arm' + s] = r
        RD.own(W); p = RD.fk(W, ph)
    return W, p, ph, info


def seat_c(fr, W, p):
    Wv = RD.skin(W, p, RD.r_seat)
    c, n = seat_metric(G, Wv, fr.Bm, S)
    return c


def hand_c(fr, W, p, s):
    Wv = _RD0.skin(W, p, _RD0.r_hand[s])
    k = GK[s]; fb = fr.m['fork_bars']; gc, gax, r_, a0, a1 = G.grip[k]
    tgt = tf(fb, (gc + gax * PR.get('grip_along', 0.0))[None])[0]
    return V3(tgt - Wv.mean(0))


def solve_frame(fr, st, iters=3):
    """per-frame corrections on the skinned surface: seat height, toe pitch for the reach, fist centres"""
    for it in range(iters):
        # spine pitch: the arms on the grips reach to arm_target of their length
        hs = [s for s in SIDES if st['w']['hand' + s] > 0.5]
        if hs and not st.get('phi_fixed'):
            def ar(ph_):
                st['phi'] = ph_; _, _, _, inf = pose(fr, st)
                return sum(inf['arm' + s] for s in hs) / len(hs)
            lo_, hi_ = math.radians(PR['phi_lo']), math.radians(PR['phi_hi'])
            grid = [lo_ + (hi_ - lo_) * k / 8 for k in range(9)]; gv = [ar(x) for x in grid]
            hi_ = grid[int(np.argmin(gv))]          # the arm ratio falls from phi_lo to its least: search that branch only
            if ar(lo_) < PR['arm_target']: st['phi'] = lo_
            elif ar(hi_) > PR['arm_target']: st['phi'] = hi_
            else:
                for _ in range(10):
                    mid = (lo_ + hi_) / 2
                    if ar(mid) > PR['arm_target']: lo_ = mid
                    else: hi_ = mid
                st['phi'] = (lo_ + hi_) / 2
            st['phi_ok'] = True
            # head clear of the bars / frame: tilt the head up first, then sit up (while the arms still reach)
            hcl = PR.get('head_clear', 0.0)
            if hcl > 0:
                for _ in range(40):
                    W_, p_, _, inf = pose(fr, st); c, pt = head_clear(fr, W_, p_)
                    if c >= hcl: break
                    if st['hp'] > -math.radians(PR.get('hp_max', 20)): st['hp'] -= math.radians(2.0)
                    elif sum(inf['arm' + s] for s in hs) / len(hs) < PR.get('arm_max', 0.9) and st['phi'] > lo_: st['phi'] -= math.radians(1.5)
                    else: break
                st['hclear'] = c
        # toe pitch: least alpha that keeps the contact legs under the reach cap
        for s in SIDES:
            if st['w']['foot' + s] <= 0: continue
            def reach(al):
                ank, _ = place_foot(fr, s, al, st['sigma'][s], True)
                W0 = {n: fr.Wh[n] for n in ANIM}
                return (ank - (fr.s_top + bike_vec(fr, st['hx'], st['hy'], st['hz']) + st['_upleg'][s])).length / (LU[s] + LL[s])
            lo_, hi_ = math.radians(PR.get('alpha_min', 0.0)), math.radians(PR['alpha_max'])
            rt = PR.get('reach_target')
            if PR.get('reach_band'):
                r0 = reach(0.0); rt = min(max(r0, PR['reach_band'][0]), PR['reach_band'][1])
            if rt:   # ankling: the toe pitch that keeps the hip-ankle distance nearest reach_target (a steadier knee)
                grid = [lo_ + (hi_ - lo_) * k / 24 for k in range(25)]
                vals = [abs(reach(x) - rt) for x in grid]; k = int(np.argmin(vals))
                a0_, a1_ = grid[max(k - 1, 0)], grid[min(k + 1, 24)]
                for _ in range(10):
                    m1 = a0_ + (a1_ - a0_) / 3; m2 = a1_ - (a1_ - a0_) / 3
                    if abs(reach(m1) - rt) < abs(reach(m2) - rt): a1_ = m2
                    else: a0_ = m1
                st['alpha'][s] = (a0_ + a1_) / 2
            elif reach(lo_) <= PR['leg_cap']: st['alpha'][s] = lo_
            else:
                for _ in range(12):
                    mid = (lo_ + hi_) / 2
                    if reach(mid) > PR['leg_cap']: lo_ = mid
                    else: hi_ = mid
                st['alpha'][s] = hi_
        W, p, ph, info = pose(fr, st)
        for s in SIDES: st['_upleg'][s] = p[s + 'UpLeg'] - ph
        if st['w']['seat'] > 0:
            c = seat_c(fr, W, p)
            if c is not None:
                st['hy'] += (PR['seat_sink'] - c) * st['w']['seat']
        for s in SIDES:
            if st['w']['hand' + s] > 0.5 and fr.hdisp[s].length <= PR.get('free_lo', 0.04):
                st['hoff'][s] = st['hoff'][s] + hand_c(fr, W, p, s) * 0.9; st.setdefault('hoff_ok', set()).add(s)
    return pose(fr, st)


# ---- which grip / pedal per side, hand reference on the grip (hare's stand t=0, fork_bars frame)
F0 = Frames(g, 'stand'); fr0 = Frame(F0, 0.0)
for s in SIDES:
    pm = (fr0.m[P + s + 'Hand'][:3, 3]); d = {k: np.linalg.norm(pm - tf(fr0.m['fork_bars'], GH.grip[k][0][None])[0]) for k in 'LR'}
    assert min(d, key=d.get) == GK[s], ('grip side', s, d)
HREF = {s: rot(fr0.m['fork_bars']).inverted() @ fr0.Wh[s + 'Hand'] for s in SIDES}
if PR.get('hand_rot'):
    for s in SIDES:
        e = PR['hand_rot']; sg = 1 if s == 'Left' else -1
        HREF[s] = HREF[s] @ Quaternion(Vector((1, 0, 0)), math.radians(e[0])) @ Quaternion(Vector((0, 1, 0)), math.radians(e[1] * sg)) @ Quaternion(Vector((0, 0, 1)), math.radians(e[2] * sg))
H_REF = fr0.dh.copy()        # hare's hips over its saddle top at stand t=0
D0 = {}; KA = {}
# the paw's let-go slot (spad.py): in the Hand frame, the direction that is the bike's down on the grip at hare's stand
SLOT = {}
for s in SIDES:
    gax = G.grip[GK[s]][1]; A_ = HREF[s].inverted() @ Vector(gax.tolist()); A_.normalize()
    e = (rot(fr0.m['fork_bars']) @ HREF[s]).inverted() @ (-fr0.up); e = e - e.dot(A_) * A_; SLOT[s] = e.normalized()
for s in SIDES:
    k = GK[s]; gc0 = tf(fr0.m['fork_bars'], GH.grip[k][0][None])[0]
    palm0 = (fr0.m[P + s + 'Hand'][:3, 3] + fr0.m[P + s + 'HandMiddle1'][:3, 3]) / 2
    D0[s] = np.array(rot(fr0.m['fork_bars']).to_matrix()).T @ (palm0 - gc0)
    ha = np.linalg.norm(fr0.m[P + s + 'ForeArm'][:3, 3] - fr0.m[P + s + 'Arm'][:3, 3]) + np.linalg.norm(fr0.m[P + s + 'Hand'][:3, 3] - fr0.m[P + s + 'ForeArm'][:3, 3])
    KA[s] = (LA[s] + LB[s]) / ha
print('FIT D0', {s: np.round(D0[s], 4).tolist() for s in SIDES}, 'KA', KA)
print('FIT S', S, 'hare hips over saddle', np.round(H_REF, 4), 'HC', {s: tuple(round(x, 4) for x in HC[s]) for s in SIDES})


def ramp(raw, loop, step):
    n = len(raw); out = []
    for i in range(n):
        best = 0.0
        for j in range(n):
            dj = abs(i - j)
            if loop: dj = min(dj, n - 1 - dj)
            best = max(best, raw[j] - step * dj)
        out.append(smooth01(0, 1, best))
    return out


def gsmooth(vals, loop, sig):
    n = len(vals); v = np.array(vals, float)
    if sig <= 0 or n < 3: return v
    R = int(math.ceil(3 * sig)); out = np.zeros_like(v)
    for i in range(n):
        acc = 0; ws = 0
        for j in range(-R, R + 1):
            k = i + j
            if loop: k = k % (n - 1)
            else: k = min(max(k, 0), n - 1)
            w_ = math.exp(-0.5 * (j / sig) ** 2); acc = acc + w_ * v[k]; ws += w_
        out[i] = acc / ws
    if loop: out[-1] = out[0]
    return out


def init_states(name, off=None):
    """frames, contact weights and starting states of a clip; off: {key: frames} forced free (hand out of reach)"""
    F = Frames(g, name); lp = name in LOOP
    frs = [Frame(F, t) for t in F.times]; n = len(frs)
    W_ = {}
    for kk in ['hand' + s for s in SIDES] + ['foot' + s for s in SIDES] + ['seat']:
        r = [f.raw[kk] for f in frs]
        if name in STANDING and kk == 'seat': r = [0.0] * n
        for i in (off or {}).get(kk, ()): r[i] = 0.0
        if kk.startswith('hand'):
            w = ramp(r, lp, PR.get('w_step_hand', PR['w_step']))
            if PR.get('w_sm_hand'):     # round the turn where a let-go ramp meets the grab ramp (no velocity flip)
                w = np.maximum(gsmooth(w, lp, PR['w_sm_hand']), [1.0 if x >= 0.999 else 0.0 for x in r])
            W_[kk] = [float(x) for x in w]
        elif kk.startswith('foot'):
            k_ = int(PR.get('foot_lead', 0))   # let go k frames earlier / grab k later (hare's toe leaves its pedal slowly)
            if k_: r = [min(r[max(0, i - k_): i + k_ + 1]) for i in range(n)]
            W_[kk] = ramp(r, lp, PR.get('w_step_foot', PR['w_step']))
        else:
            W_[kk] = ramp(r, lp, PR['w_step'])
    return F, lp, frs, W_


def band_smooth(v0, ws, lp):
    """smoothest path that keeps seated frames within the seat band around their solved height (smooth, clamp, repeat)"""
    v0 = np.array(v0, float); v = v0.copy(); lo_b, hi_b = PR.get('seat_band', [-0.004, 0.0045])
    for _ in range(int(PR.get('band_iter', 60))):
        v = gsmooth(v, lp, PR.get('sm_hy', 1.5))
        fb = PR.get('free_band', 0.01)
        for i, w in enumerate(ws):
            if w > 0.5: v[i] = min(max(v[i], v0[i] + lo_b), v0[i] + hi_b)
            else: v[i] = min(max(v[i], v0[i] - fb), v0[i] + fb)      # off the saddle: near hare's own (scaled) path
    return v


def new_state(fr, w):
    dh = fr.dh
    wv = PR.get('win')   # a smooth whole-window hips offset where hare's hips are off the bike's centre plane (bike thrown)
    ww = smooth01(wv['lat'][0], wv['lat'][1], abs(float(dh[0]))) if wv else 0.0
    st = _new_state(fr, w, dh)
    if wv:
        st['hx'] += wv.get('hx', 0.0) * ww; st['hy'] += wv.get('hy', 0.0) * ww; st['hz'] += wv.get('hz', 0.0) * ww
    return st


def _new_state(fr, w, dh):
    return {'phi': math.radians(PR['phi0']), 'hp': 0.0,
            'hx': float(dh[0]) * PR.get('kx', 1.0),
            'hy': PR['hy0'] + (float(dh[1]) - H_REF[1]) * PR['k_rise'] + PR.get('hy_add', 0.0),
            'hz': PR['sit_fwd'] + (-(float(dh[2]) - H_REF[2])) * PR['k_fwd'],
            'alpha': {s: 0.0 for s in SIDES}, 'sigma': {s: PR.get('sigma', 0.0) for s in SIDES},
            'w': w, 'hoff': {s: Vector() for s in SIDES},
            '_upleg': {s: RD.p0[s + 'UpLeg'] - RD.p0['Hips'] for s in SIDES}}


def qstep(a, b, lim):
    if a.dot(b) < 0: b = -b
    ang = a.rotation_difference(b).angle
    return b.copy() if ang <= lim else a.slerp(b, lim / ang)


def speed_cap(frs, states, WS, lp, infos):
    """(after cat/s09_anim.speed_cap) while a hand is past its slide (blending to hare's free arm) or a foot is off its
    pedal, each limb bone's turn per frame in the bike frame is held to hare's own turn there (the most of hare's within
    +-speed_win frames, x speed_k + speed_tol deg); root to tip (children keep their local turn), pinned frames on either
    side, a forward and a backward pass"""
    n = len(frs); win = int(PR.get('speed_win', 2)); tol = math.radians(PR.get('speed_tol', 0.3)); kk = PR.get('speed_k', 1.1)
    sf = PR.get('slide_frac', 0.5)
    for s in SIDES:
        for kind, ch in (('hand', [s + 'Arm', s + 'ForeArm', s + 'Hand']), ('foot', [s + 'UpLeg', s + 'Leg', s + 'Foot'])):
            if kind == 'hand': free = [1 - st['w']['hand' + s] > sf + 1e-6 for st in states]
            else: free = [st['w']['foot' + s] < 1 - 1e-6 for st in states]
            if not lp: free[0] = free[-1] = False
            if not any(free) or all(free): continue
            newW = {}
            for b in ch:
                Q = []
                for f in range(n):
                    bi = frs[f].qb.inverted()
                    if b == ch[0]: Q.append(bi @ WS[f][b])
                    else:
                        pb = par[b]; loc = WS[f][pb].inverted() @ WS[f][b]
                        Q.append(newW[pb][f] @ loc)
                HQ = [frs[f].qb.inverted() @ frs[f].Wh[b] for f in range(n)]
                hs = [0.0] + [min(HQ[f - 1].rotation_difference(HQ[f]).angle, 2 * math.pi - HQ[f - 1].rotation_difference(HQ[f]).angle) for f in range(1, n)]
                lim = [max(max(hs[max(1, f - win):min(n, f + win + 1)]) * kk + tol, math.radians(PR.get('speed_floor', 0.0))) for f in range(n)]
                Q2 = [q.copy() for q in Q]
                f = 1
                while f < n:
                    if not free[f]: f += 1; continue
                    a_ = f
                    while f < n and free[f]: f += 1
                    bnd = min(f, n - 1)
                    for k in range(a_, bnd): Q2[k] = qstep(Q2[k - 1], Q[k], lim[k])
                    for k in range(bnd - 1, a_ - 1, -1): Q2[k] = qstep(Q2[k + 1], Q2[k], lim[k + 1])
                newW[b] = Q2
            for f in range(n):
                if not free[f]: continue
                loc = {}
                for b in ANIM:
                    if b not in ch and par[b] in ch: loc[b] = WS[f][par[b]].inverted() @ WS[f][b]
                for b in ch: WS[f][b] = frs[f].qb @ newW[b][f]
                for b in loc: WS[f][b] = WS[f][par[b]] @ loc[b]


def main():
    out = {'bike_scale': S, 'bike_translation': g.j['nodes'][g.node('mtb_bike')]['translation'],
           'saddle_drop': PR['saddle_drop'], 'saddle_fwd': PR.get('saddle_fwd', 0.0), 'bar_drop': PR['bar_drop'],
           'rest_lr': {n: [q.x, q.y, q.z, q.w] for n, q in rest_lr.items()}, 'clips': {}}
    if ONLY and os.path.exists(OUT):
        old = json.load(open(OUT)); out['clips'] = old.get('clips', {})
    for an in g.j['animations']:
        name = an['name']
        if ONLY and name not in ONLY: continue
        PR.clear(); PR.update(PR0); PR.update(PR0.get('per_clip', {}).get(name, {}))   # per-clip settings
        off = {}
        for attempt in range(3):
            F, lp, frs, W_ = init_states(name, off); n = len(frs)
            states = []
            for i, fr in enumerate(frs):
                st = new_state(fr, {k: W_[k][i] for k in W_})
                st['hy_off'] = st['hy']
                _, _, _, inf0 = solve_frame(fr, st, PR.get('iters', 3))
                st['arm_r'] = {s: inf0.get('arm' + s, 0.0) for s in SIDES}
                states.append(st)
            # a grip the paw cannot reach (bars swung away): let go there (slide out of the slot) instead of a stretched arm
            more = False
            for s in SIDES:
                bad = [i for i, st in enumerate(states) if st['w']['hand' + s] > PR.get('reach_w', 0.999) and st['arm_r'][s] > PR.get('reach_max', 9)]
                if bad:
                    ext = int(PR.get('reach_ext', 3))
                    off.setdefault('hand' + s, set()).update(j for i in bad for j in range(max(0, i - ext), min(len(states), i + ext + 1))); more = True
            if not more: break
            print('FIT', name, 'out of reach, let go at', {k: sorted(v) for k, v in off.items()}, flush=True)
        # smooth the solved paths, then pose again with them fixed
        hy = band_smooth([s_['hy'] for s_ in states], [s_['w']['seat'] for s_ in states], lp)
        ph_raw = [s_['phi'] if s_.get('phi_ok') else None for s_ in states]
        if all(v is None for v in ph_raw): ph_raw = [math.radians(PR['phi0'])] * n
        known = [i for i, v in enumerate(ph_raw) if v is not None]
        for i in range(n):
            if ph_raw[i] is None:
                prv = [k for k in known if k < i]; nxt = [k for k in known if k > i]
                if prv and nxt: u = (i - prv[-1]) / (nxt[0] - prv[-1]); ph_raw[i] = ph_raw[prv[-1]] * (1 - u) + ph_raw[nxt[0]] * u
                else: ph_raw[i] = ph_raw[prv[-1]] if prv else ph_raw[nxt[0]]
        def low_env(v0, sig):   # smooth curve that stays at or under v0 (the head-clearance limits are upper bounds)
            v0 = np.array(v0, float); v = v0.copy()
            for _ in range(int(PR.get('env_iter', 40))): v = np.minimum(gsmooth(v, lp, sig), v0)
            return gsmooth(v, lp, 0.6)
        phis = low_env(ph_raw, PR.get('sm_phi', 2.0)) if PR.get('head_clear', 0) > 0 else gsmooth(ph_raw, lp, PR.get('sm_phi', 2.0))
        hps = low_env([s_['hp'] for s_ in states], PR.get('sm_phi', 2.0))
        for i, s_ in enumerate(states): s_['hp'] = float(hps[i])
        for s in SIDES:
            al = gsmooth([s_['alpha'][s] for s_ in states], lp, PR.get('sm_alpha', 1.0))
            al = np.maximum(al, [s_['alpha'][s] for s_ in states]) if PR.get('alpha_keepmax', 1) else al
            al = gsmooth(al, lp, PR.get('sm_alpha2', 0.7))
            kn = [i for i, s_ in enumerate(states) if s in s_.get('hoff_ok', ())]
            hv = [s_['hoff'][s] for s_ in states]
            if kn:   # frames without a measured fist (letting go): the hand offset of the nearest measured frames
                for i in range(n):
                    if i in kn: continue
                    prv = [k_ for k_ in kn if k_ < i]; nxt = [k_ for k_ in kn if k_ > i]
                    if prv and nxt: u_ = (i - prv[-1]) / (nxt[0] - prv[-1]); hv[i] = hv[prv[-1]] * (1 - u_) + hv[nxt[0]] * u_
                    else: hv[i] = hv[prv[-1]] if prv else hv[nxt[0]]
            hx = [gsmooth([v[c] for v in hv], lp, PR.get('sm_hand', 0.7)) for c in range(3)]
            for i, s_ in enumerate(states):
                s_['alpha'][s] = float(al[i]); s_['hoff'][s] = Vector((hx[0][i], hx[1][i], hx[2][i]))
        keys = {}; infos = []; WS = []; PHS = []
        for i, (fr, st) in enumerate(zip(frs, states)):
            st['hy'] = float(hy[i]); st['phi'] = float(phis[i])
            W, p, ph, info = pose(fr, st)
            info['phi'] = round(math.degrees(st['phi']), 1); info['hp'] = round(math.degrees(st['hp']), 1)
            info['hclear'] = round(head_clear(fr, W, p)[0] * 1000, 1)
            c = seat_c(fr, W, p) if st['w']['seat'] > 0.5 else None
            info.update({'seat': c, 'hy': st['hy'], 'alpha': {s: round(math.degrees(st['alpha'][s]), 1) for s in SIDES}, 'w': st['w']})
            for s in SIDES:
                if st['w']['hand' + s] > 0.5: info['hand' + s] = round(hand_c(fr, W, p, s).length, 4)
            infos.append(info); WS.append(W); PHS.append(ph)
        if PR.get('speed_cap'): speed_cap(frs, states, WS, lp, infos)
        for W, ph in zip(WS, PHS):
            for nm in ANIM:
                if nm == 'Hips': keys.setdefault('Hips|translation', []).append(list(ph))
                L = W[nm] if par[nm] is None else W[par[nm]].inverted() @ W[nm]
                keys.setdefault(nm + '|rotation', []).append([L.x, L.y, L.z, L.w])
        for kk, vals in keys.items():
            if kk.endswith('rotation'):
                for i in range(1, len(vals)):
                    if sum(x * y for x, y in zip(vals[i], vals[i - 1])) < 0: vals[i] = [-x for x in vals[i]]
        if lp:
            for kk, vals in keys.items(): vals[-1] = list(vals[0])
        out['clips'][name] = {'times': F.times, 'keys': keys, 'info': infos}
        rs = [v for inf in infos for k, v in inf.items() if k.startswith('reach')]
        ar = [v for inf in infos for k, v in inf.items() if k.startswith('arm')]
        sc_ = [inf['seat'] for inf in infos if inf['seat'] is not None]
        al_ = [max(inf['alpha'].values()) for inf in infos]
        hd = [v for inf in infos for k, v in inf.items() if k.startswith('hand')]
        print('FIT', name, n, 'phi %.0f..%.0f' % (min(inf['phi'] for inf in infos), max(inf['phi'] for inf in infos)), 'reach max %.3f' % max(rs or [0]), 'arm %.2f..%.2f' % (min(ar or [0]), max(ar or [0])),
              'seat ' + str((round(min(sc_) * 1000, 1), round(max(sc_) * 1000, 1)) if sc_ else '-'), 'alpha max %.0f' % max(al_), 'hp min %.0f hclear min %.1f' % (min(inf['hp'] for inf in infos), min(inf['hclear'] for inf in infos)), 'hand %.1f mm' % (max(hd or [0]) * 1000), flush=True)
    json.dump(out, open(OUT, 'w'))


if __name__ == "__main__":
    main()
