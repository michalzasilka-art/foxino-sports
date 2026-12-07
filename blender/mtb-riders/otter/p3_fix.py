# p3_fix.py - Ollie (otter) pass 3: edits on top of the v150 clips (ot_anim.json), each a smooth curve over the frames:
#   swing(limb, deg)  : the limb turns about its root -> end line (hip -> ankle, shoulder -> wrist): the knee / elbow moves
#                       on a circle, the ankle / wrist stay, the foot / hand keep their world orientation.
#   hips(dx, dy, dz)  : the Hips move (in the bike's frame, m); both feet and both hands stay where they were in the bike's
#                       frame (two-bone IK, the knee / elbow stays in its own bend plane), and keep their orientation.
#   twist unwrap      : a one-frame roll flip of an arm / leg (a big turn of the bone with almost no change of its
#                       direction, left by pass 2's IK on a straight limb) spread over 8 frames as a swing ramp.
# Edits are applied to the ORIGINAL clip from their curves every time (no drift); hips first, then swings.
import sys, os, json, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import p3_lib
from p3_lib import P_, q2m, m2q, rotvec

LIMBS = {'LL': ('LeftUpLeg', 'LeftLeg', 'LeftFoot'), 'RL': ('RightUpLeg', 'RightLeg', 'RightFoot'),
         'LA': ('LeftArm', 'LeftForeArm', 'LeftHand'), 'RA': ('RightArm', 'RightForeArm', 'RightHand')}


def axang(ax, ang):
    ax = np.asarray(ax, float); ax = ax / np.linalg.norm(ax); c, s = math.cos(ang), math.sin(ang); x, y, z = ax
    return np.array([[c + x * x * (1 - c), x * y * (1 - c) - z * s, x * z * (1 - c) + y * s],
                     [y * x * (1 - c) + z * s, c + y * y * (1 - c), y * z * (1 - c) - x * s],
                     [z * x * (1 - c) - y * s, z * y * (1 - c) + x * s, c + z * z * (1 - c)]])


def minrot(a, b):
    a = a / np.linalg.norm(a); b = b / np.linalg.norm(b); v = np.cross(a, b); s = np.linalg.norm(v); c = a @ b
    if s < 1e-9: return np.eye(3)
    return axang(v, math.atan2(s, c))


def nrm3(M):
    R = M[:3, :3].copy(); return R / np.linalg.norm(R[:, 0])


class Clip:
    def __init__(self, R, anim, cn):
        self.R = R; self.cn = cn; c = anim['clips'][cn]
        self.nf = len(c['times']); assert self.nf == R.frames(cn), (cn, self.nf, R.frames(cn))
        self.bones = list(c['rot'].keys())
        self.rot0 = {b: np.array(c['rot'][b], float) for b in self.bones}; self.hip0 = np.array(c['hips_t'], float)
        self.ni = {b: R.idx[P_ + b] for b in self.bones + ['Hips']}
        self.reset()
        # curves (per frame)
        self.cur = {'hips': np.zeros((self.nf, 3)), **{k: np.zeros(self.nf) for k in LIMBS}}

    def reset(self):
        self.rot = {b: v.copy() for b, v in self.rot0.items()}; self.hip = self.hip0.copy()

    def reset_frame(self, f):
        for b in self.bones: self.rot[b][f] = self.rot0[b][f].copy()
        self.hip[f] = self.hip0[f].copy()

    def apply_frame(self, f, hips=None, swings=None):
        """frame f from the original with the curves' values there (or the ones given)"""
        self.reset_frame(f)
        self.move_hips(f, self.cur['hips'][f] if hips is None else hips)
        for l in LIMBS: self.swing(f, l, self.cur[l][f] if swings is None or l not in swings else swings[l])

    def ov(self, f):
        o = {self.ni[b]: {'rotation': self.rot[b][f]} for b in self.bones}
        o[self.ni['Hips']] = {'translation': self.hip[f]}
        return o

    def W(self, f):
        return self.R.pose(self.cn, f, self.ov(f))

    def pos(self, Wm, b): return Wm[self.R.idx[P_ + b]][:3, 3].copy()

    def rw(self, Wm, b): return nrm3(Wm[self.R.idx[P_ + b]])

    def set_rw(self, f, Wm, b, Rw):
        Pw = nrm3(Wm[self.R.parent[self.R.idx[P_ + b]]])
        q = m2q(Pw.T @ Rw)
        if q @ self.rot[b][f] < 0: q = -q
        self.rot[b][f] = q

    def bike(self, Wm):
        return nrm3(Wm[self.R.idx['mtb_bike']])

    # ---- ops on one frame (on the current state) ----
    def swing(self, f, limb, ang):
        if abs(ang) < 1e-7: return
        a, m, e = LIMBS[limb]; Wm = self.W(f)
        A = self.pos(Wm, a); E = self.pos(Wm, e); Re = self.rw(Wm, e)
        self.set_rw(f, Wm, a, axang(E - A, ang) @ self.rw(Wm, a))
        Wm = self.W(f); self.set_rw(f, Wm, e, Re)

    def out_sign(self, f, limb, ang=0.1):
        """the sign of swing that moves the knee / elbow outward (away from the body's midplane, the bike's x)"""
        a, m, e = LIMBS[limb]; Wm = self.W(f); B = self.bike(Wm)
        A = self.pos(Wm, a); E = self.pos(Wm, e); K = self.pos(Wm, m)
        other = ('Right' if a.startswith('Left') else 'Left') + a[len('Left') if a.startswith('Left') else len('Right'):]
        out = A - self.pos(Wm, other); out = B[:, 0] * np.sign(out @ B[:, 0])
        v = np.cross((E - A) / np.linalg.norm(E - A), K - A)
        return 1.0 if v @ out >= 0 else -1.0

    def ik(self, f, limb, T, P, Re):
        a, m, e = LIMBS[limb]; Wm = self.W(f)
        A = self.pos(Wm, a); K = self.pos(Wm, m); E = self.pos(Wm, e)
        l1 = np.linalg.norm(K - A); l2 = np.linalg.norm(E - K)
        d = np.linalg.norm(T - A); d = min(max(d, abs(l1 - l2) + 1e-5), l1 + l2 - 1e-6); u = (T - A) / np.linalg.norm(T - A)
        al = (l1 * l1 - l2 * l2 + d * d) / (2 * d); h = math.sqrt(max(0.0, l1 * l1 - al * al))
        p = P - A; p = p - (p @ u) * u; pn = np.linalg.norm(p)
        if pn < 1e-6: p = K - A; p = p - (p @ u) * u; pn = np.linalg.norm(p)
        K2 = A + al * u + h * p / pn
        self.set_rw(f, Wm, a, minrot(K - A, K2 - A) @ self.rw(Wm, a))
        Wm = self.W(f); K_ = self.pos(Wm, m); E_ = self.pos(Wm, e)
        self.set_rw(f, Wm, m, minrot(E_ - K_, A + u * d - K_) @ self.rw(Wm, m))
        Wm = self.W(f); self.set_rw(f, Wm, e, Re)

    def move_hips(self, f, d_bike, pins=('LL', 'RL', 'LA', 'RA')):
        if np.linalg.norm(d_bike) < 1e-7: return
        Wm = self.W(f); B = self.bike(Wm)
        keep = {l: (self.pos(Wm, LIMBS[l][2]), self.pos(Wm, LIMBS[l][1]), self.rw(Wm, LIMBS[l][2])) for l in pins}
        Pw = Wm[self.R.parent[self.ni['Hips']]]; S = Pw[:3, :3]
        self.hip[f] = self.hip[f] + np.linalg.solve(S, B @ np.asarray(d_bike, float))
        Wm2 = self.W(f); dw = self.pos(Wm2, 'Hips') - self.pos(Wm, 'Hips')
        for l, (T, K, Re) in keep.items():
            self.ik(f, l, T, K + dw * 0.5, Re)

    # ---- apply all curves to the original ----
    def apply(self):
        for f in range(self.nf): self.apply_frame(f)

    def export(self, anim):
        c = anim['clips'][self.cn]
        for b in self.bones:
            v = self.rot[b].copy()
            for i in range(1, len(v)):
                if v[i] @ v[i - 1] < 0: v[i] = -v[i]
            c['rot'][b] = [[float(x) for x in q] for q in v]
        c['hips_t'] = [[float(x) for x in h] for h in self.hip]

    # ---- turn of a bone in the bike frame between frames ----
    def turn(self, b, f0, f1):
        W0 = self.W(f0); W1 = self.W(f1)
        Q0 = self.bike(W0).T @ self.rw(W0, b); Q1 = self.bike(W1).T @ self.rw(W1, b)
        return math.degrees(np.linalg.norm(rotvec(Q1 @ Q0.T)))


def smooth_env(x, W=7, cyc=False, blur=1.2):
    """a smooth envelope over x: every frame's value held by a cosine bump of half-width W (frames), positive and negative
    parts separately (so the curve always covers the value asked for there), then a small Gaussian blur"""
    n = len(x); out = np.zeros(n)
    m = n - 1 if cyc else n
    for sgn in (1, -1):
        xs = np.maximum(sgn * np.asarray(x, float), 0); env = np.zeros(n)
        for g in np.nonzero(xs > 1e-9)[0]:
            for f in range(n):
                d = abs(f - g)
                if cyc: d = min(d, m - d)
                if d < W: env[f] = max(env[f], xs[g] * 0.5 * (1 + math.cos(math.pi * d / W)))
        out += sgn * env
    if blur > 0:
        k = np.exp(-0.5 * (np.arange(-4, 5) / blur) ** 2); k /= k.sum(); y = np.zeros(n)
        for f in range(n):
            s = 0.0
            for j, w in zip(range(-4, 5), k):
                g = f + j
                g = (g % m) if cyc else min(max(g, 0), n - 1)
                s += w * out[g]
            y[f] = s
        # never below the asked value after the blur (scale up where needed)
        for f in range(n):
            if abs(out[f]) > 1e-9 and abs(y[f]) < abs(out[f]): y[f] = out[f]
        out = y
    if cyc: out[-1] = out[0]
    return out


def gsmooth(x, sigma, cyc=False):
    x = np.asarray(x, float); n = len(x); m = n - 1 if cyc else n
    if sigma <= 0: return x.copy()
    r = int(math.ceil(3 * sigma)); k = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma) ** 2); k /= k.sum()
    y = np.zeros_like(x)
    for f in range(n):
        for j, w in zip(range(-r, r + 1), k):
            g = f + j; g = (g % m) if cyc else min(max(g, 0), n - 1); y[f] += w * x[g]
    if cyc: y[-1] = y[0]
    return y


def taper(x, active, W=6, cyc=False):
    """x held on the active frames; off them it falls to 0 over W frames with a cosine from the nearest active value"""
    x = np.asarray(x, float); n = len(x); m = n - 1 if cyc else n; y = np.zeros_like(x)
    act = [f for f in range(n) if active[f]]
    if not act: return y
    for f in range(n):
        if active[f]: y[f] = x[f]; continue
        best = None
        for g in act:
            d = abs(f - g)
            if cyc: d = min(d, m - d)
            if best is None or d < best[0]: best = (d, g)
        d, g = best
        if d < W: y[f] = x[g] * 0.5 * (1 + math.cos(math.pi * d / W))
    if cyc: y[-1] = y[0]
    return y


def qsmooth(Q, sigma, cyc=False):
    """Gaussian smoothing of a quaternion curve (n,4): neighbours sign-aligned to the centre, weighted sum, normalized"""
    Q = np.asarray(Q, float); n = len(Q); m = n - 1 if cyc else n
    if sigma <= 0: return Q.copy()
    r = int(math.ceil(3 * sigma)); k = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma) ** 2); k /= k.sum()
    out = np.zeros_like(Q)
    for f in range(n):
        acc = np.zeros(4)
        for j, w in zip(range(-r, r + 1), k):
            g = f + j; g = (g % m) if cyc else min(max(g, 0), n - 1)
            q = Q[g] if Q[g] @ Q[f] >= 0 else -Q[g]; acc += w * q
        out[f] = acc / np.linalg.norm(acc)
    if cyc: out[-1] = out[0]
    return out


def smooth_local(clip, bones, sigma, weight, cyc=False):
    """the local rotation curves of bones Gaussian-smoothed and blended in by weight (per frame, 0..1)"""
    for b in bones:
        S = qsmooth(clip.rot[b], sigma, cyc)
        for f in range(clip.nf):
            w = float(weight[f])
            if w <= 0: continue
            q = S[f] if S[f] @ clip.rot[b][f] >= 0 else -S[f]
            v = (1 - w) * clip.rot[b][f] + w * q; clip.rot[b][f] = v / np.linalg.norm(v)


def close_loop(clip, K=10):
    """a looping clip whose last frame drifted from its first: the difference spread over the last K frames (smoothstep)"""
    n = clip.nf; out = {}
    for b in clip.bones:
        q0 = clip.rot[b][0]; q1 = clip.rot[b][-1]
        D = q2m(q0) @ q2m(q1).T                      # local: q0 = D q1
        rv = rotvec(D); out[b] = round(math.degrees(np.linalg.norm(rv)), 2)
        for f in range(n - 1 - K, n):
            s = (f - (n - 1 - K)) / K; w = s * s * (3 - 2 * s)
            Dw = axang(rv, np.linalg.norm(rv) * w) if np.linalg.norm(rv) > 1e-9 else np.eye(3)
            q = m2q(Dw @ q2m(clip.rot[b][f]))
            clip.rot[b][f] = q if q @ clip.rot[b][f] >= 0 else -q
        clip.rot[b][-1] = clip.rot[b][0].copy()
    dh = clip.hip[0] - clip.hip[-1]; out['hips_mm'] = round(float(np.linalg.norm(dh)) * 1000, 2)
    for f in range(n - 1 - K, n):
        s = (f - (n - 1 - K)) / K; clip.hip[f] = clip.hip[f] + dh * (s * s * (3 - 2 * s))
    clip.hip[-1] = clip.hip[0].copy()
    return out
