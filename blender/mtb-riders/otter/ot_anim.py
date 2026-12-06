# ot_anim.py - Ollie (otter) step 4: the skeleton's glTF data and the 20 clips retargeted from hare-ride.glb, IK-fitted to the bike.
#   blender -b --factory-startup -P ot_anim.py -- <hare-raw.glb> <hare-dec.glb> <ot_body.npz> <joints_bw.json> <out.json> [bike_scale]
# hare-raw.glb = hare-ride.glb with meshopt expanded (blender/mtb-ready/decode.mjs); hare-dec.glb = glbio.mjs decode (float mesh).
# Frames: "A" = the Armature node's local frame (glTF axes, the rider faces +X, up +Y, left -Z), as in hare's file.
#
# Retarget (rest-pose relative): every otter bone gets a bind orientation B_k = F_k * Wh_k, where Wh_k is hare's rest
# world orientation and F_k turns hare's bone frame (bone direction + a side vector: forward for spine/legs, up for feet,
# the index-finger side of the hand for the arm chain) onto the otter's. Then the otter's local rotations can be hare's own
# local rotations (rest and every key): the otter's bones point where hare's point, with the otter's lengths.
# The Hips translation is hare's scaled by k = bike_scale / 0.902 about the ground, shifted so the otter's sit point
# (the crotch) lands where hare's lands; the bike (hare's, scale bike_scale) scales about the same ground point.
# IK, per frame of every clip (two-bone, analytic, elbow/knee plane from hare's): wherever hare's palm is on the grip
# (< 3 cm, fading out to 6 cm) the otter's palm goes to hare's palm point in fork_bars space; wherever hare's ball of
# the foot is on the pedal (< 6.5 cm, fading out to 10 cm) the otter's ToeBase goes to hare's ToeBase point in pedal space.
# Hands and feet keep hare's world orientation. Off the bike (nohander, superman, cheer, spot_*, ...) the limbs keep the
# retargeted pose: hare's directions with the otter's lengths.
import bpy, sys, os, json, math
import numpy as np
from mathutils import Matrix, Quaternion, Vector
sys.path.insert(0, r'C:/Users/micha/Pictures/Claude Folder/Blender Lanes/work/c-wt/blender/mtb-ready')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'mtb-ready'))
from rd_lib import Gltf, world, sample, trs_matrix

a = sys.argv[sys.argv.index('--') + 1:]
HRAW, HDEC, BODY, JBW, OUT = a[:5]
S_BIKE = float(a[5]) if len(a) > 5 else 1.0
S_HARE = 0.902
K = S_BIKE / S_HARE
SPINE_BACK = math.radians(float(os.environ.get('OT_SPINE_BACK', '35')))
ELB = [float(x) for x in os.environ.get('OT_ELB', '0.15,1.0,0.5').split(',')]
CLEAR = float(os.environ.get('OT_CLEAR', '0.02'))   # bar centreline to the skin (not hands / forearms)
MAX_EXTRA = math.radians(float(os.environ.get('OT_MAX_EXTRA', '30')))
HINT_MODE = os.environ.get('OT_HINT', 'slerp')
HAND_WIN = int(os.environ.get('OT_HAND_WIN', '2'))
HAND_OUT = float(os.environ.get('OT_HAND_OUT', '0.0025'))
SPW = [float(x) for x in os.environ.get('OT_SPW', '0.15,0.25,0.6').split(',')]
P_ = 'mixamorig:'
g = Gltf(HRAW)
gd = Gltf(HDEC)
J = {k: Vector((-v[1], v[2], -v[0])) for k, v in json.load(open(JBW)).items() if not k.startswith('_')}   # Blender ride frame -> A
body = np.load(BODY)
ORDER = [str(x) for x in body['order']]
NI = {n: g.node(P_ + n) for n in ORDER}
PAR = {n: g.names[g.parent[NI[n]]].replace(P_, '') for n in ORDER}
CHILD = {'Hips': 'Spine', 'Spine': 'Spine1', 'Spine1': 'Spine2', 'Spine2': 'Neck', 'Neck': 'Head', 'Head': 'HeadTop_End'}
for s in ('Left', 'Right'):
    CHILD.update({s + 'Shoulder': s + 'Arm', s + 'Arm': s + 'ForeArm', s + 'ForeArm': s + 'Hand', s + 'Hand': s + 'HandMiddle1',
                  s + 'UpLeg': s + 'Leg', s + 'Leg': s + 'Foot', s + 'Foot': s + 'ToeBase', s + 'ToeBase': s + 'Toe_End'})
    for f in ('Thumb', 'Index', 'Middle', 'Ring', 'Pinky'):
        for i in (1, 2, 3): CHILD[f'{s}Hand{f}{i}'] = f'{s}Hand{f}{i + 1}'
TOPO = []                      # parents first
def _add(n):
    if n in TOPO: return
    if PAR[n] in ORDER: _add(PAR[n])
    TOPO.append(n)
for n in ORDER: _add(n)
q4 = lambda r: Quaternion((r[3], r[0], r[1], r[2]))
qv = lambda q: [q.x, q.y, q.z, q.w]

# ---- hare rest (A frame) ----
Hr = {}; Hp = {}
for n in TOPO:
    t, r, s = g.rest(NI[n]); q = q4(r)
    if PAR[n] in ORDER:
        Hr[n] = Hr[PAR[n]] @ q; Hp[n] = Hp[PAR[n]] + Hr[PAR[n]] @ Vector(t)
    else:
        Hr[n] = q; Hp[n] = Vector(t)
def dir_of(Pp, n):
    c = CHILD.get(n)
    if c: return (Pp[c] - Pp[n]).normalized()
    return (Pp[n] - Pp[PAR[n]]).normalized()
def side_of(Pp, n):
    if 'Hand' in n or 'Arm' in n or 'Shoulder' in n:
        sd = 'Left' if n.startswith('Left') else 'Right'
        return (Pp[sd + 'HandIndex1'] - Pp[sd + 'HandPinky1']).normalized()
    if 'Foot' in n or 'Toe' in n: return Vector((0, 1, 0))
    return Vector((1, 0, 0))
def frame(d, s):
    s = (s - d * s.dot(d)).normalized(); return Matrix((d, s, d.cross(s))).transposed()
F = {}; B = {}
for n in TOPO:
    Fh = frame(dir_of(Hp, n), side_of(Hp, n)); Fo = frame(dir_of(J, n), side_of(J, n))
    F[n] = (Fo @ Fh.transposed()).to_quaternion()
    B[n] = F[n] @ Hr[n]
TL = {}                         # otter local translations (constant)
for n in TOPO:
    TL[n] = (B[PAR[n]].inverted() @ (J[n] - J[PAR[n]])) if PAR[n] in ORDER else J[n].copy()
LEN = lambda n: TL[n].length

# finger curl in the otter's rest (the fingers are not in the clips): about (finger dir x palm normal)
PALM_N = Vector((1, 0, 0))      # the otter's palms face forward in the T-pose (A frame +X)
CURL = {'1': 38, '2': 48, '3': 38}; THUMB = {'1': 10, '2': 22, '3': 18}
REST = {}
for n in TOPO:
    REST[n] = q4(g.rest(NI[n])[1])
    if 'Hand' in n and n[-1] in '123' and n.replace('Left', '').replace('Right', '')[:4] == 'Hand':
        d = dir_of(J, n); ax = d.cross(PALM_N)
        if ax.length < 1e-6: continue
        ang = (THUMB if 'Thumb' in n else CURL)[n[-1]]
        REST[n] = REST[n] @ Quaternion(B[n].inverted() @ ax.normalized(), math.radians(ang))

# ---- sit points (rest, A frame): the crotch ----
def crotch_A(pos_world, xc=0.0):
    P = np.asarray(pos_world)
    m = (np.abs(P[:, 0] - xc) < 0.012) & (P[:, 1] > 0.15) & (P[:, 1] < 0.6) & (P[:, 2] > -0.03)
    i = np.nonzero(m)[0][np.argmin(P[m, 1])]
    w = P[i]; return Vector((w[2], w[1], -w[0]))      # world (x,y,z) -> A (z, y, -x)
mi = [i for i, n in enumerate(gd.j['nodes']) if 'skin' in n][0]
hpos = gd.acc(gd.j['meshes'][gd.j['nodes'][mi]['mesh']]['primitives'][0]['attributes']['POSITION'])
sit_h = crotch_A(hpos, 0.0) - Hp['Hips']
sit_o = crotch_A(body['pos'], 0.006) - J['Hips']
print('OT sit offset hare', [round(x, 4) for x in sit_h], 'otter', [round(x, 4) for x in sit_o])

# ---- the scene (trick frame) ----
TA = trs_matrix(*g.rest(g.node('Armature')))
TAi = TA.inverted()
ib = g.node('mtb_bike'); tb, rb, sb = g.rest(ib)
trickT = g.rest(g.node('trick'))[0][1]
BIKE_T = [0.0, -trickT + (trickT + tb[1]) * K, 0.0]
def bike_node(clip, name, t, otter):
    """node world in the trick frame; otter: mtb_bike with the otter's scale"""
    i = g.node(name); chain = []
    while g.names[i] != 'trick':
        chain.append(i); i = g.parent[i]
    M = Matrix.Identity(4)
    for i in reversed(chain):
        from rd_lib import local_trs
        tr, ro, sc = local_trs(g, clip, i, t)
        if otter and g.names[i] == 'mtb_bike': tr = BIKE_T; sc = [S_BIKE] * 3
        M = M @ trs_matrix(tr, ro, sc)
    return M

def hare_pose(clip, t):
    """hare joint world matrices in the A frame"""
    W = {}
    for n in TOPO:
        from rd_lib import local_trs
        L = trs_matrix(*local_trs(g, clip, NI[n], t))
        W[n] = (W[PAR[n]] @ L) if PAR[n] in ORDER else L
    return W

def fk(R, hips_t):
    """otter: local rotations R (dict), Hips translation -> world rot / pos (A frame)"""
    Wr = {}; Wp = {}
    for n in TOPO:
        if PAR[n] in ORDER:
            Wr[n] = Wr[PAR[n]] @ R[n]; Wp[n] = Wp[PAR[n]] + Wr[PAR[n]] @ TL[n]
        else:
            Wr[n] = R[n]; Wp[n] = Vector(hips_t)
    return Wr, Wp

def two_bone(Wr, Wp, R, up, mid, end, T, hint):
    """rotate `up` and `mid` (world) so `end` lands on T, the middle joint bending toward hint"""
    S = Wp[up]; a_ = LEN(mid); b_ = LEN(end)
    dvec = T - S; d = dvec.length
    reach = (a_ + b_) * 0.9995
    dd = min(max(d, abs(a_ - b_) + 1e-4), reach)
    u = dvec.normalized()
    x = (a_ * a_ - b_ * b_ + dd * dd) / (2 * dd); h = math.sqrt(max(a_ * a_ - x * x, 0.0))
    n = (hint - u * hint.dot(u)).normalized()
    E = S + u * x + n * h
    # upper: aim mid at E (shortest arc)
    q = (Wp[mid] - S).rotation_difference(E - S)
    Wr_up = q @ Wr[up]
    R[up] = Wr[PAR[up]].inverted() @ Wr_up
    Wr2, Wp2 = Wr_up, None
    pos_mid = S + Wr_up @ TL[mid]
    Wr_mid = Wr_up @ R[mid]
    pos_end = pos_mid + Wr_mid @ TL[end]
    q2 = (pos_end - pos_mid).rotation_difference(T - pos_mid)
    Wr_mid = q2 @ Wr_mid
    R[mid] = Wr_up.inverted() @ Wr_mid
    return d / reach

def _frame(x, y):
    x = x.normalized(); y = (y - x * y.dot(x)).normalized(); z = x.cross(y)
    return Matrix((x, y, z)).transposed()

def two_bone_hinge(Wr, Wp, R, up, mid, end, T, hint, bend0):
    """two-bone IK with a true hinge: the upper bone's twist comes from the bend plane (bend0 = the direction the lower
    bone folds toward in the bind pose), the lower bone turns only about the hinge axis. No shortest-arc from the FK pose,
    so the solution is a smooth function of T and hint (no twist flips frame to frame)."""
    S = Wp[up]; a_ = LEN(mid); b_ = LEN(end)
    dvec = T - S; d = dvec.length
    reach = (a_ + b_) * 0.9995
    dd = min(max(d, abs(a_ - b_) + 1e-4), reach)
    u = dvec.normalized()
    x = (a_ * a_ - b_ * b_ + dd * dd) / (2 * dd); h = math.sqrt(max(a_ * a_ - x * x, 0.0))
    n = (hint - u * hint.dot(u)).normalized()
    E = S + u * x + n * h
    Tc = S + u * dd
    x1 = (E - S).normalized(); f1 = (Tc - E)
    y1 = f1 - x1 * f1.dot(x1)
    if y1.length < 1e-6: y1 = n
    x0 = (J[mid] - J[up]).normalized()
    M_up = _frame(x1, y1) @ _frame(x0, bend0).inverted()
    Wr_up = M_up.to_quaternion() @ B[up]
    R[up] = Wr[PAR[up]].inverted() @ Wr_up
    # lower bone: same hinge axis z = x1 x y1, its own axis along E -> T
    z1 = x1.cross(y1.normalized()); x0f = (J[end] - J[mid]).normalized(); z0 = _frame(x0, bend0).col[2]
    xf = f1.normalized()
    M_lo = Matrix((xf, z1.cross(xf), z1)).transposed() @ Matrix((x0f, z0.cross(x0f), z0)).transposed().inverted()
    Wr_mid = M_lo.to_quaternion() @ B[mid]
    R[mid] = Wr_up.inverted() @ Wr_mid
    return d / reach

# the body skin (no hands / forearms) in the A frame, for the bars clearance: linear blend skinning of ot_body.npz
_rq = g.rest(g.node('Armature'))[1]; _Marm = q4(_rq).to_matrix()
VA = np.array(body['pos']) @ np.array(_Marm)          # A = Marm^-1 * world (rows: v @ Marm = Marm^T v)
JI = np.array(body['joints']).astype(int); WT = np.array(body['weights'])
_top = [ORDER[j] for j in JI[np.arange(len(JI)), np.argmax(WT, axis=1)]]
SKMASK = np.array([not ('Hand' in n or 'ForeArm' in n) for n in _top])
VA, JI, WT = VA[SKMASK], JI[SKMASK], WT[SKMASK]
_Binv = {n: B[n].to_matrix().inverted() for n in ORDER}
print('OT skin check: nearest skin vertex to Head / LeftFoot joint', round(float(np.min(np.linalg.norm(VA - np.array(J['Head'][:]), axis=1))), 3), round(float(np.min(np.linalg.norm(VA - np.array(J['LeftFoot'][:]), axis=1))), 3))
def skin_A(Wr, Wp):
    Mr = np.zeros((len(ORDER), 3, 3)); Mt = np.zeros((len(ORDER), 3))
    for k, n in enumerate(ORDER):
        r = Wr[n].to_matrix() @ _Binv[n]; Mr[k] = np.array(r); Mt[k] = np.array((Wp[n] - r @ J[n])[:])
    out = np.zeros_like(VA)
    for c in range(4):
        out += WT[:, c:c + 1] * (np.einsum('nij,nj->ni', Mr[JI[:, c]], VA) + Mt[JI[:, c]])
    return out

def body_pose(clip, t, extra=0.0):
    """the otter's retargeted local rotations + Hips translation at t, before the limb IK (seat fit, spine sit-up + extra)"""
    R = {}
    for n in TOPO:
        R[n] = q4(sample(*clip[(NI[n], 'rotation')], t, 'rotation')) if (NI[n], 'rotation') in clip else REST[n].copy()
    hips_h = Vector(sample(*clip[(NI['Hips'], 'translation')], t, 'translation'))
    hips = hips_h * K + HIPS_DELTA
    s_h = TAi @ bike_node(clip, 'mtb_bike', t, False) @ SADDLE; s_o = TAi @ bike_node(clip, 'mtb_bike', t, True) @ SADDLE
    ws = (hips_h - s_h).length; ws = 1.0 if ws < 0.12 else (0.0 if ws > 0.15 else 1 - (ws - 0.12) / 0.03); ws = ws * ws * (3 - 2 * ws)
    hips = hips.lerp(s_o + (hips_h - s_h) + SEAT_D, ws)
    # the otter's torso is twice hare's: hare's lean would put its shoulders over the bars (elbows folded).
    # Sit it up by SPINE_BACK (world, about the A-frame's lateral axis) over Spine/Spine1/Spine2; the neck gives it back,
    # so the head looks where hare's looks.
    if True:
        Wr0, _ = fk(R, hips)
        for bn, wgt in (('Spine', SPW[0]), ('Spine1', SPW[1]), ('Spine2', SPW[2])):
            Wr0, _ = fk(R, hips)
            R[bn] = Wr0[PAR[bn]].inverted() @ Quaternion((0, 0, 1), (SPINE_BACK + extra) * wgt) @ Wr0[bn]
        Wr0, _ = fk(R, hips)
        R['Neck'] = Wr0['Spine2'].inverted() @ Quaternion((0, 0, 1), -(SPINE_BACK + extra)) @ Wr0['Neck']
    return R, hips

CLIPS = [an['name'] for an in g.j['animations']]
ANIM = [n for n in ORDER if any(g.names[c['target']['node']] == P_ + n for c in g.anim('stand')['channels'])]
out = {'bike_scale': S_BIKE, 'k': K, 'bike_T': BIKE_T, 'joints': {}, 'clips': {}, 'stats': {}}
# glTF data of the skeleton: node rest TRS (A-frame locals), and bind world in the A frame (for the IBMs)
for n in ORDER:
    out['joints'][n] = {'t': list(TL[n]), 'r': qv(REST[n]), 'bind_r': qv(B[n]), 'bind_p': list(J[n])}
# seat: in hare's `stand` t=0 (seated) the otter's crotch rests 3 mm above the (scaled) saddle top, right under where
# hare's (scaled) hips are; the same vertical shift then holds in every clip (standing on the pedals stays above it)
SADDLE = Vector((0.0009, 0.1609, 0.1634))      # bike-local saddle top (measure.mjs)
st0 = g.clip('stand')
sad_o = TAi @ bike_node(st0, 'mtb_bike', 0.0, True) @ SADDLE
hips_h0 = Vector(sample(*st0[(NI['Hips'], 'translation')], 0.0, 'translation'))
SEAT_GAP = float(os.environ.get('OT_SEAT_GAP', '-0.006'))   # crotch above the saddle top in stand t=0 (hare's own sinks 8.6 mm in)
HIPS_DELTA = Vector((0.0, sad_o.y + SEAT_GAP - sit_o.y - K * hips_h0.y, 0.0))
# grips in fork_bars space (from stand t=0, bars straight)
_fb0 = TA.inverted() @ bike_node(st0, 'fork_bars', 0.0, False); _bk0 = TAi @ bike_node(st0, 'mtb_bike', 0.0, False)
GRIPS_FB = [_fb0.inverted() @ (_bk0 @ Vector(p)) for p in ((-0.1809, 0.4418, -0.1346), (0.1817, 0.441, -0.1104))]
print('OT saddle (otter, A)', [round(x, 4) for x in sad_o], 'hare hips stand0', [round(x, 4) for x in hips_h0])
# seated frames: hips = the otter's saddle + hare's own (unscaled) hips-to-saddle offset + SEAT_D (the same fit as the
# k-scaled hips at stand t=0); seated weight from hare's hips-to-saddle distance (1 below 12 cm, 0 above 15 cm)
sad_h0 = TAi @ bike_node(st0, 'mtb_bike', 0.0, False) @ SADDLE
_d = (hips_h0 * K + HIPS_DELTA) - sad_o - (hips_h0 - sad_h0)
# hare's hips-to-saddle offset as is (SEAT_D = 0): the crotch then rests (SEAT_GAP - _d.y) above the saddle top at stand t=0,
# _d.x forward of the k-scaled place
SEAT_D = Vector((0.0, float(os.environ.get('OT_SEAT_DY', '0')), 0.0))
print('OT k', round(K, 4), 'hips delta', [round(x, 4) for x in HIPS_DELTA], 'k-vs-unscaled', [round(x, 4) for x in _d],
      'crotch above saddle at stand0', round(SEAT_GAP - _d.y + SEAT_D.y, 4), 'fwd', round(-_d.x, 4))
stats = {}
for cn in CLIPS:
    clip = g.clip(cn)
    ht = max((v[0] for v in clip.values()), key=len)          # the clip's full key grid (some channels have 1 key)
    times = [float(x) for x in ht]
    keys = {n: [] for n in ANIM}; keys_t = []
    st = {'reach_arm': 0, 'reach_leg': 0, 'w_hand': [], 'w_foot': []}
    # hand contact weights over time: from hare's palm-to-grip distance (1 below 3 cm, 0 above 6 cm), then averaged over
    # +-HAND_WIN keys (dilated first, so hare's contact frames stay at 1) so a fast let-go / grab still blends over several
    # frames (no pops): the otter lets go a little after hare and grabs a little before it
    raw = {'Left': [], 'Right': []}
    for t in times:
        Hw_ = hare_pose(clip, t); fbh_ = TA.inverted() @ bike_node(clip, 'fork_bars', t, False)
        for side in raw:
            ph_ = (Hw_[side + 'Hand'].translation + Hw_[side + 'HandMiddle1'].translation) * 0.5
            d_ = min((ph_ - fbh_ @ gp_).length for gp_ in GRIPS_FB)
            raw[side].append(1.0 if d_ < 0.03 else (0.0 if d_ > 0.06 else 1 - (d_ - 0.03) / 0.03))
    WH = {}
    for side, rw in raw.items():
        dl = [max(rw[max(0, i - HAND_WIN):i + HAND_WIN + 1]) for i in range(len(rw))]          # dilate: full contact wherever hare has it
        sm = [sum(dl[max(0, i - HAND_WIN):i + HAND_WIN + 1]) / len(dl[max(0, i - HAND_WIN):i + HAND_WIN + 1]) for i in range(len(dl))]
        WH[side] = [w_ * w_ * (3 - 2 * w_) for w_ in sm]
    # bars clearance: where hare pulls the bars into its chest (air, takeoff) the otter's longer torso would put the bars
    # through its shoulders / upper arms. Per key: the smallest extra sit-up (0..MAX_EXTRA deg) that keeps the bar segment
    # CLEAR from the skinned body (hands and forearms excepted), then a +-3-key max and average so the extra eases in and out.
    need = []
    for t in times:
        fbo_ = TAi @ bike_node(clip, 'fork_bars', t, True); g0, g1 = fbo_ @ GRIPS_FB[0], fbo_ @ GRIPS_FB[1]
        def clr(ex):
            R_, hp_ = body_pose(clip, t, ex); Wr_, P_ = fk(R_, hp_)
            X = skin_A(Wr_, P_)
            a_ = np.array(g0[:]); v_ = np.array((g1 - g0)[:])
            s_ = np.clip((X - a_) @ v_ / v_.dot(v_), 0.0, 1.0)
            return float(np.min(np.linalg.norm(X - (a_ + s_[:, None] * v_), axis=1)))
        ex = 0.0; c0_ = clr(0.0); st.setdefault('clr0', []).append(c0_)
        if c0_ < CLEAR:
            lo_, hi_ = 0.0, MAX_EXTRA
            if clr(hi_) < CLEAR: ex = hi_
            else:
                for _ in range(12):
                    mid_ = (lo_ + hi_) / 2
                    if clr(mid_) < CLEAR: lo_ = mid_
                    else: hi_ = mid_
                ex = hi_
        need.append(ex)
    mx = [max(need[max(0, i - 3):i + 4]) for i in range(len(need))]
    EXTRA = [sum(mx[max(0, i - 3):i + 4]) / len(mx[max(0, i - 3):i + 4]) for i in range(len(mx))]
    st['extra_deg_max'] = round(math.degrees(max(EXTRA)), 1); st['clr0_min'] = round(min(st.pop('clr0')), 4)
    PREV = {}
    for ti_, t in enumerate(times):
        Hw = hare_pose(clip, t)
        R, hips = body_pose(clip, t, EXTRA[ti_])
        # hare's own hips include its rest offset; k scales about the A-frame origin (= ground under ride_root)
        Wr, Wp = fk(R, hips)
        fb_h = TA.inverted() @ bike_node(clip, 'fork_bars', t, False); fb_o = TAi @ bike_node(clip, 'fork_bars', t, True)
        for side in ('Left', 'Right'):
            # ---- hand ----
            palm_h = (Hw[side + 'Hand'].translation + Hw[side + 'HandMiddle1'].translation) * 0.5
            gi = min(range(2), key=lambda k_: (palm_h - fb_h @ GRIPS_FB[k_]).length)
            dist = (palm_h - fb_h @ GRIPS_FB[gi]).length
            w = WH[side][ti_]
            st['w_hand'].append(round(w, 3))
            Rh = Hw[side + 'Hand'].to_quaternion()
            v_palm = (J[side + 'Hand'] + J[side + 'HandMiddle1']) * 0.5 - J[side + 'Hand']
            v_palm = B[side + 'Hand'].inverted() @ v_palm
            # every frame: hinge IK (smooth elbow/forearm twist) to the wrist target = the retargeted (FK) wrist blended
            # toward the grip contact by w; the elbow direction blends from the FK one to elbows-out.
            wrist = Wp[side + 'Hand'].copy()
            S_ = Wp[side + 'Arm']
            out_dir = Vector((0, 0, -1 if side == 'Left' else 1))
            h0 = Wp[side + 'ForeArm'] - S_                     # FK elbow direction
            if w > 0:
                # hare's palm offset from its grip, unscaled (the grips are the same size on both bikes' hands)
                palm_t = fb_o @ GRIPS_FB[gi] + (palm_h - fb_h @ GRIPS_FB[gi])
                # HAND_OUT along the bar, outward: keeps the index side of the hand off the grip's inner flange (z-fight)
                out_ = (fb_o.to_3x3() @ (GRIPS_FB[gi] - GRIPS_FB[1 - gi])).normalized()
                palm_t = palm_t + out_ * HAND_OUT
                wrist_c = palm_t - Rh @ v_palm
                wrist = wrist.lerp(wrist_c, w)
                hh = Hw[side + 'ForeArm'].translation - Hw[side + 'Arm'].translation
                ax_ = (Hw[side + 'Hand'].translation - Hw[side + 'Arm'].translation).normalized()
                hh = (hh - ax_ * hh.dot(ax_)) / max(hh.length, 1e-6)   # ~ sin(hare's elbow bend): fades as hare's arm straightens
                # the otter's hands sit at chest height (hare's riser bars): elbows out to the side (attack position),
                # never down and back into the ribs
                h1 = hh * ELB[0] + out_dir * ELB[1] + Vector((0, -1, 0)) * ELB[2]
            else:
                h1 = h0
            ax0 = (Wp[side + 'Hand'] - S_).normalized()
            h0n = (h0 - ax0 * h0.dot(ax0) + out_dir * 0.004).normalized(); h1n = h1.normalized()
            if HINT_MODE == 'slerp' and w > 0:
                hint = h0n.slerp(h1n, w, h1n) if h0n.dot(h1n) > -0.9999 else h1n
            else:
                hint = h0n.lerp(h1n, w)
            r = two_bone_hinge(Wr, Wp, R, side + 'Arm', side + 'ForeArm', side + 'Hand', wrist, hint, Vector((1, 0, 0)))
            if w > 0.999: st['reach_arm'] = max(st['reach_arm'], r)
            Wr, Wp = fk(R, hips)
            R[side + 'Hand'] = Wr[side + 'ForeArm'].inverted() @ Rh
            Wr, Wp = fk(R, hips)
            # ---- foot ----
            toe_h = Hw[side + 'ToeBase'].translation
            dist = 1e9; best = None
            for pn in ('pedal_L', 'pedal_R'):
                Ph = TAi @ bike_node(clip, pn, t, False)
                top = Ph @ Vector((0.0352 if pn == 'pedal_R' else -0.0352, 0.0091, 0.0))   # pedal platform top centre, pedal-local (measure.mjs)
                dd_ = (toe_h - top).length
                if dd_ < dist: dist, best = dd_, pn
            w = 1.0 if dist < 0.065 else (0.0 if dist > 0.10 else 1 - (dist - 0.065) / 0.035); w = w * w * (3 - 2 * w)
            st['w_foot'].append(round(w, 3))
            Rf = Hw[side + 'Foot'].to_quaternion()
            if w > 0:
                Ph = TAi @ bike_node(clip, best, t, False); Po = TAi @ bike_node(clip, best, t, True)
                tl_ = Vector((0.0352 if best == 'pedal_R' else -0.0352, 0.0091, 0.0))
                toe_t = Po @ tl_ + (toe_h - Ph @ tl_)          # hare's toe offset from the pedal top, unscaled
                v_toe = B[side + 'Foot'].inverted() @ (J[side + 'ToeBase'] - J[side + 'Foot'])
                ankle_c = toe_t - Rf @ v_toe
                ankle = Wp[side + 'Foot'].lerp(ankle_c, w)
                hint = Hw[side + 'Leg'].translation - Hw[side + 'UpLeg'].translation
                ax_ = (Hw[side + 'Foot'].translation - Hw[side + 'UpLeg'].translation).normalized()
                hint = hint - ax_ * hint.dot(ax_)
                r = two_bone(Wr, Wp, R, side + 'UpLeg', side + 'Leg', side + 'Foot', ankle, hint)
                st['reach_leg'] = max(st['reach_leg'], r)
                Wr, Wp = fk(R, hips)
            R[side + 'Foot'] = Wr[side + 'Leg'].inverted() @ Rf
            Wr, Wp = fk(R, hips)
        if os.environ.get('OT_DEBUG') and cn == 'stand' and t == times[0]:
            for nm in ('LeftUpLeg', 'LeftLeg', 'LeftFoot', 'LeftToeBase', 'RightUpLeg', 'RightLeg', 'RightFoot', 'LeftArm', 'LeftForeArm', 'LeftHand', 'Spine2', 'Neck'):
                print('DBG', nm, 'otter', [round(x, 3) for x in Wp[nm]], 'hare', [round(x, 3) for x in Hw[nm].translation])
        for n in ANIM:
            keys[n].append(qv(R[n]))
        keys_t.append(list(hips))
    # quaternion sign continuity
    for n in ANIM:
        prev = None
        for v in keys[n]:
            if prev is not None and sum(x * y for x, y in zip(v, prev)) < 0:
                for j_ in range(4): v[j_] = -v[j_]
            prev = v
    out['clips'][cn] = {'times': times, 'rot': keys, 'hips_t': keys_t}
    stats[cn] = {'extra_deg_max': st['extra_deg_max'], 'clr0_min': st['clr0_min'], 'reach_arm': round(st['reach_arm'], 3), 'reach_leg': round(st['reach_leg'], 3),
                 'hand_contact_frames': sum(1 for w in st['w_hand'] if w >= 0.999), 'foot_contact_frames': sum(1 for w in st['w_foot'] if w >= 0.999), 'frames': len(times) * 2}
    print('OT clip', cn, stats[cn])
out['stats'] = stats
out['anim_bones'] = ANIM
json.dump(out, open(OUT, 'w'))
print('OT_ANIM_DONE', OUT)
