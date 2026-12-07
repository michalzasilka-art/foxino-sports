# p3_run.py - Ollie (otter) pass 3: clear the body out of the bike (<= 5 mm on every 30 fps frame, the pass-3 measure of
# p3_qa.py) with smooth whole-window edits (p3_fix.py), unwrap one-frame roll flips, and the per-clip recipes below.
#   blender -b --factory-startup -P p3_run.py -- <float-decoded v150 ride glb> <bike_geo.json> <ot_anim.json in> <out json> [clip,clip]
import bpy, sys, os, json, math, copy
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import p3_lib, p3_qa as Q
from p3_fix import Clip, LIMBS, smooth_env, gsmooth, taper, smooth_local, close_loop, axang
from p3_lib import GROUPS, rotvec

a = sys.argv[sys.argv.index('--') + 1:]
GLB, GEO, AIN, AOUT = a[:4]
ONLY = a[4].split(',') if len(a) > 4 and a[4] else None
Q.setup(GLB, GEO); R = Q.R
anim = json.load(open(AIN))
TARGET = float(os.environ.get('P3_TARGET', '0.0038'))      # clear to this, so the packed (quantized) file stays under 5 mm
LEGS = ('UpLeg', 'Leg', 'Foot', 'ToeBase')
ARMS = ('Shoulder', 'Arm', 'ForeArm', 'Hand')
LOG = []
NOSWING = {}
HSQ = json.load(open(os.environ['P3_HARE_SQ'])) if os.environ.get('P3_HARE_SQ') else None
HFL = HSQ['flags'] if HSQ else {}
SEAT_GAP = 0.004; SEAT_SINK = 0.0075


def seat_ex(clip, f, info):
    """how far the shorts are off the saddle top on a frame where hare sits (gap > 4 mm or sink > 7.5 mm), m; and (the
    same contact term) how far a holding hand is too deep in its grip"""
    he = info.get('hand_ex', 0.0)
    fl = HFL.get(clip.cn)
    if not fl or not fl[f]['seat']: return he
    return max(he, seat_ex0(clip, f, info))


def seat_ex0(clip, f, info):
    fl = HFL.get(clip.cn)
    g = info['seat_gap_mm'] / 1000.0
    return max(0.0, g - SEAT_GAP, -g - SEAT_SINK)


HAND_DEPTH = float(os.environ.get('P3_HAND_DEPTH', '0.0018'))   # the brief: no skin deeper than 2 mm into a held grip


def hand_ex(clip, f, rows):
    """how far the skin of a hand that hare holds the grip with (on this frame) goes deeper than HAND_DEPTH into it, m"""
    fl = HFL.get(clip.cn)
    if not fl: return 0.0
    ex = 0.0
    for r in rows:
        if r[5] != 'grip': continue
        sd = 'L' if r[4].startswith('Left') else 'R'
        if fl[f]['hand' + sd]: ex = max(ex, r[0] - HAND_DEPTH)
    return ex


def log(*x):
    s = ' '.join(str(v) for v in x); print('P3', s, flush=True); LOG.append(s)


FOCUS = {'parts': None, 'focus': None}


def counted(clip, f, full=False):
    Wm, V, rows, info = Q.frame_eval(clip.cn, f, clip.ov(f), parts=None if full else FOCUS['parts'], focus=None if full else FOCUS['focus'])
    rs = [r for r in rows if not r[5]]
    info['hand_ex'] = hand_ex(clip, f, rows)
    return (max(rs, key=lambda r: r[0]) if rs else None), Wm, info


def neighbours(reg):
    """a region and the regions next to it (the skin a change near it moves)"""
    sd = 'Left' if reg.startswith('Left') else 'Right'
    if 'Leg' in reg or 'Foot' in reg or 'Toe' in reg: return [sd + 'UpLeg', sd + 'Leg', sd + 'Foot', sd + 'ToeBase', 'Hips']
    if 'Hand' in reg: return [b for b in Q.R.jname if b.startswith(sd + 'Hand')] + [sd + 'ForeArm']
    if 'Arm' in reg or 'Shoulder' in reg: return [sd + 'Shoulder', sd + 'Arm', sd + 'ForeArm', sd + 'Hand']
    return ['Hips', 'Spine', 'Spine1', 'LeftUpLeg', 'RightUpLeg']


def limb_of(reg):
    sd = 'L' if reg.startswith('Left') else 'R'
    if 'Hand' in reg or 'Arm' in reg or 'Shoulder' in reg: return sd + 'A'
    if 'Leg' in reg or 'Foot' in reg or 'Toe' in reg: return sd + 'L'
    return None


def hand_key(reg):
    return ('hL' if reg.startswith('Left') else 'hR') if 'Hand' in reg else None


def unwrap(clip, limit=40.0, ramp=8):
    """one-frame roll flips of a limb's root bone -> swing ramps"""
    cyc = Q.R.clips[clip.cn] and clip.nf > 2 and np.allclose(clip.rot0[clip.bones[0]][0], clip.rot0[clip.bones[0]][-1], atol=1e-4)
    out = {k: np.zeros(clip.nf) for k in LIMBS}
    for l, (ra, rm, re) in LIMBS.items():
        for f in range(1, clip.nf):
            Wa = clip.W(f - 1); Wb = clip.W(f)
            da = clip.pos(Wa, rm) - clip.pos(Wa, ra); db = clip.pos(Wb, rm) - clip.pos(Wb, ra)
            Ba = clip.bike(Wa); Bb = clip.bike(Wb)
            sw = math.degrees(math.acos(np.clip((Ba.T @ da) @ (Bb.T @ db) / np.linalg.norm(da) / np.linalg.norm(db), -1, 1)))
            tot = clip.turn(ra, f - 1, f)
            if tot - sw < limit: continue
            # the swing at f that best matches f-1
            keep = {b: clip.rot[b][f].copy() for b in clip.bones}
            best = (tot, 0.0)
            for th in list(np.radians(np.arange(-180, 181, 5))):
                clip.swing(f, l, th); t_ = clip.turn(ra, f - 1, f)
                if t_ < best[0]: best = (t_, th)
                for b in keep: clip.rot[b][f] = keep[b].copy()
            th0 = best[1]
            for th in th0 + np.radians(np.arange(-5, 5.01, 0.5)):
                clip.swing(f, l, th); t_ = clip.turn(ra, f - 1, f)
                if t_ < best[0]: best = (t_, th)
                for b in keep: clip.rot[b][f] = keep[b].copy()
            th = best[1]
            log('flip', clip.cn, l, 'frame', f, 'turn', round(tot, 1), 'swing', round(sw, 1), 'unwrap', round(math.degrees(th), 1), '->', round(best[0], 1))
            for g in range(f - ramp // 2, f + ramp // 2):
                s = (g - (f - ramp // 2 - 0.5)) / ramp; s = s * s * (3 - 2 * s)
                gg = g % (clip.nf - 1) if cyc else g
                if not 0 <= gg < clip.nf: continue
                out[l][gg] += (-th * s) if g < f else (th * (1 - s))
            if cyc and f == clip.nf - 1: out[l][0] = out[l][-1]
    return out


KEYS = ['hx', 'hy', 'hz', 'LL', 'RL', 'LA', 'RA', 'hL', 'hR', 'fL', 'fR']   # hL / hR: a hand lifted off its grip (m, radially)
# fL / fR: a foot pitched about the ball of the foot (ToeBase) on its pedal, about the bike's sideways axis (rad)
STEP0 = {'hx': 0.004, 'hy': 0.004, 'hz': 0.004, 'hL': 0.003, 'hR': 0.003, 'fL': math.radians(4), 'fR': math.radians(4), 'LL': math.radians(4), 'RL': math.radians(4), 'LA': math.radians(4), 'RA': math.radians(4)}
STEPMIN = {k: (0.001 if k[0] == 'h' else math.radians(1)) for k in KEYS}
RECIPE = {}       # per clip: {'shape': 'throw' | None, 'keys': [...]} (filled below the functions)


def u_(k, v): return v * 1000 if k[0] == 'h' else np.degrees(v)


def regcost(p, pref, w_h=0.02, w_a=0.008):
    c = 0.0
    for k in p:
        c += (w_h if k[0] == 'h' else w_a) * u_(k, p[k]) ** 2
        if pref is not None: c += 0.05 * u_(k, p[k] - pref[k]) ** 2
    return c


def set_frame(clip, base, f, p):
    clip.reset_frame(f)
    clip.move_hips(f, np.array([p.get('hx', 0.0), p.get('hy', 0.0), p.get('hz', 0.0)]))
    for l in LIMBS: clip.swing(f, l, base[l][f] + p.get(l, 0.0))
    for s_, k in (('L', 'fL'), ('R', 'fR')):
        v = p.get(k, 0.0)
        if abs(v) < 1e-7: continue
        side = 'Left' if s_ == 'L' else 'Right'; l = s_ + 'L'; a_, m_, e_ = LIMBS[l]
        Wm = clip.W(f); B = clip.bike(Wm); P0 = clip.pos(Wm, side + 'ToeBase'); Rt = axang(B[:, 0], v)
        T = P0 + Rt @ (clip.pos(Wm, e_) - P0)
        clip.ik(f, l, T, clip.pos(Wm, m_), Rt @ clip.rw(Wm, e_))
    for s_, k in (('L', 'hL'), ('R', 'hR')):
        v = p.get(k, 0.0)
        if abs(v) < 1e-7: continue
        side = 'Left' if s_ == 'L' else 'Right'; l = s_ + 'A'; a_, m_, e_ = LIMBS[l]
        Wm = clip.W(f); Mb = Wm[Q.R.idx['fork_bars']]; gi, go, r = Q.GRG[s_]
        A = Mb[:3, :3] @ gi + Mb[:3, 3]; Bp = Mb[:3, :3] @ go + Mb[:3, 3]
        pc = (clip.pos(Wm, side + 'Hand') + clip.pos(Wm, side + 'HandMiddle1')) / 2
        ax = (Bp - A) / np.linalg.norm(Bp - A); c = A + ((pc - A) @ ax) * ax; u = pc - c; u = u / max(np.linalg.norm(u), 1e-9)
        clip.ik(f, l, clip.pos(Wm, e_) + v * u, clip.pos(Wm, m_), clip.rw(Wm, e_))


def fdepth(clip, f, full=False):
    """the frame's badness on the in-bike scale: the deepest counted body/bike overlap, or the seat miss above TARGET"""
    r, _, info = counted(clip, f, full); d = r[0] if r else 0.0
    return max(d, TARGET + seat_ex(clip, f, info) if seat_ex(clip, f, info) > 0 else 0.0)


def pattern(cost, p0, keys, step0, maxit=30):
    p = dict(p0); best = cost(p); step = {k: step0[k] for k in keys}; it = 0
    while it < maxit and any(step[k] >= STEPMIN[k] for k in keys):
        it += 1; improved = False
        for k in keys:
            if step[k] < STEPMIN[k]: continue
            for sg in (1, -1):
                q = dict(p); q[k] += sg * step[k]; c = cost(q)
                if c < best - 1e-6: p, best = q, c; improved = True; break
        if not improved:
            for k in keys: step[k] *= 0.5
    return p, best


def throw_shape(clip):
    """how far the hips are carried sideways / down in the bike's frame by the trick (0..1)"""
    d = []
    for f in range(clip.nf):
        Wm = clip.W(f); B = clip.bike(Wm); h = B.T @ clip.pos(Wm, 'Hips'); d.append(h)
    d = np.array(d); m = np.linalg.norm(d - d[0], axis=1)
    return m / max(m.max(), 1e-9)


def clear(clip, base, rounds=3, W=6, sig=1.0, rc=None):
    import time; t0 = time.time()
    cyc = np.allclose(clip.hip0[0], clip.hip0[-1], atol=1e-5)
    n = clip.nf; FOCUS['parts'] = None; FOCUS['focus'] = None
    curves = {k: np.zeros(n) for k in KEYS}
    def put(cv, frames=None):
        for f in (range(n) if frames is None else frames): set_frame(clip, base, f, {k: float(cv[k][f]) for k in KEYS})
    put(curves)
    dep = []
    for f in range(n):
        r, _, info = counted(clip, f, full=True); se = seat_ex(clip, f, info)
        if se > 0 and (r is None or r[0] < TARGET + se): r = (TARGET + se, 'seat', 'frame', 'saddle_top', 'Hips')
        dep.append(r)
    bad = [f for f in range(n) if dep[f] and dep[f][0] > TARGET]
    log('start', clip.cn, 'frames over', len(bad), 'worst', round(max([dep[f][0] for f in bad] or [0]) * 1000, 1), [(f, round(dep[f][0] * 1000, 1)) for f in bad])
    if not bad: return True, curves
    regs = set(dep[f][4] for f in bad)
    rc = RECIPE.get(clip.cn, {}) if rc is None else rc
    keys = rc.get('keys') or (['hx', 'hy', 'hz'] + sorted(set(limb_of(r) for r in regs if limb_of(r))) + sorted(set(hand_key(r) for r in regs if hand_key(r))))
    FOCUS['parts'] = sorted(set(dep[f][2] for f in bad) | set(rc.get('parts', []))); FOCUS['focus'] = sorted(set(nb for r in regs for nb in neighbours(r)))
    log('keys', keys, 'focus', FOCUS)
    active = np.zeros(n, bool); active[bad] = True
    # ---- stage 1: one amplitude per key over the whole window (shape: the trick's own throw, or the bad window tapered) ----
    if rc.get('shape') == 'throw': shape = throw_shape(clip)
    else:
        shape = gsmooth(taper(active.astype(float), active, W, cyc), sig, cyc); shape = shape / max(shape.max(), 1e-9)
    win = [f for f in range(n) if shape[f] > 1e-3]
    log('shape', [round(float(x), 2) for x in shape])
    def wcost(A):
        cv = {k: shape * A.get(k, 0.0) for k in KEYS}; put(cv, win)
        ex = sum(max(0.0, fdepth(clip, f) - TARGET) for f in win)
        return ex * 1000 * 10 + regcost(A, None, 0.002, 0.001)
    A0 = {k: 0.0 for k in keys}
    if rc.get('A0'): A0.update(rc['A0'])
    if rc.get('A'): A = {k: rc['A'].get(k, 0.0) for k in keys}; c = wcost(A)      # a stage 1 found earlier (same input)
    else: A, c = pattern(wcost, A0, keys, {k: (0.01 if k[0] == 'h' else math.radians(10)) for k in keys}, maxit=25)
    log('stage1', clip.cn, {k: round(u_(k, v), 1) for k, v in A.items()}, 'cost', round(c, 2), 'time', round(time.time() - t0))
    for k in KEYS: curves[k] = shape * A.get(k, 0.0)
    put(curves)
    if rc.get('spline'):
        return spline_fit(clip, base, curves, keys + [k for k in rc.get('extra', []) if k not in keys], cyc, t0, win, rc)
    if rc.get('track'):
        return track(clip, base, curves, keys + [k for k in rc.get('extra', []) if k not in keys], cyc, t0, win)
    # ---- stage 2: what is left, frame by frame around the curves, then smoothed back into them ----
    for rd in range(rounds):
        over = []
        for f in range(n):
            r, _, info = counted(clip, f, full=True); se = seat_ex(clip, f, info)
            if se > 0.0005: over.append((f, round((TARGET + se) * 1000, 1), 'frame', 'seat', 'Hips'))
            elif r and r[0] > TARGET + 0.0005: over.append((f, round(r[0] * 1000, 1), r[2], r[3], r[4]))
        log('round', clip.cn, rd, 'over', over, 'time', round(time.time() - t0))
        if not over: return True, curves
        FOCUS['parts'] = sorted(set(FOCUS['parts']) | set(o[2] for o in over))
        FOCUS['focus'] = sorted(set(FOCUS['focus']) | set(nb for o in over for nb in neighbours(o[4])))
        for o in over:
            for l in [limb_of(o[4]), hand_key(o[4])]:
                if l and l not in keys: keys.append(l)
        delta = {k: np.zeros(n) for k in KEYS}; act = np.zeros(n, bool)
        for f, *_ in over:
            pref = {k: float(curves[k][f]) for k in keys}
            def fc(p, f=f, pref=pref):
                q = {k: float(curves[k][f]) for k in KEYS}; q.update(p); set_frame(clip, base, f, q)
                return max(0.0, fdepth(clip, f) - TARGET) * 1000 * 10 + regcost({k: p[k] - pref[k] for k in p}, None)
            p, c = pattern(fc, pref, keys, STEP0)
            for k in keys: delta[k][f] = p[k] - pref[k]
            act[f] = True
        for k in KEYS:
            curves[k] = curves[k] + gsmooth(taper(delta[k], act, W, cyc), sig, cyc)
        put(curves)
    over = []
    for f in range(n):
        r, _, info = counted(clip, f, full=True); se = seat_ex(clip, f, info)
        if se > 0.0005: over.append((f, round((TARGET + se) * 1000, 1), 'frame', 'seat', 'Hips'))
        elif r and r[0] > TARGET + 0.0005: over.append((f, round(r[0] * 1000, 1), r[2], r[3], r[4]))
    log('final', clip.cn, 'over', over, 'time', round(time.time() - t0))
    return not over, curves


def bspline(x):
    """the cubic B-spline basis (support |x| < 2)"""
    x = abs(x)
    return np.where(x < 1, 2 / 3 - x * x + x ** 3 / 2, np.where(x < 2, (2 - x) ** 3 / 6, 0.0))


def spline_fit(clip, base, curves, keys, cyc, t0, win, rc, K=3, rounds=40):
    """stage 2 for the hardest clip (tabletop): each key's curve is a cubic B-spline with a knot every K frames over the
    window (zero outside it, so it ramps in / out over >= 2K frames), smooth by construction; the knot values are
    searched one at a time (pattern steps, halved when nothing helps) on the summed overlap of the frames each knot
    reaches. sym: the clip is mirror-symmetric in time (tabletop), so knot f and knot n-1-f share their value.
    P3_SPLINE_INIT=<json of curves>: start from a least-squares fit of those curves (else from stage 1's)."""
    import time
    n = clip.nf; sym = rc.get('sym', False); K = int(os.environ.get('P3_SPLINE_K', rc.get('K', K)))
    lo, hi = min(win), max(win)
    c0 = (n - 1) / 2.0 if sym else lo
    # knots: centred on the clip's middle when symmetric, one every K frames, covering [lo - K, hi + K]
    tk = sorted(set([c0 + j * K for j in range(-40, 41) if lo - K <= c0 + j * K <= hi + K]))
    tk = np.array(tk, float); nk = len(tk)
    Bm = np.array([[float(bspline((f - t) / K)) for t in tk] for f in range(n)])        # (n, nk)
    free = [j for j in range(nk) if lo < tk[j] < hi]                                      # end knots stay 0 (ramps)
    pair = {j: int(np.argmin(np.abs(tk - (n - 1 - tk[j])))) for j in range(nk)} if sym else {j: j for j in range(nk)}
    groups = []
    for j in free:
        g = tuple(sorted({j, pair[j]}))
        if g not in groups and all(x in free for x in g): groups.append(g)
    ini = os.environ.pop('P3_SPLINE_INIT', None); src = {k: np.array(curves[k], float) for k in KEYS}   # (the first pass only)
    if ini and os.path.exists(ini):
        ck = json.load(open(ini)).get(clip.cn)
        if ck: src = {k: np.array(ck.get(k, np.zeros(n)), float) for k in KEYS}; log('spline', clip.cn, 'init from', ini)
    C = {}
    for k in KEYS:
        y = src[k].copy()
        if sym: y = 0.5 * (y + y[::-1])
        cols = [j for j in free]
        if np.abs(y).max() < 1e-9 or not cols: C[k] = np.zeros(nk); continue
        sol = np.linalg.lstsq(Bm[:, cols], y, rcond=None)[0]; C[k] = np.zeros(nk); C[k][cols] = sol
    def curve(k): return Bm @ C[k]
    def put_frames(fr):
        cv = {k: curve(k) for k in KEYS}
        for f in fr: set_frame(clip, base, f, {k: float(cv[k][f]) for k in KEYS})
    ex = np.zeros(n)
    def eval_frames(fr):
        put_frames(fr)
        for f in fr: ex[f] = max(0.0, fdepth(clip, f) - (TARGET - 0.0005))
    eval_frames(range(n))
    reach = {g: sorted(set(f for j in g for f in range(n) if Bm[f, j] > 1e-9)) for g in groups}
    SPW = float(os.environ.get('P3_SPLINE_SPW', '0'))     # > 0: also pay (per deg/frame) for limb turn speeds / spikes over hare's limits
    def total(): return float(ex.sum()) * 1000 * 10 + 0.0005 * sum(float((u_(k, C[k]) ** 2).sum()) for k in keys) + (SPW * speed_excess(clip) if SPW else 0.0)
    best = total(); step = {k: (0.008 if k[0] == 'h' else math.radians(8)) for k in keys}
    log('spline', clip.cn, 'knots', nk, 'groups', len(groups), 'start excess', [(f, round(ex[f] * 1000, 1)) for f in range(n) if ex[f] > 0], 'time', round(time.time() - t0))
    for rd in range(rounds):
        imp = 0
        for g in groups:
            for k in keys:
                for sg in (1, -1):
                    old = {j: C[k][j] for j in g}; exo = ex.copy()
                    for j in g: C[k][j] += sg * step[k]
                    eval_frames(reach[g]); c = total()
                    if c < best - 1e-6: best = c; imp += 1; break
                    for j in g: C[k][j] = old[j]
                    ex[:] = exo
        put_frames(range(n))
        log('spline', clip.cn, 'round', rd, 'cost', round(best, 2), 'improved', imp, 'steps', {k: round(u_(k, v), 2) for k, v in step.items()},
            'over', [(f, round((ex[f] + TARGET - 0.0005) * 1000, 1)) for f in range(n) if ex[f] > 0.0005], 'speed excess', round(speed_excess(clip), 1) if SPW else '-', 'time', round(time.time() - t0))
        if imp == 0:
            for k in keys: step[k] *= 0.5
            if all(step[k] < STEPMIN[k] for k in keys): break
        if not any(ex[f] > 0.0005 for f in range(n)) and rd >= 2: break
    for k in KEYS: curves[k] = curve(k)
    json.dump({clip.cn: {k: [float(x) for x in curves[k]] for k in KEYS}}, open(AOUT + '.spline.json', 'w'))
    for f in range(n): set_frame(clip, base, f, {k: float(curves[k][f]) for k in KEYS})
    over = overs(clip)
    log('final', clip.cn, 'over', over, 'time', round(time.time() - t0))
    return not over, curves


def overs(clip):
    over = []
    for f in range(clip.nf):
        r, _, info = counted(clip, f, full=True); se = seat_ex(clip, f, info)
        if se > 0.0005: over.append((f, round((TARGET + se) * 1000, 1), 'frame', 'seat', 'Hips'))
        elif r and r[0] > TARGET + 0.0005: over.append((f, round(r[0] * 1000, 1), r[2], r[3], r[4]))
    return over


def track(clip, base, curves, keys, cyc, t0, win, sweeps=6, w_s=0.03, w_m=0.0005):
    """stage 2 for the hard clips: every frame of the window solved in turn, tied to its neighbours (the cost of leaving
    the mean of the frames either side), swept forward and back until no frame is over; a frame still over after its
    solve is solved again with a 5x looser tie and extra starts. Then a light smoothing and a check. The window = stage
    1's (its ramps >= 6 frames stay). P3_TRACK_INIT=<json> starts from saved curves (a checkpoint of an earlier run,
    written next to the output after every sweep)."""
    import time
    n = clip.nf
    def put(f): set_frame(clip, base, f, {k: float(curves[k][f]) for k in KEYS})
    ini = os.environ.pop('P3_TRACK_INIT', None)          # (the first pass only)
    if ini and os.path.exists(ini):
        ck = json.load(open(ini)).get(clip.cn)
        if ck:
            for k in KEYS: curves[k] = np.array(ck[k], float)
            log('track', clip.cn, 'start from', ini)
    win = sorted(set(win) | set(f for f in range(n) if any(abs(curves[k][f]) > 1e-6 for k in KEYS)))
    lo, hi = (0, n - 1) if cyc else (min(win), max(win))
    inner = [f for f in win if (cyc or lo < f < hi)]
    for f in range(n): put(f)
    extra = [dict(hx=-0.03, hy=0.04, hz=0.02), dict(hx=-0.03, hy=0.04, hz=-0.02), dict(hx=0.02, hy=0.02, hz=0.0), dict(hx=-0.02, hy=-0.02, hz=0.03)]
    near = set(inner)
    for sw in range(sweeps):
        order = inner if sw % 2 == 0 else inner[::-1]
        bad = []
        for f in order:
            if f not in near: continue
            fa = (f - 1) % (n - 1) if cyc else f - 1; fb = (f + 1) % (n - 1) if cyc else f + 1
            nb = {k: 0.5 * (curves[k][fa] + curves[k][fb]) for k in keys}
            cur = {k: float(curves[k][f]) for k in keys}
            def solve(ws, starts):
                def fc(p):
                    q = {k: float(curves[k][f]) for k in KEYS}; q.update(p); set_frame(clip, base, f, q)
                    return (max(0.0, fdepth(clip, f) - (TARGET - 0.0005)) * 1000 * 10
                            + ws * sum(u_(k, p[k] - nb[k]) ** 2 for k in p) + w_m * sum(u_(k, p[k]) ** 2 for k in p))
                best = None
                for st in starts:
                    p, c = pattern(fc, st, keys, {k: STEP0[k] * 2 for k in keys}, maxit=20)
                    if best is None or c < best[1]: best = (p, c)
                return best[0]
            p = solve(w_s, [cur, nb])
            q = {k: float(curves[k][f]) for k in KEYS}; q.update(p); set_frame(clip, base, f, q)
            if fdepth(clip, f) > TARGET:
                st = [p] + [dict(nb, **{k: v for k, v in e.items() if k in keys}) for e in extra]
                p2 = solve(w_s / 5, st)
                q = {k: float(curves[k][f]) for k in KEYS}; q.update(p2); set_frame(clip, base, f, q); d2 = fdepth(clip, f)
                q = {k: float(curves[k][f]) for k in KEYS}; q.update(p); set_frame(clip, base, f, q)
                if d2 < fdepth(clip, f) - 1e-4: p = p2
            for k in keys: curves[k][f] = p[k]
            put(f); d = fdepth(clip, f)
            if d > TARGET:
                r, _, _ = counted(clip, f, full=True); bad.append((f, round(d * 1000, 1), r[2:5] if r else 'seat'))
        if cyc:
            for k in keys: curves[k][-1] = curves[k][0]
        json.dump({clip.cn: {k: [float(x) for x in curves[k]] for k in KEYS}}, open(AOUT + '.track.json', 'w'))
        near = set(g for b_ in bad for g in range(b_[0] - 2, b_[0] + 3)) & set(inner)     # later sweeps: around what is over
        log('track', clip.cn, 'sweep', sw, 'over', sorted(bad), 'time', round(time.time() - t0))
        if not bad: break
    for k in KEYS:
        sm = gsmooth(curves[k], 0.7, cyc)
        if not cyc: sm[:lo] = 0; sm[hi + 1:] = 0
        curves[k] = sm
    for f in range(n): put(f)
    over = overs(clip)
    log('final', clip.cn, 'over', over, 'time', round(time.time() - t0))
    return not over, curves


HQA = json.load(open(os.environ['P3_HARE_QA']))['clips'] if os.environ.get('P3_HARE_QA') else {}
PEAK_TOL = 1.15; PEAK_FLOOR = 2.0; SPIKE_FLOOR = 1.0; EPS = 0.05
SPEED_MARGIN = float(os.environ.get('P3_SPEED_MARGIN', '0.95'))   # solve to this share of the limits (the packed file's quantization)


def bone_speeds(clip):
    """per animated limb / spine bone: (peak turn deg/frame, at frame), (peak spike deg/frame^2, at frame), in the bike's frame"""
    n = clip.nf; cyc = np.allclose(clip.hip[0], clip.hip[-1], atol=1e-5)
    Wl = [clip.W(f) for f in range(n)]; out = {}
    for g, bones in GROUPS.items():
        for b in bones:
            Qs = [clip.bike(W).T @ clip.rw(W, b) for W in Wl]
            w = [rotvec(Qs[i + 1] @ Qs[i].T) for i in range(n - 1)]
            pk = max(((math.degrees(np.linalg.norm(x)), i) for i, x in enumerate(w)), default=(0, 0))
            ww = w + ([w[0]] if cyc else [])
            sp = max(((math.degrees(np.linalg.norm(ww[i + 1] - ww[i])), i + 1) for i in range(len(ww) - 1)), default=(0, 0))
            out[b] = (g, pk, sp)
    return out


def speed_excess(clip):
    """every frame's limb turn speed and 2nd difference over the clip's limits (deg/frame), summed: spline_fit's speed term"""
    lim = speed_limits(clip.cn); n = clip.nf; cyc = np.allclose(clip.hip[0], clip.hip[-1], atol=1e-5)
    Wl = [clip.W(f) for f in range(n)]; Bk = [clip.bike(W).T for W in Wl]; tot = 0.0
    for g, bones in GROUPS.items():
        if g == 'spine': continue
        for b in bones:
            Qs = [Bk[i] @ clip.rw(Wl[i], b) for i in range(n)]
            w = [rotvec(Qs[i + 1] @ Qs[i].T) for i in range(n - 1)]
            tot += sum(max(0.0, math.degrees(np.linalg.norm(x)) - lim[g][0]) for x in w)
            ww = w + ([w[0]] if cyc else [])
            tot += sum(max(0.0, math.degrees(np.linalg.norm(ww[i + 1] - ww[i])) - lim[g][1]) for i in range(len(ww) - 1))
    return tot


def speed_limits(cn):
    h = HQA[cn]['speed']
    return {g: (SPEED_MARGIN * (max(h[g]['peak'] * PEAK_TOL, PEAK_FLOOR) + EPS), SPEED_MARGIN * (max(h[g]['spike'], SPIKE_FLOOR) + EPS)) for g in h}


def speed_bad(clip):
    lim = speed_limits(clip.cn); bs = bone_speeds(clip); bad = {}
    for b, (g, pk, sp) in bs.items():
        if pk[0] > lim[g][0] or sp[0] > lim[g][1]: bad[b] = (g, round(pk[0], 1), pk[1], round(sp[0], 1), sp[1], round(lim[g][0], 1), round(lim[g][1], 1))
    return bad


CHAIN = {}
for l, (a_, m_, e_) in LIMBS.items():
    for b in (a_, m_, e_): CHAIN[b] = l


def hips_smooth(clip, sigma, cyc):
    """the Hips' position in the bike's frame Gaussian-smoothed (one-frame pops of the hips' path spread out); the hands
    and feet stay where they were (move_hips pins all four)"""
    n = clip.nf; P = np.zeros((n, 3))
    for f in range(n):
        Wm = clip.W(f); B = clip.bike(Wm); P[f] = B.T @ (clip.pos(Wm, 'Hips') - Wm[R.idx['mtb_bike']][:3, 3])
    S = np.stack([gsmooth(P[:, k], sigma, cyc) for k in range(3)], 1)
    for f in range(n): clip.move_hips(f, S[f] - P[f])
    return round(float(np.linalg.norm(S - P, axis=1).max()) * 1000, 1)


END_PART = {'LA': ('fork_bars', 'handL'), 'RA': ('fork_bars', 'handR'), 'LL': ('pedal_L', 'footL'), 'RL': ('pedal_R', 'footR')}


def smooth_ends(clip, keep, fl, sigma, cyc):
    """the pinned hand / foot positions Gaussian-smoothed in the frame of the part they hold (grip: fork_bars, sole: its
    pedal), over each run of contact frames (a one-frame jump of the grip / pedal placement spread out); keep is edited"""
    n = clip.nf; mx = 0.0
    Ms = [clip.W(f) for f in range(n)]
    for l, (pn, k) in END_PART.items():
        on = [bool(fl[f][k]) for f in range(n)]
        if not any(on): continue
        loc = np.zeros((n, 3))
        for f in range(n):
            M = Ms[f][R.idx[pn]]; loc[f] = np.linalg.solve(M[:3, :3], keep[f][l][0] - M[:3, 3])
        runs = []; f = 0
        while f < n:
            if not on[f]: f += 1; continue
            g = f
            while g + 1 < n and on[g + 1]: g += 1
            runs.append((f, g)); f = g + 1
        whole = len(runs) == 1 and runs[0] == (0, n - 1)
        for a_, b_ in runs:
            if b_ - a_ < 2: continue
            seg = loc[a_:b_ + 1]
            sm = np.stack([gsmooth(seg[:, c], sigma, cyc and whole) for c in range(3)], 1)
            for i, f in enumerate(range(a_, b_ + 1)):
                M = Ms[f][R.idx[pn]]; T = M[:3, :3] @ sm[i] + M[:3, 3]; d = T - keep[f][l][0]
                mx = max(mx, float(np.linalg.norm(d)))
                keep[f][l] = (T, keep[f][l][1] + d, keep[f][l][2])
    # the elbow / knee hints (they set the bend plane of the re-pin) smoothed in the bike's frame
    for l in END_PART:
        K = np.zeros((n, 3))
        for f in range(n):
            M = Ms[f][R.idx['mtb_bike']]; K[f] = np.linalg.solve(M[:3, :3], keep[f][l][1] - M[:3, 3])
        Ks = np.stack([gsmooth(K[:, c], sigma, cyc) for c in range(3)], 1)
        for f in range(n):
            M = Ms[f][R.idx['mtb_bike']]; keep[f][l] = (keep[f][l][0], M[:3, :3] @ Ks[f] + M[:3, 3], keep[f][l][2])
    return round(mx * 1000, 2)


def speed_fix(clip, rounds=7):
    """Gaussian-smooth the bones that turn faster than hare (+15 %) or spike more, a little wider each round, then put the
    hands / feet that hare has on the grips / pedals back exactly where they were (two-bone IK, the bend plane kept)"""
    if clip.cn not in HQA: return {}
    n = clip.nf; cyc = np.allclose(clip.hip0[0], clip.hip0[-1], atol=1e-5)
    fl = HFL.get(clip.cn) or [{'handL': False, 'handR': False, 'footL': False, 'footR': False, 'seat': False}] * n
    pinkey = {'LA': 'handL', 'RA': 'handR', 'LL': 'footL', 'RL': 'footR'}
    hist = []; nohips = clip.cn in os.environ.get('P3_NO_HIPS_PATH', '').split(','); snap = None
    def score(bd):
        lim = speed_limits(clip.cn)
        return sum(max(v[1] / v[5], v[3] / v[6]) for v in bd.values())
    for rd in range(rounds):
        bad = speed_bad(clip)
        if snap is not None and score(bad) > snap[0] + 1e-6:
            # the hips-path round made it worse (a real, fast hips motion, e.g. wobble): back to before it, without
            log('speed', clip.cn, rd, 'hips path round reverted', round(score(bad), 2), '>', round(snap[0], 2))
            for b in clip.bones: clip.rot[b] = snap[1][b].copy()
            clip.hip = snap[2].copy(); nohips = True; bad = speed_bad(clip)
        snap = None
        log('speed', clip.cn, rd, bad)
        hist.append(bad)
        if not bad: break
        # the ends to keep (world) before smoothing
        keep = {}
        for f in range(n):
            Wm = clip.W(f)
            keep[f] = {l: (clip.pos(Wm, LIMBS[l][2]), clip.pos(Wm, LIMBS[l][1]), clip.rw(Wm, LIMBS[l][2])) for l in LIMBS}
        bones = set()
        for b in bad:
            if b in CHAIN: bones |= set(LIMBS[CHAIN[b]])
            elif b in clip.bones: bones.add(b)
        sig = 0.9 + 0.5 * rd
        limb_bad = any(b in CHAIN for b in bad)
        if rd >= 1 and not nohips and limb_bad and any(b in CHAIN for b in hist[-2]):
            snap = (score(bad), {b: clip.rot[b].copy() for b in clip.bones}, clip.hip.copy())
            # the pinned ends put the limb back each round: the hips' path in the bike's frame and the spine drive it
            bones |= {'Hips', 'Spine', 'Spine1', 'Spine2'} & set(clip.bones)
            log('speed', clip.cn, rd, 'hips path smoothed, mm moved', hips_smooth(clip, sig, cyc))
            log('speed', clip.cn, rd, 'held ends smoothed on their parts, mm moved', smooth_ends(clip, keep, fl, sig, cyc))
        bones = [b for b in clip.bones if b in bones]
        smooth_local(clip, bones, sig, np.ones(n), cyc)
        # re-pin: every limb on its contact frames (spine smoothing moves the shoulders too)
        for f in range(n):
            for l, k in pinkey.items():
                if fl[f][k]:
                    T, K, Re = keep[f][l]; clip.ik(f, l, T, K, Re)
    if snap is not None and score(speed_bad(clip)) > snap[0] + 1e-6:
        for b in clip.bones: clip.rot[b] = snap[1][b].copy()
        clip.hip = snap[2].copy(); log('speed', clip.cn, 'last hips path round reverted')
    return {'rounds': len(hist), 'last': hist[-1] if hist else {}}


# tabletop: the left thigh lies on the saddle / frame while the bike is thrown; a multi-start probe found the hips must go
# about 30 mm to the bike's left (-x), 40 mm up and 20 mm back (bike frame) over the whole window: start stage 1 there
RECIPE['trick_tabletop'] = {'shape': None, 'A0': {'hx': -0.03, 'hy': 0.04, 'hz': 0.02}, 'spline': True, 'sym': True, 'extra': ['fL'],
                            'A': {'hx': -0.020, 'hy': 0.0363, 'hz': 0.0475, 'LL': math.radians(15.0)}}
# superman: the shorts must stay on the saddle at the take-off (hare: 10 mm into it at key 8, 3.5 mm over it at key 9):
# key 8 wants the hips up, key 9 down: a smooth (B-spline) window solve, mirror-symmetric like the clip
RECIPE['trick_superman'] = {'spline': True, 'sym': True}


# P3_RECIPE='{"clip": {...}}': a recipe for this run (merged over the ones above)
for _cn, _rc in json.loads(os.environ.get('P3_RECIPE', '{}')).items(): RECIPE.setdefault(_cn, {}).update(_rc)


RB = p3_lib.Ride(os.environ['P3_REBIKE_FROM']) if os.environ.get('P3_REBIKE_FROM') else None


def rebike(clip):
    """the GLB's bike differs from P3_REBIKE_FROM's on some frames (a cut throw): hands and feet follow the bike (their
    pose in mtb_bike's frame kept, two-bone IK, the knee / elbow carried along), the hips stay where they were"""
    bi = R.idx['mtb_bike']; mx = 0.0
    for f in range(clip.nf):
        Wo = RB.pose(clip.cn, f, clip.ov(f)); Wn = clip.W(f)
        D = Wn[bi] @ np.linalg.inv(Wo[bi])
        if np.abs(D - np.eye(4)).max() < 1e-7: continue
        D3 = D[:3, :3] / np.linalg.norm(D[:3, 0])
        for l, (a_, m_, e_) in LIMBS.items():
            T = D[:3, :3] @ clip.pos(Wo, e_) + D[:3, 3]; K = D[:3, :3] @ clip.pos(Wo, m_) + D[:3, 3]
            mx = max(mx, float(np.linalg.norm(T - clip.pos(Wo, e_))))
            clip.ik(f, l, T, K, D3 @ clip.rw(Wo, e_))
    return round(mx * 1000, 1)


out = copy.deepcopy(anim)
summary = {}
for cn in (ONLY or list(anim['clips'])):
    clip = Clip(R, anim, cn)
    if HQA.get(cn, {}).get('cyclic'):
        d0 = max(float(np.abs(clip.rot0[b][0] @ clip.rot0[b][-1])) for b in clip.bones)
        mis = min(abs(float(clip.rot0[b][0] @ clip.rot0[b][-1])) for b in clip.bones)
        if mis < 0.99999 or np.linalg.norm(clip.hip0[0] - clip.hip0[-1]) > 1e-4:
            log('loop closed', cn, close_loop(clip))
            for b in clip.bones: clip.rot0[b] = clip.rot[b].copy()
            clip.hip0 = clip.hip.copy()
    if RB is not None:
        log('rebike', cn, 'ends moved up to mm', rebike(clip))
        for b in clip.bones: clip.rot0[b] = clip.rot[b].copy()
        if os.environ.get('P3_REBIKE_ONLY'):
            clip.export(out); summary[cn] = {'rebike_only': True}; continue
    base = unwrap(clip)
    if HQA and RECIPE.get(cn, {}).get('speed_first'):
        # the unwrap baked in, the speeds smoothed first, then one clear on top (its window curves are smooth by
        # construction, so a second smoothing is not needed; the speeds are measured again after it)
        for f in range(clip.nf): set_frame(clip, base, f, {})
        for b in clip.bones: clip.rot0[b] = clip.rot[b].copy()
        speed_fix(clip)
        for b in clip.bones: clip.rot0[b] = clip.rot[b].copy()
        clip.hip0 = clip.hip.copy(); base = {k: np.zeros(clip.nf) for k in LIMBS}
        ok, CV = clear(clip, base)
        bad = speed_bad(clip); log('speed after clear', cn, bad)
        if bad:
            speed_fix(clip, rounds=4)
            ov2 = overs(clip); log('overs after last speed fix', cn, ov2); ok = not ov2
    else:
        ok, CV = clear(clip, base)
    NOSPEED = cn in os.environ.get('P3_NO_SPEED', '').split(',')   # clear only (the speeds measured by p3_qa / p3_table after)
    if HQA and not NOSPEED and not RECIPE.get(cn, {}).get('speed_first'):
        sp = speed_fix(clip)
        # speed smoothing can move skin back toward the bike: clear again on top (the smoothed state is the new start)
        for b in clip.bones: clip.rot0[b] = clip.rot[b].copy()
        clip.hip0 = clip.hip.copy()
        # (the recipe's start offsets are already in: a second pass starts from zero, only its method is kept)
        ok2, CV2 = clear(clip, {k: np.zeros(clip.nf) for k in LIMBS}, rc={k: v for k, v in RECIPE.get(cn, {}).items() if k in ('track', 'shape', 'spline', 'sym')})
        ok = ok2
        bad = speed_bad(clip)
        if bad:
            # the second clear's window offsets made a limb too fast again: smooth once more, then check the overlap
            log('speed after second clear', cn, bad); speed_fix(clip, rounds=4)
            ov2 = overs(clip); log('overs after last speed fix', cn, ov2); ok = not ov2
    if HQA.get(cn, {}).get('cyclic'):
        # a looping clip: its last frame exactly its first (the solves' last frames drift a little)
        log('loop closed at the end', cn, close_loop(clip, K=6))
    clip.export(out)
    summary[cn] = {'clear': ok, 'curves': {k: [round(u_(k, float(v)), 2) for v in CV[k]] for k in KEYS}, 'base': {k: [round(math.degrees(float(v)), 1) for v in base[k]] for k in LIMBS}}
    log('done', cn, ok)
out['p3'] = {'summary': summary, 'log': LOG}
json.dump(out, open(AOUT, 'w'))
print('P3_RUN_DONE', AOUT)
