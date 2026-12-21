# cl_fall.py - the big fall after the third mistake (numbers: C3's FALL-SPEC.md): climb_fall_start_L 0.75 s, climb_fall 1.0 s loop, climb_fall_land 0.5 s.
# The hold broke (climb_drop_L at 0.32 s): he drops, arms and legs fly up; the right hand gets the rope; the rope pulls tight, everything swings down, he bounces;
# slides down leaning out from the rope, the left arm waving wide, the legs running in the air; lands on the ledge: soft knees, arms out, ledge_stand.
# ice_fall_*: the same with an axe in each hand, held outwards.
# Free hands are keyed from the moving shoulder in arm lengths, free feet from the moving hip joint in leg lengths: the same keys fit every climber.
import math
from mathutils import Vector
from cl_rig import yaw, tilt, pitch

RK = 1.69
START_T, LOOP_T, LAND_T, BREAK = 0.75, 1.0, 0.50, 0.32
OUT_FALL, OUT_SLIDE = 0.63, 0.51       # m, the hips from the wall
ROPE = 0.12 / RK                       # the rope in front of the hips' plane, at the hand's height
READY = ("foxino", "bear", "rob", "hare", "crew")     # climbers whose falls are delivered


def add(M):
    Z = M.Z
    HIP, SH, ARM, LEG, SX, UX, HY0 = Z["hip"], Z["sh"], Z["arm"], Z["leg"], Z["shx"], Z["uplegx"], Z["hy0"]
    TR = SH - HIP
    SIDES = (("L", 1), ("R", -1))
    GRIP = TR + {"foxino": 1.42, "bear": 1.34, "rob": 1.52, "hare": 1.42, "crew": 0.15}[M.WHO] * ARM           # the hand on the rope, over the hips (the crew: in front of the chest - an arm straight up would sink into the helmet)
    lean = 0.25 if M.WHO == "crew" else 1.0           # (the crew's big arms: he hangs more upright, his head clear of the arm on the rope)
    AWAY = {"rob": 7, "hare": 4, "crew": -8}.get(M.WHO, 0)          # the head further from the arm on the rope
    SPREAD = 0.45 if M.WHO == "crew" else 0.0
    RX, RY = (0.02, 0.22) if M.WHO == "crew" else (0.0, 0.0)          # his hand on the rope: a little to his right and in front of the helmet
    DOWN = 0.80 if M.WHO != "rob" else 0.68           # the legs reaching for the ledge

    def joints(p):
        H = Vector((p["hx"], p["hy"] + HY0, HIP + p["hz"]))
        R1 = yaw(p["hyaw"]) @ tilt(p["htilt"]) @ pitch(p["hpitch"])
        R2 = R1 @ yaw(p["syaw"]) @ tilt(p["stilt"]) @ pitch(p["spitch"])
        B = H + R1 @ Vector((0, 0, 0.25 * TR))
        return H, {s: B + R2 @ Vector((g * SX, 0, 0.75 * TR)) for s, g in SIDES}, {s: H + R1 @ Vector((g * UX, 0, 0)) for s, g in SIDES}

    def units(p, rise=0.0):
        """hands and feet of a pose, from their joints"""
        u = {**ZERO, **p, "rp": 0.0, "pin": 0.0}
        H, A, L = joints(p)
        for s, g in SIDES:
            for c, J, k in (("a", A, ARM), ("f", L, LEG)):
                v = (Vector((p[c + "x" + s], p[c + "y" + s], p[c + "z" + s] - rise)) - J[s]) / k
                u[c + "x" + s], u[c + "y" + s], u[c + "z" + s] = v
        return u

    def pose(u, rise=0.0, feet=None):
        p = dict(u)
        rp, pin = p.pop("rp"), p.pop("pin")
        H, A, L = joints(p)
        for s, g in SIDES:
            for c, J, k in (("a", A, ARM), ("f", L, LEG)):
                v = J[s] + k * Vector((u[c + "x" + s], u[c + "y" + s], u[c + "z" + s]))
                if c == "a" and SPREAD:                  # the crew's thick upper arm: a raised hand goes wider, the helmet stays clear
                    v.x += g * SPREAD * max(0.0, v.z - A[s].z)
                if c == "a" and s == "R":
                    v = v.lerp(Vector((-RX, H.y - ROPE - RY, H.z + GRIP)), rp)
                if c == "f" and feet:
                    v = v.lerp(feet[s], pin)
                p[c + "x" + s], p[c + "y" + s], p[c + "z" + s] = v.x, v.y, v.z + rise
        return p

    def curves(first, last, dur, keys, before=None, after=None):
        """before, after: (time outside the clip, pose), so that it runs through the seam with the loop's speed"""
        o = {}
        for k in first:
            ks = ([(before[0], before[1][k])] if before else []) + [(0.0, first[k])] + keys.get(k, []) + [(dur, last[k])] + ([(after[0], after[1][k])] if after else [])
            o[k] = M.pchip([t for t, _ in ks], [v for _, v in ks])
        return o

    def arm(s, ks):
        """[(t, degrees over the horizontal, reach, y)] -> keys"""
        g = 1 if s == "L" else -1
        return {"ax" + s: [(t, g * r * math.cos(math.radians(a))) for t, a, r, y in ks], "ay" + s: [(t, y) for t, a, r, y in ks],
                "az" + s: [(t, r * math.sin(math.radians(a))) for t, a, r, y in ks]}

    def leg(s, ks):
        """[(t, out, back, down)] -> keys"""
        g = 1 if s == "L" else -1
        return {"fx" + s: [(t, g * x) for t, x, y, z in ks], "fy" + s: [(t, y) for t, x, y, z in ks], "fz" + s: [(t, -z) for t, x, y, z in ks]}

    ZERO = {**M.BASE, **{k + s: 0.0 for k in M.cl_rig.SIDE_KEYS for s in "LR"}}

    M.WAY, M.MARKS = {}, getattr(M, "MARKS", {})

    def make(pre, ice, WALL):
        hy_of = lambda out: out / RK + WALL - HY0

        # ---- climb_fall: two strides, two waves and one swing round the rope a second
        def loop(t):
            w = 2 * math.pi * t / LOOP_T
            s1, s2, c2 = math.sin(w), math.sin(2 * w), math.cos(2 * w)
            th = math.radians(8 + 36 * s2)
            u = dict(ZERO, rp=1.0, pin=0.0, hx=0.010 * s1, hy=hy_of(OUT_SLIDE), hz=0.010 * (c2 - 1),
                     hyaw=12 * math.sin(w - 0.4), htilt=lean * (23 + 5 * s1), hpitch=-4 + 3 * s2, syaw=-6 * s1, stilt=lean * (16 + 4 * math.sin(w - 0.6)), spitch=-4 + 3 * c2,
                     nlook=2 + 12 * math.sin(w + 1.0), nturn=16 + 8 * math.sin(w - 0.8), ntilt=13 + AWAY + 7 * math.sin(w - 1.0),
                     axL=1.58 * math.cos(th), ayL=-0.10 + 0.12 * c2, azL=1.58 * math.sin(th), gL=0.0, cL=10 + 14 * s2, wL=30 * math.sin(2 * w - 1.2),
                     axR=0.4, ayR=-0.4, azR=1.1, gR=1.0, cR=34.0, wR=0.0)
            if ice:                                  # the axes: up and outwards, away from the head
                u.update(mL=1.0, mR=1.0, bL=0.0, bR=0.0, oL=62 + 16 * math.sin(2 * w - 0.9), oR=34.0 + 4 * s1)
            for s, g, f in (("L", 1, 2 * w + 0.5), ("R", -1, 2 * w + 0.5 + math.pi)):
                a, b = math.sin(f), math.cos(f)
                u.update({"fx" + s: g * (0.40 + 0.28 * a) - 0.05, "fy" + s: 0.06 + 0.36 * b, "fz" + s: -(0.68 - 0.25 * a),
                          "q" + s: -24 - 20 * b, "y" + s: 28 + 12 * a, "k" + s: 0.78})
            return u

        M.CLIPS[pre + "_fall"] = (LOOP_T, 60, lambda t: (pose(loop(t % LOOP_T)), 0.0))
        M.CONTACTS[pre + "_fall"] = {}

        # ---- climb_fall_start_L
        p0, r0 = M.CLIPS[pre + "_drop_L"][2](BREAK)
        U0 = units(p0, r0)
        UP = M.pchip([0.0, 0.07, 0.14, 0.27, 0.40, 0.53, 0.67, 0.75, 0.83], [0.0, -0.10, -0.40, -0.97, -1.19, -0.98, -1.12, -1.167, -1.167])
        K = {
            "hx": [(0.14, 0.0), (0.40, 0.012), (0.55, -0.008)],
            "hy": [(0.12, hy_of(0.50)), (0.27, hy_of(OUT_FALL)), (0.40, hy_of(0.60)), (0.55, hy_of(0.57))],
            "hz": [(0.12, 0.0), (0.40, 0.0)],
            "hyaw": [(0.12, -10), (0.26, 12), (0.41, -8), (0.55, 10)],
            "htilt": [(0.12, -7), (0.26, 14), (0.41, 26), (0.55, 17)],
            "hpitch": [(0.12, -8), (0.26, 4), (0.41, 16), (0.55, -10)],
            "syaw": [(0.12, 8), (0.26, -6), (0.41, 6)],
            "stilt": [(0.12, 7), (0.26, 12), (0.41, 16), (0.55, 14)],
            "spitch": [(0.12, -14), (0.26, -10), (0.41, 14), (0.55, -14)],
            "nlook": [(0.10, 28), (0.25, -14), (0.42, -26), (0.56, 20)],
            "nturn": [(0.12, 0), (0.41, 6)],
            "ntilt": [(0.12, -8), (0.26, 8 + AWAY), (0.42, 24), (0.56, 6 + AWAY)],
            "gL": [(0.08, 0.0), (0.60, 0.0)], "cL": [(0.12, 26), (0.26, 38), (0.41, -12), (0.55, 26)], "wL": [(0.12, -24), (0.27, 26), (0.42, -26), (0.56, 24)],
            "gR": [(0.08, 0.0), (0.18, 0.4), (0.26, 1.0)], "cR": [(0.12, 30), (0.26, 36), (0.41, 48), (0.55, 30)], "wR": [(0.10, -20), (0.22, 0)],
            "rp": [(0.12, 0.0), (0.25, 1.0), (0.60, 1.0)],
            "qR": [(0.13, -14), (0.26, -46), (0.41, -40), (0.55, -10)], "qL": [(0.13, -44), (0.26, -12), (0.41, -44), (0.55, -38)],
            "yR": [(0.13, 40), (0.41, 10), (0.55, 36)], "yL": [(0.13, 30), (0.26, 40), (0.41, 10), (0.55, 30)],
            "kR": [(0.13, 0.85), (0.41, 0.4), (0.55, 0.8)], "kL": [(0.13, 0.85), (0.41, 0.4), (0.55, 0.8)],
            **arm("L", [(0.07, 40, 1.45, 0.05), (0.15, 12, 1.55, 0.10), (0.27, 40, 1.58, 0.0), (0.41, -40, 1.45, 0.0), (0.56, 38, 1.58, -0.05)]),
            **arm("R", [(0.07, 52, 1.45, 0.10), (0.15, 48, 1.45, 0.05), (0.27, 80, 1.30, -0.30)]),
            **leg("R", [(0.13, 0.74, 0.05, 0.42), (0.26, 0.34, 0.40, 0.74), (0.41, 0.14, 0.16, 0.95), (0.55, 0.66, 0.10, 0.50)]),
            **leg("L", [(0.13, 0.36, 0.38, 0.74), (0.26, 0.76, 0.00, 0.44), (0.41, 0.22, 0.10, 0.94), (0.55, 0.46, 0.34, 0.66)]),
        }
        if ice:
            K.update(oR=[(0.10, 48), (0.26, 34), (0.42, 26)], oL=[(0.15, 74), (0.27, 56), (0.42, 84), (0.56, 56)], bR=[(0.12, 8), (0.26, 0)], bL=[(0.15, 14), (0.41, 0)])
        _S = curves(U0, loop(0.0), START_T, K, after=(START_T + 0.08, loop(0.08)))

        def start(t):
            u = {k: f(t) for k, f in _S.items()}
            rise = UP(t) / RK + p0["hz"] - u["hz"]
            return pose(u, rise), rise

        M.CLIPS[pre + "_fall_start_L"] = (START_T, 60, start)
        M.CONTACTS[pre + "_fall_start_L"] = {}

        # ---- climb_fall_land: on the ledge of cl_ledge (its top, its wall)
        LZ, WY, ST = M.LEDGE["top"], M.LEDGE["wall"], M.STAND
        FEET = {s: Vector((ST["fx" + s], ST["fy" + s], ST["fz" + s])) for s, g in SIDES}
        over = lambda u: dict(u, hy=u["hy"] + WY - WALL, hz=ST["hz"] + 0.35 / RK + u["hz"])
        E = dict(units(ST), pin=1.0)
        S = lambda d: ST["hz"] + d * LEG
        KL = {
            "hx": [(0.25, 0.004), (0.34, -0.006)],
            "hy": [(0.12, hy_of(0.40) + WY - WALL), (0.24, ST["hy"] + 0.030), (0.34, ST["hy"] + 0.034), (0.43, ST["hy"] + 0.004)],
            "hz": [(0.13, S(0.0) + 0.18 / RK), (0.24, S(-0.06)), (0.335, S(-0.42)), (0.43, S(0.01))],
            "hyaw": [(0.14, 6), (0.27, -5), (0.38, 2)], "htilt": [(0.14, 8), (0.27, -5), (0.38, 3)], "hpitch": [(0.14, -8), (0.25, 2), (0.34, 16), (0.43, -4)],
            "syaw": [(0.25, 4)], "stilt": [(0.14, 5), (0.27, 4), (0.38, -3)], "spitch": [(0.14, -8), (0.25, 0), (0.34, 12), (0.43, -10)],
            "nlook": [(0.12, -22), (0.25, -18), (0.35, -6), (0.44, 18)], "nturn": [(0.20, 2), (0.36, 0)], "ntilt": [(0.14, 8), (0.28, -5), (0.39, 3)],
            "gR": [(0.06, 1.0), (0.13, 0.0)], "rp": [(0.05, 1.0), (0.16, 0.0)], "cL": [(0.13, 26), (0.26, 12), (0.35, 14)], "cR": [(0.13, 30), (0.26, 12), (0.35, 14)],
            "wL": [(0.16, -20), (0.30, 22), (0.42, -8)], "wR": [(0.16, -20), (0.30, 22), (0.42, -8)],
            "pin": [(0.05, 0.12), (0.24, 1.0)],
            "qL": [(0.13, 6), (0.24, 0)], "qR": [(0.13, 10), (0.24, 0)], "yL": [(0.24, ST["yL"])], "yR": [(0.24, ST["yR"])],
            "kL": [(0.24, 0.6), (0.34, 0.85)], "kR": [(0.24, 0.6), (0.34, 0.85)],
            **arm("L", [(0.12, 34, 1.55, 0.0), (0.25, 38, 1.50, 0.05), (0.34, 8, 1.50, 0.05), (0.43, -34, 1.20, 0.0)]),
            **arm("R", [(0.15, 54, 1.50, -0.05), (0.25, 38, 1.50, 0.05), (0.34, 6, 1.50, 0.05), (0.43, -34, 1.20, 0.0)]),
            **leg("L", [(0.12, 0.30, 0.10, DOWN), (0.24, 0.1, 0.0, 0.9)]), **leg("R", [(0.12, 0.30, 0.05, DOWN), (0.24, 0.1, 0.0, 0.9)]),
        }
        if ice:
            KL.update(mL=[(0.34, 1.0)], mR=[(0.34, 1.0)], oR=[(0.15, 52), (0.26, 60), (0.38, 74)], oL=[(0.13, 58), (0.26, 60), (0.38, 74)])
        if ice and M.WHO != "foxino":                # the axes sink before the hands let go of their aim (else a hand turns the long way round)
            KL.update(bL=[(0.25, 0.0), (0.42, -62.0)], bR=[(0.25, 0.0), (0.42, -62.0)])
        _L = curves(over(loop(0.0)), E, LAND_T, KL, before=(-0.08, over(loop(LOOP_T - 0.08))))
        M.CLIPS[pre + "_fall_land"] = (LAND_T, 60, lambda t: (pose({k: f(t) for k, f in _L.items()}, 0.0, FEET), 0.0))
        M.CONTACTS[pre + "_fall_land"] = {"footL": [0.24, LAND_T], "footR": [0.24, LAND_T]}

        # ---- the way of the hips for the game: up from the break / a bob / from the ledge's top; out always from the wall's plane
        zero = {}

        def way(name, wall, top=None, first=None):
            def f(t, H, rise):
                z0 = top if top is not None else zero.setdefault(name, H.z + rise)
                o = (H.y - wall) * RK
                if first:                              # the game's own depth at the break; the difference fades out
                    o += (first - zero.setdefault(name + " out", o)) * (1 - t / START_T)
                return (H.z + rise - z0) * RK, H.x * RK, o
            return f

        M.WAY.update({pre + "_fall_start_L": way("s", WALL, None, 0.41 if ice else 0.34), pre + "_fall": way("l", WALL), pre + "_fall_land": way("e", WY, LZ)})
        M.MARKS.update({pre + "_fall_start_L": {"ropeR": [0.25, START_T], "catch": 0.40}, pre + "_fall": {"ropeR": [0, LOOP_T]}, pre + "_fall_land": {"ropeR": [0, 0.05], "touch": 0.24}})
        M.CHAINS += [(pre + "_fall_start_L", pre + "_fall"), (pre + "_fall", pre + "_fall"), (pre + "_fall", pre + "_fall_land"), (pre + "_fall_land", "ledge_stand")]
        a, b = over(loop(0.0)), loop(0.0)
        M.SHIFT[(pre + "_fall", pre + "_fall_land")] = [0.0, b["hy"] - a["hy"], b["hz"] - a["hz"]]

    make("climb", False, M.WALL)
    make("ice", True, M.WALL_ICE)
