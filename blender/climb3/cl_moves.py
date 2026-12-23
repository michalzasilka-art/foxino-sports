# cl_moves.py - the climbing clips as keys over cl_rig's pose numbers (Foxino's sizes; other climbers scale from them).
# The climber: environment variable CLIMBER (foxino, bear, rob, hare). All keys below are written in Foxino's numbers; fit() maps them.
# Hands and feet are in the WALL's space (z includes the rise), the body in the root's. One move = STEP up.
import math, os
import cl_rig
from cl_rig import BASE, SIDE_KEYS, mirror

STEP = 2 * (17.5 / 48) / 1.69          # 2 rows of Summit's ladder in file units (0.4315 m)
HX, HY, HZ = 0.42 / 1.69, -0.125, 0.728       # the wrist on a hold: out from the middle, off the hips' plane, up from the root (left hand)
FX, FY = -0.160, -0.100                # the raised foot on the rock (right)
WALL = -0.19                           # the wall's face (0.32 m in the game)

WHO = os.environ.get("CLIMBER", "foxino")
# hold: m from the middle in the game; hip, leg, uplegx: hip joint height, leg length, hip joint from the middle; sh, arm: shoulder height, arm length;
# dy: how much further his body keeps off the wall than Foxino's (belly, big feet); low: how far below the shoulder the low hand goes, against Foxino's; wide: free hands no further out than Foxino's; fup: feet a little higher; fx, fy, hz, turn: channel -> factor
SIZE = {"foxino": dict(fz=0.082, fy0=0.006, toe=0.122, belly=0.085, hy0=-0.002, hold=0.42, hip=0.365, leg=0.245, uplegx=0.056, sh=0.537, shx=0.083, arm=0.177, dy=0.0),
        "bear": dict(fz=0.048, fy0=0.036, toe=0.153, belly=0.140, hy0=0.025, hold=0.55, hip=0.381, leg=0.292, uplegx=0.090, sh=0.614, shx=0.120, arm=0.243, dy=0.0, low=0.82, jug=0.48, catch=-0.045),
        "rob": dict(fz=0.032, fy0=0.013, toe=0.166, belly=0.165, hy0=-0.021, hold=0.60, hip=0.220, leg=0.164, uplegx=0.120, sh=0.507, shx=0.204, arm=0.228, dy=0.0, wide=1, fup=0.013, jug=0.48, catch=-0.03, fx=1.0, fy=0.75, turn=dict(htilt=0.45, hyaw=0.6, hpitch=0.7, hx=0.7)),
        "hare": dict(fz=0.082, fy0=-0.002, toe=0.119, belly=0.080, hy0=-0.013, hold=0.40, hip=0.373, leg=0.279, uplegx=0.048, sh=0.522, shx=0.063, arm=0.171, dy=0.0, hz=1.0, fup=0.007, catch=-0.02),
        # Summit Club's own crew (climb4): a grown climber's long arms and legs, no stretch; up: how far over the shoulder the holds are, against Foxino's
        "crew": dict(fz=0.057, fy0=0.0, toe=0.115, belly=0.095, hy0=0.0, hold=0.50, hip=0.6036, leg=0.470, uplegx=0.064, sh=0.777, shx=0.126, arm=0.3485, dy=0.03, fup=0.022, low=1.72, back=0.055, up=1.36, jug=0.50, catch=-0.02, hz=1.0, turn=dict(c=0.5))}
cl_rig.EASE = WHO in ("rob", "hare")
HELD = {"climb_slip": 1.15, "ledge_up": 1.30}                    # the crew: a hand on its hold that cannot come closer without leaving it


FIVE = set()                            # the clips of cl_five.py


def ARMCAP(name):
    """(free, held): how far the crew's arm may stretch in a clip (the game plays "armL"/"armR"); None: as built"""
    if WHO != "crew":
        return None
    if name in FIVE:
        return (1.05, 1.05)
    if "_fall" in name:
        return (1.05, 1.05)
    return (1.10, next((v for k, v in HELD.items() if name.startswith(k)), 1.10))
F, Z = SIZE["foxino"], SIZE[WHO]
KA, KL, KX = Z["arm"] / F["arm"], Z["leg"] / F["leg"], Z["hold"] / F["hold"]
HY0 = HY
KO = 1.7 if WHO == "crew" else 1.0          # his long loose arm and leg swing further
KFX = (Z["uplegx"] + KL * (0.16 - F["uplegx"])) / 0.16
LXF = 0.42 / 1.69 + 1e-5                # the answer hold in Foxino's keys (a hair off his route hold, so that fit() can tell them apart)
LXZ = Z.get("jug", 0.42) / 1.69         # and this climber's


class Body(float):
    """a height over the body's own (z) at a moment when the body is up by r"""
    def __new__(cls, z, r):
        o = float.__new__(cls, z + r)
        o.z, o.r = z, r
        return o


def fit(k, v):
    """one number of a pose, from Foxino's size to this climber's"""
    if WHO == "foxino":
        return v
    c = k[:-1] if k[-1] in "LR" and k[:-1] in SIDE_KEYS else k
    if c in ("az", "fz"):
        z, r = (v.z, v.r) if isinstance(v, Body) else (v - STEP, STEP) if v > (0.78 if c == "az" else 0.35) else (v, 0.0)
        z = Z["sh"] + (z - F["sh"]) * (Z.get("up", KA) if z > F["sh"] else Z.get("low", KA)) if c == "az" else Z["hip"] - KL * (F["hip"] - z) + Z.get("fup", 0.0)
        return z + r
    if c == "ax":
        for past in (0.0, 0.016):                    # on the answer hold, or just past it on the way in
            if abs(abs(v) - LXF - past) < 1e-6:
                return math.copysign(LXZ + past, v)
        x = abs(v) - F["hold"] / 1.69
        return v * KX if x < 0 or "wide" not in Z else math.copysign(Z["hold"] / 1.69 + x, v)
    if c == "fx":
        return v * Z.get("fx", KFX)
    if c in ("ay", "fy"):
        b = Z.get("back", 0.0) * min(1.0, max(0.0, (v - HY0) / (0.04 - HY0))) if c == "ay" else 0.0          # a loose hand hangs behind his thick thigh, not in it
        return v * (Z.get("fy", 1.0) if c == "fy" else 1.0) - Z["dy"] + b
    if c == "hz":
        return v * Z.get("hz", KL)
    return v * Z.get("turn", {}).get(c, 1.0)


def fitted(p):
    return {k: fit(k, v) for k, v in p.items()}


# hanging from the LEFT hand: long arm, the body swung under it, right foot up on the rock with the knee out, left leg long
HANG = dict(BASE, hx=0.027, hy=0.02, hz=-0.025, hyaw=4, hpitch=4, htilt=9, syaw=-10, spitch=-4, stilt=-21,
            nlook=8, nturn=6, ntilt=-17,
            axL=HX, ayL=HY, azL=HZ, gL=1.0, cL=30, uL=0.0,
            axR=-0.250, ayR=0.04, azR=0.392, gR=0.0, cR=-8, uR=0.0,
            fxR=FX, fyR=FY, fzR=0.20, qR=10, yR=45, kR=0.66,
            fxL=0.115, fyL=-0.015, fzL=0.062, qL=-20, yL=12, kL=0.3)


def lift(p, r):
    o = dict(p)
    for k in ("azL", "azR", "fzL", "fzR"):
        o[k] = Body(o[k], r * STEP)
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
        ks = [(t, fit(k, v)) for t, v in [(0.0, first[k])] + keys.get(k, []) + [(dur, last[k])]]
        out[k] = pchip([t for t, _ in ks], [v for _, v in ks])
    return out


# ------------------------------------------------------------------------------------------------ climb_move_L, 1.0 s
# keyed on a 0.85 s clock; WARP puts it on C3's: 1.0 s, the hand on the new hold at 0.6333, the wind-up a little longer
CLIMB_T, KEY_T = 1.0, 0.85
WARP = pchip([-0.25, 0.0, 0.25, 38 / 60, 1.0, 1.3], [-0.15, 0.0, 0.15, 0.45, 0.85, 1.177])
GRAB = 0.45                            # the left hand is on the new hold from here
A0, A1 = mirror(HANG), lift(HANG, 1.0)
W = STEP
RISE = pchip([0.0, 0.16, 0.24, 0.32, 0.40, 0.47, 0.58, 0.85], [0.0, 0.0, 0.16, 0.62, 0.97, 1.04, 1.0, 1.0])
RISE0 = RISE


def at(t, z, rise=None):
    """a height off the body's own at that moment, as a place on the wall"""
    return t, Body(z, (rise or RISE)(t) * W)


CLIMB_KEYS = {
    # load: down and over to the right hand, over the left foot; then up through the left foot, hips in to the wall; settle low, swing
    "hx": [(0.15, -0.039), (0.27, 0.007), (0.40, 0.019), (0.57, 0.042)],
    "hy": [(0.15, 0.045), (0.32, -0.005), (0.45, 0.0), (0.60, 0.03)],
    "hz": [(0.15, -0.068), (0.27, -0.01), (0.40, 0.02), (0.60, -0.045)],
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
    "azL": [(0.15, 0.30), (0.27, 0.56), (0.36, HZ + W - 0.12), (0.41, HZ + W + 0.012), (GRAB, HZ + W), (0.60, HZ + W)],
    "gL": [(0.15, 0.0), (0.30, 0.35), (0.40, 1.0), (0.60, 1.0)],
    "cL": [(0.15, -10), (0.38, 34), (0.60, 28)],
    # the right hand: holds till he is past it, then drops behind and swings loose
    "axR": [(0.29, -HX), (0.42, -0.275), (0.60, -0.262)],
    "ayR": [(0.29, HY), (0.37, -0.02), (0.42, 0.03), (0.60, 0.07)],
    "azR": [(0.29, HZ), (0.42, HZ + 0.115), (0.60, 0.380 + W)],
    "gR": [(0.29, 1.0), (0.42, 0.0), (0.60, 0.0)],
    "cR": [(0.15, 44), (0.33, 6), (0.46, -14), (0.60, -4)],
    # the left foot: planted, pushes nearly straight, comes off the toe, trails long, swings under him
    "fxL": [(0.21, -FX), (0.31, 0.150), (0.42, 0.125), (0.58, 0.065)],
    "fyL": [(0.21, FY), (0.31, -0.085), (0.42, -0.045), (0.58, 0.0)],
    "fzL": [(0.20, 0.20), at(0.28, 0.135), at(0.36, 0.118), at(0.46, 0.106), at(0.60, 0.058)],
    "qL": [(0.18, 10), (0.28, 14), (0.42, 6), (0.52, -10), (0.62, -26)],
    "yL": [(0.24, 45), (0.40, 20), (0.60, 8)],
    "kL": [(0.22, 0.66), (0.38, 0.35), (0.60, 0.3)],
    # the right knee: drives up and out, the foot lands just after the hand
    "fxR": [(0.15, -0.125), (0.30, -0.205), (0.40, -0.215), (0.49, FX), (0.60, FX)],
    "fyR": [(0.15, 0.0), (0.30, -0.01), (0.40, -0.05), (0.49, FY), (0.60, FY)],
    "fzR": [at(0.09, 0.054), at(0.17, 0.052), at(0.25, 0.120), at(0.33, 0.235), at(0.41, 0.265), (0.49, 0.20 + W), (0.60, 0.20 + W)],
    "qR": [(0.15, -26), (0.32, -4), (0.49, 10), (0.60, 10)],
    "yR": [(0.15, 14), (0.34, 45), (0.60, 45)],
    "kR": [(0.15, 0.35), (0.30, 0.66), (0.60, 0.66)],
}
_C = curves(A0, A1, KEY_T, CLIMB_KEYS)


def climb_L(t):
    t = WARP(t)
    return {k: f(t) for k, f in _C.items()}, RISE(t) * STEP


def unwarp(x):
    """a key time as a clip time"""
    a, b = 0.0, 1.0
    for _ in range(40):
        a, b = ((a + b) / 2, b) if WARP((a + b) / 2) < x else (a, (a + b) / 2)
    return b


# ------------------------------------------------------------------------------------------------ hang_L, 2.4 s loop
HANG_T = 2.4


def hang_L(t):
    w = 2 * math.pi * t / HANG_T
    a = (1 - math.cos(w)) / 2                                     # 0..1..0, still at the seam
    b = math.sin(w) - 0.5 * math.sin(2 * w)                       # late: also still at the seam
    c = (1 - math.cos(2 * w)) / 2                                 # breath
    p = fitted(HANG)
    p["hx"] += 0.012 * a + 0.008 * b
    p["hz"] += -0.014 * a + 0.010 * c
    p["hy"] += 0.012 * a
    p["htilt"] += 11 * a + 4 * b
    p["hyaw"] += -5 * a
    p["stilt"] += -5 * a
    p["spitch"] += -2.5 * c
    p["ntilt"] += -1 * a - 4 * b
    p["nlook"] += 12 * a - 3 * b
    p["nturn"] += -8 * a
    p["cL"] += 2 * c
    p["cR"] += 3 * c - 5 * a
    p["axR"] += (0.062 * a + 0.020 * b) / KO
    p["ayR"] += 0.02 * a
    p["azR"] += -0.048 * a + 0.005 * c
    p["fxL"] += (0.075 * a + 0.045 * b) * (1 + 0.3 * (KO - 1))
    p["fyL"] += 0.010 * a + 0.010 * b
    p["fzL"] += 0.012 * a
    p["qL"] += -6 * a
    return p, 0.0



CLIPS = {}


def both(name, dur, fps, fn):
    """the clip and its mirror"""
    CLIPS[name + "_L"], CLIPS[name + "_R"] = (dur, fps, fn), (dur, fps, lambda t: (mirror(fn(t)[0]), fn(t)[1]))


both("climb_move", CLIMB_T, 60, climb_L)
both("climb_hang", HANG_T, 30, hang_L)
# planted from..to (s), for the game and for cl_check
CONTACTS = {"climb_move_L": {"handR": [0, unwarp(0.29)], "handL": [38 / 60, CLIMB_T], "footL": [0, unwarp(0.20)], "footR": [unwarp(0.49), CLIMB_T]},
            "climb_hang_L": {"handL": [0, HANG_T], "footR": [0, HANG_T]}}




# ------------------------------------------------------------------------------------------------ leap_L, 1.0 s
# from hang_L: sinks into a deep crouch under the left hand, both feet on the rock, the free arm wound up behind; explodes; long
# in the air; both hands catch the answer hold (LX from the middle) at 0.60; swings; the left hand drops: hang_R one move higher.
LEAP_T, CATCH, LX = 1.0, 0.60, LXF
RISEL = pchip([0.0, 0.24, 0.31, 0.38, 0.47, 0.55, 0.62, 0.74, 1.0], [0.0, 0.0, 0.09, 0.38, 0.80, 0.98, 1.02, 1.0, 1.0])
B1 = lift(mirror(HANG), 1.0)


def al(t, z):
    return at(t, z, RISEL)


LEAP_KEYS = {
    "hx": [(0.20, 0.039), (0.34, 0.016), (0.50, 0.000), (0.60, 0.000), (0.70, 0.004), (0.88, -0.038)],
    "hy": [(0.20, 0.036), (0.34, -0.01), (0.48, -0.02), (0.62, 0.018), (0.72, 0.032), (0.86, 0.018)],
    "hz": [(0.20, -0.064), (0.25, -0.063), (0.38, 0.0), (0.50, 0.045), (0.60, 0.012), (0.70, 0.004), (0.86, -0.018)],
    "hyaw": [(0.20, 12), (0.38, 0), (0.60, 0), (0.74, -8)],
    "htilt": [(0.20, 4), (0.38, 2), (0.48, -4), (0.59, 0), (0.71, 8), (0.88, -14)],
    "hpitch": [(0.20, 20), (0.36, -2), (0.50, -8), (0.62, -2), (0.72, 12), (0.88, 2)],
    "syaw": [(0.20, -22), (0.38, 0), (0.60, 0), (0.80, 6)],
    "stilt": [(0.20, -20), (0.38, -4), (0.48, 5), (0.60, 0), (0.71, -7), (0.88, 22)],
    "spitch": [(0.20, 14), (0.36, -6), (0.50, -12), (0.62, -4), (0.72, -4), (0.88, -4)],
    "nlook": [(0.18, 26), (0.36, 30), (0.52, 24), (0.62, 14), (0.74, 2)],
    "nturn": [(0.20, 2), (0.38, 0), (0.60, 0), (0.80, -4)],
    "ntilt": [(0.20, -20), (0.38, 0), (0.60, 0), (0.70, -3), (0.90, 20)],
    # the left hand: holds till the legs have fired, comes off, up to the new hold; later drops behind and hangs loose
    "axL": [(0.29, HX), (0.38, 0.300), (0.48, 0.285), (0.56, LX + 0.016), (CATCH, LX), (0.69, LX), (0.81, 0.280), (0.92, 0.262)],
    "ayL": [(0.29, HY), (0.38, -0.05), (0.48, -0.06), (0.56, HY + 0.02), (CATCH, HY), (0.69, HY), (0.81, 0.02), (0.92, 0.055)],
    "azL": [(0.29, HZ), al(0.38, 0.62), al(0.48, 0.775), (0.56, HZ + W + 0.012), (CATCH, HZ + W), (0.69, HZ + W), (0.81, 0.51 + W), (0.92, 0.375 + W)],
    "gL": [(0.29, 1.0), (0.38, 0.4), (0.54, 1.0), (0.69, 1.0), (0.80, 0.0)],
    "cL": [(0.20, 32), (0.34, 16), (0.50, 34), (0.62, 32), (0.74, 30), (0.88, -10)],
    # the right hand: wound up low behind, thrown up wide outside the head
    "axR": [(0.20, -0.240), (0.30, -0.300), (0.38, -0.330), (0.47, -0.285), (0.56, -LX - 0.016), (CATCH, -LX), (0.74, -LX), (0.90, -HX)],
    "ayR": [(0.20, 0.125), (0.30, 0.060), (0.38, -0.03), (0.47, -0.06), (0.56, HY + 0.02), (CATCH, HY), (0.74, HY), (0.90, HY)],
    "azR": [(0.20, 0.345), al(0.30, 0.420), al(0.38, 0.60), al(0.47, 0.755), (0.56, HZ + W + 0.012), (CATCH, HZ + W), (0.74, HZ + W), (0.90, HZ + W)],
    "gR": [(0.30, 0.0), (0.54, 1.0), (0.90, 1.0)],
    "cR": [(0.20, -14), (0.36, 14), (0.50, 34), (0.62, 32), (0.88, 30)],
    # the feet: the loose one comes up onto the rock too; both push till the legs are long; trail, swing up and past, land
    "fxL": [(0.13, 0.175), (0.32, 0.175), (0.42, 0.135), (0.52, 0.115), (0.60, 0.110), (0.70, 0.250), (0.83, -FX), (0.90, -FX)],
    "fyL": [(0.13, FY), (0.32, FY), (0.42, 0.01), (0.52, 0.035), (0.60, 0.04), (0.70, -0.045), (0.83, FY), (0.90, FY)],
    "fzL": [(0.13, 0.175), (0.32, 0.175), al(0.42, 0.130), al(0.52, 0.155), al(0.60, 0.150), al(0.70, 0.175), (0.83, 0.20 + W), (0.90, 0.20 + W)],
    "qL": [(0.13, 10), (0.30, 8), (0.42, -42), (0.56, -48), (0.70, -10), (0.83, 10)],
    "yL": [(0.13, 40), (0.33, 40), (0.50, 12), (0.70, 30), (0.83, 45)],
    "kL": [(0.13, 0.66), (0.30, 0.66), (0.46, 0.3), (0.58, 0.35), (0.72, 0.66), (0.83, 0.66)],
    "fxR": [(0.32, FX), (0.42, -0.150), (0.52, -0.170), (0.60, -0.110), (0.70, 0.030), (0.86, -0.150)],
    "fyR": [(0.32, FY), (0.42, 0.04), (0.52, 0.09), (0.60, 0.08), (0.70, 0.01), (0.86, -0.01)],
    "fzR": [(0.32, 0.20), al(0.42, 0.150), al(0.52, 0.205), al(0.60, 0.182), al(0.70, 0.098), al(0.86, 0.068)],
    "qR": [(0.30, 8), (0.42, -42), (0.56, -52), (0.70, -30), (0.86, -24)],
    "yR": [(0.33, 45), (0.50, 14), (0.72, 10)],
    "kR": [(0.30, 0.66), (0.46, 0.45), (0.58, 0.4), (0.72, 0.3)],
}
if WHO != "foxino":                      # big heads: they catch with the head up between the hands and leaning back, so both arms stay clear of it
    c = Z["catch"]
    LEAP_KEYS["hz"][4:7] = [(0.60, 0.012 - 0.6 * c), (0.70, -0.008 - c), (0.86, -0.018)]
    LEAP_KEYS["spitch"][3:5] = [(0.62, -10), (0.72, -12)]
    LEAP_KEYS["nlook"][3:4] = [(0.62, 26)]
    LEAP_KEYS["htilt"][4:5] = [(0.71, 6)]
    LEAP_KEYS["stilt"][4:5] = [(0.71, -6)]
_L = curves(HANG, B1, LEAP_T, LEAP_KEYS)


def leap_L(t):
    return {k: f(t) for k, f in _L.items()}, RISEL(t) * STEP


both("climb_leap", LEAP_T, 60, leap_L)
CONTACTS["climb_leap_L"] = {"handL": [0, 0.29], "handL2": [CATCH, 0.69], "handR": [CATCH, 0.74], "footR": [0, 0.32], "footL": [0.13, 0.32], "footL2": [0.83, LEAP_T]}



# ------------------------------------------------------------------------------------------------ ice_L, 1.0 s; ice_hang_L, 2.4 s loop
# both axes in the ice: the left one high (the wrist on the same place as on a hold), the right one at the chest; the front points in, knees out
WALL_ICE = HY - 0.139                   # the ice stands further off than the rock: the shaft leans in to it
IX, IZ_ = 0.290, 0.470                  # the lower axe's wrist
FIR, FIL = 0.170, 0.095                 # the ankles, front points in
ICE = dict(BASE, hx=0.021, hy=-0.030, hz=-0.030, hyaw=3, hpitch=3, htilt=7, syaw=-8, spitch=-3, stilt=-17,
           nlook=8, nturn=5, ntilt=-16,
           axL=HX, ayL=HY, azL=HZ, gL=1.0, cL=30, uL=0.0, mL=1.0, bL=0.0, oL=0.0,
           axR=-IX, ayR=HY, azR=IZ_, gR=1.0, cR=2, uR=0.0, mR=1.0, bR=0.0, oR=0.0,
           fxR=-0.135, fyR=-0.140, fzR=FIR, qR=4, yR=24, kR=0.66,
           fxL=0.065, fyL=-0.135, fzL=FIL, qL=4, yL=10, kL=0.4)
ICE_T, HIT, TAP, KICK1, KICK2 = 1.0, 0.60, 0.86, 0.74, 0.88
I0, I1 = mirror(ICE), lift(ICE, 1.0)
RISEI = pchip([0.0, 0.20, 0.32, 0.42, 0.50, 0.58, 0.66, 0.76, 1.0], [0.0, 0.0, 0.12, 0.45, 0.76, 0.96, 1.03, 1.0, 1.0])


def ai(t, z):
    return at(t, z, RISEI)


ICE_KEYS = {
    # sinks and twists away under the right axe; drives up; the hit goes through him; two kicks, each lifts him a little
    "hx": [(0.20, -0.029), (0.38, 0.003), (0.56, 0.013), (0.68, 0.023), (0.82, 0.019)],
    "hy": [(0.20, 0.022), (0.38, 0.020), (0.54, -0.010), (HIT, -0.028), (0.645, 0.022), (0.69, -0.024), (KICK1, -0.008), (0.79, -0.030), (KICK2, -0.022)],
    "hz": [(0.20, -0.070), (0.36, -0.010), (0.54, 0.020), (HIT, 0.004), (0.645, -0.048), (0.69, -0.008), (KICK1, -0.044), (0.80, -0.018), (KICK2, -0.042)],
    "hyaw": [(0.22, 14), (0.42, 12), (0.58, -8), (0.70, 0)],
    "htilt": [(0.20, -13), (0.42, -4), (0.58, 11), (0.70, 5)],
    "hpitch": [(0.20, 8), (0.42, -4), (0.58, 8), (0.66, 0), (0.80, 4)],
    "syaw": [(0.22, 24), (0.42, 36), (0.58, -24), (0.68, -8)],
    "stilt": [(0.22, 24), (0.42, 4), (0.58, -30), (0.66, -14), (0.74, -20)],
    "spitch": [(0.22, 4), (0.42, -14), (0.58, 12), (0.645, -6), (0.70, 1)],
    "nlook": [(0.16, 14), (0.42, 26), (0.58, 4), (0.645, 20), (0.70, 6), (0.82, 10)],
    "nturn": [(0.16, 12), (0.42, 10), (0.60, 6)],
    "ntilt": [(0.18, 20), (0.42, 2), (0.58, -22), (0.645, -12), (0.72, -18)],
    # the left axe: out of the ice, wide and far back over the shoulder, held there while the body goes; whips over; hits; stays
    "axL": [(0.05, IX + 0.004), (0.18, 0.310), (0.34, 0.300), (0.46, 0.296), (0.545, 0.292), (HIT, HX), (0.70, HX)],
    "ayL": [(0.05, HY + 0.02), (0.18, 0.040), (0.34, 0.110), (0.46, 0.110), (0.545, -0.03), (HIT, HY), (0.70, HY)],
    "azL": [(0.05, IZ_ + 0.005), ai(0.18, 0.490), ai(0.34, 0.625), ai(0.46, 0.695), ai(0.545, 0.785), (HIT, HZ + W), (0.70, HZ + W)],
    "bL": [(0.05, 12), (0.18, 38), (0.34, 66), (0.46, 74), (0.545, 36), (HIT, -7), (0.64, 3), (0.70, 0)],
    "oL": [(0.05, 2), (0.18, 34), (0.34, 74), (0.46, 72), (0.55, 24), (HIT, 0), (0.70, 0)],
    "cL": [(0.18, 4), (0.42, 26), (HIT, 38), (0.68, 30)],
    # the right axe holds till the left one is in; comes out, goes in again lower down
    "axR": [(0.465, -HX), (0.60, -0.305), (0.76, -0.325), (0.82, -0.315), (TAP, -IX), (0.94, -IX)],
    "ayR": [(0.465, HY), (0.60, 0.030), (0.76, 0.050), (0.82, 0.0), (TAP, HY), (0.94, HY)],
    "azR": [(0.465, HZ), ai(0.60, 0.385), ai(0.76, 0.505), ai(0.82, 0.530), (TAP, IZ_ + W), (0.94, IZ_ + W)],
    "bR": [(0.465, 0), (0.62, 20), (0.78, 46), (TAP, -4), (0.92, 0)],
    "oR": [(0.465, 0), (0.62, 14), (0.77, 48), (TAP, 0), (0.94, 0)],
    "cR": [(0.20, 34), (0.45, 4), (0.62, -10), (0.80, 4)],
    # the feet: push, come out, trail; the right one kicks in high, then the left one low
    "fxL": [(0.25, 0.135), (0.44, 0.120), (0.62, 0.085), (0.80, 0.080), (KICK2, 0.065), (0.95, 0.065)],
    "fyL": [(0.25, -0.140), (0.44, 0.010), (0.62, 0.030), (0.785, 0.070), (KICK2, -0.135), (0.95, -0.135)],
    "fzL": [(0.25, FIR), ai(0.44, 0.120), ai(0.62, 0.105), ai(0.785, 0.130), (KICK2, FIL + W), (0.95, FIL + W)],
    "qL": [(0.26, 4), (0.42, -34), (0.62, -26), (0.785, -12), (KICK2, 7), (0.95, 4)],
    "yL": [(0.28, 24), (0.62, 10)],
    "kL": [(0.28, 0.66), (0.50, 0.45), (0.80, 0.4)],
    "fxR": [(0.26, -0.065), (0.42, -0.080), (0.56, -0.135), (0.67, -0.150), (KICK1, -0.135), (0.84, -0.135)],
    "fyR": [(0.26, -0.135), (0.42, 0.020), (0.56, 0.050), (0.65, 0.065), (KICK1, -0.140), (0.84, -0.140)],
    "fzR": [(0.26, FIL), ai(0.42, 0.125), ai(0.56, 0.150), ai(0.65, 0.180), (KICK1, FIR + W), (0.84, FIR + W)],
    "qR": [(0.24, 4), (0.40, -30), (0.56, -20), (0.65, -10), (KICK1, 7), (0.82, 4)],
    "yR": [(0.26, 10), (0.60, 26)],
    "kR": [(0.26, 0.4), (0.58, 0.66)],
}
_I = curves(I0, I1, ICE_T, ICE_KEYS)


def ice_L(t):
    return {k: f(t) for k, f in _I.items()}, RISEI(t) * STEP


both("ice_move", ICE_T, 60, ice_L)
CONTACTS["ice_move_L"] = {"handR": [0, 0.465], "handL": [HIT, ICE_T], "handR2": [TAP, ICE_T], "footL": [0, 0.25], "footR": [0, 0.25],
                     "footR2": [KICK1, ICE_T], "footL2": [KICK2, ICE_T]}


def ice_hang_L(t):
    """hangs in the long left arm: breathes, sinks away from the ice, looks up and round; hands and feet stay in"""
    w = 2 * math.pi * t / HANG_T
    a, b, c = (1 - math.cos(w)) / 2, math.sin(w) - 0.5 * math.sin(2 * w), (1 - math.cos(2 * w)) / 2
    p = fitted(ICE)
    p["hx"] += -0.020 * a - 0.006 * b
    p["hy"] += 0.016 * a
    p["hz"] += -0.010 * a + 0.010 * c
    p["htilt"] += 5 * a + 2 * b
    p["hyaw"] += -2 * a
    p["stilt"] += -3 * a - 2 * b
    p["syaw"] += 3 * a
    p["spitch"] += -3 * c
    p["ntilt"] += 5 * a - 3 * b
    p["nlook"] += 14 * a - 3 * b
    p["nturn"] += -10 * a
    p["cL"] += 2 * c
    p["cR"] += 3 * c
    return p, 0.0


both("ice_hang", HANG_T, 30, ice_hang_L)
CONTACTS["ice_hang_L"] = {k: [0, HANG_T] for k in ("handL", "handR", "footL", "footR")}



# ------------------------------------------------------------------------------------------------ hang_shake_L, 1.6 s: hangs from the left hand, shakes the right arm out
SHAKE_T = 1.6
_E = pchip([0.0, 0.30, 1.05, 1.45, 1.6], [0, 1, 1, 0, 0])             # the arm is out
_V = pchip([0.0, 0.24, 0.42, 0.90, 1.18, 1.6], [0, 0, 1, 0.75, 0, 0])   # how hard it shakes


def hang_shake_L(t):
    e, v = _E(t), _V(t)
    f = 2 * math.pi * 4.6 * (t - 0.24)
    s, late = v * math.sin(f), v * math.sin(f - 1.1)
    p = fitted(HANG)
    p["hx"] += 0.008 * e + 0.004 * s
    p["hz"] += -0.012 * e + 0.005 * s
    p["htilt"] += 5 * e + 1.5 * s
    p["syaw"] += -8 * e
    p["stilt"] += -4 * e + 2.5 * s
    p["nturn"] += -26 * e                                                 # looks down at the hand
    p["nlook"] += -14 * e
    p["ntilt"] += -3 * e + 2 * late
    p["axR"] += (-0.046 * e - 0.018 * s) * KO
    p["ayR"] += 0.030 * e
    p["azR"] += (0.030 * e + 0.052 * s) * KO
    p["wR"] += 34 * late
    p["cR"] += 6 * e + 7 * s
    p["fxL"] += 0.030 * e + 0.006 * s
    return p, 0.0


both("climb_shake", SHAKE_T, 30, hang_shake_L)
CONTACTS["climb_shake_L"] = {"handL": [0, SHAKE_T], "footR": [0, SHAKE_T]}

# ------------------------------------------------------------------------------------------------ slip_catch_L, 1.3 s: from hang_L and back to it
# lifts himself a little, the foot skids off, he drops into the left arm; both legs fly out to one side, swing back past him, the free
# arm goes round like a windmill; the foot finds the rock again; a breath
SLIP_T = 1.3
SLIP_KEYS = {
    "hx": [(0.10, 0.020), (0.26, 0.112), (0.46, 0.030), (0.64, 0.034), (0.90, 0.028)],
    "hy": [(0.10, 0.005), (0.26, 0.022), (0.46, 0.026), (0.66, 0.024), (0.90, 0.020)],
    "hz": [(0.10, 0.030), (0.24, -0.026), (0.34, -0.018), (0.46, -0.030), (0.66, -0.030), (0.90, -0.028)],
    "hyaw": [(0.26, -14), (0.48, 12), (0.70, 2)],
    "htilt": [(0.10, 2), (0.27, -16), (0.48, 24), (0.66, 4), (0.92, 9)],
    "hpitch": [(0.10, 0), (0.26, 10), (0.46, 2), (0.70, 6)],
    "syaw": [(0.26, -14), (0.48, -4), (0.72, -12)],
    "stilt": [(0.10, -14), (0.25, -27), (0.48, -25), (0.70, -20), (0.95, -21)],
    "spitch": [(0.10, -2), (0.26, -2), (0.48, -3), (0.72, -2)],
    "nlook": [(0.10, -16), (0.28, 30), (0.52, 8), (0.76, -10), (1.00, 2)],
    "nturn": [(0.10, -10), (0.30, 10), (0.56, 2), (0.78, -12), (1.05, 4)],
    "ntilt": [(0.10, -8), (0.27, -25), (0.50, -8), (0.74, -20)],
    "cL": [(0.10, 26), (0.24, 50), (0.48, 46), (0.80, 32)],
    # the free arm: up and over, out, down behind
    "axR": [(0.10, -0.290), (0.24, -0.315), (0.34, -0.315), (0.48, -0.320), (0.62, -0.310), (0.80, -0.268), (1.00, -0.250)],
    "ayR": [(0.10, 0.03), (0.24, 0.02), (0.36, 0.05), (0.50, 0.11), (0.64, 0.10), (0.80, 0.06)],
    "azR": [(0.10, 0.450), (0.24, 0.415), (0.34, 0.440), (0.48, 0.640), (0.62, 0.480), (0.80, 0.365), (1.00, 0.392)],
    "cR": [(0.10, 0), (0.27, 4), (0.48, 28), (0.64, 2), (0.80, -8)],
    "wR": [(0.12, 0), (0.26, -22), (0.42, 26), (0.60, -12), (0.80, 0)],
    # both legs cut loose: long, out to his left together, then back past him to the right; the right foot lands
    "fxR": [(0.05, FX), (0.14, -0.120), (0.29, 0.135), (0.50, -0.275), (0.64, -0.205), (0.76, FX), (0.95, FX)],
    "fyR": [(0.05, FY), (0.14, -0.080), (0.29, 0.050), (0.50, 0.040), (0.64, -0.050), (0.76, FY), (0.95, FY)],
    "fzR": [(0.05, 0.20), (0.14, 0.110), (0.29, 0.085), (0.50, 0.150), (0.64, 0.215), (0.76, 0.20), (0.95, 0.20)],
    "qR": [(0.05, 10), (0.16, 16), (0.30, -36), (0.50, -30), (0.70, 0), (0.80, 10)],
    "yR": [(0.14, 36), (0.30, 6), (0.50, 24), (0.76, 45)],
    "kR": [(0.10, 0.66), (0.28, 0.2), (0.50, 0.5), (0.72, 0.66)],
    "fxL": [(0.10, 0.115), (0.29, 0.325), (0.50, -0.070), (0.72, 0.120), (0.96, 0.115)],
    "fyL": [(0.10, 0.0), (0.29, 0.050), (0.50, 0.060), (0.72, 0.010), (0.96, -0.015)],
    "fzL": [(0.10, 0.075), (0.29, 0.155), (0.50, 0.075), (0.72, 0.065), (0.96, 0.062)],
    "qL": [(0.12, -26), (0.28, -36), (0.50, -36), (0.76, -24)],
    "yL": [(0.29, 24), (0.50, 6), (0.80, 12)],
    "kL": [(0.26, 0.5), (0.50, 0.2), (0.80, 0.3)],
}
_S = curves(HANG, HANG, SLIP_T, SLIP_KEYS)


def slip_catch_L(t):
    return {k: f(t) for k, f in _S.items()}, 0.0


both("climb_slip", SLIP_T, 60, slip_catch_L)
CONTACTS["climb_slip_L"] = {"handL": [0, SLIP_T], "footR": [0, 0.05], "footR2": [0.76, SLIP_T]}


def _side(k):
    n = k.rstrip("2")
    return n[:-1] + "LR"[n[-1] == "L"] + k[len(n):]


for _n in list(CONTACTS):
    CONTACTS[_n[:-1] + "R"] = {_side(k): v for k, v in CONTACTS[_n].items()}

# which clip may follow which (the last pose is the next one's first)
_N = [("climb_move_%s", "climb_move_%o"), ("climb_move_%s", "climb_hang_%s"), ("climb_hang_%s", "climb_hang_%s"), ("climb_hang_%s", "climb_move_%o"),
      ("climb_hang_%s", "climb_leap_%s"), ("climb_leap_%s", "climb_hang_%o"), ("ice_move_%s", "ice_move_%o"), ("ice_move_%s", "ice_hang_%s"),
      ("ice_hang_%s", "ice_move_%o"), ("ice_hang_%s", "ice_hang_%s"), ("climb_hang_%s", "climb_shake_%s"), ("climb_shake_%s", "climb_hang_%s"),
      ("climb_hang_%s", "climb_slip_%s"), ("climb_slip_%s", "climb_hang_%s")]
CHAINS = [tuple(x.replace("%s", s).replace("%o", o) for x in ab) for s, o in ("LR", "RL") for ab in _N]

import sys, cl_ledge, cl_drop, cl_fall
if WHO in cl_ledge.READY:
    cl_ledge.add(sys.modules[__name__])

# from here on in this climber's size, for the checks and the pictures
HX, HY, HZ, LX = fit("axL", HX), fit("ayL", HY), fit("azL", HZ), LXZ
WALL, WALL_ICE = WALL - Z["dy"], WALL_ICE - Z["dy"]
if WHO in cl_drop.READY:
    cl_drop.add(sys.modules[__name__])
if WHO in cl_fall.READY:
    cl_fall.add(sys.modules[__name__])
if WHO == "crew":                       # the summit, the podium and the start: the old in-file loops, by their old names (C3)
    import cl_extra
    cl_extra.add(sys.modules[__name__])
    import cl_five                          # the new Summit Club's seven big moments (crew5-moves)
    cl_five.add(sys.modules[__name__])
