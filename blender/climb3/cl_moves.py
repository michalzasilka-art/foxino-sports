# cl_moves.py - the climbing clips as keys over cl_rig's pose numbers (Foxino's sizes; other climbers scale from them).
# Hands and feet are in the WALL's space (z includes the rise), the body in the root's. One move = STEP up.
import math
from cl_rig import BASE, SIDE_KEYS, mirror

STEP = 2 * (17.5 / 48) / 1.69          # 2 rows of Summit's ladder in file units (0.4315 m)
HX, HY, HZ = 0.295, -0.125, 0.722       # the wrist on a hold: out from the middle, off the hips' plane, up from the root (left hand)
WALL = -0.19                           # the wall's face (0.32 m in the game)

# hanging from the LEFT hand: long arm, the body swung under it, right foot up on the rock with the knee out, left leg long
HANG = dict(BASE, hx=0.045, hy=0.02, hz=-0.025, hyaw=4, hpitch=4, htilt=9, syaw=-10, spitch=-4, stilt=-21,
            nlook=8, nturn=6, ntilt=-17,
            axL=HX, ayL=HY, azL=HZ, gL=1.0, cL=30, uL=0.03,
            axR=-0.250, ayR=0.04, azR=0.392, gR=0.0, cR=-8, uR=0.0,
            fxR=-0.17, fyR=-0.06, fzR=0.20, qR=10, yR=45, kR=0.85,
            fxL=0.115, fyL=0.02, fzL=0.055, qL=-42, yL=12, kL=0.3)


def lift(p, r):
    o = dict(p)
    for k in ("azL", "azR", "fzL", "fzR"):
        o[k] += r * STEP
    return o


def pchip(ts, ys):
    n = len(ts)
    h = [ts[i + 1] - ts[i] for i in range(n - 1)]
    d = [(ys[i + 1] - ys[i]) / h[i] for i in range(n - 1)]
    m = [0.0] * n
    for i in range(1, n - 1):
        if d[i - 1] * d[i] > 0:
            w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])

    def f(t):
        t = min(max(t, ts[0]), ts[-1])
        i = max(k for k in range(n - 1) if ts[k] <= t + 1e-9)
        s = (t - ts[i]) / h[i]
        return ((2 * s ** 3 - 3 * s ** 2 + 1) * ys[i] + (s ** 3 - 2 * s ** 2 + s) * h[i] * m[i]
                + (-2 * s ** 3 + 3 * s ** 2) * ys[i + 1] + (s ** 3 - s ** 2) * h[i] * m[i + 1])
    return f


def curves(first, last, dur, keys):
    """keys: channel -> [(t, value)...] between the first and the last pose"""
    out = {}
    for k in first:
        ks = [(0.0, first[k])] + keys.get(k, []) + [(dur, last[k])]
        out[k] = pchip([t for t, _ in ks], [v for _, v in ks])
    return out


# ------------------------------------------------------------------------------------------------ climb_L, 0.85 s
CLIMB_T = 0.85
GRAB = 0.45                            # the left hand is on the new hold from here
A0, A1 = mirror(HANG), lift(HANG, 1.0)
W = STEP
RISE = pchip([0.0, 0.16, 0.24, 0.32, 0.40, 0.47, 0.58, 0.85], [0.0, 0.0, 0.16, 0.62, 0.97, 1.04, 1.0, 1.0])
RISE0 = RISE
CLIMB_KEYS = {
    # load: down and over to the right hand, over the left foot; then up through the left foot, hips in to the wall; settle low, swing
    "hx": [(0.15, -0.060), (0.27, 0.01), (0.40, 0.030), (0.57, 0.065)],
    "hy": [(0.15, 0.045), (0.32, -0.005), (0.45, 0.0), (0.60, 0.03)],
    "hz": [(0.15, -0.088), (0.27, -0.01), (0.40, 0.02), (0.60, -0.045)],
    "hyaw": [(0.15, -10), (0.36, 12), (0.60, 0)],
    "htilt": [(0.15, -12), (0.36, 13), (0.60, 5)],
    "hpitch": [(0.15, 10), (0.36, -3), (0.60, 7)],
    "syaw": [(0.15, 14), (0.36, -16), (0.60, -7)],
    "stilt": [(0.13, 24), (0.38, -28), (0.60, -17)],
    "spitch": [(0.15, 8), (0.38, -9), (0.60, 0)],
    # the head looks at the new hold first, then gets out of the arm's way, and nods a little late
    "nlook": [(0.13, 20), (0.36, 24), (0.62, 2)],
    "nturn": [(0.13, 14), (0.36, 12), (0.60, 4)],
    "ntilt": [(0.13, 24), (0.40, -24), (0.64, -11)],
    # the left hand: back and down, wide outside the head, over the hold, down onto it
    "axL": [(0.15, 0.235), (0.27, 0.315), (0.36, 0.322), (0.41, HX + 0.010), (GRAB, HX), (0.60, HX)],
    "ayL": [(0.15, 0.075), (0.27, 0.02), (0.36, -0.07), (0.41, HY + 0.01), (GRAB, HY), (0.60, HY)],
    "azL": [(0.15, 0.30), (0.27, 0.56), (0.36, HZ + W - 0.03), (0.41, HZ + W + 0.022), (GRAB, HZ + W), (0.60, HZ + W)],
    "gL": [(0.15, 0.0), (0.30, 0.35), (0.40, 1.0), (0.60, 1.0)],
    "cL": [(0.15, -10), (0.38, 34), (0.60, 28)],
    "uL": [(0.15, 0.0), (0.38, 0.035), (0.60, 0.03)],
    # the right hand: holds till he is past it, then drops behind and swings loose
    "axR": [(0.29, -HX), (0.42, -0.275), (0.60, -0.262)],
    "ayR": [(0.29, HY), (0.37, -0.02), (0.42, 0.03), (0.60, 0.07)],
    "azR": [(0.29, HZ), (0.42, HZ + 0.115), (0.60, 0.380 + W)],
    "gR": [(0.29, 1.0), (0.42, 0.0), (0.60, 0.0)],
    "cR": [(0.15, 32), (0.33, 6), (0.46, -14), (0.60, -4)],
    "uR": [(0.15, 0.035), (0.33, 0.0), (0.60, 0.0)],
    # the left foot: planted, pushes nearly straight, comes off the toe, trails long, swings under him
    "fxL": [(0.24, 0.17), (0.30, 0.165), (0.40, 0.135), (0.58, 0.060)],
    "fyL": [(0.24, -0.06), (0.30, -0.045), (0.40, 0.03), (0.58, 0.045)],
    "fzL": [(0.20, 0.20), (0.27, 0.235), (0.40, 0.055 + W), (0.58, 0.045 + W)],
    "qL": [(0.18, 10), (0.30, -45), (0.42, -55), (0.60, -34)],
    "yL": [(0.24, 45), (0.40, 20), (0.60, 8)],
    "kL": [(0.22, 0.85), (0.38, 0.35), (0.60, 0.3)],
    # the right knee: drives up and out, the foot lands just after the hand
    "fxR": [(0.15, -0.125), (0.30, -0.205), (0.40, -0.215), (0.49, -0.17), (0.60, -0.17)],
    "fyR": [(0.15, 0.03), (0.30, 0.01), (0.40, -0.025), (0.49, -0.06), (0.60, -0.06)],
    "fzR": [(0.15, 0.045), (0.23, 0.13), (0.32, 0.275 + 0.55 * W), (0.40, 0.285 + W), (0.49, 0.20 + W), (0.60, 0.20 + W)],
    "qR": [(0.15, -48), (0.34, -14), (0.49, 10), (0.60, 10)],
    "yR": [(0.15, 14), (0.34, 45), (0.60, 45)],
    "kR": [(0.15, 0.35), (0.30, 0.95), (0.60, 0.85)],
}
_C = curves(A0, A1, CLIMB_T, CLIMB_KEYS)


def climb_L(t):
    return {k: f(t) for k, f in _C.items()}, RISE(t) * STEP


def climb_R(t):
    p, r = climb_L(t)
    return mirror(p), r


# ------------------------------------------------------------------------------------------------ hang_L, 2.4 s loop
HANG_T = 2.4


def hang_L(t):
    w = 2 * math.pi * t / HANG_T
    a = (1 - math.cos(w)) / 2                                     # 0..1..0, still at the seam
    b = math.sin(w) - 0.5 * math.sin(2 * w)                       # late: also still at the seam
    c = (1 - math.cos(2 * w)) / 2                                 # breath
    p = dict(HANG)
    p["hx"] += 0.012 * a + 0.008 * b
    p["hz"] += -0.014 * a + 0.010 * c
    p["hy"] += 0.012 * a
    p["htilt"] += 13 * a + 5 * b
    p["hyaw"] += -5 * a
    p["stilt"] += -5 * a
    p["spitch"] += -2.5 * c
    p["ntilt"] += -1 * a - 4 * b
    p["nlook"] += 12 * a - 3 * b
    p["nturn"] += -8 * a
    p["cL"] += 2 * c
    p["cR"] += 3 * c - 5 * a
    p["axR"] += 0.062 * a + 0.020 * b
    p["ayR"] += 0.02 * a
    p["azR"] += -0.048 * a + 0.005 * c
    p["fxL"] += 0.075 * a + 0.045 * b
    p["fyL"] += 0.02 * a + 0.015 * b
    p["fzL"] += 0.012 * a
    p["qL"] += -8 * a
    return p, 0.0


def hang_R(t):
    p, r = hang_L(t)
    return mirror(p), r


CLIPS = {"climb_L": (CLIMB_T, 60, climb_L), "climb_R": (CLIMB_T, 60, climb_R), "hang_L": (HANG_T, 30, hang_L), "hang_R": (HANG_T, 30, hang_R)}
