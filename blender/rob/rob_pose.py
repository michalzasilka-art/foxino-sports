"""Rob's moves: key poses -> joint turns, 30 a second. Plain sums, no Blender window.

A clip is a list of keys; every channel has its own keys and runs smoothly between them (no overshoot, flat at the turning points):
  hips (x, y, z)            place of the hip joint; standing straight = (0, .675, 0)
  turn (yaw, pitch, roll)   of the hips, degrees. pitch + = leans forward, roll + = to HIS right, yaw + = turns to HIS left
  back (yaw, pitch, roll)   what the back adds, half in the waist, half in the chest
  head (yaw, pitch, roll)   of the head, seen from OUTSIDE (not from the chest)
  LH / RH  (space, wrist, fingers, palm)   where the wrist is, where the fingers point, where the palm looks
  LE / RE  pushes the elbow that way (chest's frame); (0, 0, 0) = it finds its own way: back and down, a little out
  LF / RF  (space, foot flat on the ground x, y, z, (yaw, pitch, roll))   pitch + = up on the toes, - = on the heel
  LK / RK  where the knee points (hips' frame)
  LG / RG  (fingers, finger tips, thumb) bent, degrees
  LS / RS  extra shoulder: (up, forward) degrees
  droop    the antenna hangs forward, degrees
space: 'w' = stays in the world, 'b' = moves with the chest (hands) or the hips (feet), 'h' = put on his head (hands); numbers as in the rest pose.
A foot with "a" as fourth value: the place is the ankle's, not the sole's.
L values are for x > 0 (his left); R values are written with their real sign too."""
import math

import numpy as np

from rob_geo import rx, ry, rz
from rob_model import AT, BONES, RK_AT, RK_R, SWEET, build

FPS = 30
D = math.pi / 180
MX = np.diag([-1.0, 1, 1])
L1, L2 = .285, .275                                               # upper arm, forearm
G1, G2 = .25, .25                                                 # thigh, shin
MAXEXT = .20                                                      # how far the hand can shoot out of the forearm
EUL = lambda e: ry(e[0] * D) @ rx(e[1] * D) @ rz(e[2] * D)
unit = lambda v: np.asarray(v, float) / max(1e-9, np.linalg.norm(v))

BASE = dict(hips=(0, .675, 0), turn=(0, 0, 0), back=(0, 0, 0), head=(0, 0, 0),
            LH=("b", (.44, .58, .05), (.12, -1, .12), (-.8, 0, .6)), RH=("b", (-.44, .58, .05), (-.12, -1, .12), (.8, 0, .6)),
            LE=(0, 0, 0), RE=(0, 0, 0), LF=("w", (.145, 0, 0), (8, 0, 0)), RF=("w", (-.145, 0, 0), (-8, 0, 0)),
            LK=(.12, 0, 1), RK=(-.12, 0, 1), LG=(18, 22, 12), RG=(18, 22, 12), LS=(0, 0), RS=(0, 0), droop=0)


def quat(m):
    t = np.trace(m)
    if t > 0:
        s = math.sqrt(t + 1) * 2
        return np.array([(m[2, 1] - m[1, 2]) / s, (m[0, 2] - m[2, 0]) / s, (m[1, 0] - m[0, 1]) / s, .25 * s])
    i = int(np.argmax(np.diag(m)))
    j, k = (i + 1) % 3, (i + 2) % 3
    s = math.sqrt(max(1e-12, m[i, i] - m[j, j] - m[k, k] + 1)) * 2
    q = np.zeros(4)
    q[i], q[j], q[k], q[3] = .25 * s, (m[j, i] + m[i, j]) / s, (m[k, i] + m[i, k]) / s, (m[k, j] - m[j, k]) / s
    return q


def rot_to(a, b, k=1.0):
    """the turn that brings direction a to b (only the part k of it)"""
    a, b = unit(a), unit(b)
    ax = np.cross(a, b)
    s = np.linalg.norm(ax)
    if s < 1e-8:
        return np.eye(3)
    return axis_turn(ax / s, math.atan2(s, a @ b) * k)


def axis_turn(u, a):
    c, s = math.cos(a), math.sin(a)
    K = np.array([[0, -u[2], u[1]], [u[2], 0, -u[0]], [-u[1], u[0], 0]])
    return np.eye(3) + s * K + (1 - c) * K @ K


def part_turn(m, k, most=None):
    a = math.acos(np.clip((np.trace(m) - 1) / 2, -1, 1))
    if a < 1e-6:
        return np.eye(3)
    u = np.array([m[2, 1] - m[1, 2], m[0, 2] - m[2, 0], m[1, 0] - m[0, 1]])
    if np.linalg.norm(u) < 1e-6:
        return np.eye(3)
    return axis_turn(unit(u), min(a, most) * k if most else a * k)


def frame6(v):
    """6 numbers -> a turn: v[:3] = where +z looks, v[3:] = where -y points"""
    y = -unit(v[3:])
    z = np.asarray(v[:3], float)
    z = z - y * (z @ y)
    if np.linalg.norm(z) < 1e-4:
        z = np.cross(y, (1, 0, 0))
    z = unit(z)
    return np.stack([np.cross(y, z), y, z], axis=1)


class Track:
    """smooth numbers through keys: monotone cubic, so nothing swings past a key"""

    def __init__(self, keys, loop=None):
        keys = sorted(keys, key=lambda q: q[0])
        T, V = np.array([q[0] for q in keys], float), np.array([np.atleast_1d(q[1]) for q in keys], float)
        if loop and len(T) > 1:
            m = [i for i in range(len(T)) if T[i] < loop - 1e-6]
            T, V = T[m], V[m]
            T = np.concatenate([T - loop, T, T + loop])
            V = np.concatenate([V, V, V])
        self.T, self.V = T, V
        n = len(T)
        if n > 1:
            h = np.diff(T)[:, None]
            d = np.diff(V, axis=0) / h
            M = np.zeros_like(V)
            for i in range(1, n - 1):
                same = d[i - 1] * d[i] > 0
                w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
                with np.errstate(divide="ignore", invalid="ignore"):
                    m_ = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])
                M[i] = np.where(same, m_, 0)
            self.M = M

    def __call__(self, t):
        T, V = self.T, self.V
        if len(T) == 1 or t <= T[0]:
            return V[0]
        if t >= T[-1]:
            return V[-1]
        i = int(np.searchsorted(T, t, side="right")) - 1
        h = T[i + 1] - T[i]
        s = (t - T[i]) / h
        return V[i] * (1 + 2 * s) * (1 - s) ** 2 + self.M[i] * h * s * (1 - s) ** 2 + V[i + 1] * s * s * (3 - 2 * s) + self.M[i + 1] * h * s * s * (s - 1)


def steps(K, loop):
    """hand turns: a big turn gets steps on the shortest way round, else the blend of the numbers snaps over in one frame"""
    K = sorted(K, key=lambda q: q[0])
    if loop:
        K = K + [(K[0][0] + loop, K[0][1])]
    out = []
    for (t0, q0), (t1, q1) in zip(K, K[1:]):
        out.append((t0, q0))
        d = q0.T @ q1
        n = int(math.acos(np.clip((np.trace(d) - 1) / 2, -1, 1)) / (32 * D))
        for i in range(1, n + 1):
            s = i / (n + 1)
            out.append((t0 + (t1 - t0) * s, q0 @ part_turn(d, .5 * s + .5 * s * s * (3 - 2 * s))))
    return out + ([] if loop else [K[-1]])


class Clip:
    def __init__(self, name, length, keys, loop=False, ground=(), ext=False, marks=None, face="focus", start=None, swing=1.0, lag=None, note="", arc=False):
        """arc: the hands swing on an arc round the shoulder and not straight past it"""
        self.arc = arc
        """keys: [(t, {channel: value})]; ground: [(t0, t1)] = the lowest point of his body rests on the floor then"""
        self.name, self.length, self.loop, self.ground, self.ext, self.marks, self.face, self.swing, self.note = name, length, loop, ground, ext, marks or {}, face, swing, note
        ch = {c: [] for c in BASE}
        first = {**BASE, **(start or {})}
        for t, k in keys:
            for c, v in k.items():
                ch[c].append((t, v))
        for c in ch:
            if not ch[c] or (ch[c][0][0] > 0 and not loop):
                ch[c].insert(0, (0.0, first[c]))
        self.ch, self.lag = ch, lag or {}

    def mirrored(self, name):
        sw = {"L": "R", "R": "L"}
        flip = lambda v: tuple(-x if i == 0 else x for i, x in enumerate(v))
        fe = lambda e: (-e[0], e[1], -e[2])
        out = {}
        for c, K in self.ch.items():
            o = sw[c[0]] + c[1] if c[0] in "LR" and len(c) == 2 else c
            q = []
            for t, v in K:
                if c == "hips":
                    v = flip(v)
                elif c in ("turn", "back", "head"):
                    v = fe(v)
                elif c[0] in "LR" and c[1] == "H":
                    v = (v[0], flip(v[1]), flip(v[2]), flip(v[3]))
                elif c == "droop":
                    pass
                elif c[1] == "F":
                    v = (v[0], flip(v[1]), fe(v[2]), *v[3:])
                elif c[1] in "EK":
                    v = flip(v)
                q.append((t, v))
            out[o] = q
        n = object.__new__(Clip)
        n.__dict__.update(self.__dict__)
        n.name, n.ch = name, out
        n.marks = dict(self.marks)
        if "hand" in n.marks:
            n.marks["hand"] = {"L": "R", "R": "L", "LR": "LR"}[n.marks["hand"]]
        return n


# ------------------------------------------------------------------ one frame
def two_bone(S, W, l1, l2, pole, knee, ext):
    """-> turns of the two bones, how far the end was pulled out, how far it missed"""
    d = W - S
    n = np.linalg.norm(d)
    u = d / max(n, 1e-9)
    e = 0.0
    full = l1 + l2 - .0015
    if n > full:
        e = n - full
        n = full
    n = max(n, abs(l1 - l2) + .10)
    p = np.asarray(pole, float) - u * (np.asarray(pole, float) @ u)
    p = unit(p) if np.linalg.norm(p) > 1e-4 else unit(np.cross(u, (1, 0, 0)))
    c = (l1 * l1 + n * n - l2 * l2) / (2 * l1 * n)
    c = min(1.0, max(-1.0, c))
    a = u * c + p * math.sqrt(max(0.0, 1 - c * c))                # first bone
    b = unit(S + u * n - (S + a * l1))
    x = np.cross(a, p) if not knee else np.cross(p, a)
    x = unit(x)
    f = lambda q: np.stack([x, -q, np.cross(x, -q)], axis=1)
    return f(a), f(b), e


def ball_pivot(e, m):
    """on his toes he turns about the ball of the foot, on the heel about the heel"""
    p = np.array([0, -.125 + .004, .165 + .035 * min(1.0, max(0.0, e[1] - 20) / 40)]) if e[1] > 0 else np.array([0, -.125, -.095])
    return p - m @ p


def above(p, q, bones):
    """the end of an arm or a leg, lifted so far that nothing of it is in the floor"""
    y = min(float(((points()[b] + AT[b] - AT[bones[0]]) @ q[1]).min()) for b in bones)
    return p + (0, max(0.0, .002 - y - p[1]), 0)


class Body:
    """turns a clip into frames"""

    def __init__(self, clip):
        self.c = clip
        lp = clip.length if clip.loop else None
        C = clip.ch
        self.T = {c: Track(C[c], lp) for c in ("hips", "turn", "back", "head", "LE", "RE", "LK", "RK", "LG", "RG", "LS", "RS", "droop")}
        for c in ("LH", "RH", "LF", "RF"):
            a, b, w, ra, rb = [], [], [], [], []
            for t, v in C[c]:
                hp, hr, sp, ch = self.trunk(t)
                R, P, o = (ch, self.chest_at(hp, hr, sp), AT["Chest"]) if c[1] == "H" else (hr, hp, AT["Hips"])
                p = np.array(v[1], float)
                if c[1] == "H":
                    f = np.concatenate([unit(v[3]), unit(v[2])])
                    q = frame6(f)
                else:
                    q = EUL(v[2])
                    if len(v) < 4:
                        p = p + (0, .125, 0) + ball_pivot(v[2], q)
                if v[0] == "h":
                    hw = EUL(self.T["head"](t))
                    hw = R @ part_turn(R.T @ hw, 1.0, 80 * D)
                    H = P + R @ (AT["Head"] - AT["Chest"])
                    p, q = R.T @ (hw @ (p - AT["Head"]) + H - P) + o, R.T @ hw @ q
                if v[0] == "w":
                    pw, qw = p, q
                    pb, qb = R.T @ (p - P) + o, R.T @ q
                else:
                    pb, qb = p, q
                    pw, qw = R @ (p - o) + P, R @ q
                six = lambda q: np.concatenate([q[:, 2], -q[:, 1]])
                a.append((t, np.concatenate([pw, six(qw)])))
                b.append((t, np.concatenate([pb, six(qb)])))
                w.append((t, 1.0 if v[0] == "w" else 0.0))
                ra.append((t, qw))
                rb.append((t, qb))
            if c[1] == "H":
                six = lambda q: np.concatenate([q[:, 2], -q[:, 1]])
                pa, pb_, ta, tb = Track([(t, v[:3]) for t, v in a], lp), Track([(t, v[:3]) for t, v in b], lp), *(Track([(t, six(q)) for t, q in steps(r, lp)], lp) for r in (ra, rb))
                if clip.arc:
                    self.T[c + "r"] = Track([(t, np.linalg.norm(v[:3] - AT["Arm" + c[0]])) for t, v in b], lp)
                self.T[c] = (lambda t, x=pa, y=ta: np.concatenate([x(t), y(t)]), lambda t, x=pb_, y=tb: np.concatenate([x(t), y(t)]), Track(w, lp))
            else:
                self.T[c] = (Track(a, lp), Track(b, lp), Track(w, lp))
        self.elbow = {}
        n = max(2, int(round(clip.length * 60)))
        P = [self.poles(i / 60) for i in range(n + 1)]
        g = np.exp(-.5 * (np.arange(-9, 10) / 2.9) ** 2)
        for s in "LR":                                            # which way the elbow looks, smoothed: it never jumps over
            v = np.array([p[s] for p in P])
            ix = (np.arange(n + 1)[:, None] + np.arange(-9, 10)[None])
            ix = ix % n if lp else np.clip(ix, 0, n)
            self.elbow[s] = np.einsum("ijk,j->ik", v[ix], g / g.sum())

    def chest_at(self, hp, hr, sp):
        return hp + hr @ (AT["Spine"] - AT["Hips"]) + sp @ (AT["Chest"] - AT["Spine"])

    def trunk(self, t):
        lag = self.c.lag
        hp, hr = self.T["hips"](t).copy(), EUL(self.T["turn"](t))
        b = self.T["back"](t - lag.get("back", 0)) / 2
        sp = hr @ EUL(b)
        return hp, hr, sp, sp @ EUL(b)

    def limb(self, c, t, R, P, o):
        a, b, w = (q(t) for q in self.T[c])
        k = float(w[0])
        A = a if k > .999 else None
        if k < .999:
            pb, qb = R @ (b[:3] - o) + P, np.concatenate([R @ b[3:6], R @ b[6:]])
            B = np.concatenate([pb, qb])
            A = B if k < .001 else A if A is not None else a * k + B * (1 - k)
            if c + "r" in self.T:
                S = R @ (AT["Arm" + c[0]] - o) + P
                d = A[:3] - S
                r = np.linalg.norm(d)
                f = min(float(self.T[c + "r"](t)[0]) / max(r, .05), 2.5)
                if f > 1:
                    A = np.concatenate([S + d * (1 + (f - 1) * (1 - k)), A[3:]])
        return A[:3], frame6(A[3:])

    def arm(self, s, t, p, ch, Pc):
        """shoulder of this frame: turn of the shoulder piece, middle of the shoulder, wanted way of the elbow (across the arm)"""
        M = np.eye(3) if s == "L" else MX
        Sh = Pc + ch @ (AT["Shoulder" + s] - AT["Chest"])
        j0 = AT["Arm" + s] - AT["Shoulder" + s]
        u = unit(M @ ch.T @ (p - (Sh + ch @ j0)))
        xs = self.T[s + "S"](t)
        up = 24 * D * max(0.0, u[1]) ** 1.2 * (1 if u[1] > 0 else 0) - 5 * D * max(0.0, -u[1]) + xs[0] * D
        fw = 13 * D * u[2] + xs[1] * D
        RS = ch @ M @ ry(-fw) @ rz(up) @ M
        S = Sh + RS @ j0
        z = max(0.0, u[2])
        v = max(0.0, u[1]) ** 2                                    # (an arm that goes up has its elbow outside and a little in front)
        pole = np.array([.35 + 1.0 * v, -.55 - .4 * z, -.8 * (1 - z) + 1.15 * v]) + M @ self.T[s + "E"](t)
        w = unit(M @ ch.T @ (p - S))
        return M, RS, S, pole - w * (pole @ w)

    def poles(self, t):
        hp, hr, sp, ch = self.trunk(t)
        Pc = self.chest_at(hp, hr, sp)
        return {s: self.arm(s, t, self.limb(s + "H", t, ch, Pc, AT["Chest"])[0], ch, Pc)[3] for s in "LR"}

    def frame(self, t, dy=0.0):
        hp, hr, sp, ch = self.trunk(t)
        hp = hp + (0, dy, 0)
        W, off, miss = {"Root": np.eye(3), "Hips": hr, "Spine": sp, "Chest": ch}, {}, {}
        Pc = self.chest_at(hp, hr, sp)
        hw = EUL(self.T["head"](t - self.c.lag.get("head", 0)))
        rel = part_turn(ch.T @ hw, 1.0, 80 * D)
        W["Neck"] = ch @ part_turn(rel, .4)
        W["Head"] = ch @ rel
        for s in "LR":
            M = np.eye(3) if s == "L" else MX
            # arm
            p, q = self.limb(s + "H", t, ch, Pc, AT["Chest"])
            if dy and self.T[s + "H"][2](t)[0] < .5:
                pass                                              # (hands in the body's space moved with Pc already)
            p = above(p, q, ("Hand" + s, "Fingers" + s, "Tips" + s))
            _, RS, S, _ = self.arm(s, t, p, ch, Pc)
            x = min(max(t, 0.0) * 60, len(self.elbow[s]) - 1.001)
            i = int(x)
            pole = self.elbow[s][i] * (1 - x + i) + self.elbow[s][i + 1] * (x - i)
            A, F, e = two_bone(M @ ch.T @ (S - Pc), M @ ch.T @ (p - Pc), L1, L2, pole, False, self.c.ext)
            W["Shoulder" + s], W["Arm" + s], W["Fore" + s] = RS, ch @ M @ A @ M, ch @ M @ F @ M
            W["Wrist" + s] = W["Fore" + s]
            a = math.acos(np.clip(W["Fore" + s][:, 1] @ q[:, 1], -1, 1))      # (a wrist bends 62 degrees at most)
            if a > 62 * D:
                q = rot_to(q[:, 1], W["Fore" + s][:, 1], 1 - 62 * D / a) @ q
            W["Hand" + s] = q
            if e > 0:
                g = min(e, MAXEXT) if self.c.ext else 0.0
                off[s] = g
                miss["hand" + s] = max(miss.get("hand" + s, 0), e - g)
            g = self.T[s + "G"](t)
            f1 = q @ rx(-g[0] * D)
            W["Fingers" + s], W["Tips" + s] = f1, f1 @ rx(-g[1] * D)
            W["Thumb" + s] = q @ M @ ry(-g[2] * D) @ rz(-g[2] * .45 * D) @ M
            # leg
            p, q = self.limb(s + "F", t, hr, hp, AT["Hips"])
            p = above(p, q, ("Foot" + s,))
            H = hp + hr @ (AT["Thigh" + s] - AT["Hips"])
            A, F, e = two_bone(M @ hr.T @ (H - hp), M @ hr.T @ (p - hp), G1, G2, M @ self.T[s + "K"](t), True, False)
            W["Thigh" + s], W["Shin" + s], W["Foot" + s] = hr @ M @ A @ M, hr @ M @ F @ M, q
            if e > 0:
                miss["foot" + s] = e
        W["Antenna1"] = W["Antenna2"] = W["Head"]
        return hp, W, off, miss


def places(hp, W, off):
    """where every joint is"""
    P = {"Root": np.zeros(3), "Hips": hp}
    for b, (p, _) in BONES.items():
        if b in P:
            continue
        d = AT[b] - AT[p]
        if b[:5] == "Wrist":
            d = d + (0, -off.get(b[-1], 0.0), 0)
        P[b] = P[p] + W[p] @ d
    return P


_pts = None
LIMBS = tuple(b + s for s in "LR" for b in ("Fore", "Wrist", "Hand", "Fingers", "Tips", "Thumb", "Shin", "Foot"))   # (these find the floor themselves)


def points():
    """points of the middle version of him, by bone, for the floor and the touching checks"""
    global _pts
    if _pts is None:
        O = build(1)["Body"]
        used, _pts = {}, {}
        for f, a in zip(O.F, O.A):
            used.setdefault(a["bone"], set()).update(f)
        for b, s in used.items():
            _pts[b] = np.array([O.V[i] for i in s]) - AT[b]
    return _pts


def lowest(W, P, skip=()):
    return min(float((q @ W[b].T)[:, 1].min() + P[b][1]) for b, q in points().items() if b not in skip)


def solve(clip):
    """-> dict(times, hips (n, 3), W {bone: (n, 3, 3)}, P {bone: (n, 3)}, off, notes)"""
    B = Body(clip)
    n = int(round(clip.length * FPS)) + 1
    ts = [i / FPS for i in range(n)]
    lift = np.zeros(n)
    if clip.ground:
        for i, t in enumerate(ts):
            k = max((min(1.0, (t - a) / .07 + 1 if t < a else 1.0, (b - t) / .10 + 1 if t > b else 1.0) for a, b in clip.ground), default=0)
            if k > 0:
                hp, W, off, _ = B.frame(t)
                dy = 0.0
                for _ in range(3):                                # (feet and hands that stand in the world do not move along: look again)
                    hp, W, off, _m = B.frame(t, dy)
                    dy -= lowest(W, places(hp, W, off), LIMBS)
                lift[i] = dy * max(0.0, k)
        for _ in range(2):                                        # (calm: no trembling from one corner to the next)
            lift[1:-1] = lift[1:-1] * .5 + (lift[:-2] + lift[2:]) * .25
    R = dict(t=ts, hips=[], W={b: [] for b in BONES}, P={b: [] for b in BONES}, off=[], miss={}, low=[])
    for i, t in enumerate(ts):
        hp, W, off, miss = B.frame(t, lift[i])
        P = places(hp, W, off)
        R["hips"].append(hp)
        for b in BONES:
            R["W"][b].append(W[b])
            R["P"][b].append(P[b])
        R["off"].append(off)
        for k, v in miss.items():
            if v > R["miss"].get(k, (0, 0))[0]:
                R["miss"][k] = (round(v, 3), round(t, 2))
        R["low"].append(lowest(W, P))
        if R["low"][-1] <= min(R["low"]):
            R["lowbone"] = min(points(), key=lambda b: float((points()[b] @ W[b].T)[:, 1].min() + P[b][1]))
    antenna(clip, R)
    return R


def antenna(clip, R):
    """the heart on its wire comes late and swings: a weight on a soft spring, worked out in small steps"""
    n = len(R["t"])
    A0, tip = AT["Antenna1"] - AT["Head"], np.array([0, 1.893, -.01]) - AT["Antenna1"]
    base = np.array([P + W @ A0 for P, W in zip(R["P"]["Head"], R["W"]["Head"])])
    want = np.array([b + W @ tip for b, W in zip(base, R["W"]["Head"])])
    m = n - 1
    cyc = 4 if clip.loop else 1
    at = lambda A, i, f: A[i % m if clip.loop else min(i, m)] * (1 - f) + A[(i + 1) % m if clip.loop else min(i + 1, m)] * f
    p, v = want[0].copy(), np.zeros(3)
    k, c, sub = (2 * math.pi * 2.7) ** 2, 2 * .20 * 2 * math.pi * 2.7, 8
    out, prev = [None] * n, want[0]
    h = 1 / FPS / sub
    for i in range(m * cyc + 1):
        if i >= m * (cyc - 1):
            out[i - m * (cyc - 1)] = p.copy()
        for s in range(sub):
            w = at(want, i, (s + 1) / sub)
            vw = (w - prev) / h
            if np.linalg.norm(vw) > 12:
                vw = vw * 0
            prev = w
            v += (k * (w - p) - c * (v - vw) * .9 - c * v * .1 + np.array([0, -1.2, 0])) * h
            p += v * h
            d = p - w
            q = np.linalg.norm(d)
            if q > .16:                                           # (never bends further than about 50 degrees)
                p = w + d / q * .16
                v = v * .7 + vw * .3
    dr = Track(clip.ch["droop"], clip.length if clip.loop else None)
    for i in range(n):
        H = R["W"]["Head"][i]
        a = H.T @ (out[i] - base[i])
        T = rot_to((0, 1, 0), a, 1.0)
        T = part_turn(T, clip.swing, 1.0) @ rx(float(dr(R["t"][i])[0]) * D)
        R["W"]["Antenna1"][i] = H @ part_turn(T, .55)
        R["W"]["Antenna2"][i] = H @ part_turn(T, 1.25)
        b = base[i]
        R["P"]["Antenna1"][i] = b
        R["P"]["Antenna2"][i] = b + R["W"]["Antenna1"][i] @ (AT["Antenna2"] - AT["Antenna1"])


# ------------------------------------------------------------------ checks, output
def inside_head(p):
    q = np.abs((p - (0, 1.475, 0)) / (.262, .206, .238))
    return 1 - (q ** 2.3).sum(axis=1) ** (1 / 2.3)


def inside_torso(p):
    y = [.785, .85, .91, .985, 1.05, 1.11, 1.16, 1.2, 1.24]
    r = [.19, .276, .311, .336, .344, .338, .314, .27, .21]
    s = np.interp(p[:, 1], y, r, left=0, right=0)
    q = np.hypot(p[:, 0], p[:, 2] / .83)
    return np.where(s > 0, (s - q) / .344, -1)


def touching(R):
    """how deep forearms, hands, thighs, shins go into head and chest (metres) and when"""
    out = {}
    pts = points()
    for i, t in enumerate(R["t"]):
        for b in ("ForeL", "ForeR", "HandL", "HandR", "FingersL", "FingersR", "TipsL", "TipsR", "ThighL", "ThighR", "ShinL", "ShinR", "FootL", "FootR"):
            w = pts[b] @ R["W"][b][i].T + R["P"][b][i]
            for part, f, k in (("Head", inside_head, .22), ("Chest", inside_torso, .30)):
                q = (w - R["P"][part][i]) @ R["W"][part][i] + AT[part]
                d = float(f(q).max()) * k
                if d > .012 and d > out.get((b, part), (0, 0))[0]:
                    out[(b, part)] = (round(d, 3), round(t, 2))
    return out


def palm(R, s, t):
    """the middle of the palm at time t"""
    i = min(len(R["t"]) - 1, int(round(t * FPS)))
    return R["P"]["Hand" + s][i] + R["W"]["Hand" + s][i] @ np.array([0, -.125, .055])


def racket_at(R, i, y=SWEET, x=0.0):
    """a point of the racket: y along it from the grip, x across"""
    return R["P"]["HandR"][i] + R["W"]["HandR"][i] @ (RK_AT + RK_R @ np.array([x, y, 0]))


def racket_check(R):
    """how deep the racket goes into head, chest and floor"""
    P = [(0, -.09), (0, .1), (0, .22)] + [(math.sin(a) * .13, .367 + math.cos(a) * .16) for a in (math.pi * k / 5 for k in range(10))]
    out = {}
    for i, t in enumerate(R["t"]):
        w = np.array([racket_at(R, i, y, x) for x, y in P])
        for part, f, k in (("Head", inside_head, .22), ("Chest", inside_torso, .30)):
            d = float(f((w - R["P"][part][i]) @ R["W"][part][i] + AT[part]).max()) * k + .012
            if d > .012 and d > out.get(part, (0, 0))[0]:
                out[part] = (round(d, 3), round(t, 2))
        d = .016 - float(w[:, 1].min())
        if d > .01 and d > out.get("floor", (0, 0))[0]:
            out["floor"] = (round(d, 3), round(t, 2))
    return out


def turns(R):
    """turns seen from the parent bone, as smooth quaternions"""
    Q = {}
    for b, (p, _) in BONES.items():
        L = []
        for i in range(len(R["t"])):
            m = R["W"][b][i] if p is None else R["W"][p][i].T @ R["W"][b][i]
            q = quat(m)
            if L and L[-1] @ q < 0:
                q = -q
            L.append(q / np.linalg.norm(q))
        Q[b] = np.array(L, np.float32)
    return Q


DONE = {}


def solved(clip):
    if clip.name not in DONE:
        R = solve(clip)
        if clip.loop:                                             # (the last frame is the first one)
            for b in BONES:
                R["W"][b][-1] = R["W"][b][0]
                R["P"][b][-1] = R["P"][b][0]
            R["hips"][-1], R["off"][-1] = R["hips"][0], R["off"][0]
        DONE[clip.name] = R
    return DONE[clip.name]


def rest_pose(clips):
    R = solved(clips[0])
    Q = turns(R)
    return {b: (Q[b][0], R["hips"][0] if b == "Hips" else AT[b] - (AT[BONES[b][0]] if BONES[b][0] else 0)) for b in BONES}


def write_clips(B, clips, IDX):
    info = {}
    for c in clips:
        R = solved(c)
        Q = turns(R)
        T = B.acc(np.array(R["t"], np.float32), "SCALAR", mm=True)
        an = dict(name=c.name, channels=[], samplers=[])

        def put(b, path, val, kind):
            an["samplers"].append(dict(input=T, output=B.acc(np.asarray(val, np.float32), kind), interpolation="LINEAR"))
            an["channels"].append(dict(sampler=len(an["samplers"]) - 1, target=dict(node=IDX[b], path=path)))
        for b in BONES:
            if b != "Root":
                put(b, "rotation", Q[b], "VEC4")
        put("Hips", "translation", R["hips"], "VEC3")
        for s in "LR":
            if any(o.get(s, 0) > 0 for o in R["off"]):
                put("Wrist" + s, "translation", [AT["Wrist" + s] - AT["Fore" + s] - (0, o.get(s, 0.0), 0) for o in R["off"]], "VEC3")
            else:
                put("Wrist" + s, "translation", [AT["Wrist" + s] - AT["Fore" + s]] * len(R["t"]), "VEC3")
        B.j["animations"].append(an)
        d = dict(length=c.length, loop=c.loop, face=c.face)
        for k, v in c.marks.items():
            if k not in ("hand", "hit", "toss"):
                d[k] = v
        if "hand" in c.marks and "t" in c.marks:
            ps = [palm(R, s, c.marks["t"]) for s in c.marks["hand"]]
            i = int(round(c.marks["t"] * FPS))
            d["ball_at"] = [round(float(x), 3) for x in np.mean([R["P"]["Hand" + s][i] + R["W"]["Hand" + s][i] @ np.array([0, -.125, .255]) for s in c.marks["hand"]], axis=0)]
            d["hand"] = [round(float(x), 3) for x in np.mean(ps, axis=0)]
            d["which"] = c.marks["hand"]
        if "hit" in c.marks:
            i = int(round(c.marks["hit"] * FPS))
            d["hit"] = dict(t=round(c.marks["hit"], 4), p=[round(float(x), 3) for x in racket_at(R, i)])
        if "toss" in c.marks:
            i = int(round(c.marks["toss"] * FPS))
            d["toss"] = dict(t=c.marks["toss"], p=[round(float(x), 3) for x in R["P"]["HandL"][i] + R["W"]["HandL"][i] @ np.array([0, -.125, .155])])
        info[c.name] = d
    return info


def report(clips):
    for c in clips:
        R = solved(c)
        j = max((float(np.linalg.norm(quat(R["W"][b][i].T @ R["W"][b][i + 1])[:3])) * 2 / D, b, round(R["t"][i], 2)) for b in BONES for i in range(len(R["t"]) - 1) if not b.startswith("Antenna"))
        e = {s: round(float(max(o.get(s, 0) for o in R["off"])), 3) for s in "LR"}
        print(f"CLIP {c.name:14s} {c.length:4.2f}s lowest {min(R['low']):+.3f} at {R['t'][int(np.argmin(R['low']))]:.2f} {R['lowbone']}  arm out {e}  out of reach " + ", ".join(f"{k} {float(a)} at {b}" for k, (a, b) in R['miss'].items()) + f"  fastest turn {j[0]:.0f} deg/frame {j[1]} {j[2]}  touching " + ", ".join(f"{a}-{b} {d} at {t}" for (a, b), (d, t) in touching(R).items()) + ("" if not c.name.startswith("tn_") else "  RACKET " + ", ".join(f"{a} {d} at {t}" for a, (d, t) in racket_check(R).items()) + (f"  HIT {racket_at(R, int(round(c.marks['hit'] * FPS))).round(2)}" if "hit" in c.marks else "")))
