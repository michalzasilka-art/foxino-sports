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
# Pass 2 (surface-exact fit; env OT_BIKEGEO = bike_geo.json from ot_bikegeo.py, OT_HARE_SQ = hare's ot_surfqa.py output,
# both required): the contacts are solved on the otter's SKIN, not its joints, on every frame where hare is on them:
#  seat  : the Hips height (and a small slide) per key so the shorts' lowest point rests on the saddle-top height field
#          (a linear off-edge measure past the saddle's outline); the saddle-follow weight is eased, slid keys re-solved,
#          off-seat heights averaged but never lowered.
#  hands : the wrist goes where the curled fingers' hollow wraps the hexagonal grip (R_WRAP); grabs / let-gos are
#          widened over HAND_WIN keys and the wrist arcs out HAND_ARC mid-blend so fingers never cut the tube; if the arm
#          cannot reach, the chest (Spine) leans toward the grip by the shortfall (LEAN_*), eased.
#  feet  : the sole is laid flat on the pedal top and the ball over the axle, turning at most FOOT_YAW off the pedal's
#          forward; knees swing out (at most KNEE_MAX) where thigh / shin skin would be deeper than FR_TOL in the frame.
#  bars  : the back sits up until the skin clears the bar by CLEAR; where that would over-stretch the arms (REACH_UP)
#          the chin lifts instead (at most HEAD_MAX); both eased over the clip.
#  grasp : the hand's skin socket (the hollow ot_surfqa.py measures) moved toward the grip axis, at most GRASP_MAX.
#  saddle: where the saddle or its nose is deeper than LIFT_TOL in the skinned body (faces, not only vertices), off the
#          saddle the hips go up; on seated keys the rider slides back along the saddle (height re-solved), or else
#          the hips go up as far as the shorts stay on it (SEAT_GAP_MAX); a slid key that would leave the saddle has its
#          slide scaled down. A one-key dip of the hips (the seat fit chasing a fast take-off) is held to DZ_SPIKE.
#  limbs : hands off the grips pushed out of the bars (both ways: skin in the bars, bar vertices in the skin); a forearm on
#          the bars swings its elbow off them (ELB_*); shoes on the pedal slid outward off the chainstay, shoes coming
#          off / onto it pushed out of the frame; seated keys whose legs moved get their height solved again.
# Late passes ease around the loop in looping clips. Debugging: OT_ONLY=clip,clip (only those), OT_KEYDBG=1 (per key).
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
CLEAR = float(os.environ.get('OT_CLEAR', '0.016'))  # bar centreline to the skin (not hands / forearms)
MAX_EXTRA = math.radians(float(os.environ.get('OT_MAX_EXTRA', '30')))
REACH_UP = 0.93                  # arm reach (of its length) above which the sit-up gives way to the chin lift
HEAD_MAX = math.radians(30.0)    # the most the chin lifts for the bars
FOOT_YAW = math.radians(25.0)    # the most a foot on its pedal turns from the pedal's forward
FR_TOL = 0.005                   # thigh / shin skin allowed this deep in the frame mesh before the knee swings out
KNEE_MAX = math.radians(24.0)    # the most a knee swings out for that
HAND_ARC = 0.025                 # how far out the wrist arcs at the middle of a grab / let-go
LEAN_REACH = 0.99                # a gripping hand's blended wrist target beyond this much of the arm's length ...
LEAN_MAX = 0.02                  # ... leans the chest (Spine) toward it by the shortfall, at most this far
HINT_MODE = os.environ.get('OT_HINT', 'slerp')
HAND_WIN = int(os.environ.get('OT_HAND_WIN', '3'))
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

# the whole skin in the A frame (bind), and the bone that leads each vertex; linear blend skinning of any subset
_rq = g.rest(g.node('Armature'))[1]; _Marm = q4(_rq).to_matrix()
VA_ALL = np.array(body['pos']) @ np.array(_Marm)          # A = Marm^-1 * world (rows: v @ Marm = Marm^T v)
JI_ALL = np.array(body['joints']).astype(int); WT_ALL = np.array(body['weights'])
TOP_ALL = np.array([ORDER[j] for j in JI_ALL[np.arange(len(JI_ALL)), np.argmax(WT_ALL, axis=1)]])
_Binv = {n: B[n].to_matrix().inverted() for n in ORDER}
def skin_sub(Wr, Wp, idx):
    V, JI_, WT_ = VA_ALL[idx], JI_ALL[idx], WT_ALL[idx]
    Mr = np.zeros((len(ORDER), 3, 3)); Mt = np.zeros((len(ORDER), 3))
    for k, n in enumerate(ORDER):
        r = Wr[n].to_matrix() @ _Binv[n]; Mr[k] = np.array(r); Mt[k] = np.array((Wp[n] - r @ J[n])[:])
    out = np.zeros_like(V)
    for c in range(4):
        out += WT_[:, c:c + 1] * (np.einsum('nij,nj->ni', Mr[JI_[:, c]], V) + Mt[JI_[:, c]])
    return out
def fk(R, hips_t):
    """otter: local rotations R (dict), Hips translation -> world rot / pos (A frame)"""
    Wr = {}; Wp = {}
    for n in TOPO:
        if PAR[n] in ORDER:
            Wr[n] = Wr[PAR[n]] @ R[n]; Wp[n] = Wp[PAR[n]] + Wr[PAR[n]] @ TL[n]
        else:
            Wr[n] = R[n]; Wp[n] = Vector(hips_t)
    return Wr, Wp

# finger curl in the otter's rest (the fingers are not in the clips).
# Pass 2: the curl WRAPS A GRIP. Worked out on the posed rest hand (hare's rest directions, the otter's lengths, the
# skin as it deforms there), in the Hand bone's frame, so it holds in every frame. A cylinder of radius R_WRAP (the
# hexagonal grip: apothem 14.3 mm, corners 16.5 mm) lies across the palm at the base of the fingers: its axis runs along
# the middle finger's curl axis, R_WRAP + the palm's palm-side thickness in front of the middle knuckle (WRAP_D along the
# hand from it). Each finger joint then bends (about its finger's curl axis, finger dir x palm normal) just enough to put
# the next joint on the circle R_WRAP + that finger's palm-side thickness around the axis, so the pads rest on the grip.
# The thumb uses the same rule, capped at the first pass's thumb curl (10/22/18 deg).
PALM_N = Vector((1, 0, 0))      # the otter's palms face forward in the T-pose (A frame +X, bind)
R_WRAP = float(os.environ.get('OT_WRAP', '0.0165'))
WRAP_D = float(os.environ.get('OT_WRAP_D', '-0.006'))
WRAP_MAX = math.radians(float(os.environ.get('OT_WRAP_MAX', '100')))
THUMB_CAP = {'1': 10, '2': 22, '3': 18}
REST0 = {n: q4(g.rest(NI[n])[1]) for n in TOPO}
_W0r, _W0p = fk(REST0, J['Hips'])
HANDV = {sd: np.nonzero(np.char.startswith(TOP_ALL.astype(str), sd + 'Hand'))[0] for sd in ('Left', 'Right')}
def _line_dist(p, C, a):
    d = p - C; return (d - a * d.dot(a)).length
def _curl_axis(Wr_, n):
    """world curl axis of bone n: its bind (dir x palm normal) carried by the bone's rest rotation"""
    return (Wr_[n] @ (B[n].inverted() @ dir_of(J, n).cross(PALM_N))).normalized()
WRAP = {}; CURL_ANG = {}
for sd in ('Left', 'Right'):
    Xh = skin_sub(_W0r, _W0p, HANDV[sd]); TOPh = TOP_ALL[HANDV[sd]]
    pn = (_W0r[sd + 'Hand'] @ (B[sd + 'Hand'].inverted() @ PALM_N)).normalized()       # posed palm normal
    def pside(bones, segs, pct=90):
        V = Xh[np.isin(TOPh, bones)]; off = []
        for v in V:
            v = Vector(v); best = None
            for p0, p1 in segs:
                s_ = p1 - p0; u = max(0.0, min(1.0, (v - p0).dot(s_) / s_.dot(s_))); c = p0 + s_ * u
                if best is None or (v - c).length < (v - best).length: best = c
            off.append((v - best).dot(pn))
        return float(np.percentile(off, pct)) if off else 0.006
    P0 = _W0p
    dm = (P0[sd + 'HandMiddle2'] - P0[sd + 'HandMiddle1']).normalized()
    ac = _curl_axis(_W0r, sd + 'HandMiddle1')
    a_out = ac if ac.dot(P0[sd + 'HandPinky1'] - P0[sd + 'HandIndex1']) > 0 else -ac       # the wrap axis, index -> pinky
    t_palm = pside([sd + 'Hand'], [(P0[sd + 'Hand'], P0[sd + 'HandMiddle1'])])
    C = P0[sd + 'HandMiddle1'] + pn * (R_WRAP + t_palm) + dm * WRAP_D
    kmid = (P0[sd + 'HandIndex1'] + P0[sd + 'HandPinky1']) * 0.5
    m = C + a_out * (kmid - C).dot(a_out)
    Hi = _W0r[sd + 'Hand'].inverted()
    WRAP[sd] = {'C_h': Hi @ (C - P0[sd + 'Hand']), 'a_h': Hi @ a_out, 'm_h': Hi @ (m - P0[sd + 'Hand']), 't_palm': t_palm}
    for f in ('Index', 'Middle', 'Ring', 'Pinky', 'Thumb'):
        nm = [f'{sd}Hand{f}{i}' for i in (1, 2, 3, 4)]
        segs = [(P0[nm[i]], P0[nm[i + 1]]) for i in range(3)]
        t_f = pside(nm[:3], segs)
        ax = _curl_axis(_W0r, nm[0])
        Rf = R_WRAP + t_f
        # the three joint angles together (all about the finger's curl axis, so they add up along the chain): a grid search,
        # then a finer one, on the joints and segment midpoints' distance to the wrap axis. Fingers: joints on the circle
        # Rf, nothing more than 1 mm inside it. Thumb (it would cross the grip): only keep it out of the circle, as little
        # bent as it can be, between 60 deg open and the first pass's curl.
        p1 = np.array(P0[nm[0]][:]); V3 = [np.array((P0[nm[i + 1]] - P0[nm[i]])[:]) for i in range(3)]
        axn = np.array(ax[:]); Cn = np.array(C[:]); an = np.array(a_out[:])
        def rot(v, th):
            th = th[..., None]; return v * np.cos(th) + np.cross(axn, v) * np.sin(th) + axn * (axn @ v) * (1 - np.cos(th))
        def ldist(P):
            D = P - Cn; return np.linalg.norm(D - (D @ an)[..., None] * an, axis=-1)
        def cost(T1, T2, T3):
            c1 = T1; c2 = T1 + T2; c3 = T1 + T2 + T3
            q2 = p1 + rot(V3[0], c1); q3 = q2 + rot(V3[1], c2); q4_ = q3 + rot(V3[2], c3)
            pts = [q2, q3, q4_]; mids = [(p1 + q2) / 2, (q2 + q3) / 2, (q3 + q4_) / 2]
            if f == 'Thumb':
                pen = sum(np.minimum(0, ldist(P) - Rf) ** 2 for P in pts + mids)
                return 100 * pen + 1e-6 * (T1 ** 2 + T2 ** 2 + T3 ** 2)
            fit = sum((ldist(P) - Rf) ** 2 for P in pts)
            pen = sum(np.minimum(0, ldist(P) - (Rf - 0.001)) ** 2 for P in pts + mids)
            return fit + 10 * pen + 1e-7 * (T1 ** 2 + T2 ** 2 + T3 ** 2)
        if f == 'Thumb':
            rng = [(math.radians(-60), math.radians(THUMB_CAP[str(i + 1)])) for i in range(3)]
        else:
            rng = [(0.0, WRAP_MAX)] * 3
        best = None
        for step, span in ((math.radians(2.5), None), (math.radians(0.5), math.radians(3))):
            axes = []
            for i in range(3):
                lo_, hi_ = rng[i]
                if span is not None: lo_, hi_ = max(lo_, best[i] - span), min(hi_, best[i] + span)
                axes.append(np.arange(lo_, hi_ + 1e-9, step))
            G = np.meshgrid(*axes, indexing='ij')
            cst = cost(*G); k = np.unravel_index(np.argmin(cst), cst.shape)
            best = [float(G[i][k]) for i in range(3)]
        cur = [P0[n_].copy() for n_ in nm]
        for i in range(3):
            pv = cur[i]; q = Quaternion(ax, best[i])
            for j_ in range(i + 1, 4): cur[j_] = pv + q @ (cur[j_] - pv)
            CURL_ANG[nm[i]] = best[i]
        print('OT wrap', sd, f, 't_f', round(t_f, 4), 'curl deg', [round(math.degrees(CURL_ANG[n_]), 1) for n_ in nm[:3]],
              'joint-to-axis', [round(_line_dist(p, C, a_out), 4) for p in cur])
    print('OT wrap', sd, 'palm t', round(t_palm, 4), 'R', R_WRAP, 'C_h', [round(x, 4) for x in WRAP[sd]['C_h']])
REST = {}
for n in TOPO:
    REST[n] = REST0[n].copy()
    if n in CURL_ANG:
        # every bone of a finger turns about its finger's curl axis (bind dir x palm normal of bone 1, in the bone's frame)
        f1 = n[:-1] + '1'; ax = dir_of(J, f1).cross(PALM_N).normalized()
        REST[n] = REST[n] @ Quaternion(B[n].inverted() @ ax, CURL_ANG[n])
_Wc, _Pc = fk(REST, J['Hips'])
for sd in ('Left', 'Right'):
    C_w = _Pc[sd + 'Hand'] + _Wc[sd + 'Hand'] @ WRAP[sd]['C_h']; a_w = _Wc[sd + 'Hand'] @ WRAP[sd]['a_h']
    print('OT wrap check', sd, 'joints to axis after curl', {f: [round(_line_dist(_Pc[f'{sd}Hand{f}{i}'], C_w, a_w), 4) for i in (2, 3, 4)] for f in ('Index', 'Middle', 'Ring', 'Pinky')})

# ---- the grasp hollow (as ot_surfqa.py measures it): the centre of the socket the curled hand's skin makes, in the hand's
# cross-section over the four fingers (largest empty circle in the hull, then a least-squares circle through the skin
# around it). The wrap axis above is built from joints and a palm-thickness percentile, so on a new mesh the socket's
# centre can sit 8-10 mm off it: the hand moves across the grip toward putting the socket centre on the grip axis, at most
# GRASP_MAX (more pushes the left fingers deeper than 5 mm into the grip).
GRASP_MAX = float(os.environ.get('OT_GRASP_MAX', '0.003'))
from mathutils.geometry import convex_hull_2d
for sd in ('Left', 'Right'):
    Xc = skin_sub(_Wc, _Pc, HANDV[sd])
    lat = _Pc[sd + 'HandPinky1'] - _Pc[sd + 'HandIndex1']; wid = lat.length; lat = lat.normalized()
    fdir = _Pc[sd + 'HandMiddle1'] - _Pc[sd + 'Hand']
    e1 = (fdir - lat * fdir.dot(lat)).normalized(); e2 = lat.cross(e1)
    mid = (_Pc[sd + 'HandIndex1'] + _Pc[sd + 'HandPinky1']) * 0.5
    Dm = Xc - np.array(mid[:]); sl = Dm[np.abs(Dm @ np.array(lat[:])) < wid / 2 + 0.002]
    Q = np.stack([sl @ np.array(e1[:]), sl @ np.array(e2[:])], 1)
    hull = Q[convex_hull_2d([tuple(q) for q in Q])]
    gu, gw = np.meshgrid(np.arange(Q[:, 0].min(), Q[:, 0].max(), 0.0004), np.arange(Q[:, 1].min(), Q[:, 1].max(), 0.0004), indexing='ij')
    G = np.stack([gu.ravel(), gw.ravel()], 1)
    E0 = hull; Ed = np.roll(hull, -1, axis=0) - E0
    cr = Ed[None, :, 0] * (G[:, None, 1] - E0[None, :, 1]) - Ed[None, :, 1] * (G[:, None, 0] - E0[None, :, 0])
    ins = (cr >= 0).all(1) | (cr <= 0).all(1)
    tt = np.clip(((G[:, None, :] - E0[None]) * Ed[None]).sum(2) / (Ed ** 2).sum(1)[None], 0, 1)
    dedge = np.linalg.norm(G[:, None, :] - (E0[None] + tt[..., None] * Ed[None]), axis=2).min(1)
    dpts = np.full(len(G), np.inf)
    for k0 in range(0, len(Q), 200):
        dpts = np.minimum(dpts, np.linalg.norm(G[:, None, :] - Q[None, k0:k0 + 200], axis=2).min(1))
    dm_ = np.where(ins, np.minimum(dedge, dpts), 0.0); k_ = int(np.argmax(dm_)); r0 = float(dm_[k_]); c0 = G[k_]
    S_h = Q[np.sqrt(((Q - c0) ** 2).sum(1)) < r0 + 0.003]
    sol = np.linalg.lstsq(np.c_[2 * S_h[:, 0], 2 * S_h[:, 1], np.ones(len(S_h))], (S_h ** 2).sum(1), rcond=None)[0]
    Hc = mid + e1 * float(sol[0]) + e2 * float(sol[1])
    Hc_h = _Wc[sd + 'Hand'].inverted() @ (Hc - _Pc[sd + 'Hand'])
    d_ = Hc_h - WRAP[sd]['m_h']; a_ = WRAP[sd]['a_h']; dp = d_ - a_ * d_.dot(a_)
    mv = min(dp.length, GRASP_MAX)
    if dp.length > 1e-6: WRAP[sd]['m_h'] = WRAP[sd]['m_h'] + dp * (mv / dp.length)
    print('OT grasp', sd, 'hollow r', round(math.sqrt(max(sol[2] + sol[0] ** 2 + sol[1] ** 2, 0.0)), 4), 'empty r', round(r0, 4),
          'socket centre off the wrap axis', round(dp.length, 4), 'moved', round(mv, 4))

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
VA, JI, WT = VA_ALL, JI_ALL, WT_ALL
_top = list(TOP_ALL)
SKMASK = np.array([not ('Hand' in n or 'ForeArm' in n) for n in _top])
VA, JI, WT = VA[SKMASK], JI[SKMASK], WT[SKMASK]
print('OT skin check: nearest skin vertex to Head / LeftFoot joint', round(float(np.min(np.linalg.norm(VA - np.array(J['Head'][:]), axis=1))), 3), round(float(np.min(np.linalg.norm(VA - np.array(J['LeftFoot'][:]), axis=1))), 3))
def skin_A(Wr, Wp):
    Mr = np.zeros((len(ORDER), 3, 3)); Mt = np.zeros((len(ORDER), 3))
    for k, n in enumerate(ORDER):
        r = Wr[n].to_matrix() @ _Binv[n]; Mr[k] = np.array(r); Mt[k] = np.array((Wp[n] - r @ J[n])[:])
    out = np.zeros_like(VA)
    for c in range(4):
        out += WT[:, c:c + 1] * (np.einsum('nij,nj->ni', Mr[JI[:, c]], VA) + Mt[JI[:, c]])
    return out

WS_T = {}
def seat_w(clip, t):
    """1 while hare's hips are within 12 cm of its saddle point (the otter's hips then follow the saddle), 0 past 15 cm"""
    hips_h = Vector(sample(*clip[(NI['Hips'], 'translation')], t, 'translation'))
    s_h = TAi @ bike_node(clip, 'mtb_bike', t, False) @ SADDLE
    ws = (hips_h - s_h).length; ws = 1.0 if ws < 0.12 else (0.0 if ws > 0.15 else 1 - (ws - 0.12) / 0.03)
    return ws * ws * (3 - 2 * ws)

def body_pose(clip, t, extra=0.0):
    """the otter's retargeted local rotations + Hips translation at t, before the limb IK (seat fit, spine sit-up + extra)"""
    extra, hlift = extra if isinstance(extra, tuple) else (extra, 0.0)
    R = {}
    for n in TOPO:
        R[n] = q4(sample(*clip[(NI[n], 'rotation')], t, 'rotation')) if (NI[n], 'rotation') in clip else REST[n].copy()
    hips_h = Vector(sample(*clip[(NI['Hips'], 'translation')], t, 'translation'))
    hips = hips_h * K + HIPS_DELTA
    s_h = TAi @ bike_node(clip, 'mtb_bike', t, False) @ SADDLE; s_o = TAi @ bike_node(clip, 'mtb_bike', t, True) @ SADDLE
    ws = WS_T.get(round(t * 30)) if WS_T else None
    if ws is None: ws = seat_w(clip, t)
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
        R['Neck'] = Wr0['Spine2'].inverted() @ Quaternion((0, 0, 1), -(SPINE_BACK + extra) + 0.6 * hlift) @ Wr0['Neck']
        if hlift:
            # chin up (bars clearance for the head): 60 % in the neck, 40 % in the head
            Wr0, _ = fk(R, hips)
            R['Head'] = Wr0['Neck'].inverted() @ Quaternion((0, 0, 1), 0.4 * hlift) @ Wr0['Head']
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
# ---- pass 2: the bike's contact surfaces (ot_bikegeo.py) and hare's per-frame surface rows (ot_surfqa.py on hare) ----
GEO = json.load(open(os.environ['OT_BIKEGEO'])); HSQ = json.load(open(os.environ['OT_HARE_SQ']))
bl2gl = lambda v: Vector((v[0], v[2], -v[1]))          # Blender axes node-local -> glTF node-local
GRIPG = {'Left': (bl2gl(GEO['grip_L']['inner']), bl2gl(GEO['grip_L']['outer'])), 'Right': (bl2gl(GEO['grip_R']['inner']), bl2gl(GEO['grip_R']['outer']))}
SADG = GEO['saddle']
SAD_H = np.array([[np.nan if v is None else v for v in r] for r in SADG['top']]); SAD_B = np.array([[np.nan if v is None else v for v in r] for r in SADG['bot']])

def saddle_gap(L, G, Ht, Hb, C, lin=False):
    """per vertex (Blender frame-local L, n x 3): the shorts-to-saddle distance. Over the saddle (a top cell under it) and
    not under its underside: z - top (< 0 = in it). Past the saddle's outline (its rear and sides, up to 3 cm) and no lower
    than 2 mm under the top there: the distance to the nearest top cell (so the measure does not jump as the bottom slides
    off the saddle's edge). inf elsewhere."""
    ix = np.round((L[:, 0] - G['x0']) / G['step']).astype(int); iy = np.round((L[:, 1] - G['y0']) / G['step']).astype(int)
    inb = (ix >= 0) & (ix < G['nx']) & (iy >= 0) & (iy < G['ny'])
    hz = np.full(len(L), np.nan); bz = hz.copy(); hz[inb] = Ht[ix[inb], iy[inb]]; bz[inb] = Hb[ix[inb], iy[inb]]
    d = np.full(len(L), np.inf)
    m = ~np.isnan(hz) & (L[:, 2] > bz - 0.001); d[m] = L[m, 2] - hz[m]
    o = np.nonzero(np.isnan(hz) & (L[:, 0] > C[:, 0].min() - 0.03) & (L[:, 0] < C[:, 0].max() + 0.03) & (L[:, 1] > C[:, 1].min() - 0.03)
                   & (L[:, 1] < C[:, 1].max() + 0.03) & (L[:, 2] > C[:, 2].min() - 0.002))[0]
    if len(o):
        dz_ = L[o, None, 2] - C[None, :, 2]
        q = (L[o, None, 0] - C[None, :, 0]) ** 2 + (L[o, None, 1] - C[None, :, 1]) ** 2 + np.maximum(dz_, 0.0) ** 2
        q = np.where(dz_ > -0.002, q, np.inf); k_ = q.argmin(1); r_ = np.arange(len(o))
        if lin:
            # for the seat solve: height over the nearest edge point plus the distance past the edge, so the measure
            # answers the hips' height 1:1 (the true distance hardly changes with height when the point is mostly beside)
            dxy = np.sqrt((L[o, 0] - C[k_, 0]) ** 2 + (L[o, 1] - C[k_, 1]) ** 2)
            d[o] = np.where(np.isfinite(q[r_, k_]), dz_[r_, k_] + dxy, np.inf)
        else:
            d[o] = np.sqrt(q[r_, k_])
    return d
def saddle_cells(G, Ht):
    ii, jj = np.nonzero(~np.isnan(Ht))
    return np.stack([G['x0'] + ii * G['step'], G['y0'] + jj * G['step'], Ht[ii, jj]], 1)
SAD_C = saddle_cells(SADG, SAD_H)
PEDG = {pn: GEO[pn] for pn in ('pedal_L', 'pedal_R')}
PED_TL = {pn: bl2gl(((PEDG[pn]['x'][0] + PEDG[pn]['x'][1]) / 2, (PEDG[pn]['y'][0] + PEDG[pn]['y'][1]) / 2, PEDG[pn]['top'])) for pn in PEDG}
SEATI = np.nonzero(np.isin(TOP_ALL, ['Hips', 'LeftUpLeg', 'RightUpLeg']))[0]
FOOTI = {sd: np.nonzero(np.isin(TOP_ALL, [sd + 'Foot', sd + 'ToeBase', sd + 'Toe_End']))[0] for sd in ('Left', 'Right')}
SOLE_GAP = float(os.environ.get('OT_SOLE_GAP', '0.001'))
SEAT_DX = float(os.environ.get('OT_SEAT_DX', '0.0'))
FOOT_X = float(os.environ.get('OT_FOOT_X', '0.0'))         # ball of the foot across the pedal, from its middle, outward
REACH = float(os.environ.get('OT_REACH', '0.97'))           # the arm's longest stretch to a grip, of its full length       # the whole rider along the bike (+ forward), metres
def _local_bl(X, M):
    """A-frame points -> Blender-axes node-local of the node whose A-frame matrix is M"""
    Mi = M.inverted(); L = X @ np.array(Mi.to_3x3()).T + np.array(Mi.translation[:])
    return np.stack([L[:, 0], -L[:, 2], L[:, 1]], 1)
def seat_d(X, Mfr, where=False):
    """shorts to saddle (saddle_gap): the least, None if no shorts vertex is over or near the saddle"""
    Lb = _local_bl(X, Mfr); d = saddle_gap(Lb, SADG, SAD_H, SAD_B, SAD_C, lin=True)
    if not np.isfinite(d).any(): return None
    k = int(np.argmin(d))
    return (float(d[k]), Lb[k].round(4).tolist()) if where else float(d[k])
def sole_d(X, Mp, pn):
    """shoe over the pedal platform: min (z - pedal top), None if no shoe vertex is over it"""
    pd = PEDG[pn]; Lb = _local_bl(X, Mp)
    m = (Lb[:, 0] > pd['x'][0]) & (Lb[:, 0] < pd['x'][1]) & (Lb[:, 1] > pd['y'][0]) & (Lb[:, 1] < pd['y'][1]) & (Lb[:, 2] > pd['top'] - 0.03)
    return float((Lb[m, 2] - pd['top']).min()) if m.any() else None
def seat_target(dh):
    """the otter's shorts-to-saddle gap from hare's: on the saddle (+1 mm) wherever hare's shorts touch or sink, then
    blending back to hare's own height above the saddle by 15 mm"""
    if dh <= 0.005: return 0.001 + 0.6 * max(dh, 0.0)
    if dh <= 0.015: return 0.004 + 1.1 * (dh - 0.005)
    return dh
def hare_rows(cn, times):
    rows = {r['f']: r for r in HSQ['rows'][cn]}
    return [rows.get(int(round(t * 30))) or rows[min(rows, key=lambda k_: abs(k_ - t * 30))] for t in times]
ramp = lambda d, a_, b_: 1.0 if d < a_ else (0.0 if d > b_ else 1 - (d - a_) / (b_ - a_))
SOLVE_T = [0.0]; CUR_CN = [""]

def grip_target(side, Hw, cx, S_):
    """hare's hand turned the least that lays the otter's wrap axis (index -> pinky) along the grip (outward); the wrap axis
    then sits on the grip axis with the finger block centred on the grip. If the arm cannot reach that wrist, the hand rolls
    about the grip (the wrap stays the same) by the least angle that brings the wrist within REACH of the shoulder.
    Returns (hand rotation, wrist, reach limit)."""
    Rh = Hw[side + 'Hand'].to_quaternion()
    gin, gout = cx['grip'][side]
    gdir = (gout - gin).normalized(); gmid = (gin + gout) * 0.5
    Rg = (Rh @ WRAP[side]['a_h']).rotation_difference(gdir) @ Rh
    lim = (LEN(side + 'ForeArm') + LEN(side + 'Hand')) * REACH
    wc = lambda ph: gmid - (Quaternion(gdir, ph) @ Rg) @ WRAP[side]['m_h']
    if (wc(0.0) - S_).length > lim:
        cand = [ph for k_ in range(1, 91) for ph in (math.radians(k_), -math.radians(k_)) if (wc(ph) - S_).length <= lim]
        ph = cand[0] if cand else min((math.radians(k_) for k_ in range(-90, 91)), key=lambda ph: (wc(ph) - S_).length)
        Rg = Quaternion(gdir, ph) @ Rg
    return Rg, gmid - Rg @ WRAP[side]['m_h'], lim

def lean_need(Wp, Hw, cx):
    """the chest lean (vector) that brings out-of-reach gripping hands' blended wrist targets within LEAN_REACH"""
    sh_ = Vector((0, 0, 0))
    for side in ('Left', 'Right'):
        if cx['wh'][side] > 0:
            _, wc_, lim_ = grip_target(side, Hw, cx, Wp[side + 'Arm'])
            d_ = Wp[side + 'Hand'].lerp(wc_, cx['wh'][side]) - Wp[side + 'Arm']     # the blended wrist target, as below
            lf_ = lim_ / REACH * LEAN_REACH
            if d_.length > lf_: sh_ += d_.normalized() * (d_.length - lf_) * cx['wh'][side]
    if sh_.length > LEAN_MAX: sh_ = sh_ * (LEAN_MAX / sh_.length)
    return sh_

def solve(clip, t, extra, dz, Hw, cx, dx=0.0, dy=0.0, lean=None, kspread=None, limb=None):
    """the otter's pose at t: retarget + seat shift dz (along the saddle's up), then hands on the grips (the wrap axis of the
    curled fingers on the grip axis) and soles on the pedal tops (sole flat on the platform, gap SOLE_GAP from the skin)"""
    R, hips = body_pose(clip, t, extra)
    hips = hips + cx['ups'] * dz + cx['fwd'] * (SEAT_DX + dy) + cx['lat'] * dx
    Wr, Wp = fk(R, hips)
    # a gripping hand still out of the arm's reach after the roll (the 360's re-grab): the chest leans toward the grip by
    # the shortfall (faded by the hand weight; the clip loop eases it over the keys and passes it in)
    sh_ = lean_need(Wp, Hw, cx) if lean is None else lean
    if sh_.length > 0:
        # the chest turns about the Spine joint so the shoulders' midpoint moves by sh_ (the bottom stays on the saddle)
        c_ = (Wp['LeftArm'] + Wp['RightArm']) * 0.5 - Wp['Spine']; ax_l = c_.cross(sh_)
        if ax_l.length > 1e-9:
            R['Spine'] = Wr[PAR['Spine']].inverted() @ Quaternion(ax_l.normalized(), sh_.length / c_.length) @ Wr['Spine']
            Wr, Wp = fk(R, hips)
    st_ = {'reach_arm': 0.0, 'reach_leg': 0.0, 'lean_mm': sh_.length * 1000}
    for side in ('Left', 'Right'):
        # ---- hand ----
        w = cx['wh'][side]
        Rh = Hw[side + 'Hand'].to_quaternion(); Rhand = Rh
        wrist = Wp[side + 'Hand'].copy()
        S_ = Wp[side + 'Arm']
        out_dir = Vector((0, 0, -1 if side == 'Left' else 1))
        h0 = Wp[side + 'ForeArm'] - S_                     # FK elbow direction
        if w > 0:
            Rg, wrist_c, lim = grip_target(side, Hw, cx, S_)
            if w < 1.0:
                # grabbing / letting go: the wrist arcs out (away from the grip, toward hare's own hand) so the curled
                # fingers come onto the grip from outside instead of cutting through it
                gin, gout = cx['grip'][side]; gd_ = (gout - gin).normalized(); gm_ = (gin + gout) * 0.5
                n_ = wrist - gm_; n_ = n_ - gd_ * n_.dot(gd_)
                if n_.length > 1e-6: wrist_c = wrist_c + n_.normalized() * (HAND_ARC * 4 * w * (1 - w) / max(w, 1e-3))
            wrist = wrist.lerp(wrist_c, w); Rhand = Rh.slerp(Rg, w)
            hh = Hw[side + 'ForeArm'].translation - Hw[side + 'Arm'].translation
            ax_ = (Hw[side + 'Hand'].translation - Hw[side + 'Arm'].translation).normalized()
            hh = (hh - ax_ * hh.dot(ax_)) / max(hh.length, 1e-6)
            h1 = hh * ELB[0] + out_dir * ELB[1] + Vector((0, -1, 0)) * ELB[2]
        else:
            h1 = h0
        ax0 = (Wp[side + 'Hand'] - S_).normalized()
        h0n = (h0 - ax0 * h0.dot(ax0) + out_dir * 0.004).normalized(); h1n = h1.normalized()
        if HINT_MODE == 'slerp' and w > 0:
            hint = h0n.slerp(h1n, w, h1n) if h0n.dot(h1n) > -0.9999 else h1n
        else:
            hint = h0n.lerp(h1n, w)
        if limb and limb['h'].get(side) is not None:
            wrist = wrist + limb['h'][side] * _hpf(w)         # a hand off the grips pushed out of the bars (limb pass)
        if limb and limb.get('e') and limb['e'][side].length > 1e-6:
            hint = (hint.normalized() + limb['e'][side]).normalized()   # the elbow swung off the bars (limb pass)
        r = two_bone_hinge(Wr, Wp, R, side + 'Arm', side + 'ForeArm', side + 'Hand', wrist, hint, Vector((1, 0, 0)))
        if w > 0.999: st_['reach_arm'] = max(st_['reach_arm'], r)
        Wr, Wp = fk(R, hips)
        R[side + 'Hand'] = Wr[side + 'ForeArm'].inverted() @ Rhand
        Wr, Wp = fk(R, hips)
        # ---- foot ----
        w = cx['wf'][side]; pn = cx['ped'][side]
        Rf = Hw[side + 'Foot'].to_quaternion()
        if w > 0:
            Ph, Po = cx['Ph'][pn], cx['Po'][pn]; tl_ = PED_TL[pn]
            # hare's toe offset from the pedal top, unscaled, but across the pedal the ball of the foot sits FOOT_X from the
            # platform's middle (hare's is at the inner edge: the otter's wider shoe would touch the crank arm and the
            # heel the chainstay)
            off = Po.to_3x3().normalized().inverted() @ (Hw[side + 'ToeBase'].translation - Ph @ tl_)
            off.x = (FOOT_X + (limb['f'].get(side, 0.0) if limb else 0.0)) * (-1 if pn == 'pedal_L' else 1)   # + the limb pass's shift
            toe_t = Po @ (tl_ + off)
            up_p = (Po.to_3x3() @ Vector((0, 1, 0))).normalized()
            sole_dn = Rf @ (B[side + 'Foot'].inverted() @ Vector((0, -1, 0)))
            Rf1 = sole_dn.rotation_difference(-up_p) @ Rf     # hare's foot turned the least that puts the sole flat on the pedal
            # and its toe line kept within FOOT_YAW of the pedal's forward (hare's turns far in the tabletop: the otter's
            # longer shoe would swing its heel / toe into the crank arm)
            fw_p = cx['fwd'] - up_p * cx['fwd'].dot(up_p); fw_p.normalize()
            td = Rf1 @ (B[side + 'Foot'].inverted() @ (J[side + 'ToeBase'] - J[side + 'Foot'])); td = td - up_p * td.dot(up_p)
            if td.length > 1e-6:
                yaw = math.atan2(fw_p.cross(td.normalized()).dot(up_p), fw_p.dot(td.normalized()))
                if abs(yaw) > FOOT_YAW: Rf1 = Quaternion(up_p, math.copysign(FOOT_YAW, yaw) - yaw) @ Rf1
            Rf2 = Rf.slerp(Rf1, w)
            v_toe = B[side + 'Foot'].inverted() @ (J[side + 'ToeBase'] - J[side + 'Foot'])
            foot_fk = Wp[side + 'Foot'].copy()
            hint = Hw[side + 'Leg'].translation - Hw[side + 'UpLeg'].translation
            ax_ = (Hw[side + 'Foot'].translation - Hw[side + 'UpLeg'].translation).normalized()
            hint = hint - ax_ * hint.dot(ax_)
            if kspread and kspread.get(side):
                # the knee swung out (about the hip -> pedal line) where the thigh / shin would be in the frame
                hint = Quaternion((toe_t - Wp[side + 'UpLeg']).normalized(), kspread[side]) @ hint
            Ru0, Rl0 = R[side + 'UpLeg'].copy(), R[side + 'Leg'].copy()
            def leg(target, Rfoot):
                R[side + 'UpLeg'] = Ru0.copy(); R[side + 'Leg'] = Rl0.copy()
                Wr_, Wp_ = fk(R, hips)
                rr = two_bone(Wr_, Wp_, R, side + 'UpLeg', side + 'Leg', side + 'Foot', target, hint)
                Wr_, Wp_ = fk(R, hips); R[side + 'Foot'] = Wr_[side + 'Leg'].inverted() @ Rfoot
                return rr
            # the sole height from the skinned shoe, worked out at full contact, then blended in with w
            dzf = 0.0
            for it in range(4):
                leg(toe_t - Rf1 @ v_toe + up_p * dzf, Rf1)
                Wr_, Wp_ = fk(R, hips)
                d = sole_d(skin_sub(Wr_, Wp_, FOOTI[side]), Po, pn)
                if d is None: break
                dzf += SOLE_GAP - d
                if abs(SOLE_GAP - d) < 2e-4: break
            tgt_f = foot_fk.lerp(toe_t - Rf2 @ v_toe + up_p * dzf, w)
            if limb and limb['fp'].get(side) is not None:
                tgt_f = tgt_f + limb['fp'][side] * _hpf(w)     # a shoe coming off / onto the pedal pushed out of the frame
            r = leg(tgt_f, Rf2)
            # while the foot blends on / off the pedal it must not pass through it: lift it to SOLE_GAP where it would
            for it in range(4):
                Wr_, Wp_ = fk(R, hips)
                d = sole_d(skin_sub(Wr_, Wp_, FOOTI[side]), Po, pn)
                if d is None or d >= SOLE_GAP - 2e-4: break
                tgt_f = tgt_f + up_p * (SOLE_GAP - d); r = leg(tgt_f, Rf2)
            st_['reach_leg'] = max(st_['reach_leg'], r)
            Wr, Wp = fk(R, hips)
        else:
            if limb and limb['fp'].get(side) is not None and limb['fp'][side].length > 1e-6:
                # a shoe off the pedal pushed out of the frame (limb pass): the leg's IK to the moved ankle
                hint = Hw[side + 'Leg'].translation - Hw[side + 'UpLeg'].translation
                ax_ = (Hw[side + 'Foot'].translation - Hw[side + 'UpLeg'].translation).normalized(); hint = hint - ax_ * hint.dot(ax_)
                two_bone(Wr, Wp, R, side + 'UpLeg', side + 'Leg', side + 'Foot', Wp[side + 'Foot'] + limb['fp'][side], hint)
                Wr, Wp = fk(R, hips)
            R[side + 'Foot'] = Wr[side + 'Leg'].inverted() @ Rf
            Wr, Wp = fk(R, hips)
    return R, hips, Wr, Wp, st_

# the legs' clearance from the frame mesh (top tube, saddle sides, seat stays): skin led by Hips / UpLeg / Leg
from mathutils.bvhtree import BVHTree
LEGI = np.nonzero(np.isin(TOP_ALL, ['Hips', 'LeftUpLeg', 'RightUpLeg', 'LeftLeg', 'RightLeg']))[0]
_FM = GEO.get('frame_mesh')
FRT = BVHTree.FromPolygons([Vector(v) for v in _FM['v']], [tuple(f) for f in _FM['f']]) if _FM else None
_FDIRS = [Vector(d).normalized() for d in ((0.0013, 0.0007, 1), (0.001, 0.002, -1), (1, 0.002, 0.001))]
LEGS = {sd: np.nonzero(np.isin(TOP_ALL, [sd + 'UpLeg', sd + 'Leg']))[0] for sd in ('Left', 'Right')}
def frame_pen(Wr, Wp, Mfr, skip_saddle=False, idx=None):
    """the deepest Hips / UpLeg / Leg skin point inside the frame mesh: (depth, outward normal, point), Blender frame-local;
    (0, None, None) if none (nearest face behind the point, confirmed by ray parity on 2 of 3 rays)"""
    if FRT is None: return 0.0, None, None
    Lb = _local_bl(skin_sub(Wr, Wp, LEGI if idx is None else idx), Mfr); best = (0.0, None, None)
    if skip_saddle:
        # the saddle's own slab (the seat fit's job on seated keys) left out
        ix = np.round((Lb[:, 0] - SADG['x0']) / SADG['step']).astype(int); iy = np.round((Lb[:, 1] - SADG['y0']) / SADG['step']).astype(int)
        inb = (ix >= 0) & (ix < SADG['nx']) & (iy >= 0) & (iy < SADG['ny'])
        bz = np.full(len(Lb), np.nan); bz[inb] = SAD_B[ix[inb], iy[inb]]
        Lb = Lb[~(~np.isnan(bz) & (Lb[:, 2] > bz - 0.002))]
    for p in Lb:
        pv = Vector(p); loc, nor, idx, d = FRT.find_nearest(pv, 0.04)
        if loc is None or d <= max(best[0], 1e-3) or (pv - loc).dot(nor) >= 0: continue
        odd = 0
        for dr in _FDIRS:
            o2 = pv.copy(); n_ = 0
            for _ in range(32):
                h = FRT.ray_cast(o2, dr, 3.0)
                if h[0] is None: break
                n_ += 1; o2 = h[0] + dr * 1e-5
            odd += n_ % 2
        if odd >= 2: best = (d, nor.normalized(), pv)
    return best

# the saddle's own clearance (the hips lift, last): frame-mesh vertices of the saddle and its nose inside the skinned body
# (its faces, not only its vertices: the narrow nose pokes up between the thighs' vertices), and Hips / UpLeg skin inside
# the frame mesh around the saddle. Where that is deeper than LIFT_TOL the hips go up (2 mm steps, at most LIFT_MAX).
BTRI = [tuple(int(i) for i in t) for t in np.array(body['ind']).reshape(-1, 3)]
ALLI = np.arange(len(VA_ALL))
SEATZ = np.nonzero(np.isin(TOP_ALL, ['Hips', 'LeftUpLeg', 'RightUpLeg']))[0]
_FV = np.array(_FM['v']) if _FM else np.zeros((0, 3))
SADV = [Vector(v) for v in _FV[(np.abs(_FV[:, 0]) < 0.06) & (_FV[:, 2] > 0.10) & (_FV[:, 1] > -0.26) & (_FV[:, 1] < 0.012)]]
LIFT_TOL = float(os.environ.get('OT_LIFT_TOL', '0.009')); LIFT_MAX = 0.03; SLIDE_MAX = 0.02
SEAT_LIFT_MAX = 0.012           # on seated keys, the most the hips go up when sliding back does not clear the saddle
SEAT_GAP_MAX = 0.0045           # on hare's seated keys the lift stops before the shorts float more than this over the saddle
def _parity(tree, p):
    odd = 0
    for dr in _FDIRS:
        o2 = p.copy(); n_ = 0
        for _ in range(32):
            h = tree.ray_cast(o2, dr, 3.0)
            if h[0] is None: break
            n_ += 1; o2 = h[0] + dr * 1e-5
        odd += n_ % 2
    return odd >= 2
BTRI_LEAD = TOP_ALL[np.array(BTRI)[:, 0]]
def bike_in_body(Wr, Wp, M, verts, leads):
    """the deepest of verts (bike part node-local, Blender axes) inside the skinned body, on faces led by leads:
    (depth, the body face's outward normal there, node-local)"""
    Xl = _local_bl(skin_sub(Wr, Wp, ALLI), M)
    bt = BVHTree.FromPolygons([Vector(v) for v in Xl], BTRI); best = (0.0, None)
    for p in verts:
        loc, nor, fi, d = bt.find_nearest(p, 0.04)
        if loc is None or d <= max(best[0], 1e-3) or (p - loc).dot(nor) >= 0 or BTRI_LEAD[fi] not in leads: continue
        if _parity(bt, p): best = (d, nor.normalized())
    return best
FRV = [Vector(v) for v in _FV]
_FBV = [Vector(v) for v in (GEO.get('fork_bars_mesh') or {'v': []})['v']]
ARMV = {sd: np.nonzero(np.char.startswith(TOP_ALL.astype(str), sd + 'Hand') | (TOP_ALL == sd + 'ForeArm'))[0] for sd in ('Left', 'Right')}
ARML = {sd: {n_ for n_ in ORDER if n_.startswith(sd + 'Hand') or n_ == sd + 'ForeArm'} for sd in ('Left', 'Right')}
FOOTL = {sd: {sd + 'Foot', sd + 'ToeBase', sd + 'Toe_End'} for sd in ('Left', 'Right')}
def saddle_pen(Wr, Wp, Mfr, side=None):
    """side: only the saddle in that thigh / shin (the knee swing's test)"""
    Xl = _local_bl(skin_sub(Wr, Wp, ALLI), Mfr)
    bt = BVHTree.FromPolygons([Vector(v) for v in Xl], BTRI); best = 0.0
    for p in SADV:
        loc, nor, fi, d = bt.find_nearest(p, 0.04)
        if loc is None or d <= max(best, 1e-3) or (p - loc).dot(nor) >= 0: continue
        if side and BTRI_LEAD[fi] not in (side + 'UpLeg', side + 'Leg'): continue
        if _parity(bt, p): best = d
    if side: return best
    d2, _, pv = frame_pen(Wr, Wp, Mfr, False, SEATZ)
    if pv is not None and abs(pv.x) < 0.08 and pv.z > 0.10 and -0.27 < pv.y < 0.03: best = max(best, d2)
    return best

# hands off the grips and shoes on the pedals vs the bars / the frame (the limb pass, after the hips lift): a hand off the
# grips deeper than HAND_TOL in the fork_bars mesh is pushed out along that face's normal; a shoe deeper than FOOT_TOL in
# the frame mesh (heel on the chainstay) slides outward along the pedal, 3 mm steps, at most FX_MAX
_FBM = GEO.get('fork_bars_mesh')
FBT = BVHTree.FromPolygons([Vector(v) for v in _FBM['v']], [tuple(f) for f in _FBM['f']]) if _FBM else None
HAND_TOL = 0.004; FOOT_TOL = 0.005; FX_MAX = 0.02
FA_TOL = 0.006; ELB_STEP = 0.08; ELB_MAX = float(os.environ.get('OT_ELB_MAX', '0.6'))    # forearm on the bars: the elbow hint's swing, per step / at most
FAV = {sd: np.nonzero(TOP_ALL == sd + 'ForeArm')[0] for sd in ('Left', 'Right')}
def _hpf(w): return min(1.0, (1.0 - w) * 10.0)          # the push fades out as the hand closes on the grip (w 0.9 -> 1)
def _deep(tree, Lb):
    best = (0.0, None, None)
    for p in Lb:
        pv = Vector(p); loc, nor, _i, d = tree.find_nearest(pv, 0.04)
        if loc is None or d <= max(best[0], 1e-3) or (pv - loc).dot(nor) >= 0: continue
        if _parity(tree, pv): best = (d, nor.normalized(), pv)
    return best
def _bl_dir_A(M, n):
    """a Blender-axes node-local direction -> A frame"""
    return (M.to_3x3() @ Vector((n.x, n.z, -n.y))).normalized()
def limb_pass(clip, t, EX_, dz, Hw, cx, dx, dy, lean, ks):
    lm = {'h': {'Left': Vector((0, 0, 0)), 'Right': Vector((0, 0, 0))}, 'f': {'Left': 0.0, 'Right': 0.0},
          'fp': {'Left': Vector((0, 0, 0)), 'Right': Vector((0, 0, 0))}, 'e': {'Left': Vector((0, 0, 0)), 'Right': Vector((0, 0, 0))}}
    for _it in range(8):
        _, _, Wr_, Wp_, _ = solve(clip, t, EX_, dz, Hw, cx, dx, dy, lean, ks, lm); moved = False
        for sd in ('Left', 'Right'):
            w_ = cx['wh'][sd]
            if FBT is not None and w_ < 0.999:
                d, n, _p = _deep(FBT, _local_bl(skin_sub(Wr_, Wp_, ARMV[sd]), cx['Mfb']))
                d2, n2 = bike_in_body(Wr_, Wp_, cx['Mfb'], _FBV, ARML[sd])
                if d2 > d: d, n = d2, -n2
                if d > HAND_TOL and lm['h'][sd].length * _hpf(w_) < 0.04:
                    lm['h'][sd] = lm['h'][sd] + _bl_dir_A(cx['Mfb'], n) * ((d + 0.002) / max(_hpf(w_), 0.1)); moved = True
            if FBT is not None and w_ > 0 and lm['e'][sd].length < ELB_MAX:
                # a forearm on the bars (hand on the grip): the elbow swings off them, around the shoulder-wrist line
                d, n, _p = _deep(FBT, _local_bl(skin_sub(Wr_, Wp_, FAV[sd]), cx['Mfb']))
                d2, n2 = bike_in_body(Wr_, Wp_, cx['Mfb'], _FBV, {sd + 'ForeArm'})
                if d2 > d: d, n = d2, -n2
                if d > FA_TOL:
                    nA = _bl_dir_A(cx['Mfb'], n); ax_ = (Wp_[sd + 'Hand'] - Wp_[sd + 'Arm']).normalized(); nA = nA - ax_ * nA.dot(ax_)
                    if nA.length > 1e-6: lm['e'][sd] = lm['e'][sd] + nA.normalized() * ELB_STEP; moved = True
            wf_ = cx['wf'][sd]
            if FRT is not None and wf_ < 0.999:
                d, n, _p = _deep(FRT, _local_bl(skin_sub(Wr_, Wp_, FOOTI[sd]), cx['Mfr']))
                d2, n2 = bike_in_body(Wr_, Wp_, cx['Mfr'], FRV, FOOTL[sd])
                if d2 > d: d, n = d2, -n2
                if d > FOOT_TOL and lm['fp'][sd].length * _hpf(wf_) < 0.04:
                    lm['fp'][sd] = lm['fp'][sd] + _bl_dir_A(cx['Mfr'], n) * ((d + 0.002) / max(_hpf(wf_), 0.1)); moved = True
            if FRT is not None and cx['wf'][sd] > 0 and lm['f'][sd] < FX_MAX - 1e-9:
                d, _n, _p = _deep(FRT, _local_bl(skin_sub(Wr_, Wp_, FOOTI[sd]), cx['Mfr']))
                d = max(d, bike_in_body(Wr_, Wp_, cx['Mfr'], FRV, FOOTL[sd])[0])
                if d > FOOT_TOL: lm['f'][sd] = min(FX_MAX, lm['f'][sd] + 0.003); moved = True
        if not moved: break
    return lm

SEAT_BUTT = SEATI[np.isin(TOP_ALL[SEATI], ['Hips'])]; SEAT_THIGH = SEATI[np.isin(TOP_ALL[SEATI], ['LeftUpLeg', 'RightUpLeg'])]
THIGH_SINK = float(os.environ.get('OT_THIGH_SINK', '0.006'))
DZ_LO, DZ_HI = -0.12, 0.03
DZ_SPIKE = float(os.environ.get('OT_DZ_SPIKE', '0.02'))
def seat_eff(db, dt_):
    """the shorts' contact height: the bottom (Hips skin) or the inner thighs (UpLeg skin) less THIGH_SINK, whichever is
    lower; None if neither is over or near the saddle"""
    v = [x for x in (db, None if dt_ is None else dt_ + THIGH_SINK) if x is not None]
    return min(v) if v else None

def seat_dz(clip, t, extra, Hw, cx, dh, dz0, dx, dy, lean=None, ks=None, limb=None):
    """the height part of seat_solve alone, with the sideways / fore-aft shifts fixed"""
    if dh is None or ramp(dh, 0.03, 0.06) <= 0: return 0.0
    tgt = seat_target(dh); dz = min(max(dz0, DZ_LO), DZ_HI); best = None
    for it in range(6):
        R_, hp_, Wr_, Wp_, _ = solve(clip, t, extra, dz, Hw, cx, dx, dy, lean, ks, limb)
        db = seat_d(skin_sub(Wr_, Wp_, SEAT_BUTT), cx['Mfr']); dt_ = seat_d(skin_sub(Wr_, Wp_, SEAT_THIGH), cx['Mfr'])
        e_ = seat_eff(db, dt_)
        if e_ is None: break
        err = abs(tgt - e_)
        if best is None or err < best[0]: best = (err, dz)
        step = tgt - e_
        if abs(step) < 2e-4: break
        dz = min(max(dz + step, DZ_LO), DZ_HI)
    return best[1] * ramp(dh, 0.03, 0.06) if best else 0.0

def seat_solve(clip, t, extra, Hw, cx, dh, dz0=0.0):
    """(dz, dx, dy): dz along the saddle's up rests the otter's bottom (skin led by Hips) at seat_target(hare's gap) on the
    saddle, the inner thighs allowed to touch the saddle by up to THIGH_SINK. Where that cannot be met by height alone (the
    bike swung under the rider, tabletop: the saddle nose turns into the crotch) a small search over height, sideways (dx)
    and fore-aft (dy) shifts finds the least move that clears it. The weight fades as hare rises 3 -> 6 cm above the saddle."""
    if dh is None: return 0.0, 0.0, 0.0
    ws_ = ramp(dh, 0.03, 0.06)
    if ws_ <= 0: return 0.0, 0.0, 0.0
    tgt = seat_target(dh); dz = min(max(dz0, DZ_LO), DZ_HI); best = None
    def meas(dz_, dx_, dy_):
        R_, hp_, Wr_, Wp_, _ = solve(clip, t, extra, dz_, Hw, cx, dx_, dy_)
        return seat_d(skin_sub(Wr_, Wp_, SEAT_BUTT), cx['Mfr']), seat_d(skin_sub(Wr_, Wp_, SEAT_THIGH), cx['Mfr'])
    for it in range(6):
        db, dt_ = meas(dz, 0.0, 0.0)
        e_ = seat_eff(db, dt_)
        if e_ is None: break
        err = abs(tgt - e_)
        if best is None or err < best[0]: best = (err, dz)
        step = tgt - e_
        if abs(step) < 2e-4: break
        dz = min(max(dz + step, DZ_LO), DZ_HI)
    if best is None: return 0.0, 0.0, 0.0
    if best[0] <= 0.002: return best[1] * ws_, 0.0, 0.0
    # fallback: coordinate search on (dz, dx, dy) for the least move that keeps the thighs out (<= THIGH_SINK) and the bottom
    # neither in the saddle nor floating over it
    def J(v):
        db, dt_ = meas(*v)
        j = max(0.0, -THIGH_SINK - dt_) if dt_ is not None else 0.0
        if db is not None:
            j += max(0.0, -db - 0.002) + (0.3 * max(0.0, db - tgt) if db < 0.03 else 0.0)
        return j + 0.02 * (abs(v[0] - best[1]) + abs(v[1]) + abs(v[2]))
    v = [best[1], 0.0, 0.0]; jv = J(v)
    lim = ((DZ_LO, DZ_HI), (-0.04, 0.04), (-0.04, 0.04))
    for stp in (0.01, 0.005, 0.0025):
        moved = True
        while moved:
            moved = False
            for k_ in range(3):
                for sg in (1, -1):
                    w_ = list(v); w_[k_] = min(max(w_[k_] + sg * stp, lim[k_][0]), lim[k_][1])
                    jw = J(w_)
                    if jw < jv - 1e-6: v, jv, moved = w_, jw, True
    return v[0] * ws_, v[1] * ws_, v[2] * ws_

def frame_ctx(clip, t, wh, wf, Hw):
    cx = {'wh': wh, 'wf': wf}
    fb_o = TAi @ bike_node(clip, 'fork_bars', t, True)
    cx['grip'] = {sd: (fb_o @ GRIPG[sd][0], fb_o @ GRIPG[sd][1]) for sd in GRIPG}
    cx['Mfr'] = TAi @ bike_node(clip, 'frame', t, True); cx['Mfb'] = fb_o
    cx['ups'] = (cx['Mfr'].to_3x3() @ Vector((0, 1, 0))).normalized()
    cx['fwd'] = (cx['Mfr'].to_3x3() @ Vector((0, 0, -1))).normalized()       # the saddle's nose direction (bike forward)
    cx['lat'] = (cx['Mfr'].to_3x3() @ Vector((1, 0, 0))).normalized()        # the saddle's +x side
    cx['Ph'] = {pn: TAi @ bike_node(clip, pn, t, False) for pn in PEDG}; cx['Po'] = {pn: TAi @ bike_node(clip, pn, t, True) for pn in PEDG}
    cx['ped'] = {sd: min(PEDG, key=lambda pn: (Hw[sd + 'ToeBase'].translation - cx['Ph'][pn] @ PED_TL[pn]).length) for sd in ('Left', 'Right')}
    return cx

stats = {}
def _ease_c(xs, cyc, r=2, key=None, zero=0.0):
    """max over +-r keys, then the mean over +-r keys; around the loop if cyc (the last key is the first key again)"""
    n = len(xs); key = key or (lambda v: v)
    if cyc and n > 2:
        m = n - 1
        dl = [max((xs[j % m] for j in range(i - r, i + r + 1)), key=key) for i in range(m)]
        out = [sum((dl[j % m] for j in range(i - r, i + r + 1)), zero) / (2 * r + 1) for i in range(m)]
        return out + [out[0]]
    dl = [max(xs[max(0, i - r):i + r + 1], key=key) for i in range(n)]
    return [sum(dl[max(0, i - r):i + r + 1], zero) / len(dl[max(0, i - r):i + r + 1]) for i in range(n)]
_ONLY = [c_ for c_ in os.environ.get('OT_ONLY', '').split(',') if c_]    # debugging: only these clips
for cn in [c_ for c_ in CLIPS if not _ONLY or c_ in _ONLY]:
    clip = g.clip(cn); CUR_CN[0] = cn
    ht = max((v[0] for v in clip.values()), key=len)          # the clip's full key grid (some channels have 1 key)
    times = [float(x) for x in ht]
    HR = hare_rows(cn, times)
    # the hips' saddle-follow weight, eased over the keys (dilated +-2, averaged +-2): hare leaves its saddle within a key
    # or two in the jumps, and the otter's two hips placements (saddle-relative / scaled) are several cm apart
    WS_T.clear(); _w = [seat_w(clip, t) for t in times]
    _w = [max(_w[max(0, i - 2):i + 3]) for i in range(len(_w))]
    _w = [sum(_w[max(0, i - 2):i + 3]) / len(_w[max(0, i - 2):i + 3]) for i in range(len(_w))]
    WS_T.update({round(t * 30): w_ for t, w_ in zip(times, _w)})
    keys = {n: [] for n in ANIM}; keys_t = []
    st = {'reach_arm': 0, 'reach_leg': 0, 'w_hand': [], 'w_foot': [], 'dz': [], 'seat': []}
    # contact weights over time, from hare's surface-QA rows (the same rules as the QA's contact frames): hands 1 where
    # hare's palm point is < 35 mm from the grip middle (0 above 65 mm), feet 1 where hare's ToeBase is < 65 mm from the
    # pedal top centre (0 above 100 mm). Dilated by +-HAND_WIN keys and averaged, so hare's contact keys stay at 1 and a fast
    # let-go / grab still blends over a few frames (no pops).
    def wts(raw):
        dl = [max(raw[max(0, i - HAND_WIN):i + HAND_WIN + 1]) for i in range(len(raw))]
        sm = [sum(dl[max(0, i - HAND_WIN):i + HAND_WIN + 1]) / len(dl[max(0, i - HAND_WIN):i + HAND_WIN + 1]) for i in range(len(dl))]
        return [w_ * w_ * (3 - 2 * w_) for w_ in sm]
    WH = {sd: wts([ramp(r['palmC' + sd[0]], 0.035, 0.065) for r in HR]) for sd in ('Left', 'Right')}
    # feet: hare's ToeBase ramp, its let-go / landing softened over +-2 keys outside the contact keys (no dilation: a foot
    # held on its pedal after hare's has left would stretch the leg)
    def wtsf(raw):
        av = [sum(raw[max(0, i - 2):i + 3]) / len(raw[max(0, i - 2):i + 3]) for i in range(len(raw))]
        return [w_ * w_ * (3 - 2 * w_) for w_ in (max(r_, a_) for r_, a_ in zip(raw, av))]
    WF = {sd: wtsf([ramp(r['toe' + sd[0]], 0.065, 0.10) for r in HR]) for sd in ('Left', 'Right')}
    CX = []; HWS = []; DZ0 = []
    for ti_, t in enumerate(times):
        Hw = hare_pose(clip, t); HWS.append(Hw)
        cx = frame_ctx(clip, t, {sd: WH[sd][ti_] for sd in WH}, {sd: WF[sd][ti_] for sd in WF}, Hw); CX.append(cx)
        DZ0.append(seat_solve(clip, t, 0.0, Hw, cx, HR[ti_]['seat']))
    # a looping clip (hare's first and last keys the same pose): the late passes ease around the loop
    CYC = all(max(abs(a_ - b_) for ra_, rb_ in zip(HWS[0][n_], HWS[-1][n_]) for a_, b_ in zip(ra_, rb_)) < 1e-4 for n_ in TOPO)
    # the sideways / fore-aft slides ease in and out over +-2 keys (dilated first, so their peak keys keep their full value)
    def _ease(xs):
        dl = [max(xs[max(0, i - 2):i + 3], key=abs) for i in range(len(xs))]
        return [sum(dl[max(0, i - 2):i + 3]) / len(dl[max(0, i - 2):i + 3]) for i in range(len(dl))]
    _dx = _ease([d_[1] for d_ in DZ0]); _dy = _ease([d_[2] for d_ in DZ0])
    DZ0 = [(d_[0], x_, y_) for d_, x_, y_ in zip(DZ0, _dx, _dy)]
    # where a slide was eased in, the height is worked out again with it
    for ti_, t in enumerate(times):
        if (DZ0[ti_][1] or DZ0[ti_][2]) and HR[ti_]['seat'] is not None:
            ws_ = ramp(HR[ti_]['seat'], 0.03, 0.06)
            DZ0[ti_] = (seat_dz(clip, t, 0.0, HWS[ti_], CX[ti_], HR[ti_]['seat'], DZ0[ti_][0] / max(ws_, 1e-6), DZ0[ti_][1], DZ0[ti_][2]), DZ0[ti_][1], DZ0[ti_][2])
    # off the saddle (hare's shorts 5 mm or more above it) the height is averaged over +-2 keys (never lower than the
    # key's own, so no sink), so leaving and coming back to the saddle does not jolt the hips
    _dz = [d_[0] for d_ in DZ0]
    DZ0 = [(max(sum(_dz[max(0, i - 2):i + 3]) / len(_dz[max(0, i - 2):i + 3]), d_[0]) if (HR[i]['seat'] is None or HR[i]['seat'] >= 0.005) else d_[0], d_[1], d_[2])
           for i, d_ in enumerate(DZ0)]
    # bars clearance: where hare pulls the bars into its chest (air, takeoff) the otter's longer torso would put the bars
    # through its shoulders / upper arms. Per key: the smallest extra sit-up (0..MAX_EXTRA deg) that keeps the bar segment
    # CLEAR from the skinned body (hands and forearms excepted), then a +-3-key max and average so the extra eases in and out.
    need = []; needh = []
    for ti_, t in enumerate(times):
        fbo_ = TAi @ bike_node(clip, 'fork_bars', t, True); g0, g1 = fbo_ @ GRIPS_FB[0], fbo_ @ GRIPS_FB[1]
        def clr(ex, hl=0.0):
            R_, hp_ = body_pose(clip, t, (ex, hl)); hp_ = hp_ + CX[ti_]['ups'] * DZ0[ti_][0] + CX[ti_]['fwd'] * SEAT_DX + CX[ti_]['lat'] * DZ0[ti_][1] + CX[ti_]['fwd'] * DZ0[ti_][2]; Wr_, P_ = fk(R_, hp_)
            X = skin_A(Wr_, P_)
            a_ = np.array(g0[:]); v_ = np.array((g1 - g0)[:])
            s_ = np.clip((X - a_) @ v_ / v_.dot(v_), 0.0, 1.0)
            return float(np.min(np.linalg.norm(X - (a_ + s_[:, None] * v_), axis=1)))
        ex = 0.0; hl = 0.0; c0_ = clr(0.0); st.setdefault('clr0', []).append(c0_)
        if c0_ < CLEAR:
            lo_, hi_ = 0.0, MAX_EXTRA
            if clr(hi_) < CLEAR: ex = hi_
            else:
                for _ in range(12):
                    mid_ = (lo_ + hi_) / 2
                    if clr(mid_) < CLEAR: lo_ = mid_
                    else: hi_ = mid_
                ex = hi_
            if clr(0.0, HEAD_MAX) >= CLEAR:
                lo_, hi_ = 0.0, HEAD_MAX
                for _ in range(12):
                    mid_ = (lo_ + hi_) / 2
                    if clr(0.0, mid_) < CLEAR: lo_ = mid_
                    else: hi_ = mid_
                hl = hi_
            else: hl = None
        need.append(ex)
        needh.append(hl)
    def _ease3(xs):
        mx = [max(xs[max(0, i - 3):i + 4]) for i in range(len(xs))]
        return [sum(mx[max(0, i - 3):i + 4]) / len(mx[max(0, i - 3):i + 4]) for i in range(len(mx))]
    EXTRA = _ease3(need); HLIFT = [0.0] * len(times)
    # the sit-up pulls the shoulders back: if that takes a gripping hand out of the arm's reach anywhere in the clip, the
    # keys where the head alone comes near the bars (the 360's crouch) lift the chin instead
    rch = max((solve(clip, t, (EXTRA[ti_], 0.0), DZ0[ti_][0], HWS[ti_], CX[ti_], DZ0[ti_][1], DZ0[ti_][2])[4]['reach_arm']
               for ti_, t in enumerate(times) if EXTRA[ti_] > 0), default=0.0)
    if rch > REACH_UP:
        EXTRA = _ease3([0.0 if h_ is not None else e_ for e_, h_ in zip(need, needh)])
        HLIFT = _ease3([h_ or 0.0 for h_ in needh])
    st['head_lift_deg_max'] = round(math.degrees(max(HLIFT)), 1)
    st['extra_deg_max'] = round(math.degrees(max(EXTRA)), 1); st['clr0_min'] = round(min(st.pop('clr0')), 4)
    # the chest lean toward an out-of-reach grip, per key from the pose with its seat fit, eased over +-3 keys (dilated by
    # the longest, then averaged) so it comes and goes smoothly
    LN = []
    for ti_, t in enumerate(times):
        EX_ = (EXTRA[ti_], HLIFT[ti_]); R_, hp_ = body_pose(clip, t, EX_)
        hp_ = hp_ + CX[ti_]['ups'] * DZ0[ti_][0] + CX[ti_]['fwd'] * (SEAT_DX + DZ0[ti_][2]) + CX[ti_]['lat'] * DZ0[ti_][1]
        LN.append(lean_need(fk(R_, hp_)[1], HWS[ti_], CX[ti_]))
    _ld = [max(LN[max(0, i - 3):i + 4], key=lambda v: v.length) for i in range(len(LN))]
    LEAN = [sum(_ld[max(0, i - 3):i + 4], Vector((0, 0, 0))) / len(_ld[max(0, i - 3):i + 4]) for i in range(len(_ld))]
    # knees: where a thigh / shin is in the frame mesh deeper than FR_TOL (the saddle's own slab left to the seat fit on
    # seated keys), that knee swings out by the least angle (3 deg steps, at most KNEE_MAX) that clears it; eased
    KS = {sd: [] for sd in ('Left', 'Right')}
    for ti_, t in enumerate(times):
        EX_ = (EXTRA[ti_], HLIFT[ti_]); dz_, dx_, dy_ = DZ0[ti_]
        seated_ = HR[ti_]['seat'] is not None and HR[ti_]['seat'] < 0.005
        for sd in ('Left', 'Right'):
            def pen_(a_):
                _, _, Wr_, Wp_, _ = solve(clip, t, EX_, dz_, HWS[ti_], CX[ti_], dx_, dy_, LEAN[ti_], {sd: a_})
                pf_ = frame_pen(Wr_, Wp_, CX[ti_]['Mfr'], seated_, LEGS[sd])[0]
                if seated_:
                    # the saddle itself in this thigh (its side, on a tilted bike): allowed to LIFT_TOL
                    pf_ = max(pf_, saddle_pen(Wr_, Wp_, CX[ti_]['Mfr'], sd) - (LIFT_TOL - FR_TOL))
                if seated_:
                    # on the saddle the swing must not turn the inner thigh deeper into the saddle's nose
                    d_ = seat_d(skin_sub(Wr_, Wp_, SEAT_THIGH), CX[ti_]['Mfr'])
                    if d_ is not None and a_ != 0.0 and d_ < dt0_[0] - 0.001: pf_ = max(pf_, FR_TOL + 1.0)
                    if a_ == 0.0: dt0_[0] = d_ if d_ is not None else -1.0
                return pf_
            dt0_ = [-1.0]; ang = 0.0; p0 = pen_(0.0)
            if p0 > FR_TOL:
                # the side that clears it (the knee away from the frame), then the least angle that way
                st3 = math.radians(3); sg = 1.0 if pen_(st3) <= pen_(-st3) else -1.0
                ok_ = False; bst = (p0, 0.0)
                while abs(ang) < KNEE_MAX - 1e-6:
                    ang += sg * st3; pa_ = pen_(ang)
                    if pa_ < bst[0]: bst = (pa_, ang)
                    if pa_ <= FR_TOL: ok_ = True; break
                # the knee alone cannot clear it (the leg straddles the tube): the best angle if it helps by 3 mm, else none
                if not ok_: ang = bst[1] if bst[0] < p0 - 0.003 else 0.0
            KS[sd].append(ang)
    for sd in KS: KS[sd] = _ease_c(KS[sd], CYC, key=abs)
    st['knee_out_deg'] = round(math.degrees(max(abs(x) for sd in KS for x in KS[sd])), 1)
    # seated keys: the height worked out again with the knees where they now are
    for ti_, t in enumerate(times):
        dh_ = HR[ti_]['seat']; ks_ = {sd: KS[sd][ti_] for sd in KS}
        if dh_ is not None and dh_ < 0.005 and any(ks_.values()):
            DZ0[ti_] = (seat_dz(clip, t, (EXTRA[ti_], HLIFT[ti_]), HWS[ti_], CX[ti_], dh_, DZ0[ti_][0], DZ0[ti_][1], DZ0[ti_][2], LEAN[ti_], ks_), DZ0[ti_][1], DZ0[ti_][2])
    DZF = []
    for ti_, t in enumerate(times):
        dz, dx, dy = DZ0[ti_]; EX_ = (EXTRA[ti_], HLIFT[ti_])
        if (EXTRA[ti_] > 0 or HLIFT[ti_] > 0) and HR[ti_]['seat'] is not None:
            ws_ = ramp(HR[ti_]['seat'], 0.03, 0.06)
            if ws_ > 0: dz = seat_dz(clip, t, EX_, HWS[ti_], CX[ti_], HR[ti_]['seat'], dz / ws_, dx, dy, LEAN[ti_], {sd: KS[sd][ti_] for sd in KS})
        DZF.append(dz)
    # the saddle's clearance: where the saddle (and its nose) is deeper than LIFT_TOL in the body, or the shorts in the
    # frame around it: off the saddle the hips go up (the least 2 mm step that clears it); on hare's seated keys the rider
    # slides back along the saddle instead (2 mm steps, at most SLIDE_MAX, the height worked out again each time, the
    # shorts kept on the saddle: not more than SEAT_GAP_MAX over it, never deeper in it than before). Kept only if it
    # clears, or at least helps by 2 mm; eased over +-2 keys (dilated first; around the loop in looping clips)
    LF = []; BK = []; PEN0 = []
    for ti_, t in enumerate(times):
        _, dx, dy = DZ0[ti_]; EX_ = (EXTRA[ti_], HLIFT[ti_]); ks_ = {sd: KS[sd][ti_] for sd in KS}
        seated_ = HR[ti_]['seat'] is not None and HR[ti_]['seat'] < 0.005
        def sp_(dz_, dy_, dx_=dx):
            _, _, Wr_, Wp_, _ = solve(clip, t, EX_, dz_, HWS[ti_], CX[ti_], dx_, dy_, LEAN[ti_], ks_)
            g_ = seat_d(skin_sub(Wr_, Wp_, SEATI), CX[ti_]['Mfr']) if seated_ else None
            return saddle_pen(Wr_, Wp_, CX[ti_]['Mfr']), g_
        p0_, g0_ = sp_(DZF[ti_], dy); PEN0.append((round(p0_ * 1000, 1), None if g0_ is None else round(g0_ * 1000, 1)))
        best_ = (p0_, 0.0, 0.0)
        if p0_ > LIFT_TOL:
            if not seated_:
                for k_ in range(1, int(round(LIFT_MAX / 0.002)) + 1):
                    p_, _ = sp_(DZF[ti_] + 0.002 * k_, dy)
                    if p_ < best_[0]: best_ = (p_, 0.002 * k_, 0.0)
                    if p_ <= LIFT_TOL: break
            else:
                glo_ = min((g0_ if g0_ is not None else 0.0) - 0.001, -0.006)
                def gok_(g_): return g_ is not None and glo_ <= g_ <= SEAT_GAP_MAX
                for k_ in range(1, int(round(SLIDE_MAX / 0.002)) + 1):
                    b_ = 0.002 * k_
                    dzs_ = seat_dz(clip, t, EX_, HWS[ti_], CX[ti_], HR[ti_]['seat'], DZF[ti_], dx, dy - b_, LEAN[ti_], ks_)
                    p_, g_ = sp_(dzs_, dy - b_)
                    if not gok_(g_) or g_ < min(g0_ if g0_ is not None else 0.0, 0.0) - 0.001: continue
                    if p_ < best_[0]: best_ = (p_, dzs_ - DZF[ti_], b_)
                    if p_ <= LIFT_TOL: break
                if best_[0] > LIFT_TOL:
                    # no slide clears it (the saddle's side in a thigh on a tilted bike): the hips up instead (1 mm steps),
                    # the shorts kept on the saddle (not over SEAT_GAP_MAX above it, not sunk more than 6 mm or 1 mm deeper)
                    for k_ in range(1, int(round(SEAT_LIFT_MAX / 0.001)) + 1):
                        p_, g_ = sp_(DZF[ti_] + 0.001 * k_, dy)
                        if g_ is None or g_ > SEAT_GAP_MAX: break
                        if not gok_(g_): continue
                        if p_ < best_[0] - 1e-4: best_ = (p_, 0.001 * k_, 0.0)
                        if p_ <= LIFT_TOL: break
        ok_ = best_[0] <= LIFT_TOL or best_[0] < p0_ - 0.002
        LF.append(best_[1] if ok_ else 0.0); BK.append(best_[2] if ok_ else 0.0)
    SEATED = [HR[i]['seat'] is not None and HR[i]['seat'] < 0.005 for i in range(len(times))]
    LS = _ease_c([LF[i] if SEATED[i] and BK[i] <= 1e-5 else 0.0 for i in range(len(times))], CYC)
    # an eased seated lift never floats a neighbouring seated key's shorts more than SEAT_GAP_MAX over the saddle
    LS = [min(LS[i], max(0.0, SEAT_GAP_MAX - PEN0[i][1] / 1000.0)) if SEATED[i] and PEN0[i][1] is not None else LS[i] for i in range(len(times))]
    LF = _ease_c([0.0 if SEATED[i] else LF[i] for i in range(len(times))], CYC); BK = _ease_c(BK, CYC)
    LF = [LF[i] if SEATED[i] else max(LF[i], LS[i]) for i in range(len(times))]
    # seated keys: the height worked out again for the eased slide (a key only moved by its neighbours' easing
    # was never solved with it)
    for ti_, t in enumerate(times):
        if SEATED[ti_]:
            if BK[ti_] > 1e-5:
                _, dx, dy = DZ0[ti_]
                LF[ti_] = seat_dz(clip, t, (EXTRA[ti_], HLIFT[ti_]), HWS[ti_], CX[ti_], HR[ti_]['seat'], DZF[ti_], dx, dy - BK[ti_], LEAN[ti_], {sd: KS[sd][ti_] for sd in KS}) - DZF[ti_]
            else: LF[ti_] = LS[ti_]
    # every slid seated key checked: its shorts still on the saddle (a tilted bike, the tabletop: the height re-solve can
    # fail where the easing gave a key its neighbour's larger move); else that key's slide is scaled down until they are
    def _gchk(ti_, t, sc_):
        d_ = DZ0[ti_]; dx, dy = d_[1], d_[2] - BK[ti_] * sc_; ks_ = {sd: KS[sd][ti_] for sd in KS}
        lf_ = seat_dz(clip, t, (EXTRA[ti_], HLIFT[ti_]), HWS[ti_], CX[ti_], HR[ti_]['seat'], DZF[ti_], dx, dy, LEAN[ti_], ks_) - DZF[ti_]
        _, _, Wr_, Wp_, _ = solve(clip, t, (EXTRA[ti_], HLIFT[ti_]), DZF[ti_] + lf_, HWS[ti_], CX[ti_], dx, dy, LEAN[ti_], ks_)
        g_ = seat_d(skin_sub(Wr_, Wp_, SEATI), CX[ti_]['Mfr'])
        return (g_ is not None and -0.007 <= g_ <= SEAT_GAP_MAX + 0.0005), lf_
    for ti_, t in enumerate(times):
        if SEATED[ti_] and (BK[ti_] > 1e-5):
            ok_, lf_ = _gchk(ti_, t, 1.0)
            if ok_: continue
            for sc_ in (0.75, 0.5, 0.25, 0.0):
                ok_, lf_ = _gchk(ti_, t, sc_)
                if ok_ or sc_ == 0.0:
                    if os.environ.get('OT_KEYDBG'): print('OT slide scaled', cn, ti_, sc_, BK[ti_])
                    BK[ti_] *= sc_; LF[ti_] = lf_ if sc_ > 0 else LS[ti_]
                    st['slides_scaled'] = st.get('slides_scaled', 0) + 1
                    break
    st['slide_back_mm'] = round(max(BK) * 1000, 1)
    st['hips_lift_mm'] = round(max(LF) * 1000, 1)
    # the limb pass (hands off the grips out of the bars, shoes off the chainstay), eased over +-2 keys (dilated first)
    LM = []
    for ti_, t in enumerate(times):
        _, dx, dy = DZ0[ti_]
        LM.append(limb_pass(clip, t, (EXTRA[ti_], HLIFT[ti_]), DZF[ti_] + LF[ti_], HWS[ti_], CX[ti_], dx, dy - BK[ti_], LEAN[ti_], {sd: KS[sd][ti_] for sd in KS}))
    for sd in ('Left', 'Right'):
        hv = _ease_c([m['h'][sd] for m in LM], CYC, key=lambda v: v.length, zero=Vector((0, 0, 0)))
        fv = _ease_c([m['f'][sd] for m in LM], CYC)
        pv = _ease_c([m['fp'][sd] for m in LM], CYC, key=lambda v: v.length, zero=Vector((0, 0, 0)))
        ev = _ease_c([m['e'][sd] for m in LM], CYC, key=lambda v: v.length, zero=Vector((0, 0, 0)))
        for i, m in enumerate(LM): m['h'][sd] = hv[i]; m['f'][sd] = fv[i]; m['fp'][sd] = pv[i]; m['e'][sd] = ev[i]
    st['hand_push_mm'] = round(max(m['h'][sd].length for m in LM for sd in m['h']) * 1000, 1)
    st['foot_out_mm'] = round(max(m['f'][sd] for m in LM for sd in m['f']) * 1000, 1)
    st['foot_push_mm'] = round(max(m['fp'][sd].length for m in LM for sd in m['fp']) * 1000, 1)
    st['elbow_swing'] = round(max(m['e'][sd].length for m in LM for sd in m['e']), 2)
    # seated keys whose legs the limb pass moved: the height worked out again with it (the thighs carry the shorts)
    for ti_, t in enumerate(times):
        if SEATED[ti_] and any(LM[ti_]['fp'][sd].length > 1e-4 or LM[ti_]['f'][sd] > 1e-5 for sd in ('Left', 'Right')):
            _, dx, dy = DZ0[ti_]
            LF[ti_] = seat_dz(clip, t, (EXTRA[ti_], HLIFT[ti_]), HWS[ti_], CX[ti_], HR[ti_]['seat'], DZF[ti_] + LF[ti_], dx, dy - BK[ti_], LEAN[ti_], {sd: KS[sd][ti_] for sd in KS}, LM[ti_]) - DZF[ti_]
    # a one-key dip (the seat fit chasing hare's shorts through a fast take-off, superman) is held to DZ_SPIKE under the
    # lower of its neighbours: else the whole body jerks down for one key
    nk_ = len(times)
    for i in range(nk_):
        if (i == 0 or i == nk_ - 1) and not CYC: continue
        a_, b_ = DZF[(i - 1) % nk_] + LF[(i - 1) % nk_], DZF[(i + 1) % nk_] + LF[(i + 1) % nk_]
        lo_ = min(a_, b_) - DZ_SPIKE
        if DZF[i] + LF[i] < lo_:
            st['dips_held'] = st.get('dips_held', 0) + 1; LF[i] = lo_ - DZF[i]
    st['hips_lift_mm'] = round(max(LF) * 1000, 1)
    for ti_, t in enumerate(times):
        Hw = HWS[ti_]; cx = CX[ti_]
        _, dx, dy = DZ0[ti_]; dz = DZF[ti_] + LF[ti_]; dy = dy - BK[ti_]
        EX_ = (EXTRA[ti_], HLIFT[ti_])
        R, hips, Wr, Wp, st_ = solve(clip, t, EX_, dz, Hw, cx, dx, dy, LEAN[ti_], {sd: KS[sd][ti_] for sd in KS}, LM[ti_])
        st['reach_arm'] = max(st['reach_arm'], st_['reach_arm']); st['reach_leg'] = max(st['reach_leg'], st_['reach_leg']); st['lean_mm'] = max(st.get('lean_mm', 0.0), st_['lean_mm'])
        st['w_hand'] += [cx['wh']['Left'], cx['wh']['Right']]; st['w_foot'] += [cx['wf']['Left'], cx['wf']['Right']]
        st['dz'].append(dz); sd_ = seat_d(skin_sub(Wr, Wp, SEATI), cx['Mfr']); st['seat'].append(sd_)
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
    seats = [s_ for s_, r in zip(st['seat'], HR) if r['seat'] is not None and r['seat'] < 0.005 and s_ is not None]
    stats[cn] = {'extra_deg_max': st['extra_deg_max'], 'head_lift_deg_max': st['head_lift_deg_max'], 'clr0_min': st['clr0_min'], 'reach_arm': round(st['reach_arm'], 3), 'reach_leg': round(st['reach_leg'], 3), 'knee_out_deg': st.get('knee_out_deg', 0.0), 'lean_mm': round(st.get('lean_mm', 0.0), 1),
                 'hand_contact_frames': sum(1 for w in st['w_hand'] if w >= 0.999), 'foot_contact_frames': sum(1 for w in st['w_foot'] if w >= 0.999), 'frames': len(times) * 2,
                 'dz_mm': [round(min(st['dz']) * 1000, 1), round(max(st['dz']) * 1000, 1)], 'dx_mm': round(max(abs(d_[1]) for d_ in DZ0) * 1000, 1), 'dy_mm': round(max(abs(d_[2]) for d_ in DZ0) * 1000, 1),
                 'seat_mm_on_contact': [round(min(seats) * 1000, 1), round(max(seats) * 1000, 1)] if seats else None,
                 'loop': CYC, 'hips_lift_mm': st.get('hips_lift_mm', 0.0), 'slide_back_mm': st.get('slide_back_mm', 0.0), 'slides_scaled': st.get('slides_scaled', 0), 'dips_held': st.get('dips_held', 0), 'hand_push_mm': st.get('hand_push_mm', 0.0), 'foot_push_mm': st.get('foot_push_mm', 0.0), 'foot_out_mm': st.get('foot_out_mm', 0.0), 'elbow_swing': st.get('elbow_swing', 0.0), 'seated_lift_mm': round(max(LS) * 1000, 1)}
    if os.environ.get('OT_KEYDBG'):
        print('OT keys', cn, [(i, PEN0[i], round(DZF[i] * 1000, 1), round(LF[i] * 1000, 1), round(BK[i] * 1000, 1), None if HR[i]['seat'] is None else round(HR[i]['seat'] * 1000, 1),
                               None if st['seat'][i] is None else round(st['seat'][i] * 1000, 1)) for i in range(len(times))])
    print('OT clip', cn, stats[cn], flush=True)
out['stats'] = stats
out['anim_bones'] = ANIM
json.dump(out, open(OUT, 'w'))
print('OT_ANIM_DONE', OUT)


