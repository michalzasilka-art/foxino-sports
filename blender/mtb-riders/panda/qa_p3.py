# qa_p3.py: the pass-3 measure (BRIEF-P3 "one measure for all four riders"), every frame at 30/s of every clip, on the skinned surface.
#   blender -b --factory-startup -P qa_p3.py -- <hare_dec.glb> <ride_dec.glb> <hare_points.json> <bar_drop,saddle_drop> <out.json>
# (decoded files from mtb-ready/decode.mjs; run it with ride = hare_dec.glb and drops 0,0 for hare's own numbers.)
# 1 body in bike: the deepest body vertex inside any bike part, and the deepest bike vertex inside the body, per part. Not counted:
#   grip    the bar end inside a closed hand / wrist that holds it (hand on the grip by hare's contact rule, or the fist centre within
#           25 mm of the grip axis), bar vertices within 6 cm of the grip centre only;
#   sole    a foot on its own pedal up to 3 mm;
#   seat    hips / thigh / spine skin and the saddle's TOP surface (face / vertex normal more up than sideways) up to 8 mm, seated frames.
#   Everything else counts (saddle sides in the thighs, shins on the top tube, feet on the crank, head in the bars ...). Limit 5 mm.
# 2 contacts (hare's contact frames): seat: gap (surf.seat_metric) or sink (shorts into the saddle top, p3m) (gap <= 5, sink <= 8), sole to the pedal top (gap <= 3),
#   fist: palm skin (main bone = Hand) nearest the grip rubber (<= 5 mm), hand skin depth into the rubber (<= 2 mm), fist centre to
#   the grip axis (pass 2's number).
# 3 speed: per bone, the world rotation in the bike's frame, turn per frame (deg) and its 2nd difference (|w_i - w_i-1|, deg), peak
#   per group (arms / legs / spine+head); the Hips point in the bike's frame (mm per frame, 2nd difference).
# 4 elbow / knee bend-plane flips (> 60 deg between frames while bent > 15), knees backwards, bone length drift, loop closure.
import sys, os, json, math
sys.stdout.reconfigure(line_buffering=True)
import numpy as np
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', '..', 'mtb-ready'))
from rd_lib import Gltf, world
import surf, p3m
from surf import P, np4, tf

a = sys.argv[sys.argv.index('--') + 1:]
HARE, RIDE, PTS, OUT = a[0], a[1], a[2], a[4]; DROP, SDROP = (list(map(float, a[3].split(','))) + [0.0])[:2]
ONLY = [c for c in os.environ.get('SQ_ONLY', '').split(',') if c]
pts = json.load(open(PTS))
ONCE = {'takeoff', 'land', 'trick_tabletop', 'trick_nohander', 'trick_superman', 'trick_360', 'trick_backflip', 'wobble', 'bush_land',
        'cheer', 'spot_left', 'spot_right', 'look_back'}
GROUPS = {'arms': ['LeftShoulder', 'LeftArm', 'LeftForeArm', 'LeftHand', 'RightShoulder', 'RightArm', 'RightForeArm', 'RightHand'],
          'legs': ['LeftUpLeg', 'LeftLeg', 'LeftFoot', 'LeftToeBase', 'RightUpLeg', 'RightLeg', 'RightFoot', 'RightToeBase'],
          'spine': ['Hips', 'Spine', 'Spine1', 'Spine2', 'Neck', 'Head']}
ALLB = [b for v in GROUPS.values() for b in v]
UP_TOP = 0.7


def vnormals(V, T):
    fn = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    N = np.zeros_like(V)
    for k in range(3): np.add.at(N, T[:, k], fn)
    return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)


class Rider:
    def __init__(self, path, drop, sdrop):
        g = Gltf(path); self.g = g
        self.G = surf.BikeGeo(g, pts, drop, sdrop, geo_done=True); self.B = surf.Body.from_gltf(g)
        self.S = g.j['nodes'][g.node('mtb_bike')].get('scale', [1])[0]
        self.VN = {p: vnormals(self.G.local[p], self.G.tris[p]) for p in surf.PARTS}
        B = self.B
        self.r_palm = {s: np.array([t == s + 'Hand' for t in B.top]) for s in ('Left', 'Right')}
        self.r_handarm = {s: B.r_hand[s] | np.array([t == s + 'ForeArm' for t in B.top]) for s in ('Left', 'Right')}
        # grip rubber region (fork_bars-local): bar vertices within 6 cm of each grip centre
        fl = self.G.local['fork_bars']
        self.grip_v = {k: np.linalg.norm(fl - self.G.grip[k][0], axis=1) < 0.06 for k in 'LR'}
        # saddle region (bike-local = frame-local) and its top vertices
        s = self.G; fv = s.local['frame']
        self.sad_v = (fv[:, 0] > s.saddle_lo[0] - 0.005) & (fv[:, 0] < s.saddle_hi[0] + 0.005) & (fv[:, 2] > s.saddle_lo[2] - 0.005) & \
                     (fv[:, 2] < s.saddle_hi[2] + 0.005) & (fv[:, 1] > s.saddle_lo[1] - 0.005)
        self.sad_top_v = self.sad_v & (self.VN['frame'][:, 1] > UP_TOP)
        self.X = p3m.Extra(self.G, self.B)


def main_bone_side(b):
    return 'Left' if b.startswith('Left') else ('Right' if b.startswith('Right') else None)


def measure(rd, clip, t, fl, pedal_of):
    g, G, B, S = rd.g, rd.G, rd.B, rd.S
    cache = {}; w = lambda n: np4(world(g, clip, g.node(n), t, cache))
    JW = {n: w(n) for n in B.joints}
    Wv = B.skin(JW)
    bikeW = w('mtb_bike'); PW = {p: w(p) for p in surf.PARTS}
    out = {}
    # --- contacts
    sc, _ = surf.seat_metric(B, G, Wv[B.r_seat], bikeW, S); out['seat'] = sc
    hold = {}
    for s in ('Left', 'Right'):
        pm = min(((surf.palm_metric(G, Wv[B.r_hand[s]], PW['fork_bars'], k), k) for k in 'LR'), key=lambda x: x[0][0] ** 2 + x[0][1] ** 2)   # nearest grip (both lie on one line)
        out['fist' + s[0]] = pm[0][0]; out['along' + s[0]] = pm[0][1]; gk = pm[1]
        hold[s] = (fl['hand' + s[0]] or pm[0][0] <= 0.025, gk)
        # palm skin to the rubber, hand skin depth into the rubber (fork-local, grip region faces only)
        Lh = tf(np.linalg.inv(PW['fork_bars']), Wv[B.r_hand[s]]); gc = G.grip[gk][0]
        near = np.linalg.norm(Lh - gc, axis=1) < 0.07
        Lp = tf(np.linalg.inv(PW['fork_bars']), Wv[rd.r_palm[s]]); nearp = np.linalg.norm(Lp - gc, axis=1) < 0.07
        tree = G.bvh['fork_bars']; gap = None; dep = 0.0
        for p in Lp[nearp]:
            loc, nor, idx, dist = tree.find_nearest(Vector(p), 0.2)
            if loc is None: continue
            sd = dist if (Vector(p) - loc).dot(nor) >= 0 else -dist
            gap = sd if gap is None else min(gap, sd)
        for p in Lh[near]:
            loc, nor, idx, dist = tree.find_nearest(Vector(p), 0.05)
            if loc is None or (Vector(p) - loc).dot(nor) >= 0 or dist <= 0.0005: continue
            if dist > dep and G.inside('fork_bars', p): dep = dist
        out['palm' + s[0]] = None if gap is None else gap * S
        out['grip_in' + s[0]] = dep * S
        so = surf.sole_metric(G, Wv[B.r_foot[s]], PW[pedal_of[s]], pedal_of[s], S)
        out['sole' + s[0]] = so[0]
    seated = fl['seat']
    best = p3m.bib(B, G, rd.X, Wv, PW, S, seated, hold, pedal_of)
    out['parts'] = best.pop('parts'); out['bib'] = best
    # seat contact: the gap where the shorts float over the saddle top (surf.seat_metric, all over the footprint), else minus the
    # depth of the shorts into the saddle TOP (p3m's seat class)
    out['seat_raw'] = out['seat']
    if seated and not (out['seat'] is not None and out['seat'] > 0): out['seat'] = -best.get('seat_sink', 0.0)
    # --- speed / pose data
    bR = bikeW[:3, :3] / np.linalg.norm(bikeW[:3, 0])
    out['rot'] = {b: (bR.T @ (JW[P + b][:3, :3] / np.linalg.norm(JW[P + b][:3, 0]))) for b in ALLB}
    out['hips'] = (np.linalg.inv(bikeW) @ JW[P + 'Hips'][:, 3])[:3] * S
    out['jw'] = {n: JW[n][:3, 3] for n in B.joints}
    out['fwd'] = bR @ np.array([0, 0, -1.0])
    return out


def rotvec(R):
    c = max(-1.0, min(1.0, (np.trace(R) - 1) / 2)); ang = math.acos(c)
    if ang < 1e-9: return np.zeros(3)
    v = np.array([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]])
    n = np.linalg.norm(v)
    if n < 1e-9:   # ~180 deg
        w_, V_ = np.linalg.eigh((R + R.T) / 2); ax = V_[:, np.argmax(w_)]; return ax * ang
    return v / n * ang


def hare_flags(H, clip, t, gripH):
    g, G = H.g, H.G; cache = {}; w = lambda n: np4(world(g, clip, g.node(n), t, cache))
    fl = {}
    hips = w(P + 'Hips')[:3, 3]; sad = tf(w('mtb_bike'), G.s_top[None])[0]
    fl['seat'] = float(np.linalg.norm(hips - sad)) <= 0.115
    gw = [tf(w('fork_bars'), G.grip[k][0][None])[0] for k in 'LR']
    pw = [tf(w(k), G.pedal[k][0][None])[0] for k in ('pedal_L', 'pedal_R')]
    for s in ('Left', 'Right'):
        palm = (w(P + s + 'Hand')[:3, 3] + w(P + s + 'HandMiddle1')[:3, 3]) * 0.5
        dh_ = min(np.linalg.norm(palm - x) for x in gw); fl['hand' + s[0]] = bool(dh_ <= 0.035); fl['dh' + s[0]] = round(float(dh_) * 1000, 1)
        toe = w(P + s + 'ToeBase')[:3, 3]
        fl['foot' + s[0]] = min(np.linalg.norm(toe - x) for x in pw) <= 0.075
    return fl


H = Rider(HARE, 0.0, 0.0)
R = H if os.path.abspath(RIDE) == os.path.abspath(HARE) else Rider(RIDE, DROP, SDROP)
# which pedal each foot uses (hare stand t=0)
_c = H.g.clip('stand'); _k = {}
pedal_of = {}
for s in ('Left', 'Right'):
    toe = np4(world(H.g, _c, H.g.node(P + s + 'ToeBase'), 0.0, _k))[:3, 3]
    pedal_of[s] = min(('pedal_L', 'pedal_R'), key=lambda k: np.linalg.norm(toe - tf(np4(world(H.g, _c, H.g.node(k), 0.0, _k)), H.G.pedal[k][0][None])[0]))
print('PEDAL_OF', pedal_of)
LIMBS = {'elbowL': ('LeftArm', 'LeftForeArm', 'LeftHand'), 'elbowR': ('RightArm', 'RightForeArm', 'RightHand'),
         'kneeL': ('LeftUpLeg', 'LeftLeg', 'LeftFoot'), 'kneeR': ('RightUpLeg', 'RightLeg', 'RightFoot')}
rep = {'ride': RIDE, 'pedal_of': pedal_of, 'clips': {}}
for an in H.g.j['animations']:
    name = an['name']
    if ONLY and name not in ONLY: continue
    ch = H.g.clip(name); cr = R.g.clip(name)
    dur = max(float(ch[k][0][-1]) for k in ch)
    n = int(round(dur * 30)) + 1
    rows = []; ms = []
    for i in range(n):
        t = min(dur, i / 30.0)
        fl = hare_flags(H, ch, t, None)
        m = measure(R, cr, t, fl, pedal_of); ms.append(m)
        row = {'i': i, 'flags': fl, 'bib': round(m['bib']['v'] * 1000, 1), 'bib_at': {k: v for k, v in m['bib'].items() if k != 'v'},
               'parts': m['parts']}
        for k in ('seat', 'seat_raw', 'fistL', 'fistR', 'alongL', 'alongR', 'palmL', 'palmR', 'grip_inL', 'grip_inR', 'soleL', 'soleR'):
            row[k] = None if m[k] is None else round(m[k] * 1000, 1)
        rows.append(row)
    loop = name not in ONCE
    # speed
    sp = {}; d2 = {}; spb = {}
    for gk, bones in GROUPS.items():
        pk = (0.0, None); dk = (0.0, None)
        for b in bones:
            W_ = [rotvec(ms[i + 1]['rot'][b] @ ms[i]['rot'][b].T) for i in range(n - 1)]
            for i, wv in enumerate(W_):
                v = math.degrees(np.linalg.norm(wv))
                if v > pk[0]: pk = (v, '%s#%d' % (b, i))
            rng = range(n - 1) if loop else range(1, n - 1)
            for i in rng:
                v = math.degrees(np.linalg.norm(W_[i] - W_[i - 1]))
                if v > dk[0]: dk = (v, '%s#%d' % (b, i))
            spb[b] = [round(math.degrees(np.linalg.norm(x)), 2) for x in W_]
        sp[gk] = (round(pk[0], 1), pk[1]); d2[gk] = (round(dk[0], 1), dk[1])
    hp = np.array([m['hips'] for m in ms]); hv = np.diff(hp, axis=0)
    hs = np.linalg.norm(hv, axis=1) * 1000
    hd = np.linalg.norm(np.diff(np.vstack([hv[-1:], hv]) if loop else hv, axis=0), axis=1) * 1000
    sp['hips_mm'] = (round(float(hs.max()), 1), int(hs.argmax())); d2['hips_mm'] = (round(float(hd.max()), 1), int(hd.argmax()))
    # flips, knees back, bone lengths, loop
    flips = []; kb = []; prev = {}
    for i, m in enumerate(ms):
        for k, (u, mi, e) in LIMBS.items():
            A_, B_, C_ = (m['jw'][P + x] for x in (u, mi, e))
            uu, ww = B_ - A_, C_ - B_
            ang = math.degrees(math.acos(max(-1, min(1, uu @ ww / (np.linalg.norm(uu) * np.linalg.norm(ww))))))
            nn = np.cross(uu, ww); nn = nn / np.linalg.norm(nn) if np.linalg.norm(nn) > 1e-9 else None
            if nn is not None and ang > 15 and prev.get(k) is not None:
                fa = math.degrees(math.acos(max(-1, min(1, nn @ prev[k]))))
                if fa > 60: flips.append((k, i, round(fa)))
            prev[k] = nn if ang > 15 else None
            if k.startswith('knee') and ang > 15:
                mid = A_ + (C_ - A_) * ((B_ - A_) @ (C_ - A_) / max((C_ - A_) @ (C_ - A_), 1e-9))
                if (B_ - mid) @ m['fwd'] < -0.01: kb.append((k, i))
    par = {}
    for j, nd in enumerate(R.g.j['nodes']):
        for c in nd.get('children', []): par[c] = j
    drift = 0.0
    for nm in R.B.joints:
        pi = par.get(R.g.node(nm))
        if pi is None or not R.g.names[pi].startswith(P): continue
        Ls = [np.linalg.norm(m['jw'][nm] - m['jw'][R.g.names[pi]]) for m in ms]
        drift = max(drift, max(Ls) - min(Ls))
    lc = None
    if loop:
        lc = max(max(math.degrees(np.linalg.norm(rotvec(ms[-1]['rot'][b] @ ms[0]['rot'][b].T))) for b in ALLB),
                 0.0) , float(np.linalg.norm(hp[-1] - hp[0]) * 1000)
    sm = {'n': n, 'loop': loop, 'bib_max': max(r['bib'] for r in rows), 'bib_at': max(rows, key=lambda r: r['bib'])['i'],
          'speed': sp, 'd2': d2, 'flips': flips, 'knee_back': kb, 'bone_drift_mm': round(drift * 1000, 2), 'loop_close': lc}
    rep['clips'][name] = {'rows': rows, 'summary': sm, 'spb': spb, 'hips_path': hp.round(5).tolist()}
    print('P3', name, json.dumps(sm, default=str)[:400])
json.dump(rep, open(OUT, 'w'), default=lambda o: o.tolist() if hasattr(o, 'tolist') else str(o))
print('P3_DONE')
