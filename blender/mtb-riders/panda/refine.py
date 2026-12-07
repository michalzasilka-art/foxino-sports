# refine.py: pass 3 on top of fit.py's solve. Takes fit.py's per-frame choices (lean, seat height dz, back shift dx, head pitch, sideways
# dl, knee splay ks: anim.json 'prm') and adds SMOOTH OFFSET CURVES so that no body part is more than 5 mm in the bike on any frame
# (p3m.bib: the same measure qa_p3.py reports), without breaking the contacts:
#   offsets (per clip, per DOF): dx (hips along the saddle), dz (hips up), dl (hips sideways), ksL / ksR (each knee swung out),
#   given at control frames every K frames and eased between them (smoothstep), so a change always spreads over >= K frames.
#   Only the controls next to a frame with a problem move (coordinate search, each trial re-poses the frames it touches).
# Also: the hand / foot contact blends are eased over >= 6 frames where hare lets go or grabs (no 1-2 frame release), the per-frame
# seat height / back shift is lightly smoothed, and looping clips close exactly (the last frame = the first).
#   blender -b --factory-startup -P refine.py -- <hare_dec.glb> <hare_points.json> <rig.json> <params.json> <base anim.json> <out anim.json>
import sys, os, json, math
sys.stdout.reconfigure(line_buffering=True)
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
_a = sys.argv[sys.argv.index('--') + 1:]
HARE_, PTS_, RIG_, PAR_, BASE_, OUT_ = _a[:6]
sys.argv = [sys.argv[0], '--', HARE_, PTS_, RIG_, PAR_, OUT_]
_FIT = os.path.join(HERE, 'fit.py'); _src = open(_FIT).read()
exec(compile(_src[:_src.index("for a in g.j['animations']:")], _FIT, 'exec'), globals())
import p3m
X3 = p3m.Extra(GB, PB)
BASE = json.load(open(BASE_))
RP = prm.get('refine', {})
TGT = RP.get('target_mm', 4.0) / 1000          # aim under the 5 mm limit with a margin
K = RP.get('ctrl_every', 6)                     # control spacing (frames): every change is eased over at least K frames
RAMP = RP.get('ramp', 6)                        # hand / foot contact blends: frames to let go / grab
DOFS = RP.get('dofs', ['dx', 'dz', 'dl', 'ksL', 'ksR', 'huL', 'huR', 'lean'])
STEP = {'huL': 0.01, 'huR': 0.01, 'dx': 0.004, 'dz': 0.003, 'dl': 0.005, 'ksL': 0.3, 'ksR': 0.3, 'lean': 2.0}
LIM = {'huL': (-0.05, 0.10), 'huR': (-0.05, 0.10), 'dx': (-0.05, 0.03), 'dz': (-0.02, 0.05), 'dl': (-0.06, 0.06), 'ksL': (-1.5, 3.0), 'ksR': (-1.5, 3.0), 'lean': (-10, 10)}
for k_, v_ in RP.get('lim', {}).items(): LIM[k_] = tuple(v_)      # wider offset limits for one run (trick_tabletop: the left knee out)
REG = {'huL': 0.5, 'huR': 0.5, 'dx': 2.0, 'dz': 2.0, 'dl': 2.0, 'ksL': 0.02, 'ksR': 0.02, 'lean': 0.01}   # cost per metre / per unit (tiny: a tie-break)
VERB = bool(os.environ.get('REF_DBG'))


def hare_info(clipd, t):
    cache = {}; hw = lambda n: world(g, clipd, g.node(n), t, cache)
    fl = {'seat': hare_seat(clipd, t)[1]}
    hfork = hw('fork_bars'); gw = [hfork @ GRIP_H[k] for k in 'LR']
    pw = [hw(k) @ PED_L[k] for k in ('pedal_L', 'pedal_R')]
    for s in ('Left', 'Right'):
        palm = (hw(P + s + 'Hand').translation + hw(P + s + 'HandMiddle1').translation) * 0.5
        dh = min((palm - x).length for x in gw); fl['dh' + s[0]] = dh; fl['hand' + s[0]] = dh <= 0.035
        toe = hw(P + s + 'ToeBase').translation
        df = min((toe - x).length for x in pw); fl['df' + s[0]] = df; fl['foot' + s[0]] = df <= 0.075
    return fl


CUR_CLIP = [None]


def eased_blend(raw, on, loop):
    """contact weight per frame: 1 where hare is on the contact, and from there down to the free path over RAMP frames (smoothstep),
    never below hare's own blend (raw). With RP ramp_early = E > 0 a release starts E frames before hare's last contact frame (hare's
    arm already moves there while the paw rolls off the grip; waiting makes the arm catch up too fast) and raw is not used; a grab
    still ends on hare's first contact frame."""
    n = len(raw); idx = [i for i in range(n) if on[i]]; out = list(raw)
    if not idx: return out
    E = RP.get('ramp_early_clip', {}).get(CUR_CLIP[0], RP.get('ramp_early', 0))
    m = (n - 1) if loop else n

    def walk(i, want, step):      # frames from i to the nearest frame with on == want, walking by step (None: none)
        for d in range(1, m + 1):
            j = i + d * step
            if loop: j %= (n - 1)
            elif j < 0 or j >= n: return None
            if on[j] == want: return d
        return None

    def ramp(u):
        u = min(1.0, max(0.0, u)); return 1.0 - u * u * (3 - 2 * u)
    for i in range(n):
        if on[i]:
            df = walk(i, False, 1) if E else None
            out[i] = 1.0 if df is None else ramp((1 - df + E) / float(E + RAMP + 1))
        else:
            dp = walk(i, True, -1); dn = walk(i, True, 1)
            wr = 0.0 if dp is None else ramp((dp + E) / float(E + RAMP + 1))
            wg = 0.0 if dn is None else ramp(dn / float(RP.get('ramp_grab', RAMP) + 1))
            out[i] = max(wr, wg) if E else max(raw[i], wr, wg)
    if loop: out[-1] = out[0]
    return out


def smooth_arr(v, win, loop):
    n = len(v)
    if win <= 0 or n < 3: return list(v)
    at = (lambda i: v[i % (n - 1)]) if loop else (lambda i: v[min(max(i, 0), n - 1)])
    o = [sum(at(i + k) for k in range(-win, win + 1)) / (2 * win + 1) for i in range(n)]
    if loop: o[-1] = o[0]
    return o


GROUPS = {'arms': ['LeftShoulder', 'LeftArm', 'LeftForeArm', 'LeftHand', 'RightShoulder', 'RightArm', 'RightForeArm', 'RightHand'],
          'legs': ['LeftUpLeg', 'LeftLeg', 'LeftFoot', 'LeftToeBase', 'RightUpLeg', 'RightLeg', 'RightFoot', 'RightToeBase'],
          'spine': ['Hips', 'Spine', 'Spine1', 'Spine2', 'Neck', 'Head']}
ALLB = [b for v in GROUPS.values() for b in v]
SPW = RP.get('speed_w', 10.0)
REGD = {'huL': 5.0, 'huR': 5.0, 'dx': 20.0, 'dz': 20.0, 'dl': 20.0, 'ksL': 0.2, 'ksR': 0.2, 'lean': 0.1}


def rotvec(R):
    c = max(-1.0, min(1.0, (np.trace(R) - 1) / 2)); ang = math.acos(c)
    if ang < 1e-9: return np.zeros(3)
    v = np.array([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]]); n = np.linalg.norm(v)
    if n < 1e-9:
        w_, V_ = np.linalg.eigh((R + R.T) / 2); return V_[:, np.argmax(w_)] * ang
    return v / n * ang


def speed_peaks(rots, hips, loop):
    """{group: (peak turn deg / frame, peak 2nd difference)}, 'hips': (mm / frame, mm / frame^2)"""
    n = len(rots); out = {}
    for gk, bones in GROUPS.items():
        pk = 0.0; dk = 0.0
        for bn in bones:
            W_ = [rotvec(rots[i + 1][bn] @ rots[i][bn].T) for i in range(n - 1)]
            pk = max([pk] + [np.linalg.norm(x) * 57.29578 for x in W_])
            for i in (range(n - 1) if loop else range(1, n - 1)): dk = max(dk, np.linalg.norm(W_[i] - W_[i - 1]) * 57.29578)
        out[gk] = (pk, dk)
    hv = np.diff(np.array(hips), axis=0)
    hs = np.linalg.norm(hv, axis=1) * 1000
    hd = np.linalg.norm(np.diff(np.vstack([hv[-1:], hv]) if loop else hv, axis=0), axis=1) * 1000
    out['hips'] = (float(hs.max()), float(hd.max()) if len(hd) else 0.0)
    return out


class Clip:
    def __init__(self, name):
        self.name = name; self.cd = g.clip(name); b = BASE['clips'][name]
        self.times = b['times']; self.n = len(self.times); self.loop = name not in ONCE and self.n > 2
        CUR_CLIP[0] = name
        # the upper arm's roll from the elbow's hinge (fit.py hinge_roll) for the clips listed: their arms' roll is otherwise hare's
        if name in RP.get('hinge_roll_clips', []): prm['hinge_roll'] = RP['hinge_roll']
        else: prm.pop('hinge_roll', None)
        THROW.clear(); self.throw = RP.get('throw', {}).get(name, 1.0)     # the bike's throw cut to k (the brief's last resort)
        if self.throw != 1.0:
            kb = (g.node('mtb_bike'), 'rotation')
            THROW.update(clipd=self.cd, k=self.throw, q0=list(sample(*self.cd[kb], self.times[0], 'rotation')))
        self.p = {k: list(v) for k, v in b['prm'].items()}
        self.fl = [hare_info(self.cd, t) for t in self.times]
        # hare's contact flags flicker where a hand or toe hovers near the 35 / 75 mm line: close gaps of up to 2 frames
        for key in ('handL', 'handR', 'footL', 'footR'):
            on = [f[key] for f in self.fl]
            out_ = list(on)
            for i in range(self.n):
                if on[i]: continue
                j = i
                while j < self.n and not on[j]: j += 1
                if i > 0 and j < self.n and j - i <= 2 and on[i - 1]:
                    for k in range(i, j): out_[k] = True
            for i in range(self.n): self.fl[i][key] = out_[i]
        # fit.py's per-frame choices jump in places (lean dips at a re-grab, hip heights in the off-seat search): ease them first
        for k, w in RP.get('base_smooth', {'lean': 3, 'hp': 3, 'dz': 1, 'dx': 2, 'dl': 3, 'ks': 3}).items():
            pad = RP.get('dz_off_pad', 0)       # the seated frames next to a take-off / landing count as off-seat too (no jump at the edge)
            off_ = [i for i in range(self.n) if any(not self.fl[j]['seat'] for j in range(max(0, i - pad), min(self.n, i + pad + 1)))]
            v = smooth_arr(self.p[k], w, self.loop)
            if k == 'dz' and off_:     # off the seat the height jumps more: a wider window there
                v2 = smooth_arr(self.p[k], RP.get('dz_off_win', 3), self.loop); v = [v2[i] if i in off_ else v[i] for i in range(self.n)]
            self.p[k] = v
        if self.loop:
            for k in self.p: self.p[k][-1] = self.p[k][0]
        # contact blends, eased
        self.wch = {}; self.wcf = {}
        for s in ('Left', 'Right'):
            raw = [smooth(f['dh' + s[0]], prm['hand_on'][0], prm['hand_on'][1]) for f in self.fl]
            self.wch[s] = eased_blend(raw, [f['hand' + s[0]] for f in self.fl], self.loop)
            raw = [smooth(f['df' + s[0]], prm['foot_on'][0], prm['foot_on'][1]) for f in self.fl]
            self.wcf[s] = eased_blend(raw, [f['foot' + s[0]] for f in self.fl], self.loop)
        # control frames
        last = self.n - 1
        self.ctrl = list(range(0, last, K)) + [last]
        if len(self.ctrl) > 2 and self.ctrl[-1] - self.ctrl[-2] < K // 2: self.ctrl.pop(-2)
        self.cv = {d: [0.0] * len(self.ctrl) for d in DOFS}
        for d, v in RP.get('seed', {}).get(name, {}).items():      # a start found by a grid probe (probe_grid.py), the search goes on from it
            if d in self.cv and len(v) == len(self.ctrl): self.cv[d] = [float(x) for x in v]
        self.cache = {}
        # the fist-on-the-grip correction: fit.py solves it per frame (4 skin iterations), which makes the forearm twitch from frame to
        # frame; here it is measured once per frame, eased over +-HCW frames and then applied as it is (one IK per hand)
        # arms too short for hare's full-stretch grips (360 release and re-grab, hare's torso twisted round): fit.py's arm shift (hips
        # toward the bars) measured per frame, spread to the frames around (max over +-3, then a +-3 triangle mean) and added to dx/dz/dl
        if RP.get('arm_shift', 0) > 0 and any(self.wch[s][i] > 0 for s in self.wch for i in range(self.n)):
            save = prm.get('arm_shift_max', 0.0); prm['arm_shift_max'] = RP['arm_shift']; sv = []
            for i in range(self.n):
                a = self.args(i)
                _, _, res = pose_frame(self.cd, self.times[i], None, a['lean'], a['dz'], a['dx'], a['hp'], True if self.fl[i]['seat'] else 2, a['dl'],
                                       a['ks'], a['wch'], a['wcf'], lite=True, hu=a['hu'])
                sv.append(np.array(res['shiftv']))
            prm['arm_shift_max'] = save
            at = (lambda j: sv[j % (self.n - 1)]) if self.loop else (lambda j: sv[min(max(j, 0), self.n - 1)])
            SW = RP.get('shift_win', 3)
            dil = [max((at(i + k) for k in range(-SW, SW + 1)), key=lambda v: float(np.linalg.norm(v))) for i in range(self.n)]
            atd = (lambda j: dil[j % (self.n - 1)]) if self.loop else (lambda j: dil[min(max(j, 0), self.n - 1)])
            sm = [sum(atd(i + k) * (SW + 1 - abs(k)) for k in range(-SW, SW + 1)) / float((SW + 1) ** 2) for i in range(self.n)]
            if self.loop: sm[-1] = sm[0]
            for i in range(self.n):
                self.p['dl'][i] += float(sm[i][0]); self.p['dz'][i] += float(sm[i][1]); self.p['dx'][i] += -float(sm[i][2])
            print('  REF %s arm shift: max %.0f mm at f%d' % (self.name, max(np.linalg.norm(v) for v in sm) * 1000, int(np.argmax([np.linalg.norm(v) for v in sm]))))
        self.hc = None; self.hn = None
        if RP.get('hc_win', 3) >= 0:
            raw = {s: [] for s in ('Left', 'Right')}; rawn = {s: [] for s in ('Left', 'Right')}
            for i in range(self.n):
                a = self.args(i)
                _, _, res = pose_frame(self.cd, self.times[i], None, a['lean'], a['dz'], a['dx'], a['hp'], True if self.fl[i]['seat'] else 2, a['dl'],
                                       a['ks'], a['wch'], a['wcf'], lite=True, hu=a['hu'])
                for s in raw: raw[s].append(np.array(res['hc' + s[0]])); rawn[s].append(np.array(res['hn' + s[0]]))
            Wn = RP.get('hc_win', 3); self.hc = {}
            for s in raw:
                out_ = []
                for i in range(self.n):
                    acc = []; wt = []
                    for k in range(-Wn, Wn + 1):
                        j = (i + k) % (self.n - 1) if self.loop else i + k
                        if j < 0 or j >= self.n: continue
                        wj = self.wch[s][j]
                        if wj > 0.01: acc.append(raw[s][j] / max(wj, 1e-3)); wt.append(wj)
                    v = (sum(x * w_ for x, w_ in zip(acc, wt)) / sum(wt)) if wt else np.zeros(3)
                    v = v * min(1.0, RP.get('hc_max', 0.03) / max(float(np.linalg.norm(v)), 1e-9))   # a sane size only
                    out_.append(tuple(float(x) for x in v * self.wch[s][i]))
                self.hc[s] = out_
            # the elbow's pole (bend-plane direction): hare's bend plane turns fast on a nearly straight arm, which swings the elbow
            # 2-3 cm in one frame; eased over +-HNW frames (normalised mean)
            HNW = RP.get('hn_win', 4); self.hn = {}
            for s in rawn:
                out_ = []
                for i in range(self.n):
                    v = np.zeros(3)
                    for k in range(-HNW, HNW + 1):
                        j = (i + k) % (self.n - 1) if self.loop else min(max(i + k, 0), self.n - 1)
                        v = v + rawn[s][j] * (1.0 - abs(k) / (HNW + 1.0))
                    out_.append(tuple(float(x) for x in v / max(np.linalg.norm(v), 1e-9)))
                self.hn[s] = out_
            self.cache = {}
        # hare's peaks (turn per frame and its 2nd difference, deg; hips mm per frame) per bone group: the speed limits
        hr = []; hh = []
        for t in self.times:
            cache = {}; hw = lambda n: world(g, self.cd, g.node(n), t, cache)
            bR = np.array(hw('mtb_bike').to_3x3().normalized()); hr.append({b: bR.T @ np.array(hw(P + b).to_3x3().normalized()) for b in ALLB})
            hh.append(np.array(hw('mtb_bike').inverted() @ hw(P + 'Hips').translation) * HS)
        self.hlim = speed_peaks(hr, hh, self.loop)
        self.lim = {k: (v[0] * RP.get('speed_k', 1.10) + 0.3, v[1] + 0.3) for k, v in self.hlim.items()}

    def off(self, d, i):
        c = self.ctrl; v = self.cv[d]
        if i <= c[0]: return v[0]
        for j in range(len(c) - 1):
            if c[j] <= i <= c[j + 1]:
                u = (i - c[j]) / float(c[j + 1] - c[j]); e = u * u * (3 - 2 * u)
                return v[j] * (1 - e) + v[j + 1] * e
        return v[-1]

    def args(self, i):
        o = {d: self.off(d, i) for d in DOFS}
        p = self.p
        return dict(lean=p['lean'][i] + o.get('lean', 0.0), dz=p['dz'][i] + o.get('dz', 0.0), dx=p['dx'][i] + o.get('dx', 0.0), hp=p['hp'][i],
                    dl=p['dl'][i] + o.get('dl', 0.0), ks=(p['ks'][i] + o.get('ksL', 0.0), p['ks'][i] + o.get('ksR', 0.0)),
                    wch={s: self.wch[s][i] for s in ('Left', 'Right')}, wcf={s: self.wcf[s][i] for s in ('Left', 'Right')},
                    hu={'Left': o.get('huL', 0.0), 'Right': o.get('huR', 0.0)})

    def pose(self, i):
        a = self.args(i); t = self.times[i]; fl = self.fl[i]
        key = (i,) + tuple(round(a[k], 6) for k in ('lean', 'dz', 'dx', 'dl')) + tuple(round(x, 4) for x in a['ks']) + (round(a['hu']['Left'], 5), round(a['hu']['Right'], 5))
        if key in self.cache: return self.cache[key]
        locR, hipsT, res = pose_frame(self.cd, t, None, a['lean'], a['dz'], a['dx'], a['hp'], True if fl['seat'] else 2, a['dl'], a['ks'],
                                      a['wch'], a['wcf'], lite=True, hu=a['hu'], hcorr=None if self.hc is None else {s: self.hc[s][i] for s in ('Left', 'Right')},
                                      hint_ov=getattr(self, 'hn', None) and {s: self.hn[s][i] for s in ('Left', 'Right')})
        M = my_nodes(self.cd, t); W = fk(M['Armature'], locR, hipsT); Wv = PB.skin(np_w(W))
        PW = {q: surf.np4(M[q]) for q in surf.PARTS}; bw = surf.np4(M['mtb_bike'])
        hold = {}; fist = {}
        for s in ('Left', 'Right'):
            pm = min(((surf.palm_metric(GB, Wv[PB.r_hand[s]], PW['fork_bars'], k), k) for k in 'LR'), key=lambda x: x[0][0] ** 2 + x[0][1] ** 2)
            pm = (pm[0][0], pm[1])        # (centre to the axis, the nearest grip: both grips lie on one line, so by full distance)
            fist[s] = pm[0]; hold[s] = (fl['hand' + s[0]] or pm[0] <= 0.025, pm[1])
        b = p3m.bib(PB, GB, X3, Wv, PW, S, fl['seat'], hold, prm['pedal_of'])
        seat = surf.seat_metric(PB, GB, Wv[PB.r_seat], bw, S)[0]
        sole = {}
        for s in ('Left', 'Right'):
            pk = prm['pedal_of'][s]; sole[s] = surf.sole_metric(GB, Wv[PB.r_foot[s]], PW[pk], pk, S)[0]
        bRm = M['mtb_bike'].to_3x3().normalized(); bR = np.array(bRm)
        rot = {bn: bR.T @ np.array(W[P + bn].to_3x3().normalized()) for bn in ALLB}
        hips = np.array(M['mtb_bike'].inverted() @ W[P + 'Hips'].translation) * S
        r = {'bib': b['v'], 'b': {k: v for k, v in b.items() if k != 'parts'}, 'seat': seat, 'sink': b['seat_sink'], 'fist': fist, 'sole': sole,
             'clear': res['clear'], 'locR': locR, 'hipsT': hipsT, 'rot': rot, 'hips': hips}
        if len(self.cache) > 4000: self.cache.clear()
        self.cache[key] = r
        return r

    def pen(self, i, r):
        """penalty (mm-ish) of frame i: body in bike over the target, seat / sole / fist contacts off their limits"""
        fl = self.fl[i]; p = 0.0
        p += 100.0 * max(0.0, r['bib'] - TGT) * 1000
        if fl['seat']:   # shorts on the saddle: gap <= 4 mm (the limit is 5), sink into the top <= 7 (8)
            if r['seat'] is not None and r['seat'] > 0: p += 30.0 * max(0.0, r['seat'] - RP.get('seat_gap', 0.004)) * 1000
            p += 30.0 * max(0.0, r['sink'] - 0.007) * 1000
        for s in ('Left', 'Right'):
            if fl['hand' + s[0]]: p += 30.0 * max(0.0, r['fist'][s] - RP.get('fist_mm', 8) / 1000) * 1000
            if fl['foot' + s[0]] and r['sole'][s] is not None:
                p += 30.0 * (max(0.0, r['sole'][s] - 0.0025) + max(0.0, -0.0025 - r['sole'][s])) * 1000
        p += 30.0 * max(0.0, 0.002 - r['clear']) * 1000      # head / chest off the bars
        return p

    def reg(self):
        r = sum(REG[d] * sum(abs(x) for x in self.cv[d]) for d in DOFS)
        return r + sum(REGD[d] * sum(abs(self.cv[d][j + 1] - self.cv[d][j]) for j in range(len(self.ctrl) - 1)) for d in DOFS)

    # ---- speed: turn per frame of each bone in the bike's frame, against hare's peak for the group (+10 %), and its 2nd difference
    def w(self, i):
        a = self.pose(i); b = self.pose(i + 1)
        return {bn: rotvec(b['rot'][bn] @ a['rot'][bn].T) for bn in ALLB}, b['hips'] - a['hips']

    def tpen(self, i, wcache=None):
        """speed penalty of the step i -> i+1 (and of its 2nd difference against the step before)"""
        if i < 0 or i >= self.n - 1: return 0.0
        wi, hi_ = self.w(i)
        if i == 0 and not self.loop: wp = None
        else:
            j = i - 1 if i > 0 else self.n - 2
            wp, hp_ = self.w(j)
        p = 0.0
        for gk, bones in GROUPS.items():
            v = max(np.linalg.norm(wi[bn]) for bn in bones) * 57.29578
            p += SPW * max(0.0, v - self.lim[gk][0])
            if wp is not None:
                d2 = max(np.linalg.norm(wi[bn] - wp[bn]) for bn in bones) * 57.29578
                p += SPW * max(0.0, d2 - self.lim[gk][1])
        v = np.linalg.norm(hi_) * 1000; p += SPW * 0.5 * max(0.0, v - self.lim['hips'][0])
        if wp is not None: p += SPW * 0.5 * max(0.0, np.linalg.norm(hi_ - hp_) * 1000 - self.lim['hips'][1])
        return p


def ctrl_frames(c, j):
    """the frames control j moves"""
    lo = c.ctrl[j - 1] if j > 0 else c.ctrl[0]; hi = c.ctrl[j + 1] if j < len(c.ctrl) - 1 else c.ctrl[-1]
    fr = set(range(lo, hi + 1))
    if c.loop and (j == 0 or j == len(c.ctrl) - 1):     # the first and last control are one (tied)
        fr |= set(range(c.ctrl[-2], c.n)) | set(range(0, c.ctrl[1] + 1))
    return sorted(fr)


def set_cv(c, d, j, v):
    c.cv[d][j] = v
    if c.loop and j == 0: c.cv[d][-1] = v
    if c.loop and j == len(c.ctrl) - 1: c.cv[d][0] = v


def dofs_for(c, frames, pens):
    """which offsets can help the bad frames among these: seat / thighs on the saddle or the top tube -> hips along / up / sideways and
    the knees; legs and feet -> sideways, up and the knees; free hands in the bars -> hand lift; head / chest -> lean"""
    ds = set()
    for i in frames:
        if pens[i] <= 0: continue
        r = c.pose(i); b = r['b']; bone = b.get('bone') or ''
        if r['bib'] > TGT:
            if 'Hand' in bone or 'ForeArm' in bone: ds |= {'huL', 'huR', 'dx'}
            elif bone in ('Head', 'Neck', 'Spine1', 'Spine2', 'HeadTop_End'): ds |= {'lean', 'dx'}
            elif bone in ('Hips', 'Spine', 'LeftUpLeg', 'RightUpLeg'): ds |= {'dx', 'dz', 'dl', 'ksL', 'ksR'}
            else: ds |= {'dl', 'dz', 'ksL', 'ksR', 'dx'}
        elif c.pen(i, r) > 0: ds |= {'dx', 'dz'}
        else: ds |= {'dx', 'dz', 'dl', 'ksL', 'ksR', 'lean', 'huL', 'huR'}     # a speed problem: any offset may smooth it
    return [d for d in DOFS if d in ds]


def score(c, frames, stop=None):
    """frame penalties of frames + speed penalties of every step a change on those frames touches"""
    t = 0.0
    for i in frames:
        t += c.pen(i, c.pose(i))
        if stop is not None and t >= stop: return t
    for k in sorted(set(k for f in frames for k in (f - 1, f, f + 1) if 0 <= k < c.n - 1)):
        t += c.tpen(k)
        if stop is not None and t >= stop: return t
    return t


def badness(c):
    tp = [c.tpen(k) for k in range(c.n - 1)] + [0.0]
    return [c.pen(i, c.pose(i)) + tp[i] + (tp[i - 1] if i > 0 else 0.0) for i in range(c.n)]


def search(c, ctrls, frames, dofs, label, rounds=3, mults=(1, -1, 3, -3)):
    """coordinate search: the offsets of the controls ctrls (moved together) along each dof, scored on frames"""
    cur = score(c, frames) + c.reg(); improved = False
    for rnd in range(rounds):
        best = None
        for d in dofs:
            v0 = [c.cv[d][j] for j in ctrls]
            for m in mults:
                vs = [min(LIM[d][1], max(LIM[d][0], v + STEP[d] * m)) for v in v0]
                if all(abs(a - b) < 1e-9 for a, b in zip(vs, v0)): continue
                for j, v in zip(ctrls, vs): set_cv(c, d, j, v)
                rg = c.reg(); lim = (best[0] if best else cur) - rg
                tot = score(c, frames, lim) + rg
                if tot < cur - 1e-3 and (best is None or tot < best[0]): best = (tot, d, vs)
                for j, v in zip(ctrls, v0): set_cv(c, d, j, v)
        if best is None: break
        for j, v in zip(ctrls, best[2]): set_cv(c, best[1], j, v)
        cur = best[0]; improved = True
        if VERB: print('  REF %s %s %s=%s pen %.1f' % (c.name, label, best[1], [round(v, 3) for v in best[2]][:3], cur))
    return improved


def report(c, tag):
    bd = badness(c); worst = max(c.pose(i)['bib'] for i in range(c.n))
    sp = speed_peaks([c.pose(i)['rot'] for i in range(c.n)], [c.pose(i)['hips'] for i in range(c.n)], c.loop)
    print('REF %s %s: worst bib %.1f mm, bad %s | speed %s (hare %s)' % (c.name, tag, worst * 1000, [i for i, p in enumerate(bd) if p > 0][:40],
          {k: [round(x, 1) for x in v] for k, v in sp.items()}, {k: [round(x, 1) for x in v] for k, v in c.hlim.items()}))
    return bd


def refine_clip(c):
    bd = report(c, 'start')
    bad0 = [i for i, p in enumerate(bd) if p > 0]
    # 1) the seated crotch / saddle: if most frames are bad, one offset for the whole clip first (every 3rd frame scored)
    if len(bad0) > 0.5 * c.n:
        allc = list(range(len(c.ctrl))); sub = sorted(set(list(range(0, c.n, 3)) + sorted(bad0, key=lambda i: -bd[i])[:4]))
        search(c, allc, sub, [d for d in ('dx', 'dz') if d in DOFS], 'all', rounds=RP.get('all_rounds', 8))
        bd = report(c, 'after the whole-clip move')
    # 2) control by control around the frames still bad
    for sweep in range(RP.get('sweeps', 3)):
        improved = False
        bad = [i for i in range(c.n) if bd[i] > 0]
        if not bad: break
        act = sorted(set(j for j in range(len(c.ctrl)) for i in bad if i in ctrl_frames(c, j)))
        act.sort(key=lambda j: -max(bd[i] for i in ctrl_frames(c, j)))
        for j in act:
            fr = ctrl_frames(c, j)
            if max(bd[i] for i in fr) <= 0: continue
            ds = dofs_for(c, fr, bd)
            if search(c, [j], fr, ds, 'ctrl %d (f%d) %s' % (j, c.ctrl[j], ds)): improved = True
            bd = badness(c)
        if not improved: break
    report(c, 'done')
    print('REF %s offsets %s' % (c.name, {d: [round(x, 3) for x in c.cv[d]] for d in DOFS if any(abs(x) > 1e-9 for x in c.cv[d])}))


ONLY = [x for x in os.environ.get('FIT_ONLY', '').split(',') if x]
out = {k: v for k, v in BASE.items() if k not in ('clips', 'summary')}; out['clips'] = {}; out['summary'] = {}
for a in g.j['animations']:
    name = a['name']
    if ONLY and name not in ONLY: continue
    c = Clip(name)
    refine_clip(c)
    keys = {f'{n}|{p}': [] for n, p in BONE_CH}; rows = []
    for i in range(c.n):
        r = c.pose(i)
        for n, p in BONE_CH:
            if p == 'translation': keys[f'{n}|{p}'].append([r['hipsT'].x, r['hipsT'].y, r['hipsT'].z])
            else:
                q = r['locR'][n]; keys[f'{n}|{p}'].append([q.x, q.y, q.z, q.w])
        rows.append({'bib': round(r['bib'] * 1000, 1), 'seat': None if r['seat'] is None else round(r['seat'] * 1000, 1)})
    for key, vals in keys.items():
        if key.endswith('rotation'):
            prev = vals[0]
            for v in vals:
                if sum(x * y for x, y in zip(v, prev)) < 0:
                    for j in range(4): v[j] = -v[j]
                prev = v
    if c.loop:   # close the loop exactly: the last key is the first (the solve can leave a few tenths of a degree)
        for key, vals in keys.items(): vals[-1] = list(vals[0])
    out['clips'][name] = {'times': c.times, 'keys': keys, 'prm': {**{k: list(v) for k, v in c.p.items()}},
                          'offsets': {'ctrl': c.ctrl, **{d: c.cv[d] for d in DOFS}}, 'wch': c.wch, 'wcf': c.wcf}
    if c.throw != 1.0:    # the cut bike rotation per key, for build_glb.mjs (it replaces hare's mtb_bike rotation channel)
        kb = (g.node('mtb_bike'), 'rotation'); q0 = Q(THROW['q0']); br = []
        for t in c.times:
            q_ = q0.slerp(Q(sample(*c.cd[kb], t, 'rotation')), c.throw); br.append([q_.x, q_.y, q_.z, q_.w])
        out['clips'][name]['bike_rot'] = br; out['clips'][name]['throw_k'] = c.throw
    out['summary'][name] = {'bib_max_mm': max(r['bib'] for r in rows)}
    print('REFCLIP', name, json.dumps(out['summary'][name]))
if 'layout' not in out: out['layout'] = BONE_CH
json.dump(out, open(OUT_, 'w'))
print('REF_DONE')
