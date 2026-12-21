# cl_moves.py - the climbing clips as keys over cl_rig's pose numbers (Foxino's sizes; other climbers scale from them).
# Hands and feet are in the WALL's space (z includes the rise), the body in the root's. One move = STEP up.
import math
from cl_rig import BASE, SIDE_KEYS, mirror

STEP = 2 * (17.5 / 48) / 1.69          # 2 rows of Summit's ladder in file units (0.4315 m)
HX, HY, HZ = 0.42 / 1.69, -0.125, 0.748       # the wrist on a hold: out from the middle, off the hips' plane, up from the root (left hand)
WALL = -0.19                           # the wall's face (0.32 m in the game)

# hanging from the LEFT hand: long arm, the body swung under it, right foot up on the rock with the knee out, left leg long
HANG = dict(BASE, hx=0.022, hy=0.02, hz=-0.025, hyaw=4, hpitch=4, htilt=9, syaw=-10, spitch=-4, stilt=-21,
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


# ------------------------------------------------------------------------------------------------ climb_move_L, 1.0 s (C3's CLIP-SPEC times)
# the game plays it in 0.5 to 0.85 s. LEFT reaches: it lets go at 0.20 and is on the new hold from 0.633
CLIMB_T = 1.0
LET, GRAB, FREE, OFF, LAND = 0.20, 19 / 30, 14 / 30, 8 / 30, 0.70   # hand lets go, hand grabs, other hand lets go, foot leaves, foot lands
A0, A1 = mirror(HANG), lift(HANG, 1.0)
W = STEP
RISE = pchip([0.0, 0.18, 0.30, 0.42, 0.54, 0.65, 0.82, 1.0], [0.0, 0.0, 0.185, 0.505, 0.85, 1.045, 1.0, 1.0])


def at(t, z):
    """a height off the body's own at that moment, as a place on the wall"""
    return t, z + RISE(t) * W


CLIMB_KEYS = {
    # load: down and over to the right hand, over the left foot; then up through the left foot, hips in to the wall; settle low, swing
    "hx": [(0.20, -0.050), (0.36, 0.0), (0.56, 0.015), (0.78, 0.032)],
    "hy": [(0.20, 0.045), (0.42, -0.005), (0.62, 0.0), (0.80, 0.03)],
    "hz": [(0.20, -0.080), (0.36, -0.01), (0.54, 0.02), (0.80, -0.045)],
    "hyaw": [(0.20, -10), (0.50, 12), (0.80, 0)],
    "htilt": [(0.20, -12), (0.50, 13), (0.80, 5)],
    "hpitch": [(0.20, 10), (0.50, -3), (0.80, 7)],
    "syaw": [(0.20, 14), (0.50, -16), (0.80, -7)],
    "stilt": [(0.18, 24), (0.54, -28), (0.80, -17)],
    "spitch": [(0.20, 8), (0.54, -9), (0.80, 0)],
    # the head looks at the new hold first, then gets out of the arm's way, and nods a little late
    "nlook": [(0.18, 20), (0.50, 24), (0.83, 2)],
    "nturn": [(0.18, 14), (0.50, 12), (0.80, 4)],
    "ntilt": [(0.17, 25), (0.56, -25), (0.84, -12)],
    # the left hand: back and down, wide outside the head, over the hold, down onto it
    "axL": [(0.18, 0.250), (0.34, 0.300), (0.48, 0.300), (0.59, HX + 0.012), (GRAB, HX), (0.80, HX)],
    "ayL": [(0.18, 0.060), (0.34, 0.01), (0.48, -0.07), (0.58, HY + 0.01), (GRAB, HY), (0.80, HY)],
    "azL": [(0.18, 0.325), at(0.30, 0.42), at(0.42, 0.60), at(0.52, 0.73), (0.59, HZ + W + 0.020), (GRAB, HZ + W), (0.80, HZ + W)],
    "gL": [(0.20, 0.0), (0.58, 1.0), (0.80, 1.0)],
    "cL": [(0.20, -10), (0.54, 34), (0.80, 28)],
    "uL": [(0.20, 0.0), (0.54, 0.035), (0.80, 0.03)],
    # the right hand: holds till he is past it, then opens and swings loose beside the hip
    "axR": [(FREE, -HX), (0.57, -0.296), (0.70, -0.290), (0.84, -0.264)],
    "ayR": [(FREE, HY), (0.57, -0.050), (0.70, 0.02), (0.84, 0.065)],
    "azR": [(FREE, HZ), (0.58, 0.422 + W), (0.70, 0.412 + W), (0.84, 0.380 + W)],
    "gR": [(0.30, 1.0), (0.76, 0.0), (0.84, 0.0)],
    "cR": [(0.16, 32), (0.48, 4), (0.66, -14), (0.80, -4)],
    "uR": [(0.20, 0.035), (0.54, 0.0), (0.80, 0.0)],
    # the left foot: planted, pushes straight, comes off the toe, trails long, swings under him
    "fxL": [(OFF, 0.17), (0.42, 0.145), (0.58, 0.120), (0.78, 0.065)],
    "fyL": [(OFF, -0.06), (0.42, -0.04), (0.56, 0.03), (0.78, 0.045)],
    "fzL": [(0.24, 0.20), at(0.36, 0.138), at(0.47, 0.100), at(0.60, 0.085), at(0.80, 0.045)],
    "qL": [(0.22, 10), (0.44, -45), (0.60, -55), (0.80, -34)],
    "yL": [(0.30, 45), (0.56, 20), (0.80, 8)],
    "kL": [(0.22, 0.85), (0.56, 0.35), (0.80, 0.3)],
    # the right knee: drives up and out, the foot lands just after the hand
    "fxR": [(0.20, -0.125), (0.40, -0.180), (0.54, -0.205), (LAND, -0.17), (0.80, -0.17)],
    "fyR": [(0.20, 0.03), (0.40, 0.01), (0.56, -0.025), (LAND, -0.06), (0.80, -0.06)],
    "fzR": [at(0.20, 0.060), at(0.30, 0.085), at(0.40, 0.165), at(0.50, 0.222), at(0.60, 0.258), (LAND, 0.20 + W), (0.80, 0.20 + W)],
    "qR": [(0.20, -48), (0.50, -14), (LAND, 10), (0.80, 10)],
    "yR": [(0.20, 14), (0.50, 45), (0.80, 45)],
    "kR": [(0.20, 0.35), (0.42, 0.95), (0.80, 0.85)],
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
    p["hx"] += -0.004 * a + 0.007 * b
    p["hz"] += -0.014 * a + 0.010 * c
    p["hy"] += 0.012 * a
    p["htilt"] += 13 * a + 5 * b
    p["hyaw"] += -5 * a
    p["stilt"] += -5 * a
    p["spitch"] += -2.5 * c
    p["ntilt"] += -5 * a - 4 * b
    p["nlook"] += 12 * a - 3 * b
    p["nturn"] += -8 * a
    p["cL"] += 2 * c
    p["cR"] += 3 * c - 5 * a
    p["axR"] += 0.018 * a + 0.014 * b
    p["ayR"] += 0.035 * a
    p["azR"] += -0.022 * a + 0.006 * c
    p["fxL"] += 0.075 * a + 0.045 * b
    p["fyL"] += 0.02 * a + 0.015 * b
    p["fzL"] += 0.012 * a
    p["qL"] += -8 * a
    return p, 0.0


def hang_R(t):
    p, r = hang_L(t)
    return mirror(p), r


# planted from..to (s), for the game and for cl_check
CONTACTS = {"climb_move_L": {"handR": [0, FREE], "handL": [GRAB, CLIMB_T], "footL": [0, 0.24], "footR": [LAND, CLIMB_T]},
            "climb_hang_L": {"handL": [0, HANG_T], "footR": [0, HANG_T]}}
CONTACTS["climb_move_R"] = {k[:-1] + "LR"[k[-1] == "L"]: v for k, v in CONTACTS["climb_move_L"].items()}
CONTACTS["climb_hang_R"] = {k[:-1] + "LR"[k[-1] == "L"]: v for k, v in CONTACTS["climb_hang_L"].items()}

CLIPS = {"climb_move_L": (CLIMB_T, 30, climb_L), "climb_move_R": (CLIMB_T, 30, climb_R), "climb_hang_L": (HANG_T, 30, hang_L), "climb_hang_R": (HANG_T, 30, hang_R)}
