# cl_extra.py - the crew's loops for the summit, the podium and the start (C3: the game plays them by these old names from the clip file):
#   ledge_idle 2.4 s   standing at the start, on a ledge, 4th on the podium: breathes, looks along the wall, shifts his weight
#   cheer_summit 1.0 s places 1-3: both fists up in a wide V (an arm straight up would sink into the helmet), two pumps, knees bouncing
#   summit_walk 1.0 s  walking onto the top, in place: two steps; the game moves him at 0.8 m/s, the planted foot slides back as fast
#   idle_hang          a quiet hang, the fingers' base pose (climb_hang_L)
# Feet on the ground under the hips (the game stands him and moves him; the clips carry the turns only, as all of ours).
import math

RK = 1.69
IDLE_T, CHEER_T, WALK_T = 2.4, 1.0, 1.0
WALK_V = 0.8 / RK                     # file units a second


def add(M):
    Z, BASE = M.Z, M.BASE
    HIP, SH, ARM, LEG, SX, UX, HY0, FZ, TOE = Z["hip"], Z["sh"], Z["arm"], Z["leg"], Z["shx"], Z["uplegx"], Z["hy0"], Z["fz"], Z["toe"]
    TR = SH - HIP
    SY = 24 if TOE < 0.14 else 36
    DROP = 0.034                                            # soft knees: the hips this much under their rest
    AY = HY0 - 0.006                                        # the ankles, just in front of the hips
    AX = max(0.066, UX * 0.98)
    STH = HIP - DROP
    HAX, HAZ = max(SX + 0.30 * ARM, UX + 0.105), STH + TR - 0.80 * ARM
    STAND = dict(BASE, hx=0.0, hy=0.0, hz=-DROP, hyaw=0, hpitch=-2, htilt=0, syaw=0, spitch=-5, stilt=0, nlook=4, nturn=0, ntilt=0)
    for s, g in (("L", 1), ("R", -1)):
        STAND.update({"ax" + s: g * HAX, "ay" + s: AY - 0.012, "az" + s: HAZ, "g" + s: 0.0, "c" + s: -6, "u" + s: 0.0, "j" + s: 0.0,
                      "fx" + s: g * AX, "fy" + s: AY, "fz" + s: FZ, "q" + s: 0, "y" + s: SY, "k" + s: 0.42})
    per = lambda T: (lambda ts, ys: (lambda f: (lambda t: f(t % T)))(M.pchip(ts, ys)))

    # ---- ledge_idle: one slow breath, a look left and right, the weight over to the left foot and back
    breath = per(IDLE_T)([0, 0.9, 1.6, 2.4], [0, 1, 0.2, 0])
    look = per(IDLE_T)([0, 0.5, 0.9, 1.5, 1.9, 2.4], [0, 1, 1, -1, -1, 0])
    shift = per(IDLE_T)([0, 0.6, 1.4, 2.0, 2.4], [0, 0, 1, 0, 0])

    def idle(t):
        b, l, w = breath(t), look(t), shift(t)
        p = dict(STAND)
        p["hz"] += 0.004 * b - 0.006 * w
        p["hx"] += 0.012 * w
        p["htilt"] += -3 * w
        p["stilt"] += 2.5 * w
        p["spitch"] += -3 * b
        p["syaw"] += 4 * l
        p["nturn"] += 22 * l
        p["nlook"] += 6 * b
        for q, g in (("L", 1), ("R", -1)):
            p["az" + q] += 0.010 * b
            p["ax" + q] += 0.012 * w
            p["c" + q] += 6 * b
        return p, 0.0

    # ---- cheer_summit: fists up in a wide V, two pumps a second, knees bouncing with them
    def cheer(t):
        f = 2 * math.pi * 2 * t / CHEER_T
        pump = 0.5 - 0.5 * math.cos(f)                      # 0 high, 1 down
        p = dict(STAND)
        p["hz"] += -0.030 * pump
        p["spitch"] += 8 - 6 * pump
        p["nlook"] += 18 - 6 * pump
        p["ntilt"] += 4 * math.sin(f / 2)
        for q, g in (("L", 1), ("R", -1)):
            p["ax" + q] = g * (SX + (0.66 - 0.10 * pump) * ARM)
            p["az" + q] = STH + TR + (0.78 - 0.34 * pump) * ARM - 0.030 * pump
            p["ay" + q] = AY - 0.04
            p["c" + q] = 70
            p["w" + q] = 10 * g * math.sin(f)
        return p, 0.0

    # ---- summit_walk: two steps in place; a planted foot slides back at the game's walking speed
    STANCE = 0.6
    SL = WALK_V * WALK_T * STANCE                            # how far a planted foot slides back
    def walk(t):
        u = (t % WALK_T) / WALK_T
        p = dict(STAND)
        f = 2 * math.pi * 2 * u
        p["hz"] += -0.010 + 0.010 * math.cos(f)              # down at each contact
        p["hyaw"] += 5 * math.sin(2 * math.pi * u)
        p["syaw"] += -8 * math.sin(2 * math.pi * u)
        p["htilt"] += 2 * math.sin(2 * math.pi * u)
        p["spitch"] += 4
        p["nlook"] += 2
        for q, g, ph in (("L", 1, 0.0), ("R", -1, 0.5)):
            v = (u - ph) % 1.0
            if v < STANCE:                                   # on the ground, from in front to behind
                y, z, k = AY - SL / 2 + SL * v / STANCE, FZ, 0.30
            else:                                            # swinging forward, lifted
                s = (v - STANCE) / (1 - STANCE)
                e = s * s * (3 - 2 * s)
                y, z, k = AY + SL / 2 - SL * e, FZ + 0.055 * math.sin(math.pi * s), 0.30 + 0.5 * math.sin(math.pi * s)
            p["fy" + q], p["fz" + q], p["k" + q] = y - 0.03, z, k
            sw = math.cos(2 * math.pi * (u - ph))               # the arm swings against its leg
            p["ay" + q] = AY - 0.012 + 0.10 * ARM * sw
            p["az" + q] = HAZ + 0.03 * ARM * abs(sw)
        return p, 0.0

    M.CLIPS["ledge_idle"] = (IDLE_T, 30, idle)
    M.CONTACTS["ledge_idle"] = {"footL": [0, IDLE_T], "footR": [0, IDLE_T]}
    M.CLIPS["cheer_summit"] = (CHEER_T, 30, cheer)
    M.CONTACTS["cheer_summit"] = {"footL": [0, CHEER_T], "footR": [0, CHEER_T]}
    M.CLIPS["summit_walk"] = (WALK_T, 30, walk)
    M.CONTACTS["summit_walk"] = {}
    M.CLIPS["idle_hang"] = M.CLIPS["climb_hang_L"]
    M.CONTACTS["idle_hang"] = M.CONTACTS.get("climb_hang_L", {})
    M.CHAINS += [("ledge_idle", "ledge_idle"), ("cheer_summit", "cheer_summit"), ("summit_walk", "summit_walk"), ("idle_hang", "idle_hang")]
