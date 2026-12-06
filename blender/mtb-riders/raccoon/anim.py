# anim.py <hare_dec.glb> <rig.json> <hare_points.json> <params.json> <out anim.json>
# Retargets hare-ride's 20 clips onto the raccoon (direction-matched world rotations, raccoon bone lengths),
# bike scaled to s_r, then per frame: seat offset, spine pitch for arm reach, two-bone IK hands->grips and feet->pedal tops
# (blended by hare's own contact), and writes glTF node-local keys in hare's channel layout.
import sys, json, math
sys.path.insert(0, r'C:/Users/micha/Pictures/Claude Folder/Main Session/fs-int/blender/mtb-ready')
from rd_lib import Gltf, world, local_trs
from mathutils import Matrix, Vector, Quaternion
a = sys.argv[sys.argv.index('--') + 1:]
HARE, RIGJ, PTS, PARJ, OUT = a[:5]
g = Gltf(HARE); gb = Gltf(HARE)
R = json.load(open(RIGJ)); PR = json.load(open(PARJ)); PT = json.load(open(PTS))['points']
S_H = g.j['nodes'][g.node('mtb_bike')]['scale'][0]; S_R = PR['bike_scale']; K = S_R / S_H
bn = gb.j['nodes'][gb.node('mtb_bike')]; ty_h = bn['translation'][1]; trick_y = g.j['nodes'][g.node('trick')]['translation'][1]
bn['translation'] = [0, -trick_y + (ty_h + trick_y) * K, 0]; bn['scale'] = [S_R] * 3
P = 'mixamorig:'
order = R['order']; par = R['parent']
Br = {n: Quaternion(R['q'][n]) for n in order}
lt = {n: Vector(R['lt'][n]) for n in order}
ANIM = ['Hips', 'LeftUpLeg', 'LeftLeg', 'LeftFoot', 'RightUpLeg', 'RightLeg', 'RightFoot', 'Spine', 'Spine1', 'Spine2', 'LeftArm', 'LeftForeArm', 'LeftHand', 'Neck', 'Head', 'RightArm', 'RightForeArm', 'RightHand']
MATCH = set(ANIM)
# own joints: rigid with their parent as in the raccoon's bind
rest_lr = {}
for n in order:
    rest_lr[n] = Br[n] if par[n] is None else Br[par[n]].inverted() @ Br[n]
def V(x): return Vector(x)
# bike contact points in their node's local frame (hare rest; the local coords do not depend on the bike scale)
def wrest(gg, name): return world(gg, None, gg.node(name), 0.0)
bikeW = wrest(g, 'mtb_bike')
loc = {}
for side, key in (('L', 'gripL'), ('R', 'gripR')):
    loc['grip' + side] = ('fork_bars', wrest(g, 'fork_bars').inverted() @ bikeW @ V(PT[key]))
for side in ('L', 'R'):
    pd = PT['pedal_' + side]; c = pd['meshCentre']
    loc['ped' + side] = ('pedal_' + side, wrest(g, 'pedal_' + side).inverted() @ bikeW @ V((c[0], pd['top'], c[2])))
loc['saddle'] = ('mtb_bike', V(PT['saddleTop']))
def bikept(gg, clip, t, key, Ai):
    node, l = loc[key]; return Ai @ (world(gg, clip, gg.node(node), t) @ l)
def nodeR(gg, clip, t, name, Ai):
    return (Ai @ world(gg, clip, gg.node(name), t)).to_quaternion()
STATE = {}
def unwrap(key, ang):
    """keep an angle continuous with its value on the previous key (final bake pass only)"""
    if not CUR.get('final'): return ang
    pv = STATE.get(key)
    if pv is not None:
        ang = min((ang, ang + 2 * math.pi, ang - 2 * math.pi), key=lambda x: abs(x - pv))
    STATE[key] = ang
    return ang
def twist_follow(Wlo, Wend, k, key=None):
    """turn the lower bone about its own axis so it takes a share k of the end bone's twist (no wrist / ankle wringing)"""
    L = Wlo.inverted() @ Wend
    if abs(L.w) + abs(L.y) < 1e-6: return Wlo
    th = 2 * math.atan2(L.y, L.w)                 # twist about the bone's own Y
    th = math.atan2(math.sin(th), math.cos(th))
    if key: th = unwrap(key, th)
    return Wlo @ Quaternion(Vector((0, 1, 0)), th * k)
def two_bone(S, M0, T, a_, b_, pole=None, key=None):
    d0 = (T - S); d = d0.length
    dd = min(max(d, abs(a_ - b_) + 1e-4), (a_ + b_) * 0.9995)
    u = d0.normalized()
    x = (a_ * a_ - b_ * b_ + dd * dd) / (2 * dd); h = math.sqrt(max(a_ * a_ - x * x, 0.0))
    n = (M0 - S); n = n - n.dot(u) * u
    if pole is not None:   # bend plane: the FK limb's own (free limb) blended to a fixed pole (limb on the bike) by the contact weight
        pv, wp = pole
        pp = pv - pv.dot(u) * u
        pp.normalize()
        nf = n.normalized() if n.length > 1e-4 else pp
        ang = math.atan2(u.dot(nf.cross(pp)), nf.dot(pp))
        if key: ang = unwrap(key, ang)
        n = Quaternion(u, ang * wp) @ nf          # turn about the limb line: never passes through zero
    if n.length < 1e-6: n = Vector((1, 0, 0))
    n.normalize()
    hinge = u.cross(n).normalized()
    return S + u * x + n * h, d / (a_ + b_), hinge
def hinge_rot(cur, tgt, ax):
    """rotation taking direction cur onto tgt: a swing into the bend plane, then a turn about the hinge axis (stable at 180 deg)"""
    cur = cur.normalized(); tgt = tgt.normalized()
    c = cur - cur.dot(ax) * ax
    if c.length < 1e-5: return cur.rotation_difference(tgt)
    c.normalize(); q1 = cur.rotation_difference(c)
    t = tgt - tgt.dot(ax) * ax; t.normalize()
    return Quaternion(ax, math.atan2(ax.dot(c.cross(t)), c.dot(t))) @ q1
def smooth01(e0, e1, x):
    t = min(1, max(0, (x - e0) / (e1 - e0))); return t * t * (3 - 2 * t)
Z = Vector((0, 0, 1))
def fk(W, phips):
    p = {}
    for n in order:
        p[n] = phips.copy() if par[n] is None else p[par[n]] + W[par[n]] @ lt[n]
    return p
def own(W):
    for n in order:
        if n not in MATCH and par[n] is not None:
            W[n] = W[par[n]] @ rest_lr[n]
CUR = {'back': 0.0}
def pose_frame(clip, t, phi, side_map, drop=0.0, wov=None):
    Ai = world(g, clip, g.node('Armature'), t).inverted()
    Aib = world(gb, clip, gb.node('Armature'), t).inverted()
    W = {}; Ph = {}
    for n in order:
        Mh = Ai @ world(g, clip, g.node(P + n), t)
        Ph[n] = Mh.translation.copy()
        if n in MATCH: W[n] = Mh.to_quaternion()
    W['Hips'] = Br['Hips'].copy()
    own(W)
    # hips: hare's hips in the k-scaled bike frame + seat offset along the bike's own up / forward
    Rb = nodeR(gb, clip, t, 'mtb_bike', Aib) @ nodeR(gb, None, 0, 'mtb_bike', world(gb, None, gb.node('Armature'), 0).inverted()).inverted()
    ph = Ph['Hips'] * K + Rb @ Vector((PR['seat_fwd'] - CUR['back'], PR['seat_up'], 0))
    if drop:
        if PR.get('drop_dir', 'up') == 'pedals':
            mid = (bikept(gb, clip, t, 'pedL', Aib) + bikept(gb, clip, t, 'pedR', Aib)) * 0.5
            ph = ph + (mid - ph).normalized() * drop
        else:
            ph = ph - Rb @ Vector((0, drop, 0))
    # spine pitch (forward = head toward +X): rotate about the armature Z through each joint
    if phi:
        for nm, w in (('Spine', PR['spine_w'][0]), ('Spine1', PR['spine_w'][1]), ('Spine2', PR['spine_w'][2])):
            pass
        acc = 0.0
        for nm, w in (('Spine', PR['spine_w'][0]), ('Spine1', PR['spine_w'][1]), ('Spine2', PR['spine_w'][2])):
            acc += w; W[nm] = Quaternion(Z, -phi * acc) @ W[nm]
        W['Neck'] = Quaternion(Z, -phi * PR['neck_keep']) @ W['Neck']
        own(W)
    p = fk(W, ph)
    info = {'phi': phi, 'drop': drop}
    # ---- arms
    for side in ('Left', 'Right'):
        gk = side_map[side]
        grip_r = bikept(gb, clip, t, 'grip' + gk, Aib); grip_h = bikept(g, clip, t, 'grip' + gk, Ai)
        palm_h = (Ph[side + 'Hand'] + Ph[side + 'HandMiddle1']) * 0.5
        dh = (palm_h - grip_h).length
        w = 1 - smooth01(PR['hand_on'], PR['hand_off'], dh)
        if wov: w = wov['arm' + side[0]]
        palm_fk = (p[side + 'Hand'] + p[side + 'HandMiddle1']) * 0.5
        tgt_ik = grip_r + (palm_h - grip_h) * K * PR['palm_keep']
        tgt = palm_fk.lerp(tgt_ik, w)
        wrist = tgt - W[side + 'Hand'] @ (lt[side + 'HandMiddle1'] * 0.5)
        Sh = p[side + 'Arm']; a_ = lt[side + 'ForeArm'].length; b_ = lt[side + 'Hand'].length
        sg = -1 if side == 'Left' else 1
        pole = (W['Spine2'] @ Br['Spine2'].inverted()) @ Vector((-0.6, -0.5, 0.6 * sg)).normalized()
        M, ratio, hg = two_bone(Sh, p[side + 'ForeArm'], wrist, a_, b_, (pole, w), side + 'Arm_pole')
        up, lo_ = side + 'Arm', side + 'ForeArm'
        sw = (W[up] @ lt[lo_]).rotation_difference(M - Sh)
        W[up] = sw @ W[up]; W[lo_] = W[up] @ rest_lr[lo_]   # forearm from the upper arm (raccoon bind), bent about the hinge
        W[lo_] = hinge_rot(W[lo_] @ lt[side + 'Hand'], wrist - M, hg) @ W[lo_]
        W[lo_] = twist_follow(W[lo_], W[side + 'Hand'], PR.get('arm_twist', 0.6), side + 'Arm_tw')
        own(W); p = fk(W, ph)
        rh = (Ph[side + 'Hand'] - Ph[side + 'Arm']).length / ((Ph[side + 'ForeArm'] - Ph[side + 'Arm']).length + (Ph[side + 'Hand'] - Ph[side + 'ForeArm']).length)
        info['arm' + side[0]] = (round(w, 3), round(ratio, 4), round(dh, 4), round(rh, 4))
    # ---- legs
    for side in ('Left', 'Right'):
        pk = side_map['ped' + side]
        ped_r = bikept(gb, clip, t, 'ped' + pk, Aib); ped_h = bikept(g, clip, t, 'ped' + pk, Ai)
        dh = (Ph[side + 'ToeBase'] - ped_h).length
        w = 1 - smooth01(PR['foot_on'], PR['foot_off'], dh)
        if wov: w = wov['leg' + side[0]]
        Rp = nodeR(gb, clip, t, 'pedal_' + pk, Aib) @ nodeR(gb, None, 0, 'pedal_' + pk, world(gb, None, gb.node('Armature'), 0).inverted()).inverted()
        Wf_ik = Rp @ Br[side + 'Foot']
        Wf = W[side + 'Foot'].slerp(Wf_ik, w) if w > 0 else W[side + 'Foot']
        if W[side + 'Foot'].dot(Wf_ik) < 0 and w > 0: Wf = W[side + 'Foot'].slerp(-Wf_ik, w)
        W[side + 'Foot'] = Wf; own(W); p = fk(W, ph)
        up_p = Rp @ Vector((0, 1, 0))
        toe_ik = ped_r + up_p * PR['toe_h'] + (Rp @ Vector((PR['toe_fwd'], 0, 0))) + Rb @ Vector((0, 0, PR.get('foot_out', 0.0) * (-1 if side == 'Left' else 1)))
        toe_tgt = p[side + 'ToeBase'].lerp(toe_ik, w)
        Hp = p[side + 'UpLeg']; a_ = lt[side + 'Leg'].length; b_ = lt[side + 'Foot'].length
        ankle = toe_tgt - Wf @ lt[side + 'ToeBase']
        lmax = PR.get('leg_max', 0.99) * (a_ + b_)
        if (ankle - Hp).length > lmax: ankle = Hp + (ankle - Hp).normalized() * lmax
        sg = -1 if side == 'Left' else 1
        pole = Rb @ Vector((1.0, 0.0, 0.12 * sg)).normalized()
        M, ratio, hg = two_bone(Hp, p[side + 'Leg'], ankle, a_, b_, (pole, w), side + 'Leg_pole')
        up, lo_ = side + 'UpLeg', side + 'Leg'
        sw = (W[up] @ lt[lo_]).rotation_difference(M - Hp)
        W[up] = sw @ W[up]; W[lo_] = W[up] @ rest_lr[lo_]
        W[lo_] = hinge_rot(W[lo_] @ lt[side + 'Foot'], ankle - M, hg) @ W[lo_]
        W[lo_] = twist_follow(W[lo_], Wf, PR.get('leg_twist', 0.3), side + 'Leg_tw')
        W[side + 'Foot'] = Wf
        own(W); p = fk(W, ph)
        info['leg' + side[0]] = (round(w, 3), round(ratio, 4), round(dh, 4))
    # contacts achieved (raccoon)
    for side in ('Left', 'Right'):
        gk = side_map[side]; pk = side_map['ped' + side]
        info['cH' + side[0]] = round(((p[side + 'Hand'] + p[side + 'HandMiddle1']) * 0.5 - bikept(gb, clip, t, 'grip' + gk, Aib)).length, 4)
        info['cF' + side[0]] = round((p[side + 'ToeBase'] - bikept(gb, clip, t, 'ped' + pk, Aib)).length, 4)
    info['seat'] = round((p['Hips'] - bikept(gb, clip, t, 'saddle', Aib)).length, 4)
    return W, p, ph, info
def solve_frame(clip, t, side_map, wov=None):
    """hips drop so the contact legs reach (<= leg_reach), then the spine pitch that puts the contact arms at arm_target"""
    def legs(drop):
        _, _, _, inf = pose_frame(clip, t, 0.0, side_map, drop, wov)
        r = [inf['leg' + s][1] for s in 'LR' if inf['leg' + s][0] > 0.5]
        return max(r) if r else 0.0
    drop = 0.0
    if legs(0.0) > PR['leg_reach']:
        lo_, hi_ = 0.0, PR['drop_max']
        for _ in range(14):
            m = (lo_ + hi_) / 2
            if legs(m) > PR['leg_reach']: lo_ = m
            else: hi_ = m
        drop = hi_
    def cost(phi, back):
        CUR['back'] = back
        _, _, _, inf = pose_frame(clip, t, phi, side_map, drop, wov)
        c = ((phi - math.radians(PR['phi_pref'])) / math.radians(PR['phi_soft'])) ** 2 + (back / PR.get('back_soft', 0.04)) ** 2
        for s_ in 'LR':
            if inf['arm' + s_][0] <= 0.5: continue
            r = inf['arm' + s_][1]
            tg = min(max(inf['arm' + s_][3] * PR['arm_k'], PR['arm_lo']), PR['arm_hi'])
            c += ((r - tg) / 0.05) ** 2 + (max(0.0, PR['arm_min'] - r) / 0.02) ** 2 + (max(0.0, r - 0.97) / 0.01) ** 2
        return c
    table = [cost(math.radians(f), bk) for f, bk in STATES]
    CUR['back'] = 0.0
    return drop, table
STATES = [(f, bk) for f in range(-85, 51, 5) for bk in (0.0, 0.02, 0.04, 0.06, 0.08)]
def viterbi(tables):
    """smoothest low-cost path through the (spine pitch, hips back) states"""
    n = len(tables); S = len(STATES)
    def tr(i, j):
        return ((STATES[i][0] - STATES[j][0]) / PR.get('phi_step', 6.0)) ** 2 + ((STATES[i][1] - STATES[j][1]) / 0.01) ** 2
    TR = [[tr(i, j) for j in range(S)] for i in range(S)]
    acc = list(tables[0]); bp = []
    for k in range(1, n):
        nb = []; na = []
        for j in range(S):
            i = min(range(S), key=lambda i_: acc[i_] + TR[i_][j]); nb.append(i); na.append(acc[i] + TR[i][j] + tables[k][j])
        bp.append(nb); acc = na
    j = min(range(S), key=lambda j_: acc[j_]); path = [j]
    for k in range(n - 2, -1, -1):
        j = bp[k][j]; path.append(j)
    path.reverse()
    return [STATES[j] for j in path]
def fill_smooth(vals, loop, default, win, avg=2):
    n = len(vals)
    if all(v is None for v in vals): return [default] * n
    known = [i for i, v in enumerate(vals) if v is not None]
    out = []
    for i in range(n):
        if vals[i] is not None: out.append(vals[i]); continue
        prv = [k for k in known if k < i]; nxt = [k for k in known if k > i]
        if loop:
            if not prv: prv = [known[-1] - n]
            if not nxt: nxt = [known[0] + n]
        if prv and nxt:
            a_, b_ = prv[-1], nxt[0]; u = (i - a_) / (b_ - a_)
            out.append(vals[a_ % n] * (1 - u) + vals[b_ % n] * u)
        else:
            out.append(vals[prv[-1]] if prv else vals[nxt[0]])
    def at(arr, i): return arr[i % n] if loop else arr[min(max(i, 0), n - 1)]
    if win:
        out = [max(at(out, i + j) for j in range(-win, win + 1)) for i in range(n)]
    out = [sum(at(out, i + j) for j in range(-avg, avg + 1)) / (2 * avg + 1) for i in range(n)]
    if loop and n > 1: out[-1] = out[0]
    return out
# which grip / pedal each side uses (nearest at stand t=0, hare)
st = g.clip('stand'); Ai0 = world(g, st, g.node('Armature'), 0).inverted()
side_map = {}
for side in ('Left', 'Right'):
    ph_ = (Ai0 @ world(g, st, g.node(P + side + 'Hand'), 0)).translation
    side_map[side] = min('LR', key=lambda k: (bikept(g, st, 0, 'grip' + k, Ai0) - ph_).length)
    pt_ = (Ai0 @ world(g, st, g.node(P + side + 'ToeBase'), 0)).translation
    side_map['ped' + side] = min('LR', key=lambda k: (bikept(g, st, 0, 'ped' + k, Ai0) - pt_).length)
print('ANIM side map', side_map, 'K', K)
LOOP = {'stand', 'pedal', 'tuck', 'pump', 'air', 'idle_start', 'ready'}
out = {'bike_scale': S_R, 'bike_translation': bn['translation'], 'K': K, 'side_map': side_map, 'rest_lr': {n: [q.x, q.y, q.z, q.w] for n, q in rest_lr.items()}, 'clips': {}}
clips = PR.get('only') or [an['name'] for an in g.j['animations']]
for an in g.j['animations']:
    name = an['name']
    if name not in clips: continue
    clip = g.clip(name)
    times = max((v[0] for v in clip.values()), key=len)
    times = [float(x) for x in times]
    lp = name in LOOP
    # contact weights: hare's own (per key), then widened so every release / grab ramps over ~1/w_step keys
    CUR['back'] = 0.0
    raw = [pose_frame(clip, t, 0.0, side_map, 0.0)[3] for t in times]
    n_ = len(times); wovs = [{} for _ in range(n_)]
    for kk in ('armL', 'armR', 'legL', 'legR'):
        r = [inf[kk][0] for inf in raw]
        for i in range(n_):
            best = 0.0
            for j in range(n_):
                dj = abs(i - j)
                if lp: dj = min(dj, n_ - 1 - dj)
                best = max(best, r[j] - PR.get('w_step', 0.25) * dj)
            wovs[i][kk] = smooth01(0, 1, best)
    sol = [solve_frame(clip, t, side_map, wv) for t, wv in zip(times, wovs)]
    drops = fill_smooth([d for d, _ in sol], lp, 0.0, PR['phi_win'])
    path = viterbi([tb for _, tb in sol])
    phis = fill_smooth([math.radians(f) for f, _ in path], lp, 0.0, 0, 1)
    backs = fill_smooth([bk for _, bk in path], lp, 0.0, 0, 1)
    keys = {}; infos = []
    STATE.clear(); CUR['final'] = True
    for t, phi, drop, wov, bk in zip(times, phis, drops, wovs, backs):
        CUR['back'] = bk
        W, p, ph, info = pose_frame(clip, t, phi, side_map, drop, wov); info['back'] = bk
        infos.append(info)
        for nm in ANIM:
            if nm == 'Hips':
                keys.setdefault('Hips|translation', []).append(list(ph))
            else:
                L = W[par[nm]].inverted() @ W[nm]
                keys.setdefault(nm + '|rotation', []).append([L.x, L.y, L.z, L.w])
    CUR["final"] = False
    for kk, vals in keys.items():
        if kk.endswith('rotation'):
            for i in range(1, len(vals)):
                if sum(x * y for x, y in zip(vals[i], vals[i - 1])) < 0: vals[i] = [-x for x in vals[i]]
    out['clips'][name] = {'times': times, 'keys': keys, 'info': infos}
    wc = {}
    for inf in infos:
        for s in 'LR':
            if inf['arm' + s][0] > 0.99: wc['hand'] = max(wc.get('hand', 0), inf['cH' + s]); wc['armR'] = max(wc.get('armR', 0), inf['arm' + s][1]); wc['armRmin'] = min(wc.get('armRmin', 9), inf['arm' + s][1]); wc['hareR'] = max(wc.get('hareR', 0), inf['arm' + s][3])
            if inf['leg' + s][0] > 0.99: wc['foot'] = max(wc.get('foot', 0), inf['cF' + s]); wc['legR'] = max(wc.get('legR', 0), inf['leg' + s][1])
        wc['seat_min'] = min(wc.get('seat_min', 9), inf['seat']); wc['phi_max'] = max(wc.get('phi_max', -99), math.degrees(inf['phi'])); wc['phi_min'] = min(wc.get('phi_min', 99), math.degrees(inf['phi'])); wc['drop'] = max(wc.get('drop', 0), inf['drop']); wc['back'] = max(wc.get('back', 0), inf['back'])
    print('ANIM', name, len(times), {k: round(v, 4) for k, v in wc.items()})
json.dump(out, open(OUT, 'w'))
