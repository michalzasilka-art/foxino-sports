# p3_qa.py - Ollie (otter) pass 3: the pass-3 measure (BRIEF-P3.md), the same script for any rider (otter, hare, ...):
#   blender -b --factory-startup -P p3_qa.py -- <float-decoded ride glb> <bike_geo.json> <out.json> [clip,clip...]
# Every frame at 30 fps of every clip (the clips' keys are at 30 fps, so this is every key and nothing in between is
# skipped), on the skinned surface (p3_lib: the same maths as three.js), against the bike parts' real triangles:
#  inbike : body vertices inside a bike part and bike vertices inside the closed body (nearest face behind the point, then
#           ray parity on 2 of 3 rays), depth = distance to the other surface. Not counted (kept apart as "allowed"):
#           finger / palm skin in the grip of the hand holding it (that hand's palm within 5 cm of the grip axis), the sole
#           on its own pedal's top up to 3 mm, the shorts (Hips / thigh skin) in the saddle top up to 8 mm while seated
#           (the shorts' lowest point from 12 mm under to 10 mm over the saddle top; the saddle top = faces facing up, the
#           height field over the whole saddle, nose included). Feature names: saddle_top / saddle (its sides and
#           nose) / frame, grip_L / grip_R / bars, pedal_top / pedal, crank, wheel_*.
#  speed  : per animated bone, its world turn per frame in the bike's frame (mtb_bike's world rotation), deg / frame; the
#           peak per group (arms, legs, spine / head); the one-frame spike = |w(f+1) - w(f)| (2nd difference of the turn,
#           as angular velocity vectors), deg / frame^2. Looping clips wrap.
#  flips  : knee / elbow bend axis in the thigh's / upper arm's own frame against the rider's own stand@0 axis, on frames
#           bent > 20 deg (a negative dot = a flip); bone lengths (joint to child joint) against the bind pose.
#  loop   : the largest joint world-position difference between the first and the last frame (bike frame).
import bpy, sys, os, json, math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import p3_lib
from p3_lib import P_, GROUPS, PARTS, rotvec

DIRS = [Vector(d).normalized() for d in ((0.0013, 0.0007, 1), (0.001, 0.002, -1), (1, 0.002, 0.001))]
TOL = 0.001
SH = {'Hips', 'LeftUpLeg', 'RightUpLeg'}
FOOT = lambda n: any(k in n for k in ('Foot', 'ToeBase', 'Toe_End'))
HAND = lambda n: 'Hand' in n
b2g = lambda p: np.array([p[0], p[2], -p[1]])            # Blender part-local -> glTF part-local
g2b = lambda p: np.array([p[0], -p[2], p[1]])
R = GEO = SD = STOP = GRG = PT = REG_V = BF = TOPV = SADD = None


def setup(glb, geo):
    """load a rider (float-decoded ride glb) and the bike's contact geometry (bike_geo.json)"""
    global R, GEO, SD, STOP, GRG, PT, REG_V, BF, TOPV, SADD
    R = p3_lib.Ride(glb) if isinstance(glb, str) else glb
    GEO = json.load(open(geo)) if isinstance(geo, str) else geo
    GRG = {s: (b2g(np.array(GEO['grip_' + s]['inner'])), b2g(np.array(GEO['grip_' + s]['outer'])), GEO['grip_' + s]['r']) for s in ('L', 'R')}
    # the saddle = its own island of the frame mesh (all of it above 0.13 m and behind y -0.07, Blender part-local axes);
    # saddle_top = its up-facing faces (and every vertex sitting where a vertex of one is: the mesh is split per face)
    fv, ff = R.part['frame']
    key = {}
    rep = np.array([key.setdefault(tuple(np.round(p, 4)), i) for i, p in enumerate(fv)])
    par = list(range(len(fv)))
    def find(x):
        while par[x] != x: par[x] = par[par[x]]; x = par[x]
        return x
    for t in ff:
        a_, b_, c_ = rep[t]
        for u, w in ((a_, b_), (b_, c_)):
            ru, rw = find(u), find(w)
            if ru != rw: par[ru] = rw
    isl = np.array([find(rep[i]) for i in range(len(fv))])
    SADV = np.zeros(len(fv), bool)
    for k in set(isl.tolist()):
        m = isl == k; bb = np.c_[fv[m, 0], -fv[m, 2], fv[m, 1]]
        if bb[:, 2].min() > 0.13 and bb[:, 1].max() < -0.07: SADV |= m
    SADF = np.array([SADV[t[0]] for t in ff])
    TOPV = np.zeros(len(fv), bool); upf = np.zeros(len(ff), bool)
    for k, t in enumerate(ff):
        if not SADF[k]: continue
        a_, b_, c_ = fv[t[0]], fv[t[1]], fv[t[2]]; nn = np.cross(b_ - a_, c_ - a_); ln = np.linalg.norm(nn)
        if ln > 0 and nn[1] / ln > 0.5: upf[k] = True; TOPV[list(t)] = True
    toppos = set(tuple(np.round(fv[i], 4)) for i in np.nonzero(TOPV)[0])
    TOPV = np.array([tuple(np.round(p, 4)) in toppos for p in fv]) & SADV
    # the saddle-top height field (rays down onto the saddle's up-facing faces)
    ftree = BVHTree.FromPolygons([Vector(x) for x in fv], [tuple(int(k) for k in t) for t in ff])
    SD = {'x0': -0.04, 'y0': -0.225, 'step': 0.002}; SD['nx'] = 41; SD['ny'] = 74
    STOP = np.full((SD['nx'], SD['ny']), np.nan)
    for i in range(SD['nx']):
        for j in range(SD['ny']):
            bx = SD['x0'] + i * SD['step']; by = SD['y0'] + j * SD['step']
            h = ftree.ray_cast(Vector((bx, 0.3, -by)), Vector((0, -1, 0)), 0.5)
            if h[0] is not None and SADF[h[2]] and upf[h[2]]: STOP[i, j] = h[0].y
    SADD = {'v': SADV, 'f': SADF}
    G = GEO['saddle']; SADD['G'] = G
    SADD['Ht'] = np.array([[np.nan if v is None else v for v in r] for r in G['top']]); SADD['Hb'] = np.array([[np.nan if v is None else v for v in r] for r in G['bot']])
    gi, gj = np.nonzero(~np.isnan(SADD['Ht'])); SADD['gcells'] = np.stack([G['x0'] + gi * G['step'], G['y0'] + gj * G['step'], SADD['Ht'][gi, gj]], 1)
    ci, cj = np.nonzero(~np.isnan(STOP))      # the top cells (x, -z, height) for the seat gap past the saddle's outline
    SADD['cells'] = np.stack([SD['x0'] + ci * SD['step'], SD['y0'] + cj * SD['step'], STOP[ci, cj]], 1)
    PT = {}
    for pn in PARTS:
        v, f = R.part[pn]
        PT[pn] = (BVHTree.FromPolygons([Vector(x) for x in v], [tuple(int(k) for k in t) for t in f]), v, v.min(0) - 1e-4, v.max(0) + 1e-4)
    REG_V = R.lead
    BF = [tuple(int(k) for k in t) for t in R.F]


def saddle_top(bx, by):
    i = int(round((bx - SD['x0']) / SD['step'])); j = int(round((by - SD['y0']) / SD['step']))
    if 0 <= i < SD['nx'] and 0 <= j < SD['ny']:
        v = STOP[i, j]; return None if np.isnan(v) else float(v)
    return None


def seg_dist(p, a_, b_):
    d = b_ - a_; u = float(np.clip((p - a_) @ d / (d @ d), -0.15, 1.15)); return float(np.linalg.norm(p - (a_ + u * d))), u


def feature(pn, pl, nrm_b=None, vi=None, fi=None):
    """bike feature at a point in part-local glTF coordinates (nrm_b: the face normal there in part-local Blender axes;
    vi: the bike vertex index (bike vertices); fi: the bike face index (body vertices, the nearest face))"""
    b = g2b(pl)
    if pn == 'frame':
        if vi is not None:
            if TOPV[vi]: return 'saddle_top'
            return 'saddle' if SADD['v'][vi] else 'frame'
        if fi is not None and SADD['f'][fi]:
            return 'saddle_top' if (nrm_b is not None and nrm_b[2] > 0.5) else 'saddle'
        return 'frame'
    if pn == 'fork_bars':
        for s, (gi, go, r) in GRG.items():
            d, u = seg_dist(pl, gi, go)
            if d <= r + 0.005 and -0.1 <= u <= 1.1: return 'grip_' + s
        return 'bars'
    if pn.startswith('pedal'):
        top = GEO[pn]['top']
        if b[2] >= top - 0.006 and (nrm_b is None or nrm_b[2] > 0.5): return 'pedal_top'
        return 'pedal'
    return pn


def parity(tree, p):
    odd = 0
    for d in DIRS:
        o2 = p.copy(); hits = 0
        for _ in range(32):
            h = tree.ray_cast(o2, d, 3.0)
            if h[0] is None: break
            hits += 1; o2 = h[0] + d * 1e-5
        odd += hits % 2
    return odd >= 2


def inside_all(tree, pts, idxs, maxd=0.05):
    """[(depth, point index, face index, nearest loc, face normal)] for the points of idxs inside the closed mesh"""
    out = []
    for i in idxs:
        p = Vector(pts[i]); loc, nor, fi, dist = tree.find_nearest(p, maxd)
        if loc is None or dist <= TOL or (p - loc).dot(nor) >= 0: continue
        if parity(tree, p): out.append((dist, i, fi, loc, nor))
    return out




def saddle_gap(L):
    """ot_surfqa.py's saddle_gap (Blender frame-local points, n x 3): z - top over the saddle (not under its underside);
    past the outline (up to 3 cm, no lower than 2 mm under the top) the distance to the nearest top cell; inf elsewhere"""
    G, Ht, Hb, C = SADD['G'], SADD['Ht'], SADD['Hb'], SADD['gcells']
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
        q = np.where(dz_ > -0.002, q, np.inf); d[o] = np.sqrt(q.min(1))
    return d


def frame_eval(clip, f, override=None, want_rows=False, parts=None, focus=None):
    """parts: only these bike parts; focus: only body vertices led by these bones (and the bike vertices near them)"""
    Wm = R.pose(clip, f, override); V = R.skin(Wm)
    btree = BVHTree.FromPolygons([Vector(x) for x in V], BF)
    bmin, bmax = V.min(0) - 1e-4, V.max(0) + 1e-4
    # seated: the shorts' lowest point within 10 mm of the saddle top
    Mf = Wm[R.idx['frame']]; Mfi = np.linalg.inv(Mf); sc_f = np.linalg.norm(Mf[:3, 0])
    shi = [i for i, n in enumerate(REG_V) if n in SH]
    Vf = (Mfi[:3, :3] @ V[shi].T).T + Mfi[:3, 3]
    # the seat gap exactly as ot_surfqa.py measures it (bike_geo.json's saddle grid, top and underside; past the outline
    # (rear, sides, nose; up to 3 cm) and no lower than 2 mm under the top: the distance to the nearest top cell)
    gap = 9.0
    Lb = np.c_[Vf[:, 0], -Vf[:, 2], Vf[:, 1]]
    dS = saddle_gap(Lb)
    if np.isfinite(dS).any(): gap = float(dS[np.isfinite(dS)].min()) * sc_f
    seated = -0.012 <= gap <= 0.010
    hold = {}
    for s, side in (('L', 'Left'), ('R', 'Right')):
        Mb = Wm[R.idx['fork_bars']]; Mbi = np.linalg.inv(Mb)
        pc = (R.jw(Wm, side + 'Hand')[:3, 3] + R.jw(Wm, side + 'HandMiddle1')[:3, 3]) / 2
        pl = Mbi[:3, :3] @ pc + Mbi[:3, 3]; gi, go, r = GRG[s]
        hold[s] = seg_dist(pl, gi, go)[0] * np.linalg.norm(Mb[:3, 0]) < 0.05
    hits = []          # (depth m, dir, part, feature, region, counted?, why)
    fm = np.ones(len(V), bool) if focus is None else np.isin(np.array(REG_V), list(focus))
    fmin, fmax = (bmin, bmax) if focus is None else (V[fm].min(0) - 0.02, V[fm].max(0) + 0.02)
    for pn in (parts or PARTS):
        tree, pv, lo, hi = PT[pn]; M = Wm[R.idx[pn]]; Mi = np.linalg.inv(M); s_ = np.linalg.norm(M[:3, 0])
        # body vertices in the part
        Vl = (Mi[:3, :3] @ V.T).T + Mi[:3, 3]
        idx = np.nonzero(np.all((Vl >= lo) & (Vl <= hi), axis=1) & fm)[0]
        for (d, i, fi, loc, nor) in inside_all(tree, Vl, idx):
            ft = feature(pn, np.array(loc), g2b(np.array(nor)), fi=fi); hits.append((d * s_, 'body_in_bike', pn, ft, REG_V[i], i, (M[:3, :3] @ (np.array(loc) - Vl[i])) , V[i]))
        # bike vertices in the body
        Pw = (M[:3, :3] @ pv.T).T + M[:3, 3]
        idx = np.nonzero(np.all((Pw >= np.maximum(bmin, fmin)) & (Pw <= np.minimum(bmax, fmax)), axis=1))[0]
        for (d, i, fi, loc, nor) in inside_all(btree, Pw, idx):
            reg = REG_V[BF[fi][0]]; ft = feature(pn, pv[i], vi=i if pn == 'frame' else None); hits.append((d, 'bike_in_body', pn, ft, reg, i, (np.array(loc) - Pw[i]) * -1.0, np.array(loc)))
    rows = []
    for (d, dr, pn, ft, reg, i, push, at) in hits:
        why = None
        if HAND(reg) and ft in ('grip_L', 'grip_R') and hold[ft[-1]] and reg.startswith('Left' if ft[-1] == 'L' else 'Right'): why = 'grip'
        elif FOOT(reg) and pn.startswith('pedal') and ft == 'pedal_top' and reg.startswith('Left' if pn[-1] == 'L' else 'Right') and d <= 0.003: why = 'sole'
        elif reg in SH and ft == 'saddle_top' and seated and d <= 0.008: why = 'seat'
        rows.append((d, dr, pn, ft, reg, why, i, push, at))
    return Wm, V, rows, {'seated': seated, 'seat_gap_mm': round(gap * 1000, 1), 'hold': hold}


def qrel(Wm, name):
    Mb = Wm[R.idx['mtb_bike']][:3, :3]; Mb = Mb / np.linalg.norm(Mb[:, 0])
    Mj = R.jw(Wm, name)[:3, :3]; Mj = Mj / np.linalg.norm(Mj[:, 0])
    return Mb.T @ Mj


CYCF = None
_cf = os.environ.get('P3_CYC_FROM')
if _cf:
    CYCF = json.load(open(_cf)); CYCF = CYCF.get('clips', CYCF)


def run(clips=None, override_for=None, keep_frames=False):
    res = {}
    for cn in (clips or [c for c in R.clips]):
        nf = R.frames(cn); ov = override_for(cn) if override_for else None
        worst = (0.0, None); allowed = {'grip': 0.0, 'sole': 0.0, 'seat': 0.0}; per_frame = []; over = {}
        REL = {n: [] for n in sum(GROUPS.values(), [])}; JP = []
        for f in range(nf):
            Wm, V, rows, info = frame_eval(cn, f, ov[f] if ov else None)
            fw = 0.0; fwr = None
            for r in rows:
                if r[5]: allowed[r[5]] = max(allowed[r[5]], r[0]); continue
                if r[0] > fw: fw = r[0]; fwr = r
            per_frame.append(round(fw * 1000, 1))
            if fwr and fw > worst[0]: worst = (fw, dict(frame=f, dir=fwr[1], part=fwr[2], feature=fwr[3], region=fwr[4]))
            if fw > 0.005: over[f] = [round(fw * 1000, 1), fwr[1], fwr[2], fwr[3], fwr[4]]
            for n in REL: REL[n].append(qrel(Wm, n))
            Mb = Wm[R.idx['mtb_bike']]; Mbi = np.linalg.inv(Mb)
            JP.append({n: (Mbi[:3, :3] @ R.jw(Wm, n)[:3, 3] + Mbi[:3, 3]) * np.linalg.norm(Mb[:3, 0]) for n in R.jname})
        # loop: first vs last frame
        loopd = max(float(np.linalg.norm(JP[0][n] - JP[-1][n])) for n in R.jname)
        cyc = loopd < 0.002
        # P3_CYC_FROM=<hare's p3 json>: a clip loops (its wrap counted in the spike) when hare's does; a clip that only
        # happens to end near its start (otter's land, 0.45 mm) is not wrapped
        if CYCF is not None and cn in CYCF: cyc = bool(CYCF[cn]['cyclic'])
        sp = {}
        for g, bones in GROUPS.items():
            pk = (0.0, None, None); s2 = (0.0, None, None)
            for n in bones:
                Q = REL[n]; m = len(Q)
                w = [rotvec(Q[i + 1] @ Q[i].T) for i in range(m - 1)]
                for i, wi in enumerate(w):
                    dg = math.degrees(np.linalg.norm(wi))
                    if dg > pk[0]: pk = (dg, n, i)
                ww = w + ([w[0]] if cyc else [])
                for i in range(len(ww) - 1):
                    dg = math.degrees(np.linalg.norm(ww[i + 1] - ww[i]))
                    if dg > s2[0]: s2 = (dg, n, i + 1)
            sp[g] = {'peak': round(pk[0], 2), 'peak_bone': pk[1], 'peak_frame': pk[2], 'spike': round(s2[0], 2), 'spike_bone': s2[1], 'spike_frame': s2[2]}
        res[cn] = {'frames': nf, 'inbike_mm': round(worst[0] * 1000, 1), 'inbike_at': worst[1], 'over5': over, 'per_frame': per_frame,
                   'allowed_mm': {k: round(v * 1000, 1) for k, v in allowed.items()}, 'speed': sp, 'loop_mm': round(loopd * 1000, 2), 'cyclic': cyc,
                   '_jp': JP if keep_frames else None}
        print('P3QA', cn, res[cn]['inbike_mm'], res[cn]['inbike_at'], {g: (v['peak'], v['spike']) for g, v in sp.items()}, flush=True)
    return res


def flips_and_lengths(res):
    # reference bend axes: stand@0, in the thigh's / upper arm's frame
    def axes(Wm):
        o = {}
        for s in ('Left', 'Right'):
            for up, mid, lo in (('UpLeg', 'Leg', 'Foot'), ('Arm', 'ForeArm', 'Hand')):
                pu, pm, pl = (R.jw(Wm, s + x)[:3, 3] for x in (up, mid, lo))
                d1 = pm - pu; d2 = pl - pm; ax = np.cross(d1, d2); n_ = np.linalg.norm(ax)
                bend = math.degrees(math.atan2(n_, d1 @ d2))
                Mu = R.jw(Wm, s + up)[:3, :3]; Mu = Mu / np.linalg.norm(Mu[:, 0])
                o[s + mid] = (Mu.T @ (ax / n_) if n_ > 1e-9 else np.zeros(3), bend)
        return o
    ref = axes(R.pose('stand', 0))
    # bind lengths
    L0 = {}
    Wb = R.worlds([list(x) for x in R.rest])
    for k, n in enumerate(R.jname):
        p = R.parent[R.jn[k]]
        if p in R.jn: L0[n] = (R.jname[R.jn.index(p)], float(np.linalg.norm(Wb[R.jn[k]][:3, 3] - Wb[p][:3, 3])) / np.linalg.norm(Wb[p][:3, 0]))
    for cn in res:
        mind = {}; dl = 0.0
        for f in range(res[cn]['frames']):
            Wm = R.pose(cn, f); ax = axes(Wm)
            for k, (v, bend) in ax.items():
                if bend > 20: mind[k] = min(mind.get(k, 1.0), float(v @ ref[k][0]))
            for n, (pn, l0) in L0.items():
                l = float(np.linalg.norm(R.jw(Wm, n)[:3, 3] - R.jw(Wm, pn)[:3, 3])) / np.linalg.norm(R.jw(Wm, pn)[:3, 0])
                dl = max(dl, abs(l - l0))
        res[cn]['flip_min_dot'] = {k: round(v, 3) for k, v in mind.items()}
        res[cn]['flips'] = sum(1 for v in mind.values() if v < 0)
        res[cn]['bone_len_dev_mm'] = round(dl * 1000, 3)


if __name__ == '__main__' and '--' in sys.argv:
    a = sys.argv[sys.argv.index('--') + 1:]
    setup(a[0], a[1]); OUT = a[2]
    ONLY = a[3].split(',') if len(a) > 3 and a[3] else None
    res = run(ONLY)
    flips_and_lengths(res)
    for c in res.values(): c.pop('_jp', None)
    json.dump({'file': a[0], 'clips': res}, open(OUT, 'w'), indent=1)
    print('P3QA_DONE', OUT)
