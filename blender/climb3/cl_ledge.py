# cl_ledge.py - the clips at a ledge: ledge_up_L, ledge_up_ice_L, ledge_stand, ledge_on_L, ledge_on_ice_L (numbers: C3's LEDGE-SPEC.md).
# cl_moves calls add(). Keys are absolute, in this climber's own size: heights from the ledge's top (LZ), depths from the wall's plane (WY),
# the body from shoulder, hip, arm and leg lengths. The root stays at the row of the hang below the edge: the hips' path has the same zero as climb_hang_L.
# The rock leans out over the shoes (measured in the game): the shoes go in under it, the body stays outside (SHOES, BODY).
import math

RK = 1.69
READY = ("foxino", "bear", "rob", "hare", "crew")                       # climbers whose ledge clips are delivered
UP_T, ON_T, STAND_T = 1.30, 0.50, 2.0
FOUR, FOUR_ICE = (0.0, -0.17, 1.50), (0.0, -0.068, 1.374)             # m: the hang four rows up, against the one under the edge (side, out, up)


SHOES = {"foxino": -0.108, "bear": -0.102, "rob": -0.108, "hare": -0.069, "crew": -0.108}   # m, further in than "toes at the wall's plane": the tips come to -0.06 / -0.07
BODY = {"foxino": -0.032, "bear": 0.0, "rob": 0.0, "hare": -0.020, "crew": -0.032}      # m, the hips against the same line: knees, belly and hands stay outside -0.03


def add(M):
    Z, STEP, BASE = M.Z, M.STEP, M.BASE
    HX, HY, HZ = M.fit("axL", M.HX), M.fit("ayL", M.HY), M.fit("azL", M.HZ)
    HIP, SH, ARM, LEG, SX, UX = Z["hip"], Z["sh"], Z["arm"], Z["leg"], Z["shx"], Z["uplegx"]
    TR = SH - HIP                                                    # shoulders over hips
    LZ = HZ + 0.05 / RK                                              # the ledge's top
    WY = HY - 0.25 / RK                                              # the wall behind it (out = 0)
    EY = HY                                                          # the edge, where the hands hold
    FZ, FY0, TOE, BELLY, HY0 = Z["fz"], Z["fy0"], Z["toe"], Z["belly"], Z["hy0"]
    out = lambda o: WY + o / RK
    hz = lambda z: z - HIP
    hy = lambda y: y - HY0
    sm = lambda x: x * x * (3 - 2 * x)

    # ---- standing: soles on the top, toes just off the wall and turned out, knees soft, leaning back a little, looking up at the wall
    SY = 24 if TOE < 0.14 else 36
    AY = WY + TOE * math.cos(math.radians(SY)) + 0.006 + SHOES[M.WHO] / RK      # the ankle
    AX = max(0.066, UX * 0.98)
    M.STAND_OUT = (AY - WY) * RK
    OFFW = (BODY[M.WHO] - SHOES[M.WHO]) / RK + (max(0.0, BELLY + 0.014 - TOE * math.cos(math.radians(SY)) - 0.006) if M.WHO == "bear" else 0.0)      # the hips behind the feet
    SHORT = M.WHO == "rob"                              # his short legs
    LOW = LEG - math.sqrt(LEG * LEG - OFFW * OFFW) + (0.004 if SHORT else 0.0)                      # the legs lean: that much lower
    STH = LZ + HIP - 0.019 - LOW - (0.015 if M.WHO == "crew" else 0.0)        # the hips (the crew's long straight leg: knees a little softer)
    HAX, HAZ = max(SX + 0.52 * ARM, UX + 0.120), STH + TR - 0.74 * ARM                # the hands: hanging loose, a bit out from the sides
    STAND = dict(BASE, hx=0.0, hy=hy(AY + 0.006 + OFFW), hz=hz(STH), hyaw=0, hpitch=-2, htilt=0, syaw=0, spitch=-9, stilt=0, nlook=16, nturn=0, ntilt=0)
    for s, g in (("L", 1), ("R", -1)):
        STAND.update({"ax" + s: g * HAX, "ay" + s: AY + OFFW - 0.012, "az" + s: HAZ, "g" + s: 0.0, "c" + s: -6, "u" + s: 0.0, "j" + s: 0.0,
                      "fx" + s: g * AX, "fy" + s: AY, "fz" + s: LZ + FZ, "q" + s: 0, "y" + s: SY, "k" + s: 0.42})
    M.STAND = STAND

    def raw(first, last, dur, keys):
        o = {}
        for k in first:
            ks = [(0.0, first[k])] + keys.get(k, []) + [(dur, last[k])]
            o[k] = M.pchip([t for t, _ in ks], [v for _, v in ks])
        return o

    # ---- ledge_stand, 2.0 s: shakes both hands out, bouncing (0..0.6), looks up left and right along the way he will go, one deep breath
    env = M.pchip([0.0, 0.10, 0.45, 0.66, 2.0], [0, 1, 1, 0, 0])
    look = M.pchip([0.0, 0.14, 0.60, 0.78, 1.14, 1.34, 1.66, 1.90, 2.0], [0, 0.25, 0.25, 1, 1, -1, -1, 0, 0])
    high = M.pchip([0.0, 0.16, 0.60, 0.80, 1.60, 1.90, 2.0], [0, 0.4, 0.5, 1, 1, 0, 0])
    breath = M.pchip([0.0, 0.70, 1.25, 1.85, 2.0], [0, 0, 1, 0, 0])

    def stand(t):
        e, f = env(t), 2 * math.pi * 5.0 * t
        s, late = e * math.sin(f), e * math.sin(f - 1.1)
        b = e * (1 - math.cos(2 * math.pi * t / 0.30)) / 2           # two bounces
        l, h, c = look(t), high(t), breath(t)
        p = dict(STAND)
        p["hz"] += -0.055 * LEG / 0.245 * b + 0.006 * LEG / 0.245 * c
        p["hx"] += 0.020 * LEG / 0.245 * l
        p["htilt"] += 5 * l + 4 * s
        p["hyaw"] += 4 * l
        p["syaw"] += 7 * l
        p["stilt"] += -5 * l - 3 * s
        p["spitch"] += 4 * b - 4 * c
        p["nturn"] += 26 * l
        p["ntilt"] += 5 * l
        p["nlook"] += 24 * h - 6 * b
        for q, g in (("L", 1), ("R", -1)):
            p["ax" + q] += g * (0.42 * ARM * e + 0.05 * ARM * s) + 0.016 * l
            p["az" + q] += 0.62 * ARM * e + 0.24 * ARM * s * g + 0.012 * c
            p["ay" + q] += 0.008 * e
            p["w" + q] += 42 * late * g
            p["c" + q] += 12 * e + 5 * s * g + 4 * c
        return p, 0.0

    M.CLIPS["ledge_stand"] = (STAND_T, 30, stand)
    M.CONTACTS["ledge_stand"] = {"footL": [0, STAND_T], "footR": [0, STAND_T]}

    # ---- ledge_up_L, 1.30 s: hangs in the left arm; the right hand slaps onto the edge; a dip under both; the pull, chin over the edge, legs swinging;
    # turns over into the press, long arms, hips on the edge; the right knee swings out and over, foot down; up on it, the left foot follows; tall, settles
    GX = max(HX * 0.93, SX + 0.035)                                  # the right hand's place on the edge
    PZ, PY = LZ + 0.030, EY - 0.022                                  # the wrists in the press, palms on the top
    DIP = LZ - TR - 1.30 * ARM
    CHIN = LZ - TR + 0.06 * ARM
    PRESS = LZ + 0.90 * ARM - TR * 0.88
    KNEE = LZ + FZ + (0.46 if M.WHO in ("bear", "crew") else 0.34) * LEG        # Bruno's and the crew's thick legs cannot fold so far
    BY = EY + BELLY + 0.030                                          # the belly just clears the edge
    TK = LZ + HIP - 0.003 - LOW - (0.015 if M.WHO == "crew" else 0.0)     # tall
    FR, FL = min(AX * 1.9, AX + 0.065), AX
    OFF = LZ + HIP - 0.36 * LEG + TR - 1.20 * ARM                    # the hands as they come off, under the rising shoulders

    def up_keys(H, AY=AY):
        K = {
            "hx": [(0.14, 0.022), (0.30, 0.010), (0.42, 0.0), (0.60, 0.0), (0.76, 0.012), (0.92, -0.020), (1.06, -0.030), (1.18, 0.0)],
            "hy": [(0.16, hy(BY) + 0.012), (0.40, hy(BY) + 0.044), (0.58, hy(BY) + 0.006), (0.74, hy(BY) + 0.010), (0.90, hy(EY + 0.062)), (1.04, hy(AY + 0.062) + OFFW / 2), (1.18, hy(AY) + 0.004 + OFFW)],
            "hz": [(0.14, H["hz"] - 0.030), (0.28, H["hz"] + 0.012), (0.40, hz(DIP)), (0.58, hz(CHIN)), (0.74, hz(PRESS)), (0.90, hz(KNEE)), (1.03, hz(LZ + HIP - 0.36 * LEG)), (1.17, hz(TK))],
            "hyaw": [(0.14, 8), (0.30, -4), (0.44, 0), (0.62, 0), (0.80, 14), (0.95, 10), (1.10, 2)],
            "htilt": [(0.14, 12), (0.32, 0), (0.45, 0), (0.60, 0), (0.76, 9), (0.92, 7), (1.08, 2)],
            "hpitch": [(0.16, 0), (0.40, 14), (0.58, -4), (0.74, 14), (0.90, 12), (1.05, 6), (1.18, -4)],
            "syaw": [(0.14, -16), (0.32, 4), (0.44, 0), (0.80, -4), (1.10, 0)],
            "stilt": [(0.14, -24), (0.32, -6), (0.44, 0), (0.60, 0), (0.78, -10), (0.94, -12), (1.10, 0)],
            "spitch": [(0.16, -2), (0.40, 8), (0.58, 6), (0.74, 6), (0.90, 6), (1.05, 0), (1.18, -13)],
            "nlook": [(0.14, 26), (0.30, 30), (0.42, 14), (0.58, 20), (0.74, 12), (0.90, 6), (1.05, 16), (1.18, 26)],
            "nturn": [(0.16, -8), (0.34, 0), (0.80, -10), (1.00, -6), (1.14, 0)],
            "ntilt": [(0.14, -20), (0.34, -4), (0.44, 0), (0.80, -8), (1.00, -4), (1.14, 0)],
            # the left hand: holds the edge, turns over, presses, comes off as he stands
            "axL": [(0.52, HX), (0.64, HX), (0.81, HX), (0.95, HX * 1.12), (1.15, HAX * 1.45)],
            "ayL": [(0.52, HY), (0.64, PY), (0.81, PY), (0.95, PY + 0.030), (1.15, AY + OFFW - 0.005)],
            "azL": [(0.52, HZ), (0.64, PZ), (0.81, PZ), (0.95, OFF), (1.15, HAZ + 0.120)],
            "gL": [(0.80, 1.0), (0.94, 0.0)], "jL": [(0.52, 0.0), (0.64, 1.0), (0.87, 1.0), (0.99, 0.0)],
            "cL": [(0.14, 34), (0.40, 34), (0.58, 12), (0.74, -4), (0.95, 0), (1.12, 8)],
            # the right hand: swings back down, up over the edge, slap
            "axR": [(0.12, H["axR"] * 0.96), (0.21, -GX * 1.10), (0.27, -GX * 1.03), (0.30, -GX), (0.52, -GX), (0.64, -GX), (0.75, -GX), (0.86, -GX * 1.30), (1.01, -GX * 1.30), (1.17, -HAX * 1.45)],
            "ayR": [(0.12, H["ayR"] + 0.060), (0.21, HY + 0.075), (0.27, HY - 0.004), (0.30, HY), (0.52, HY), (0.64, PY), (0.75, PY), (0.86, PY + 0.050), (1.01, PY + 0.040), (1.17, AY + OFFW - 0.005)],
            "azR": [(0.12, H["azR"] - 0.030), (0.21, HZ - 0.040), (0.27, HZ + 0.050), (0.30, HZ), (0.52, HZ), (0.64, PZ), (0.75, PZ), (0.86, PZ + 0.10), (1.01, OFF + 0.05), (1.17, HAZ + 0.120)],
            "gR": [(0.12, 0.0), (0.26, 1.0), (0.74, 1.0), (0.86, 0.0)], "jR": [(0.52, 0.0), (0.64, 1.0), (0.74, 1.0), (0.86, 0.0)],
            "cR": [(0.12, -12), (0.27, 34), (0.42, 34), (0.58, 12), (0.74, -4), (0.98, 0), (1.12, 8)],
        }
        hipz = M.pchip([0.0] + [t for t, _ in K["hz"]] + [UP_T], [H["hz"] + HIP] + [v + HIP for _, v in K["hz"]] + [STH])
        under = lambda t, d: (t, hipz(t) - d * LEG)                      # a hanging foot: d leg lengths under the hips
        K.update({
            # the right foot: off the rock as he drops into both arms, trails, kicks back in the pull, then out to the side and over
            "fxR": [(0.10, H["fxR"]), (0.24, -AX * 1.5), (0.42, -AX * 1.25), (0.58, -AX * 1.7), (0.72, -AX * 2.3), (0.80, -AX * 2.5), (0.89, -FR), (1.01, -FR), (1.19, -AX)],
            "fyR": [(0.10, H["fyR"]), (0.24, EY + 0.035), (0.42, EY + 0.050), (0.58, EY + 0.110), (0.72, EY + 0.090), (0.80, EY + 0.030), (0.89, AY + 0.010), (1.01, AY + 0.010), (1.19, AY)],
            "fzR": [(0.10, H["fzR"]), under(0.24, 0.86), under(0.42, 0.93), under(0.58, 0.72), under(0.72, 0.62), (0.80, LZ + FZ + 0.060), (0.89, LZ + FZ), (1.01, LZ + FZ), (1.11, LZ + FZ + 0.022), (1.19, LZ + FZ)],
            "qR": [(0.10, H["qR"]), (0.26, -26), (0.44, -14), (0.60, -48), (0.74, -30), (0.82, 6), (0.89, 0), (1.01, 0), (1.19, 0)],
            "yR": [(0.10, H["yR"]), (0.30, 20), (0.60, 24), (0.78, 48), (0.89, SY + 8), (1.01, SY + 8), (1.19, SY)],
            "kR": [(0.10, H["kR"]), (0.30, 0.8), (0.42, 1.15), (0.60, 1.05), (0.80, 1.1), (0.96, 0.85), (1.12, 0.5)],
            # the left foot: hangs, kicks back with the other, stays behind long, then up and over beside it
            "fxL": [(0.14, H["fxL"]), (0.28, AX * 1.2), (0.42, AX * 1.1), (0.58, AX * 1.2), (0.76, AX * 1.5), (0.92, AX * 1.6), (1.02, AX * 1.7), (1.12, FL)],
            "fyL": [(0.14, H["fyL"] + 0.02), (0.28, EY + 0.060), (0.42, EY + 0.055), (0.58, EY + 0.130), (0.76, EY + 0.150), (0.92, EY + 0.130), (1.02, EY + 0.045), (1.12, AY)],
            "fzL": [(0.14, H["fzL"]), under(0.28, 0.95), under(0.42, 0.95), under(0.58, 0.80), under(0.76, 0.90), under(0.92, 0.80), (1.02, LZ + FZ + 0.045), (1.12, LZ + FZ)],
            "qL": [(0.14, -22), (0.30, -32), (0.44, -18), (0.60, -52), (0.80, -46), (0.94, -36), (1.04, -4), (1.12, 0)],
            "yL": [(0.30, 8), (0.60, 10), (0.90, 14), (1.12, SY)],
            "kL": [(0.30, 0.7), (0.42, 1.15), (0.60, 1.0), (0.95, 0.8), (1.14, 0.42)],
        })
        return K

    H = dict(M.fitted(M.HANG), jL=0.0, jR=0.0)
    K = up_keys(H)
    _U = raw(H, STAND, UP_T, K)
    M.CLIPS["ledge_up_L"] = (UP_T, 60, lambda t: ({k: f(t) for k, f in _U.items()}, 0.0))
    M.CONTACTS["ledge_up_L"] = {"handL": [0, 0.52], "handR": [0.30, 0.52], "handL2": [0.64, 0.81], "handR2": [0.64, 0.75], "footR": [0, 0.10], "footR2": [0.89, 1.01], "footR3": [1.19, UP_T], "footL2": [1.12, UP_T]}

    # ---- ledge_up_ice_L: the same out of ice_hang_L, an axe in each hand: the right one swings over the edge, then the left one turns over; both lie on
    # the top with the picks down; he pulls and presses on them. The summit has free ground ahead: he stands 0.07 m further in
    I = dict(M.fitted(M.ICE), jL=0.0, jR=0.0)
    IN = 0.07 / RK
    TOP = dict(STAND, hy=STAND["hy"] - IN)
    for s in "LR":
        TOP["ay" + s] -= IN
        TOP["fy" + s] -= IN
        TOP.update({"m" + s: 1.0, "b" + s: -78.0, "o" + s: 8.0})
    KI = up_keys(I, AY - IN)
    if SHORT:
        KI["hy"][4] = (0.90, hy(EY + 0.062 - IN))
    KI["hz"][0] = (0.14, I["hz"] - 0.018)
    KI["azL"][0:2] = [(0.30, HZ), (0.42, HZ + 0.012), (0.52, HZ + 0.012), (0.64, PZ)]
    KI["axR"][0:1] = [(0.06, I["axR"]), (0.13, I["axR"] * 1.12)]
    KI["ayR"][0:1] = [(0.06, I["ayR"]), (0.13, I["ayR"] + 0.120)]
    KI["azR"][0:1] = [(0.06, I["azR"]), (0.13, I["azR"] + 0.020)]
    KI["jL"], KI["jR"] = [], []
    KI["gR"][0:2] = [(0.06, 1.0), (0.14, 0.0), (0.26, 1.0)]
    for k in ("fx", "fy", "fz", "q", "y", "k"):
        KI[k + "L"].insert(0, (0.07, I[k + "L"]))
    KI["bL"] = [(0.30, 0.0), (0.42, -62.0), (0.88, -70.0), (1.05, -50.0)]
    KI["bR"] = [(0.06, 0.0), (0.18, 50.0), (0.29, -62.0), (0.75, -70.0), (0.95, -50.0)]
    KI["oL"] = [(0.88, 0.0), (1.05, 16.0)]
    KI["oR"] = [(0.06, 0.0), (0.17, 24.0), (0.29, 0.0), (0.75, 0.0), (0.95, 20.0)]
    _UI = raw(I, TOP, UP_T, KI)
    M.CLIPS["ledge_up_ice_L"] = (UP_T, 60, lambda t: ({k: f(t) for k, f in _UI.items()}, 0.0))
    M.CONTACTS["ledge_up_ice_L"] = {"handL": [0, 0.30], "handR": [0, 0.06], "handR2": [0.30, 0.52], "handL2": [0.42, 0.52], "handL3": [0.64, 0.81], "handR3": [0.64, 0.75], "footR": [0, 0.07], "footL": [0, 0.05],
                                    "footR2": [0.89, 1.01], "footL2": [1.12, UP_T], "footR3": [1.19, UP_T]}

    # ---- ledge_on_L, 0.50 s: a quick crouch, arms back; springs up; the left hand takes the hold four rows up, the feet land on the rock
    def higher(p, four):
        v = [x / RK for x in four]
        o = dict(p)
        o["hy"] += v[1]
        o["hz"] += v[2]
        for s in "LR":
            o["ay" + s] += v[1]
            o["az" + s] += v[2]
            o["fy" + s] += v[1]
            o["fz" + s] += v[2]
        return o

    def on_keys(E):
        TX, TY, TZ = E["axL"], E["ayL"], E["azL"]
        O = {
            "hx": [(0.12, -0.012), (0.26, 0.010)],
            "hy": [(0.12, STAND["hy"] + (0.015 if SHORT else 0.050)), (0.24, STAND["hy"] + 0.030), (0.36, E["hy"] + 0.006)],
            "hz": [(0.12, STAND["hz"] - 0.34 * LEG), (0.19, STAND["hz"] - (0.13 if SHORT else 0.05) * LEG), (0.30, E["hz"] + 0.012), (0.36, E["hz"] + 0.030), (0.44, E["hz"] - 0.012)],
            "hyaw": [(0.12, -8), (0.28, 6)], "htilt": [(0.12, -4), (0.30, -4)], "hpitch": [(0.12, 14), (0.24, -6), (0.36, 4)],
            "syaw": [(0.12, 10), (0.30, -12)], "stilt": [(0.12, 6), (0.30, -10)], "spitch": [(0.12, 6), (0.24, -10), (0.36, -8)],
            "nlook": [(0.12, 30), (0.28, 32)], "ntilt": [(0.12, 0), (0.30, -8)],
            "axL": [(0.12, HAX * 1.10), (0.22, HAX * 1.05), (0.32, TX), (0.44, TX)],
            "ayL": [(0.12, STAND["ayL"] + 0.110), (0.22, STAND["ayL"] - 0.005), (0.32, TY), (0.44, TY)],
            "azL": [(0.12, HAZ - 0.060), (0.22, HAZ + 0.190), (0.32, TZ), (0.44, TZ)],
            "gL": [(0.16, 0.0), (0.30, 1.0)], "cL": [(0.12, -12), (0.24, 26), (0.34, 38)],
            "axR": [(0.12, -HAX * 1.15), (0.24, -HAX * 1.30), (0.36, E["axR"] * 1.12)],
            "ayR": [(0.12, STAND["ayR"] + 0.120), (0.24, STAND["ayR"] + 0.010), (0.36, E["ayR"] + 0.015)],
            "azR": [(0.12, HAZ - 0.050), (0.24, HAZ + 0.130), (0.36, E["azR"] + 0.040)],
            "cR": [(0.12, -14), (0.26, 14), (0.38, -2)],
            "fxL": [(0.17, AX), (0.28, AX * 1.1), (0.40, E["fxL"])], "fxR": [(0.17, -AX), (0.27, -AX * 1.6), (0.38, E["fxR"]), (0.44, E["fxR"])],
            "fyL": [(0.17, AY), (0.28, AY + 0.060), (0.40, E["fyL"] + 0.010)], "fyR": [(0.17, AY), (0.27, AY + 0.050), (0.38, E["fyR"]), (0.44, E["fyR"])],
            "fzL": [(0.17, LZ + FZ), (0.28, E["fzL"] - 0.030), (0.40, E["fzL"])], "fzR": [(0.17, LZ + FZ), (0.27, E["fzR"] - 0.080), (0.38, E["fzR"]), (0.44, E["fzR"])],
            "qL": [(0.13, 0), (0.24, -42), (0.40, -22)], "qR": [(0.13, 0), (0.22, -36), (0.36, 8)],
            "yR": [(0.17, SY), (0.36, E["yR"]), (0.44, E["yR"])], "yL": [(0.17, SY)], "kR": [(0.17, 0.5), (0.36, 0.66)],
        }
        return O

    E = higher(H, FOUR)
    O = on_keys(E)
    _O = raw(STAND, E, ON_T, O)
    M.CLIPS["ledge_on_L"] = (ON_T, 60, lambda t: ({k: f(t) for k, f in _O.items()}, 0.0))
    M.CONTACTS["ledge_on_L"] = {"footL": [0, 0.17], "footR": [0, 0.17], "handL": [0.32, ON_T], "footR2": [0.38, ON_T]}

    # ---- ledge_on_ice_L: the same onto the ice: the left axe hits, the right one, the right boot kicks in, the left one
    E2 = higher(I, FOUR_ICE)
    O2 = on_keys(E2)
    O2["gR"] = [(0.18, 0.0), (0.40, 1.0)]
    O2["mL"] = O2["mR"] = [(0.09, 1.0)]
    O2["bL"] = [(0.12, 10.0), (0.22, 50.0), (0.32, -4.0), (0.40, 0.0)]
    O2["bR"] = [(0.12, 10.0), (0.30, 46.0), (0.42, -4.0)]
    O2["oL"], O2["oR"] = [(0.22, 14.0), (0.32, 0.0)], [(0.30, 26.0), (0.42, 0.0)]
    O2["axR"] = [(0.12, -HAX * 1.15), (0.28, E2["axR"] * 1.14), (0.42, E2["axR"])]
    O2["ayR"] = [(0.12, STAND["ayR"] + 0.090), (0.28, E2["ayR"] + 0.120), (0.42, E2["ayR"])]
    O2["azR"] = [(0.12, HAZ - 0.050), (0.28, E2["azR"] + 0.030), (0.42, E2["azR"])]
    O2["fxL"], O2["fyL"], O2["fzL"] = [(0.17, AX), (0.30, AX * 1.1), (0.44, E2["fxL"])], [(0.17, AY), (0.33, AY + 0.070), (0.44, E2["fyL"])], [(0.17, LZ + FZ), (0.32, E2["fzL"] - 0.020), (0.44, E2["fzL"])]
    O2["qL"] = [(0.13, 0), (0.24, -36), (0.36, -8), (0.44, 6)]
    _O2 = raw(STAND, E2, ON_T, O2)
    M.CLIPS["ledge_on_ice_L"] = (ON_T, 60, lambda t: ({k: f(t) for k, f in _O2.items()}, 0.0))
    M.CONTACTS["ledge_on_ice_L"] = {"footL": [0, 0.17], "footR": [0, 0.17], "handL": [0.32, ON_T], "handR": [0.42, ON_T], "footR2": [0.38, ON_T], "footL2": [0.44, ON_T]}
    M.LEDGE = dict(top=LZ, wall=WY, edge=EY, four=[x / RK for x in FOUR], TOP=TOP)
    M.CHAINS += [("climb_hang_L", "ledge_up_L"), ("ledge_up_L", "ledge_stand"), ("ledge_stand", "ledge_stand"), ("ledge_stand", "ledge_on_L"), ("ledge_on_L", "climb_hang_L"),
                 ("ice_hang_L", "ledge_up_ice_L"), ("ledge_on_ice_L", "ice_hang_L")]
    M.SHIFT = {("ledge_on_L", "climb_hang_L"): [x / RK for x in FOUR], ("ledge_on_ice_L", "ice_hang_L"): [x / RK for x in FOUR_ICE]}
