# cl_five.py - the big moments of the new Summit Club for its crew (order: Coder 4's CLIPS5.md): crew5-moves.glb.
#   climb_gap_R 2.0 s, climb_swing_R 3.2 s, climb_stones_L/R 2.8 s, climb_storm_L/R 2.8 s, ice_break_L/R 2.8 s, ice_gap_R 2.0 s, summit_win 3.0 s
# How a clip is written: the body is keyed; while he hangs, his hips follow from the hand (a pendulum: the way from the hold to the shoulder is
# keyed as two angles and a length, so the arm is never too long). Free hands are keyed from the moving shoulder in arm lengths (degrees over
# the horizontal, reach, back), free feet from the hip joint in leg lengths IN THE PELVIS'S OWN FRAME (they swing with it). In a contact
# window hand and foot stand exactly on their place; the free curves begin and end there by themselves.
import math
from mathutils import Vector
import cl_rig
from cl_rig import yaw, tilt, pitch, mirror

RK = 1.69
SIDES = (("L", 1), ("R", -1))
BODY = ("hyaw", "htilt", "hpitch", "syaw", "stilt", "spitch", "nlook", "nturn", "ntilt")
LIMB = ("g", "c", "u", "q", "y", "k", "m", "b", "o", "w", "j")
deg, rad = math.degrees, math.radians


def add(M):
    Z = M.Z
    ARM, LEG, UX, HIP, HY0 = Z["arm"], Z["leg"], Z["uplegx"], Z["hip"], Z["hy0"]
    STEP = M.STEP
    pelvis = lambda p: yaw(p["hyaw"]) @ tilt(p["htilt"]) @ pitch(p["hpitch"])

    def shoulder(p, s):
        """where the shoulder joint is with the hips at rest: from the rig itself"""
        return cl_rig.LAST.solve(dict(p, hx=0.0, hy=0.0, hz=0.0))[5]["sh" + s]

    def leg0(p, s, g):
        r = cl_rig.LAST
        H = r.H0["Hips"]
        return H + Vector((p["hx"], p["hy"], p["hz"])) + pelvis(p) @ (r.H0[{"L": "Left", "R": "Right"}[s] + "UpLeg"] - H)

    def make(name, dur, p0, r0, p1, r1, body, limb, pins, hang=(), fps=60, contacts=None, marks=None, flight=(), auto=False):
        """p0, r0 / p1, r1: first and last pose and how far the root is up; body: channel -> keys, "tz" = the hips' height over their rest, rise included;
        limb: channel -> keys; "aL" [(t, deg, reach, y)], "fL" [(t, out, back, down)] free places
        pins: [(limb "aL".., t0, t1, place or function of t)]
        hang: [(side, place or function, t0, t1, keys (t, side deg, out deg, arm lengths), ease in s, ease out s)]
        auto: the hips' own keys (hx, hy, tz) get the places at the ends of every hang by themselves
        flight: [(let go, catch)]: between the two hangs the hips fly like a thrown stone"""
        st = {}

        def setup():
            for a in (p0, p1):
                for k in ("iL", "iR"):
                    a.setdefault(k, 0.0)
            c = {}
            for k in BODY + ("hx", "hy"):
                c[k] = M.pchip(*zip(*([(0.0, p0[k])] + body.get(k, []) + [(dur, p1[k])])))
            c["tz"] = M.pchip(*zip(*([(0.0, p0["hz"] + r0)] + body.get("tz", []) + [(dur, p1["hz"] + r1)])))
            for k in LIMB:
                for s in "LR":
                    c[k + s] = M.pchip(*zip(*([(0.0, p0[k + s])] + limb.get(k + s, []) + [(dur, p1[k + s])])))
            st["c"] = c
            st["hang"] = []
            for s, at, t0, t1, keys, e0, e1 in hang:
                at = at if callable(at) else (lambda t, v=at: v)
                ks = list(keys)

                def way(p, rise, t):
                    v = shoulder(p, s) + Vector((p["hx"], p["hy"], p["hz"] + rise)) - at(t)
                    return deg(math.atan2(v.x, -v.z)), deg(math.atan2(v.y, -v.z)), v.length / ARM
                if t0 <= 0:
                    ks = [(0.0, *way(p0, r0, 0.0))] + ks
                if t1 >= dur:
                    ks = ks + [(dur, *way(p1, r1, dur))]
                f = [M.pchip([k[0] for k in ks], [k[i] for k in ks]) for i in (1, 2, 3)]
                st["hang"].append((s, at, t0, t1, f, e0, e1))
            if auto:
                own = {k: dict([(0.0, p0[k])] + body.get(k, []) + [(dur, p1[k])]) for k in ("hx", "hy")}
                own["tz"] = dict([(0.0, p0["hz"] + r0)] + body.get("tz", []) + [(dur, p1["hz"] + r1)])
                for h in st["hang"]:
                    for t in (h[2], h[3], h[2] + 0.05, h[3] - 0.05):      # (the two inside give the path its speed there)
                        if 0 < t < dur:
                            H = hips(t, h)
                            own["hx"][t], own["hy"][t], own["tz"][t] = H
                for k in own:
                    ts = sorted(own[k])
                    c[k] = M.pchip(ts, [own[k][t] for t in ts])
            st["fly"] = []
            for a, b in flight:
                A = hips(a, next(h for h in st["hang"] if abs(h[3] - a) < 1e-9))
                B = hips(b, next(h for h in st["hang"] if abs(h[2] - b) < 1e-9))
                st["fly"].append((a, b, A, B))
            # the free limbs: their own keys, and the places at the ends of every contact
            st["pins"] = [(l, a, b, v if callable(v) else (lambda t, v=v: v)) for l, a, b, v in pins]
            for l in ("aL", "aR", "fL", "fR"):
                s, g = l[1], 1 if l[1] == "L" else -1
                ks = {}
                for k in limb.get(l, []):
                    if l[0] == "a":
                        ks[k[0]] = (g * k[2] * math.cos(rad(k[1])), k[3], k[2] * math.sin(rad(k[1])))
                    else:
                        ks[k[0]] = (g * k[1], k[2], -k[3])
                for t, q in ((0.0, p0), (dur, p1)):
                    P = Vector((q[l[0] + "x" + s], q[l[0] + "y" + s], q[l[0] + "z" + s]))
                    ks[t] = self_units(l, P, q)
                for l2, a, b, v in st["pins"]:
                    if l2 == l:
                        for t in (a, b):
                            if 0 < t < dur:
                                q, rise = base(t)
                                ks[t] = self_units(l, v(t) - Vector((0, 0, rise)), q)
                ts = sorted(ks)
                c[l] = [M.pchip(ts, [ks[t][i] for t in ts]) for i in range(3)]

        def self_units(l, P, q):
            s, g = l[1], 1 if l[1] == "L" else -1
            if l[0] == "a":
                v = (P - shoulder(q, s) - Vector((q["hx"], q["hy"], q["hz"]))) / ARM
            else:
                v = pelvis(q).transposed() @ (P - leg0(q, s, g)) / LEG
            return tuple(v)

        def hips(t, h):
            """where the hips are when he hangs so"""
            p = dict(p0)
            for k, f in st["c"].items():
                if not isinstance(f, list) and k != "tz":
                    p[k] = f(t)
            x, y, l = (g(t) for g in h[4])
            return h[1](t) + Vector((math.tan(rad(x)), math.tan(rad(y)), -1.0)).normalized() * l * ARM - shoulder(p, h[0])

        def base(t):
            """the body, the limbs' plain numbers, and how far the root is up"""
            c = st["c"]
            p = dict(p0)
            for k, f in c.items():
                if not isinstance(f, list) and k != "tz":
                    p[k] = f(t)
            H = Vector((p["hx"], p["hy"], c["tz"](t)))
            for s, at, t0, t1, f, e0, e1 in st["hang"]:
                a = 1.0 if t0 <= 0 else sm((t - t0) / e0) if e0 else float(t >= t0)
                b = 1.0 if t1 >= dur else sm((t1 - t) / e1) if e1 else float(t <= t1)
                w = min(a, b)
                if w > 0:
                    x, y, l = (g(t) for g in f)
                    v = Vector((math.tan(rad(x)), math.tan(rad(y)), -1.0)).normalized() * l * ARM
                    H = H.lerp(at(t) + v - shoulder(p, s), w)
            for a, b, A, B in st["fly"]:
                if a <= t <= b:
                    x = (t - a) / (b - a)
                    H = A.lerp(B, x) + Vector((0, 0, 0.5 * 9.81 / RK * (b - a) ** 2 * x * (1 - x)))
            k = t / dur
            p["hz"] = p0["hz"] + (p1["hz"] - p0["hz"]) * k * k * (3 - 2 * k)
            p["hx"], p["hy"] = H.x, H.y
            return p, H.z - p["hz"]

        def fn(t):
            if not st:
                setup()
            p, rise = base(t)
            up = Vector((0, 0, rise))
            for l in ("aL", "aR", "fL", "fR"):
                s, g = l[1], 1 if l[1] == "L" else -1
                v = Vector([f(t) for f in st["c"][l]])
                if l[0] == "a":
                    P = shoulder(p, s) + Vector((p["hx"], p["hy"], p["hz"])) + v * ARM + up
                else:
                    P = leg0(p, s, g) + pelvis(p) @ v * LEG + up
                    free = 1.0
                    for l2, a, b, w in st["pins"]:
                        if l2 == l:
                            free = min(free, sm((a - t) / 0.12) if t < a else sm((t - b) / 0.12) if t > b else 0.0)
                    if (t < 1e-9 or t > dur - 1e-9):
                        free = 0.0
                    p["i" + s] = free * max(-75.0, min(75.0, p["htilt"]))
                for l2, a, b, w in st["pins"]:
                    if l2 == l and a - 1e-7 <= t <= b + 1e-7:
                        P = w(t)
                p[l[0] + "x" + s], p[l[0] + "y" + s], p[l[0] + "z" + s] = P
            return p, rise

        M.FIVE.add(name)
        M.CLIPS[name] = (dur, fps, fn)
        M.CONTACTS[name] = contacts or {}
        M.MARKS[name] = marks or {}
        return fn

    sm = lambda x: (lambda k: k * k * (3 - 2 * k))(min(1.0, max(0.0, x)))
    M.MARKS = getattr(M, "MARKS", {})
    place = lambda p, l, r=0.0: Vector((p[l[0] + "x" + l[1]], p[l[0] + "y" + l[1]], p[l[0] + "z" + l[1]] + r))

    # ------------------------------------------------------------------------------------------------ climb_gap_R, 2.0 s
    # hangs from the right hand; both feet high on the rock, down into the knees, looks up; fires; long in the air; the right hand catches, alone;
    # he drops into the long arm, swings out from the wall and to his left, looks down; swings back, left shoe on the rock
    HR = mirror(M.fitted(M.HANG))
    GAP = 4 * STEP / 2                                         # 4 rows: 1.458 m
    H0, H1 = place(HR, "aR"), place(HR, "aR", GAP)
    FL0, FL1 = place(HR, "fL"), place(HR, "fL", GAP)           # the raised left shoe on the rock
    LAUNCH, CATCH, BACK = 0.36, 0.80, 1.62
    G = 9.81 / RK
    V0 = (GAP + 0.030 - 0.200 + 0.5 * G * (CATCH - LAUNCH) ** 2) / (CATCH - LAUNCH)
    air = lambda t: 0.200 + V0 * (t - LAUNCH) - 0.5 * G * (t - LAUNCH) ** 2          # a real throw: the hips from the push-off to the catch
    FRX = Vector((-0.120, FL0.y, FL0.z + 0.000))               # the right shoe comes up onto the rock beside it
    FLX = Vector((0.135, FL0.y, FL0.z + 0.055))
    make("climb_gap_R", 2.0, HR, 0.0, HR, GAP, {
        "hx": [(0.20, -0.055), (0.36, -0.020), (0.58, 0.010), (0.80, 0.0), (1.0, 0.0)],
        "hy": [(0.20, 0.120), (0.36, 0.010), (0.58, 0.030), (0.80, 0.030), (1.0, 0.05)],
        "tz": [(0.12, -0.058), (0.21, -0.075), (0.29, 0.045)] + [(t, air(t)) for t in (LAUNCH, 0.44, 0.52, 0.60, 0.68, 0.76, 0.84)] + [(1.0, GAP - 0.03)],
        "hyaw": [(0.20, -8), (0.40, 4), (0.62, 10), (0.80, 6), (1.18, 20), (1.42, 12), (1.66, -10)],
        "htilt": [(0.20, -4), (0.40, 2), (0.62, 4), (0.80, -4), (0.96, -26), (1.18, -52), (1.40, -24), (1.62, -4)],
        "hpitch": [(0.20, 26), (0.38, -4), (0.60, -10), (0.80, 6), (0.98, 18), (1.18, 14), (1.40, 10), (1.62, 6)],
        "syaw": [(0.20, 8), (0.42, -6), (0.62, -14), (0.80, -10), (1.18, 6), (1.42, 6)],
        "stilt": [(0.20, 18), (0.40, 4), (0.62, 14), (0.80, 20), (1.0, 28), (1.18, 34), (1.42, 30), (1.64, 24)],
        "spitch": [(0.20, 4), (0.38, -10), (0.60, -14), (0.80, -8), (1.0, -10), (1.18, -14), (1.42, -8)],
        "nlook": [(0.16, 30), (0.36, 34), (0.62, 32), (0.80, 26), (0.96, 8), (1.18, -34), (1.34, -26), (1.56, 14)],
        "nturn": [(0.20, -4), (0.62, -6), (0.80, -6), (1.18, 22), (1.40, 6), (1.62, -6)],
        "ntilt": [(0.20, 16), (0.40, 6), (0.62, 12), (0.80, 18), (1.0, 14), (1.18, 6), (1.42, 14)],
    }, {
        # the right hand lets go with the shoes, goes up wide outside the helmet, over the hold, down onto it
        "aR": [(0.44, 26, 0.86, -0.10), (0.56, 22, 0.90, 0.02), (0.68, 52, 0.96, -0.12), (0.76, 62, 0.98, -0.30)],
        # the left: wound up low behind, thrown up with the jump, reaches too, misses; flung out and back by the swing
        "aL": [(0.20, -62, 0.86, 0.42), (0.34, -10, 0.90, 0.10), (0.50, 48, 0.96, -0.05), (0.72, 58, 0.98, -0.10), (0.90, 40, 0.98, 0.15), (1.16, 14, 0.99, 0.32), (1.38, -8, 0.96, 0.30), (1.62, -46, 0.90, 0.20)],
        "gR": [(0.33, 1.0), (0.46, 0.2), (0.70, 0.9), (0.80, 1.0), (1.9, 1.0)], "gL": [(0.5, 0.2), (0.74, 0.5), (0.92, 0.0)],
        "cR": [(0.20, 32), (0.40, 12), (0.60, 16), (0.80, 40), (1.18, 38), (1.5, 34)], "cL": [(0.20, -16), (0.50, 26), (0.74, 34), (1.0, 20), (1.2, 16), (1.6, -6)],
        "wL": [(0.36, -10), (0.60, 8), (0.92, -16), (1.18, 14), (1.45, -10), (1.75, 0)],
        # the legs: push till they are long, trail behind him, are thrown out by the catch; the left shoe comes back first
        "fL": [(0.46, 0.10, 0.10, 0.97), (0.62, 0.10, 0.34, 0.86), (0.80, 0.14, 0.24, 0.92), (0.98, 0.26, 0.12, 0.95), (1.18, 0.26, 0.06, 0.96), (1.40, 0.24, 0.05, 0.86), (1.54, 0.30, -0.20, 0.70)],
        "fR": [(0.46, 0.16, 0.16, 0.95), (0.62, 0.20, 0.56, 0.66), (0.80, 0.10, 0.44, 0.76), (0.98, -0.02, 0.22, 0.90), (1.18, 0.16, 0.38, 0.72), (1.40, 0.06, 0.24, 0.88), (1.70, 0.08, 0.08, 0.95)],
        "qL": [(0.10, 8), (0.30, 6), (0.46, -44), (0.80, -40), (1.18, -34), (1.44, -10), (BACK, 10)], "qR": [(0.14, 8), (0.30, 6), (0.46, -44), (0.80, -46), (1.18, -44), (1.5, -28)],
        "yL": [(0.10, 40), (0.36, 34), (0.62, 14), (1.2, 16), (BACK, 45)], "yR": [(0.14, 38), (0.36, 32), (0.62, 14), (1.2, 12)],
        "kL": [(0.10, 0.7), (0.34, 0.66), (0.60, 0.35), (1.18, 0.45), (1.5, 0.66)], "kR": [(0.14, 0.7), (0.34, 0.66), (0.60, 0.45), (1.18, 0.3), (1.6, 0.3)],
    }, [("aR", 0.0, 0.34, H0), ("aR", CATCH, 2.0, H1), ("fL", 0.09, LAUNCH, FLX), ("fR", 0.15, LAUNCH, FRX), ("fL", BACK, 2.0, FL1)],
        hang=[("R", H0, 0.0, 0.32, [(0.20, 22, 36, 1.00), (0.40, 24, 30, 0.95)], 1, 0.12),
              ("R", H1, CATCH, 2.0, [(0.80, 30, 24, 0.86), (0.95, 32, 26, 1.015), (1.18, 46, 34, 1.03), (1.40, 34, 30, 1.02), (1.62, 26, 26, 1.0)], 0.10, 1)],
        contacts={"handR": [0, 0.34], "handR2": [CATCH, 2.0], "footL": [0.09, LAUNCH], "footR": [0.15, LAUNCH], "footL2": [BACK, 2.0]},
        marks={"launch": LAUNCH, "catch": CATCH, "gap": round(GAP * RK, 4)})
    M.CHAINS += [("climb_hang_R", "climb_gap_R"), ("climb_gap_R", "climb_hang_R")]

    # ------------------------------------------------------------------------------------------------ climb_swing_R, 3.2 s
    # a rope hangs on his left; the left hand takes it, he leans over, the right hand goes above it, he pushes off; out to the left with the legs
    # behind him; back through the middle, legs kicked forward; pulls himself up on the rope, lets go, flies; the right hand catches the high hold; swings past, back on the rock
    RX, RY = 0.80 / RK, H0.y + 0.35 / RK                       # 0.80 m left of the middle (nearer he would swing past his hold), 0.35 m in front of the holds
    ANCHOR = Vector((RX, RY, H0.z + 3.2 / RK))
    ZR = 0.080                                                 # the upper hand this much over the first hold's height
    LR = ANCHOR.z - H0.z - ZR                                  # the rope from the anchor to the upper hand
    T_L, T_R, LET, CATCH2, OFF, BACK2, SW, GO = 0.24, 0.48, 2.22, 2.60, 0.38, 3.02, 3.2, 0.36
    w = lambda t: t if t <= 0.24 else 0.24 + (t - 0.24) * 1.6 if t <= 0.48 else t + 0.144          # reaching over takes him a little longer than first planned
    wk = lambda ks: [(round(w(k[0]), 4),) + tuple(k[1:]) for k in ks]
    wd = lambda d: {k: wk(v) for k, v in d.items()}
    TH = M.pchip([w(t) for t in (0.0, 0.48, 0.60, 0.84, 1.04, 1.20, 1.36, 1.56, 1.76, 1.96, 2.12, 2.30)], [0, -1, 3, 19, 28.5, 31, 27.5, 13, -2, -11.5, -15.5, -17.5])     # the rope, degrees to his left
    TO = M.pchip([w(t) for t in (0.0, 0.5, 1.2, 1.76, 2.30)], [0, 0, 5, 1, 0])                                                                            # and out from the wall

    def rope(t, d=0.0):
        a, b = rad(TH(t)), rad(TO(t))
        return ANCHOR + Vector((math.sin(a), math.cos(a) * math.sin(b), -math.cos(a) * math.cos(b))) * (LR + d)
    hold = lambda d: (lambda t: rope(t, d))
    GL = 0.200                                                 # the left hand under the right one
    M.ROPES = getattr(M, "ROPES", {})
    T_R, LET, CATCH2, OFF, BACK2, SW, GO = (round(w(t), 4) for t in (T_R, LET, CATCH2, OFF, BACK2, SW, GO))
    SW = round(SW * 60) / 60
    M.ROPES["climb_swing_R"] = lambda t, a=T_R, b=LET: (ANCHOR, rope(t, 0.0 if a <= t <= b else 0.5))
    make("climb_swing_R", SW, HR, 0.0, HR, GAP, wd({
        "hyaw": [(0.20, 14), (0.44, 18), (0.70, 24), (1.18, 34), (1.46, 8), (1.80, -26), (2.10, -22), (2.40, -6), (2.60, -4), (2.84, -14), (3.02, -8)],
        "htilt": [(0.22, 6), (0.44, 4), (0.62, 10), (0.86, 2), (1.04, -28), (1.22, -52), (1.40, -46), (1.60, -8), (1.80, 30), (2.00, 44), (2.20, 30), (2.40, 10), (2.60, 6), (2.80, 24), (3.00, 2)],
        "hpitch": [(0.22, 4), (0.44, 8), (0.70, 14), (1.20, 18), (1.60, 2), (1.88, -26), (2.10, -34), (2.24, -20), (2.42, -4), (2.60, 6), (2.80, 12), (3.0, 6)],
        "syaw": [(0.22, 6), (0.50, 0), (1.20, -10), (1.80, 8), (2.24, 6), (2.60, -10), (2.84, 4)],
        "stilt": [(0.22, 14), (0.44, 6), (0.70, -6), (1.04, 10), (1.22, 24), (1.42, 20), (1.62, 0), (1.84, -18), (2.05, -26), (2.24, -12), (2.44, 8), (2.60, 16), (2.82, 4), (3.02, 22)],
        "spitch": [(0.22, -4), (0.50, -6), (1.20, -8), (1.60, -10), (1.90, 8), (2.12, 14), (2.26, -6), (2.44, -14), (2.60, -10), (2.84, -8)],
        "nlook": [(0.14, 22), (0.40, 26), (0.66, 12), (1.10, 6), (1.36, 12), (1.70, 18), (2.05, 32), (2.40, 34), (2.60, 26), (2.84, 6), (3.04, 12)],
        "nturn": [(0.14, 34), (0.40, 30), (0.70, 30), (1.15, 40), (1.40, 10), (1.70, -30), (2.05, -34), (2.40, -18), (2.60, -8), (2.84, -14)],
        "ntilt": [(0.20, 10), (0.50, 8), (0.70, 12), (1.10, 10), (1.40, 10), (1.80, 16), (2.05, 17), (2.24, 12), (2.60, 16), (2.84, 12)],
    }), wd({
        "aL": [(0.12, -14, 0.92, 0.02), (2.28, 24, 0.42, -0.62), (2.34, 16, 0.76, -0.45), (2.42, 4, 0.95, -0.08), (2.50, -10, 0.97, 0.20), (2.66, 2, 0.98, 0.28), (2.86, 12, 0.98, 0.25), (3.04, -34, 0.92, 0.22)],
        "aR": [(0.42, 30, -0.10, -0.42), (2.33, 30, 0.80, -0.35), (2.44, 58, 0.92, -0.25), (2.54, 62, 0.98, -0.30)],
        "gR": [(0.36, 1.0), (0.42, 0.6), (0.48, 1.0), (2.22, 1.0), (2.34, 0.3), (2.56, 1.0), (3.1, 1.0)], "gL": [(0.14, 0.4), (0.24, 1.0), (2.22, 1.0), (2.36, 0.0)],
        "cR": [(0.24, 26), (0.48, 34), (1.6, 34), (2.10, 22), (2.36, 14), (2.60, 40), (2.84, 38)], "cL": [(0.16, 16), (0.24, 34), (1.6, 28), (2.10, 14), (2.40, 4), (2.80, 14)],
        "wL": [(2.22, 0), (2.40, -18), (2.62, 14), (2.86, -8), (3.05, 0)],
        # the legs: push off, trail behind him to the left, kick forward to the right, long in the throw, past him, the left shoe back on the rock
        "fL": [(0.62, 0.02, 0.22, 0.92), (0.86, -0.12, 0.34, 0.86), (1.20, 0.22, 0.22, 0.92), (1.44, 0.26, 0.28, 0.88), (1.66, 0.06, 0.30, 0.84), (1.90, -0.10, -0.22, 0.86), (2.10, -0.08, -0.34, 0.82), (2.26, 0.04, 0.08, 0.96), (2.44, 0.06, 0.32, 0.86), (2.60, 0.08, 0.20, 0.92), (2.80, 0.02, 0.16, 0.90), (2.93, 0.18, -0.14, 0.74)],
        "fR": [(0.62, 0.16, 0.40, 0.78), (0.86, 0.20, 0.52, 0.68), (1.20, -0.06, 0.48, 0.70), (1.44, -0.02, 0.44, 0.74), (1.66, 0.08, 0.10, 0.92), (1.90, 0.22, -0.46, 0.66), (2.10, 0.24, -0.62, 0.52), (2.26, 0.14, -0.10, 0.92), (2.44, 0.12, 0.46, 0.76), (2.60, 0.14, 0.30, 0.86), (2.80, 0.24, 0.14, 0.92), (3.00, 0.10, 0.10, 0.95)],
        "qL": [(0.40, 0), (0.62, -40), (1.20, -46), (1.90, -26), (2.28, -46), (2.60, -42), (2.86, -6), (3.02, 10)], "qR": [(0.10, -20), (0.62, -44), (1.20, -48), (1.90, -14), (2.28, -46), (2.60, -46), (3.0, -26)],
        "yL": [(0.40, 40), (0.70, 16), (2.80, 16), (3.02, 45)], "yR": [(0.30, 14), (2.80, 12)],
        "kL": [(0.40, 0.6), (0.70, 0.35), (1.90, 0.4), (2.80, 0.6)], "kR": [(0.30, 0.4), (0.70, 0.45), (1.90, 0.5), (2.80, 0.3)],
    }), [("aR", 0.0, GO, H0), ("aL", T_L, LET, hold(GL)), ("aR", T_R, LET, hold(0.0)), ("aR", CATCH2, SW, H1), ("fL", 0.0, OFF, FL0), ("fL", BACK2, SW, FL1)],
        hang=[("R", H0, 0.0, GO, wk([(0.22, 45, 26, 1.02), (0.36, 56, 34, 1.02)]), 0, 0),
              ("R", hold(0.0), T_R, LET, wk([(0.48, -31, 34, 1.03), (0.62, -17, 34, 1.03), (0.84, 2, 33, 1.03), (1.04, 13, 32, 1.03), (1.22, 18, 32, 1.02), (1.40, 11, 33, 1.03), (1.58, -6, 34, 1.03), (1.76, -20, 36, 1.0), (1.94, -29, 37, 0.99), (2.09, -31, 41, 0.86), (2.22, -30, 52, 0.42), (2.28, -29, 56, 0.17)]), 0, 0),
              ("R", H1, CATCH2, SW, wk([(2.60, 22, 26, 1.02), (2.80, 2, 34, 1.03), (3.00, 24, 28, 1.02)]), 0, 0)],
        auto=True, flight=[(LET, CATCH2)],
        contacts={"handR": [0, GO], "handR2": [CATCH2, SW], "footL": [0, OFF], "footL2": [BACK2, SW]},
        marks={"ropeL": [T_L, LET], "ropeR": [T_R, LET], "letgo": LET, "catch": CATCH2, "off": OFF, "gap": round(GAP * RK, 4),
               "anchor": [3.2, round(RX * RK, 4), 0.35], "rope": round(LR * RK, 4)})
    M.CHAINS += [("climb_hang_R", "climb_swing_R"), ("climb_swing_R", "climb_hang_R")]
