# qa3.py -- <ride_dec.glb> <out.json> <saddle_drop> <saddle_fwd> <bar_drop> [clips]
# The pass-3 measure (BRIEF-P3), the same for every rider file: every frame at 30/s of every clip, on the skinned surface
# (linear blend skinning exactly as three.js: joint world x inverse bind matrix x stored position), against the bike's triangles.
# Contact frames are hare's (hare-ride.glb joints): hand = palm within 35 mm of its grip centre, foot = ToeBase within 75 mm of
# its pedal top, seated = hare's Hips joint < 80 mm over its saddle top (never in ready / pump / tuck).
#  1 body in bike: deepest body vertex inside a part (nearest-surface + ray parity) and deepest bike vertex inside the body;
#    classes: 'other' (limit 5 mm), 'grip' (hand skin in the grip rubber while holding: limit 2), 'wrap' (the bar inside the
#    closed paw round it, by geometry: bar vertex in the grip zone inside a hand: no limit), 'sole' (shoe in / pedal in shoe, own pedal while on it: 3), 'saddle' (seat skin and saddle while seated: 8)
#  2 contacts: seat gap (+) / sink (-) of the shorts on the saddle top, sole height over the pedal top, fist: hand skin centre to
#    grip axis, closest hand skin to the rubber (<= 5 mm), deepest skin in it (<= 2 mm)
#  3 speed: per bone, world turn per frame in the bike (mtb_bike) frame, peak per group; 2nd difference (one-frame spike)
#  4 elbow / knee flips (bend axis reverses), loops close
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rlib import *
a = sys.argv[sys.argv.index('--') + 1:]
FILE, OUT = a[0], a[1]; SDROP, SFWD, BDROP = float(a[2]), float(a[3]), float(a[4])
ONLY = a[5].split(',') if len(a) > 5 and a[5] else None
T = r'C:/Users/micha/Pictures/Claude Folder/Blender Lanes/work/b-tmp/'
g = Gltf(FILE); gh = Gltf(T + 'hare_dec.glb'); pts = json.load(open(T + 'hare_points.json'))
G = BikeGeo(g, pts, SDROP, SFWD, BDROP, geo_done=True)
GH = BikeGeo(gh, pts)
S = g.j['nodes'][g.node('mtb_bike')]['scale'][0]; SH = gh.j['nodes'][gh.node('mtb_bike')]['scale'][0]
ni = [i for i, n in enumerate(g.j['nodes']) if n.get('skin') is not None][0]
nd = g.j['nodes'][ni]; pr = g.j['meshes'][nd['mesh']]['primitives'][0]; at = pr['attributes']
sk = g.j['skins'][nd['skin']]; JN = [g.names[j] for j in sk['joints']]
IBM = np.array([r.reshape(4, 4).T for r in g.acc(sk['inverseBindMatrices'])])
Vq = g.acc(at['POSITION']); Vh = np.c_[Vq, np.ones(len(Vq))]
Jn = g.acc(at['JOINTS_0']).astype(int); Wt = g.acc(at['WEIGHTS_0']); Wt /= Wt.sum(1, keepdims=True)
TR = g.acc(pr['indices'])[:, 0].astype(int).reshape(-1, 3)
top = np.array([JN[Jn[i, np.argmax(Wt[i])]][10:] for i in range(len(Vq))])
has = lambda *k: np.array([any(t.startswith(x) for x in k) for t in top])
R_HAND = {s: has(s + 'Hand') for s in ('Left', 'Right')}
R_FOOT = {s: has(s + 'Foot', s + 'ToeBase', s + 'Toe_End') for s in ('Left', 'Right')}
R_SEAT = has('Hips', 'LeftUpLeg', 'RightUpLeg', 'Spine')
REG = np.array(['hand' if (R_HAND['Left'][i] or R_HAND['Right'][i]) else 'foot' if (R_FOOT['Left'][i] or R_FOOT['Right'][i]) else 'seat' if R_SEAT[i] else 'other' for i in range(len(Vq))])
SIDEV = np.array(['Left' if (R_HAND['Left'][i] or R_FOOT['Left'][i]) else 'Right' if (R_HAND['Right'][i] or R_FOOT['Right'][i]) else '' for i in range(len(Vq))])
GK = {'Left': 'L', 'Right': 'R'}
SAD_LOC = None
# saddle top vs sides: frame vertices of the saddle whose area-weighted normal points up (frame-local y > 0.6) are its top;
# the shorts may sit into the top (<= 8 mm, 'saddle'); the saddle's sides and nose into a thigh count as 'other' (5 mm)
_Vfr = G.local['frame']; _Tfr = G.tris['frame']; _fn = np.cross(_Vfr[_Tfr[:, 1]] - _Vfr[_Tfr[:, 0]], _Vfr[_Tfr[:, 2]] - _Vfr[_Tfr[:, 0]])
_vn = np.zeros_like(_Vfr)
for _c in range(3): np.add.at(_vn, _Tfr[:, _c], _fn)
_vn /= np.linalg.norm(_vn, axis=1, keepdims=True) + 1e-12
STOP = G.sm & (_vn[:, 1] > 0.6)
# the bar under a paw (grip zone): bar vertices near either grip axis, from the collar to the bar end. A bar vertex inside a
# hand there is the bar through the closed paw ('wrap'), holding or in its let-go / grab slide (fit3 slide out of the slot)
_Vf = G.local['fork_bars']; GZ = np.zeros(len(_Vf), bool)
for _k in 'LR':
    _c, _ax, _r, _a0, _a1 = G.grip[_k]; _d = _Vf - _c; _al = _d @ _ax; _rr = np.linalg.norm(_d - np.outer(_al, _ax), axis=1)
    GZ |= (_al > -0.09) & (_al < 0.05) & (_rr < 0.03)


def skin(JW):
    SK = np.array([JW[n] @ IBM[k] for k, n in enumerate(JN)])
    out = np.zeros((len(Vh), 3))
    for i in range(4):
        out += Wt[:, i:i + 1] * np.einsum('nij,nj->ni', SK[Jn[:, i]][:, :3, :], Vh)
    return out


def in_saddle(pl):   # bike-local point inside the saddle wedge
    return parity(G.saddle_bvh, pl)


def hare_flags(clip, t):
    c = gh.clip(clip); cache = {}
    m = {n: np4(world(gh, c, gh.node(n), t, cache)) for n in ['mtb_bike', 'fork_bars', 'pedal_L', 'pedal_R'] + [P + x for x in ('LeftHand', 'LeftHandMiddle1', 'RightHand', 'RightHandMiddle1', 'LeftToeBase', 'RightToeBase', 'Hips')]}
    f = {}
    for s in ('Left', 'Right'):
        k = GK[s]; gc = tf(m['fork_bars'], GH.grip[k][0][None])[0]
        palm = (m[P + s + 'Hand'][:3, 3] + m[P + s + 'HandMiddle1'][:3, 3]) / 2
        f['hand' + s] = bool(np.linalg.norm(palm - gc) < 0.035)
        c_, hs = GH.pedal['pedal_' + k]; pc = tf(m['pedal_' + k], c_[None])[0]
        f['foot' + s] = bool(np.linalg.norm(m[P + s + 'ToeBase'][:3, 3] - pc) < 0.075)
    hl = tf(np.linalg.inv(m['mtb_bike']), m[P + 'Hips'][:3, 3][None])[0]
    f['seat'] = bool((hl[1] - pts['points']['saddleTop'][1]) * SH < 0.08 and clip not in STANDING)
    return f


def rotvec(q):
    q = q.normalized()
    if q.w < 0: q = -q
    ax, ang = q.to_axis_angle(); return ax * ang


res = {'file': FILE, 'S': S, 'clips': {}}
bike_parts_world = None
for an in g.j['animations']:
    clip = an['name']
    if ONLY and clip not in ONLY: continue
    c = g.clip(clip)
    times = [float(x) for x in max((v[0] for v in c.values()), key=len)]
    rows = []; Q = {n: [] for grp in GROUPS.values() for n in grp}; bends = {}
    for fi, t in enumerate(times):
        cache = {}
        JW = {n: np4(world(g, c, g.node(n), t, cache)) for n in JN}
        PW = {p_: np4(world(g, c, g.node(p_), t, cache)) for p_ in PARTS}
        Bm = np4(world(g, c, g.node('mtb_bike'), t, cache)); qb = rot_ = Matrix((Bm[:3, :3] / S).tolist()).to_quaternion()
        fl = hare_flags(clip, t)
        Wv = skin(JW)
        row = {'f': fi, 'flags': fl, 'in': {}, 'bin': {}}
        # ---- body vertices inside bike parts
        worst = {}
        for part in PARTS:
            d = part_depths(G, part, Wv, PW[part], S)
            for i in np.where(d > 0)[0]:
                reg = REG[i]; sd = SIDEV[i]; cls = 'other'
                if part == 'fork_bars' and reg == 'hand' and fl.get('hand' + sd):
                    cls = 'grip'
                elif part.startswith('pedal') and reg == 'foot' and fl.get('foot' + sd) and part == 'pedal_' + GK[sd]:
                    cls = 'sole'
                elif part == 'frame' and reg == 'seat' and fl['seat']:
                    pl = tf(G.rest['frame'] @ np.linalg.inv(PW['frame']), Wv[i][None])[0]   # bike-local, as the saddle BVH
                    if in_saddle(pl):
                        nl = G.saddle_bvh.find_nearest(Vector(pl.tolist()), 0.1)
                        if nl[0] is not None and nl[1].y > 0.6: cls = 'saddle'
                key = cls
                if d[i] > worst.get(key, (0,))[0]: worst[key] = (float(d[i]), part, str(top[i]), int(i))
        row['in'] = worst
        # ---- bike vertices inside the body
        tree = body_tree(TR, Wv); lo = Wv.min(0) - 0.01; hi = Wv.max(0) + 0.01
        bw = {}
        for part in PARTS:
            Pw = tf(PW[part], G.local[part])
            dep, bi, bf = bike_in_body(tree, TR, Pw, None, lo, hi)
            while bi >= 0:
                vreg = REG[TR[bf][0]]; sd = SIDEV[TR[bf][0]]; cls = 'other'
                if part == 'fork_bars' and vreg == 'hand' and GZ[bi]: cls = 'wrap'
                elif part.startswith('pedal') and vreg == 'foot' and fl.get('foot' + sd): cls = 'sole'
                elif part == 'frame' and vreg == 'seat' and fl['seat'] and STOP[bi]: cls = 'saddle'
                if dep > bw.get(cls, (0,))[0]: bw[cls] = (float(dep), part, str(top[TR[bf][0]]), int(bi))
                if cls == 'other': break
                # look again without the classified wrap / sole / saddle vertices: deepest 'other'
                keep = np.ones(len(Pw), bool); keep[bi] = False
                mask = np.array([True] * len(Pw))
                # cheap: scan the rest for 'other' points only
                best = 0.0; bi2 = -1; bf2 = -1
                for j, pnt in enumerate(Pw):
                    if j == bi or np.any(pnt < lo) or np.any(pnt > hi): continue
                    loc, nor, idx, dist = tree.find_nearest(Vector(pnt), 0.08)
                    if loc is None or dist <= 0.0015 or dist <= best or (Vector(pnt) - loc).dot(nor) >= 0: continue
                    vr = REG[TR[idx][0]]; sd2 = SIDEV[TR[idx][0]]
                    if part == 'fork_bars' and vr == 'hand' and GZ[j]: continue
                    if part.startswith('pedal') and vr == 'foot' and fl.get('foot' + sd2): continue
                    if part == 'frame' and vr == 'seat' and fl['seat'] and STOP[j]: continue
                    if not parity(tree, pnt): continue
                    best = dist; bi2 = j; bf2 = idx
                if bi2 >= 0: bw['other'] = max(bw.get('other', (0,)), (float(best), part, str(top[TR[bf2][0]]), int(bi2)))
                break
        row['bin'] = bw
        # ---- contacts
        if fl['seat']:
            row['seat'] = seat_metric(G, Wv[R_SEAT], Bm, S)[0]
        for s in ('Left', 'Right'):
            if fl['foot' + s]:
                row['sole' + s] = sole_metric(G, Wv[R_FOOT[s]], PW['pedal_' + GK[s]], 'pedal_' + GK[s], S)[0]
            if fl['hand' + s]:
                row['fist' + s] = grip_metric(G, Wv[R_HAND[s]], PW['fork_bars'], GK[s], S)
        rows.append(row)
        for grp, names in GROUPS.items():
            for n in names:
                q = rot_.inverted() @ Matrix(JW[P + n][:3, :3].tolist()).to_quaternion()
                Q[n].append(q)
        for s in ('Left', 'Right'):
            for up, lo_, end in ((s + 'Arm', s + 'ForeArm', s + 'Hand'), (s + 'UpLeg', s + 'Leg', s + 'Foot')):
                A_ = JW[P + up][:3, 3]; B_ = JW[P + lo_][:3, 3]; C_ = JW[P + end][:3, 3]
                u = B_ - A_; v = C_ - B_; n_ = np.cross(u, v); ang = math.degrees(math.acos(max(-1, min(1, u @ v / np.linalg.norm(u) / np.linalg.norm(v)))))
                Ru = JW[P + up][:3, :3]; nl = np.linalg.solve(Ru, n_)
                bends.setdefault(lo_, []).append((ang, nl / (np.linalg.norm(nl) + 1e-12)))
    # speed
    sp = {}
    for grp, names in GROUPS.items():
        pk = 0.0; pkb = None; acc = 0.0; accb = None
        for n in names:
            qs = Q[n]; om = []
            for i in range(1, len(qs)):
                d = qs[i - 1].rotation_difference(qs[i]); ang = math.degrees(d.angle); ang = min(ang, 360 - ang)
                om.append(ang)
                if ang > pk: pk, pkb = ang, (n, i)
            rv = [rotvec(qs[i] @ qs[i - 1].inverted()) for i in range(1, len(qs))]
            for i in range(1, len(rv)):
                a2 = math.degrees((rv[i] - rv[i - 1]).length)
                if a2 > acc: acc, accb = a2, (n, i)
        sp[grp] = {'peak': pk, 'at': pkb, 'spike': acc, 'spike_at': accb}
    OM = {n: [round(math.degrees(min(Q[n][i - 1].rotation_difference(Q[n][i]).angle, 2 * math.pi - Q[n][i - 1].rotation_difference(Q[n][i]).angle)), 1) for i in range(1, len(Q[n]))] for grp in GROUPS.values() for n in grp}
    flips = []
    for lo_, seq in bends.items():
        for i in range(1, len(seq)):
            (a0, n0), (a1, n1) = seq[i - 1], seq[i]
            if a0 > 15 and a1 > 15 and float(n0 @ n1) < 0: flips.append((lo_, i))
    loop = None
    if clip in LOOP:
        loop = max(math.degrees(Q[n][0].rotation_difference(Q[n][-1]).angle) for n in Q)
    res['clips'][clip] = {'rows': rows, 'speed': sp, 'flips': flips, 'loop_deg': loop, 'om': OM}
    def mx(key, cls):
        v = [r[key][cls][0] for r in rows if cls in r[key]]
        return round(max(v) * 1000, 1) if v else 0.0
    print('QA', clip, len(rows), 'in other %.1f bin other %.1f grip %.1f sole %.1f/%.1f saddle %.1f/%.1f' % (mx('in', 'other'), mx('bin', 'other'), mx('in', 'grip'), mx('in', 'sole'), mx('bin', 'sole'), mx('in', 'saddle'), mx('bin', 'saddle')),
          'speed', {k: round(v['peak'], 1) for k, v in sp.items()}, 'flips', len(flips), flush=True)
json.dump(res, open(OUT, 'w'))
