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
LIMB = ("g", "c", "u", "q", "y", "k", "m", "b", "o", "w", "j", "e")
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
                for k in ("iL", "iR", "eL", "eR"):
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

    # ================================================================ the clips on one hold: up 0 at the end
    HL = M.fitted(M.HANG)
    swap = lambda k: k.translate(str.maketrans("LR", "RL"))

    def pair(stem, dur, *a, contacts=None, marks=None, **kw):
        """keys for _L; _R is the mirror"""
        fn = make(stem + "_L", dur, *a, contacts=contacts, marks=marks, **kw)
        M.FIVE.add(stem + "_R")
        M.CLIPS[stem + "_R"] = (dur, 60, lambda t: (lambda q: (mirror(q[0]), q[1]))(fn(t)))
        M.CONTACTS[stem + "_R"] = {k[:-2] + swap(k[-2:]) if k[-1].isdigit() else k[:-1] + swap(k[-1]): v for k, v in (contacts or {}).items()}
        M.MARKS[stem + "_R"] = dict(marks or {})
        base = "ice_hang_" if stem.startswith("ice") else "climb_hang_"
        for s in "LR":
            M.CHAINS.append((base + s, stem + "_" + s)); M.CHAINS.append((stem + "_" + s, base + s))

    # ------------------------------------------------------------------------------------------------ climb_stones, 2.8 s
    # hears it, looks up; pulls himself flat to the wall; the free arm over the helmet, chin down; two jolts; looks after the stones
    A0, F0 = place(HL, "aL"), place(HL, "fR")
    IN = 0.95                                                  # the hanging foot comes onto the rock
    pair("climb_stones", 2.8, HL, 0.0, HL, 0.0, {
        "hx": [(0.34, 0.030), (0.95, 0.030), (1.30, 0.020), (2.30, 0.020)],
        "hy": [(0.16, HL["hy"] - 0.004), (0.34, HL["hy"] + 0.012), (0.60, HL["hy"] + 0.010), (1.02, HL["hy"] - 0.060), (1.30, HL["hy"] - 0.110), (1.58, HL["hy"] - 0.108), (1.64, HL["hy"] - 0.070), (1.80, HL["hy"] - 0.110), (1.98, HL["hy"] - 0.108), (2.04, HL["hy"] - 0.064), (2.20, HL["hy"] - 0.106), (2.32, HL["hy"] - 0.080), (2.58, HL["hy"] + 0.012)],
        "tz": [(0.16, HL["hz"] - 0.004), (0.34, HL["hz"] + 0.014), (0.60, HL["hz"] + 0.016), (1.02, HL["hz"] + 0.050), (1.30, HL["hz"] + 0.066), (1.58, HL["hz"] + 0.060), (1.65, HL["hz"] + 0.024), (1.80, HL["hz"] + 0.056), (1.98, HL["hz"] + 0.054), (2.05, HL["hz"] + 0.012), (2.22, HL["hz"] + 0.046), (2.34, HL["hz"] + 0.040), (2.60, HL["hz"] - 0.010)],
        "hyaw": [(0.34, -4), (0.60, -4), (1.30, 2), (2.30, 2), (2.55, -8)], "htilt": [(0.34, 10), (1.30, 3), (2.30, 3), (2.58, 8)], "hpitch": [(0.34, 0), (1.05, -4), (1.30, 2), (1.65, 8), (1.80, 2), (2.05, 10), (2.22, 2), (2.55, 4)],
        "syaw": [(0.34, -16), (0.60, -14), (1.30, -2), (2.30, -4), (2.52, -26)], "stilt": [(0.34, -20), (0.60, -20), (1.05, -12), (1.30, -8), (2.30, -8), (2.55, -20)], "spitch": [(0.16, -2), (0.34, -14), (0.60, -12), (1.05, 2), (1.30, 10), (1.65, 18), (1.80, 10), (2.05, 20), (2.22, 10), (2.52, -2)],
        "nlook": [(0.12, 10), (0.32, 40), (0.62, 38), (1.00, 14), (1.28, -11), (1.58, -11), (1.66, -21), (1.82, -11), (1.98, -11), (2.06, -23), (2.26, -12), (2.50, -40), (2.62, -28)],
        "nturn": [(0.32, -8), (0.62, -8), (1.28, 0), (2.26, -4), (2.50, -34), (2.62, -20)], "ntilt": [(0.32, -14), (0.62, -14), (1.28, -6), (2.26, -6), (2.50, -12)],
    }, {
        "aR": [(0.20, -36, 0.90, 0.05), (0.36, -18, 0.86, 0.22), (0.62, -14, 0.88, 0.16), (0.90, 20, 0.98, 0.10), (1.10, 64, 0.96, 0.20), (1.30, 118, 0.78, 0.26), (1.58, 118, 0.78, 0.26), (1.66, 124, 0.70, 0.22), (1.82, 118, 0.78, 0.26), (2.06, 124, 0.70, 0.22), (2.26, 114, 0.80, 0.26), (2.42, 40, 0.98, 0.20), (2.60, -30, 0.94, 0.14)],
        "cL": [(0.34, 26), (1.30, 42), (2.30, 42), (2.60, 32)], "cR": [(0.34, 10), (0.90, 14), (1.30, 46), (2.30, 44), (2.60, 4)], "wR": [(0.36, 14), (0.70, 0), (1.30, -20), (2.30, -20), (2.60, 6)],
        "fL": [(0.34, 0.06, 0.10, 0.95), (0.70, 0.10, 0.08, 0.86), (2.50, 0.08, 0.14, 0.88)],
        "qL": [(0.60, -14), (IN, 8), (2.36, 8), (2.56, -18)], "yL": [(0.60, 14), (IN, 26), (2.36, 26), (2.60, 14)], "kL": [(0.60, 0.4), (IN, 0.62), (2.36, 0.62), (2.60, 0.4)],
        "kR": [(1.30, 0.80), (2.30, 0.80)],
    }, [("aL", 0.0, 2.8, A0), ("fR", 0.0, 2.8, F0), ("fL", IN, 2.36, Vector((0.115, F0.y, F0.z - 0.055)))],
        contacts={"handL": [0, 2.8], "footR": [0, 2.8], "footL": [IN, 2.36]}, marks={"jolts": [1.6, 2.0]})

    # ------------------------------------------------------------------------------------------------ climb_storm, 2.8 s
    # the wind always blows from the picture's right to its left (= to HIS LEFT): so _R is no mirror. Ducks into it, second hand onto the hold;
    # the gust tears his feet off, he lies in the wind like a flag; back on the wall
    RIP, LULL, HOLD2 = 1.50, 2.30, 0.62
    for s, g in SIDES:
        o = "R" if s == "L" else "L"
        S0 = HL if s == "L" else HR
        A, FP, up_ = place(S0, "a" + s), place(S0, "f" + o), "f" + o
        A2 = A + Vector((-g * 0.050, 0.004, -0.010))
        FO, RIP1, LET2 = Vector((g * 0.110, FP.y, FP.z - 0.050)), RIP - (0.07 if g > 0 else 0.0), 2.30
        flut = lambda t, a, ph=0.0: a * math.sin(2 * math.pi * 3.2 * (t - RIP) + ph)
        fk = lambda x, b, d, a, ph: [(t, x + 0.5 * flut(t, a, ph + 1.2), b + flut(t, a, ph), d) for t in (1.80, 1.88, 1.96, 2.04, 2.12, 2.20, 2.28)]
        make("climb_storm_" + s, 2.8, S0, 0.0, S0, 0.0, {
            "hx": [(0.35, S0["hx"] + 0.010), (0.80, (0.42 if g < 0 else 0.60) * A.x - 0.030), (1.36, (0.42 if g < 0 else 0.62) * A.x - 0.040), (2.62, S0["hx"] + 0.020)], "hy": [(0.35, S0["hy"] + 0.016), (0.80, S0["hy"] - 0.010), (1.36, S0["hy"] - 0.022), (2.62, S0["hy"] + 0.010)],
            "tz": [(0.35, S0["hz"] - 0.008), (0.80, S0["hz"] + 0.026), (1.10, S0["hz"] + 0.020), (1.36, S0["hz"] + 0.014), (2.62, S0["hz"] - 0.012)],
            "hyaw": [(0.80, 6 * g - 4), (1.36, 8 * g - 6), (1.60, 0), (1.84, 16), (2.10, 10), (2.28, 14), (2.60, 4 * g)], "htilt": [(0.35, 4 * g - 5), (0.80, 3 * g - 4), (1.36, 4 * g - 8), (1.56, -20), (1.76, -48), (1.92, -57), (2.08, -50), (2.24, -56), (2.40, -30), (2.62, 9 * g - 4)],
            "hpitch": [(0.80, 12), (1.36, 18), (1.60, 14), (1.84, 22), (2.04, 14), (2.24, 20), (2.50, 8)], "syaw": [(0.35, -10), (0.80, 14 * g), (1.36, 20 * g), (1.60, 4 * g), (1.84, 8), (2.28, 6), (2.60, -8 * g)],
            "stilt": [(0.35, -14 * g - 4), (0.80, 6 * g - 4), (1.36, 7 * g - 7), (1.58, -14), (1.80, -36), (1.96, -42), (2.12, -36), (2.26, -40), (2.44, -22), (2.62, -20 * g)], "spitch": [(0.35, 2), (0.80, 12), (1.36, 18), (1.60, 4), (1.84, -6), (2.26, -6), (2.56, -2)],
            "nlook": [(0.20, 12), (0.50, 4), (0.80, -14), (1.36, -22), (1.60, 10), (1.84, 26), (2.10, 14), (2.28, 22), (2.60, 10)], "nturn": [(0.20, -26), (0.50, -30), (0.80, -12), (1.36, -8), (1.70, -10), (1.90, -22), (2.28, -14), (2.60, 4 * g)],
            "ntilt": [(0.50, -12 * g), (0.80, -4), (1.36, -8), (1.70, -8), (1.90, -24), (2.28, -22), (2.60, -14 * g)],
        }, {
            "a" + o: [(0.22, -44, 0.88, 0.10), (0.42, 6, 0.94, -0.10), (2.40, -20, 0.50, -0.42), (2.50, -14, 0.84, -0.20), (2.60, -20, 0.94, 0.05), (2.70, -36, 0.90, 0.05)], "g" + o: [(0.40, 0.2), (HOLD2, 1.0), (LET2, 1.0), (LET2 + 0.22, 0.0)],
            "c" + s: [(0.80, 34), (1.84, 34), (2.60, 30)], "c" + o: [(0.40, 14), (HOLD2, 32), (1.84, 34), (2.38, 24), (2.60, 0)], "e" + s: [(1.30, 0), (1.52, 1), (2.26, 1), (2.60, 0)], "e" + o: [(1.30, 0), (1.52, 1), (2.40, 1), (2.66, 0)], "w" + s: [(1.46, 0), (1.80, -36 * g), (2.28, -36 * g), (2.46, 0)], "w" + o: [(0.40, 0), (1.46, 0), (1.80, 36 * g), (2.28, 36 * g), (2.38, 14 * g), (2.46, -12), (2.64, 8)],
            "f" + s: [(0.30, 0.05, 0.05, 0.93), (1.60, 0.16, 0.14, 0.94)] + fk(0.14, 0.10, 0.92, 0.16, 0.0) + [(2.52, 0.10, 0.20, 0.86)],
            "f" + o: [(1.62, 0.10, 0.24, 0.86)] + fk(0.12, 0.28, 0.84, 0.20, 2.2) + [(2.46, 0.24, 0.02, 0.76)],
            "q" + s: [(0.52, 8), (RIP, 8), (1.66, -30), (2.28, -34), (2.62, -20)], "q" + o: [(RIP, 10), (1.66, -34), (2.28, -36), (2.58, 10)], "y" + s: [(0.52, 26), (RIP, 26), (1.8, 14)], "y" + o: [(RIP, 45), (1.8, 16), (2.3, 20), (2.58, 45)],
            "k" + s: [(0.52, 0.6), (RIP, 0.6), (1.8, 0.4), (2.6, 0.35)], "k" + o: [(RIP, 0.7), (1.8, 0.4), (2.3, 0.45), (2.58, 0.66)],
        }, [("a" + s, 0.0, 2.8, A), ("a" + o, HOLD2, LET2, A2), (up_, 0.0, RIP1, FP), ("f" + s, 0.55, RIP - 0.03, FO), (up_, 2.58, 2.8, FP)],
            hang=[("R", A2, RIP, 2.40, [(1.44, -52, 14, 0.98), (1.50, -48, 18, 0.99), (1.62, 0, 32, 0.98), (1.80, 50, 44, 1.02), (1.94, 58, 42, 1.03), (2.08, 51, 46, 1.01), (2.22, 57, 42, 1.03), (2.32, 40, 38, 1.00), (2.40, 10, 32, 0.96), (2.46, -8, 28, 0.94)], 0, 0) if g > 0 else (s, A, RIP, 2.40, [(1.44, 2 - g * 12, 16, 0.76), (1.50, 5 - g * 12, 20, 0.80), (1.62, 28 - g * 8, 34, 0.94), (1.80, 50 - g * 6, 44, 1.02), (1.94, 56 - g * 6, 42, 1.03), (2.08, 50 - g * 6, 46, 1.01), (2.22, 55 - g * 6, 42, 1.03), (2.32, 42 - g * 8, 38, 1.00), (2.40, 27 - g * 10, 32, 0.98), (2.46, 18 - g * 12, 28, 1.00)], 0, 0)], auto=True,
            contacts={"hand" + s: [0, 2.8], "hand" + o: [HOLD2, LET2], "foot" + o: [0, RIP1], "foot" + s: [0.55, RIP - 0.03], "foot" + o + "2": [2.58, 2.8]}, marks={"gust": [RIP, LULL]})
        M.CHAINS += [("climb_hang_" + s, "climb_storm_" + s), ("climb_storm_" + s, "climb_hang_" + s)]

    # ------------------------------------------------------------------------------------------------ ice_break, 2.8 s
    # it cracks: he freezes and looks at the pick of the lower axe; that ice breaks away; he opens like a door round the axe that holds; swings back, hits
    IL = M.fitted(M.ICE)
    BRK, HIT = 1.50, 2.45
    J0, J1, K0, K1 = place(IL, "aL"), place(IL, "aR"), place(IL, "fL"), place(IL, "fR")
    pair("ice_break", 2.8, IL, 0.0, IL, 0.0, {
        "hx": [(0.16, IL["hx"] + 0.004), (0.24, IL["hx"] + 0.010), (1.30, IL["hx"] + 0.016), (1.46, IL["hx"] + 0.012), (2.62, IL["hx"] + 0.004)], "hy": [(0.16, IL["hy"] + 0.012), (0.24, IL["hy"] - 0.006), (0.44, IL["hy"] - 0.008), (0.52, IL["hy"] + 0.016), (0.62, IL["hy"] - 0.006), (0.70, IL["hy"] + 0.013), (0.82, IL["hy"] - 0.008), (0.98, IL["hy"] - 0.008), (1.04, IL["hy"] + 0.020), (1.12, IL["hy"] - 0.008), (1.36, IL["hy"] - 0.004), (1.46, IL["hy"] + 0.012), (2.62, IL["hy"] + 0.010)],
        "tz": [(0.16, IL["hz"] - 0.014), (0.24, IL["hz"] + 0.006), (0.44, IL["hz"] + 0.012), (0.52, IL["hz"] - 0.018), (0.62, IL["hz"] + 0.010), (0.70, IL["hz"] - 0.014), (0.82, IL["hz"] + 0.012), (0.98, IL["hz"] + 0.012), (1.04, IL["hz"] - 0.030), (1.12, IL["hz"] + 0.004)] + [(1.16 + 0.04 * n, IL["hz"] + (0.012 if n % 2 else 0.002)) for n in range(6)] + [ (1.46, IL["hz"] + 0.008), (2.62, IL["hz"] - 0.012)],
        "hyaw": [(0.30, 0), (1.40, -2), (1.50, -3), (1.60, -11), (1.80, -38), (1.96, -48), (2.12, -40), (2.30, -14), (HIT, 3), (2.60, 4)], "htilt": [(0.30, 9), (1.40, 9), (1.60, 14), (1.84, 24), (2.00, 16), (2.16, 22), (HIT, 9), (2.60, 8)], "hpitch": [(0.30, 2), (1.40, 4), (1.62, 14), (1.88, -8), (2.12, 6), (2.32, 14), (HIT, 4), (2.55, 0)],
        "syaw": [(0.30, -12), (0.44, -12), (0.52, -19), (0.62, -12), (0.70, -18), (0.82, -12), (0.98, -12), (1.04, -4), (1.14, -14), (1.40, -14), (1.50, -14), (1.60, -18), (1.80, -18), (1.96, -16), (2.14, -2), (2.32, 22), (HIT, -12), (2.58, -6)], "stilt": [(0.30, -12), (0.98, -12), (1.04, -6), (1.14, -11), (1.40, -10), (1.60, -18), (1.90, -24), (2.14, -20), (2.32, -14), (HIT, -22), (2.60, -18)], "spitch": [(0.18, -8), (0.30, 0), (1.40, 2), (1.60, -10), (1.90, -14), (2.14, -8), (2.32, -14), (HIT, 8), (2.54, -6)],
        "nlook": [(0.14, 22), (0.40, -4), (0.96, -10), (1.05, 14), (1.16, 4), (1.36, -8), (1.46, -4), (1.60, 6), (1.84, -18), (2.06, -10), (2.26, 12), (HIT, 2), (2.60, 10)], "nturn": [(0.14, 0), (0.40, -36), (1.36, -40), (1.52, -30), (1.84, -30), (2.06, -6), (2.26, 16), (HIT, -8), (2.62, 2)], "ntilt": [(0.14, -14), (0.40, -8), (1.40, -8), (1.90, -18), (2.26, -14), (2.60, -16)],
    }, {
        "aR": [(1.57, 14, 0.94, 0.20), (1.70, 24, 0.90, 0.36), (1.86, 4, 0.88, 0.50), (2.00, -8, 0.86, 0.54), (2.16, 16, 0.92, 0.42), (2.30, 44, 0.97, 0.16), (2.38, 24, 0.98, -0.08)],
        "bR": [(BRK, 0), (1.66, 30), (1.90, 18), (2.14, 44), (2.33, 66), (HIT, -7), (2.52, 3), (2.60, 0)], "oR": [(BRK, 0), (1.66, 34), (1.90, 40), (2.14, 56), (2.33, 40), (HIT, 0), (2.60, 0)],
        "cL": [(0.30, 34), (1.40, 32), (1.90, 40), (HIT, 34), (2.6, 30)], "cR": [(0.30, 6), (1.40, 4), (1.66, 12), (1.95, 20), (2.30, 30), (HIT, 8), (2.6, 2)],
        "fL": [(1.66, 0.04, 0.16, 0.95), (1.84, 0.10, 0.34, 0.84), (2.00, 0.16, 0.10, 0.92), (2.18, 0.12, 0.26, 0.84), (2.36, 0.08, 0.22, 0.84)], "fR": [(1.64, 0.20, 0.12, 0.92), (1.82, 0.42, 0.20, 0.80), (2.00, 0.50, 0.00, 0.76), (2.18, 0.32, 0.26, 0.74), (2.36, 0.22, 0.24, 0.68)],
        "qL": [(1.52, 4), (1.70, -34), (2.40, -20), (2.56, 6)], "qR": [(1.52, 4), (1.70, -36), (2.34, -16), (2.50, 6)], "kR": [(1.7, 0.4), (2.3, 0.6)],
    }, [("aL", 0.0, 2.8, J0), ("aR", 0.0, BRK, J1), ("aR", HIT, 2.8, J1), ("fL", 0.0, 1.54, K0), ("fR", 0.0, 1.52, K1), ("fR", 2.52, 2.8, K1), ("fL", 2.60, 2.8, K0)],
        hang=[("L", J0, BRK, HIT, [(1.44, -17, 6, 0.86), (1.50, -17, 7, 0.87), (1.60, -10, 22, 1.03), (1.82, -4, 34, 1.03), (1.98, -3, 38, 1.03), (2.14, -6, 34, 1.03), (2.30, -12, 20, 1.02), (HIT, -15, 6, 1.0), (2.52, -15, 5, 0.99)], 0, 0)], auto=True,
        contacts={"handL": [0, 2.8], "handR": [0, BRK], "handR2": [HIT, 2.8], "footL": [0, 1.54], "footR": [0, 1.52], "footR2": [2.52, 2.8], "footL2": [2.60, 2.8]}, marks={"break": BRK, "hit": HIT})

    # ------------------------------------------------------------------------------------------------ ice_gap_R, 2.0 s
    IR = mirror(IL)
    Q0, Q1, QL0, QL1 = place(IR, "aR"), place(IR, "aR", GAP), place(IR, "aL"), place(IR, "aL", GAP)
    E0, E1, EL0, EL1 = place(IR, "fR"), place(IR, "fR", GAP), place(IR, "fL"), place(IR, "fL", GAP)
    TAP = 1.52
    vz = (GAP + 0.030 - 0.190 + 0.5 * G * (CATCH - LAUNCH) ** 2) / (CATCH - LAUNCH)
    air2 = lambda t: 0.190 + vz * (t - LAUNCH) - 0.5 * G * (t - LAUNCH) ** 2
    make("ice_gap_R", 2.0, IR, 0.0, IR, GAP, {
        "hx": [(0.20, -0.050), (0.36, -0.020), (0.58, 0.010), (0.80, 0.0), (1.0, 0.0)], "hy": [(0.20, 0.090), (0.36, -0.010), (0.58, 0.020), (0.80, 0.020), (1.0, 0.03)],
        "tz": [(0.12, -0.066), (0.21, -0.085), (0.29, 0.035)] + [(t, air2(t)) for t in (LAUNCH, 0.44, 0.52, 0.60, 0.68, 0.76, 0.84)] + [(1.0, GAP - 0.03)],
        "hyaw": [(0.20, -8), (0.40, 4), (0.62, 10), (0.80, 4), (1.18, 20), (1.40, 6), (1.60, -4)], "htilt": [(0.20, -4), (0.40, 2), (0.62, 4), (0.80, -4), (0.96, -24), (1.16, -48), (1.36, -22), (1.54, -6)],
        "hpitch": [(0.20, 26), (0.38, -4), (0.60, -10), (0.80, 6), (0.98, 18), (1.18, 14), (1.38, 8), (1.56, 6)], "syaw": [(0.20, 8), (0.42, -6), (0.62, -14), (0.80, 6), (1.18, 6), (1.38, -14), (TAP, 14), (1.66, 6)],
        "stilt": [(0.20, 16), (0.40, 4), (0.62, 12), (0.80, 20), (1.0, 28), (1.18, 32), (1.40, 24), (1.60, 18)], "spitch": [(0.20, 4), (0.38, -10), (0.60, -16), (0.80, 2), (0.88, -10), (1.18, -12), (1.40, -10), (TAP, 6), (1.62, -4)],
        "nlook": [(0.16, 30), (0.36, 34), (0.62, 32), (0.80, 20), (0.96, 8), (1.18, -34), (1.32, -20), (TAP, 6), (1.70, 14)], "nturn": [(0.20, -4), (0.62, -6), (0.80, -6), (1.18, 22), (1.38, 10), (1.62, 0)], "ntilt": [(0.20, 16), (0.40, 6), (0.62, 12), (0.80, 18), (1.0, 14), (1.18, 6), (1.42, 14)],
    }, {
        "aR": [(0.44, 26, 0.88, -0.05), (0.56, 34, 0.90, 0.22), (0.68, 56, 0.94, 0.10), (0.76, 62, 0.98, -0.22)], "bR": [(0.33, 0), (0.44, 30), (0.58, 72), (0.68, 62), (CATCH, -7), (0.86, 4), (0.94, 0)], "oR": [(0.33, 0), (0.46, 40), (0.60, 54), (0.70, 30), (CATCH, 0), (0.94, 0)],
        "aL": [(0.24, -20, 0.92, 0.24), (0.36, -4, 0.92, 0.16), (0.50, 44, 0.96, 0.06), (0.72, 50, 0.98, 0.02), (0.92, 34, 0.98, 0.18), (1.16, 12, 0.99, 0.32), (1.32, 34, 0.92, 0.34), (1.43, 34, 0.96, 0.04)],
        "bL": [(0.12, 0), (0.26, 34), (0.50, 50), (0.90, 30), (1.16, 36), (1.40, 66), (TAP, -7), (1.60, 3), (1.68, 0)], "oL": [(0.12, 0), (0.26, 40), (0.50, 50), (0.90, 60), (1.16, 56), (1.40, 44), (TAP, 0), (1.68, 0)],
        "cR": [(0.20, 32), (0.40, 12), (0.60, 20), (0.80, 40), (1.18, 38), (1.5, 34)], "cL": [(0.20, 4), (0.50, 26), (0.74, 30), (1.0, 20), (1.2, 16), (1.40, 26), (TAP, 8)],
        "fL": [(0.38, 0.12, 0.06, 0.97), (0.46, 0.10, 0.12, 0.96), (0.62, 0.10, 0.34, 0.86), (0.80, 0.14, 0.24, 0.92), (0.98, 0.26, 0.12, 0.95), (1.18, 0.26, 0.06, 0.96), (1.38, 0.24, 0.12, 0.84), (1.50, 0.28, 0.06, 0.72)],
        "fR": [(0.32, 0.12, 0.10, 0.96), (0.46, 0.16, 0.24, 0.92), (0.62, 0.20, 0.56, 0.66), (0.80, 0.10, 0.44, 0.76), (0.98, -0.02, 0.22, 0.90), (1.18, 0.16, 0.38, 0.72), (1.40, 0.06, 0.26, 0.86), (1.60, 0.08, 0.20, 0.88)],
        "qL": [(0.26, 4), (0.46, -40), (0.80, -38), (1.18, -34), (1.44, -10), (1.60, 6)], "qR": [(0.20, 4), (0.40, -40), (0.80, -42), (1.18, -44), (1.5, -22), (1.72, 6)], "yL": [(0.36, 24), (0.62, 14), (1.2, 14), (1.6, 24)], "yR": [(0.36, 10), (1.4, 10)], "kL": [(0.34, 0.66), (0.60, 0.35), (1.18, 0.45), (1.5, 0.66)], "kR": [(0.34, 0.5), (0.60, 0.45), (1.18, 0.3), (1.6, 0.4)],
    }, [("aR", 0.0, 0.34, Q0), ("aR", CATCH, 2.0, Q1), ("aL", 0.0, 0.13, QL0), ("aL", TAP, 2.0, QL1), ("fL", 0.0, 0.28, EL0), ("fR", 0.0, 0.21, E0), ("fL", 1.62, 2.0, EL1), ("fR", 1.74, 2.0, E1)],
        hang=[("R", Q0, 0.0, 0.32, [(0.20, 20, 20, 0.95), (0.40, 24, 24, 0.95)], 1, 0.12),
              ("R", Q1, CATCH, 2.0, [(0.80, 28, 20, 0.84), (0.95, 30, 24, 1.01), (1.16, 44, 32, 1.03), (1.38, 32, 24, 1.02), (1.56, 22, 14, 1.0)], 0.10, 1)],
        contacts={"handR": [0, 0.34], "handR2": [CATCH, 2.0], "handL": [0, 0.13], "handL2": [TAP, 2.0], "footL": [0, 0.28], "footR": [0, 0.21], "footL2": [1.62, 2.0], "footR2": [1.74, 2.0]},
        marks={"launch": LAUNCH, "catch": CATCH, "gap": round(GAP * RK, 4)})
    M.CHAINS += [("ice_hang_R", "ice_gap_R"), ("ice_gap_R", "ice_hang_R")]

    # ------------------------------------------------------------------------------------------------ summit_win, 3.0 s
    # on the top: two breaths bent over, hands on the knees; looks up; both fists; a jump; lands, the arms stay up; ends in cheer_summit's first frame
    W1 = dict(M.CLIPS["cheer_summit"][2](0.0)[0])
    GL_, GR_ = place(W1, "fL"), place(W1, "fR")
    UP, DOWN_ = 1.57, 2.03
    WD = 0.050                                                 # he stands wide while he breathes, lands with the feet together (Blender E)
    GL0, GR0 = GL_ + Vector((WD, 0, 0)), GR_ - Vector((WD, 0, 0))
    W0 = dict(W1, hy=W1["hy"] + 0.085, hz=-0.120, hpitch=44, spitch=30, nlook=-14, ntilt=0, gL=1.0, gR=1.0, jL=1.0, jR=1.0, cL=8, cR=8, wL=0, wR=0, kL=0.16, kR=0.16, fxL=GL0.x, fxR=GR0.x)
    for q, g in SIDES:
        W0.update({"ax" + q: g * (GL0.x + 0.020), "ay" + q: W1["fy" + q] - 0.075, "az" + q: W1["fz" + q] + 0.665 * LEG})
    KN = {q: place(W0, "a" + q) for q in "LR"}
    hop = 0.5 * G * ((DOWN_ - UP) / 2) ** 2
    jump = lambda t: -0.012 + hop - 0.5 * G * (t - (UP + DOWN_) / 2) ** 2
    SHX = Z["shx"]
    make("summit_win", 3.0, W0, 0.0, W1, 0.0, {
        "hx": [(0.8, 0.004), (1.2, 0.0)], "hy": [(0.80, W0["hy"]), (1.14, W1["hy"] + 0.010), (1.40, W1["hy"] + 0.030), (UP, W1["hy"]), (DOWN_, W1["hy"]), (2.16, W1["hy"] + 0.030), (2.42, W1["hy"])],
        "tz": [(0.18, -0.110), (0.40, -0.124), (0.60, -0.110), (0.82, -0.124), (1.12, -0.030), (1.24, -0.026), (1.42, -0.115), (1.50, -0.068)] + [(t, jump(t)) for t in (UP, 1.65, 1.72, 1.80, 1.88, 1.95, DOWN_)] + [(2.15, -0.100), (2.38, -0.024), (2.52, -0.060), (2.68, -0.030), (2.84, -0.062)],
        "hpitch": [(0.18, 41), (0.40, 45), (0.60, 41), (0.82, 42), (1.14, 2), (1.42, 20), (UP, 0), (1.80, -8), (DOWN_, 4), (2.15, 18), (2.40, -2)],
        "spitch": [(0.18, 20), (0.40, 32), (0.60, 19), (0.82, 26), (1.14, -6), (1.42, 10), (UP, -14), (1.80, -16), (DOWN_, -4), (2.15, 8), (2.40, -4)],
        "nlook": [(0.18, -8), (0.40, -16), (0.60, -6), (0.74, 6), (0.96, 30), (1.20, 24), (1.42, 14), (UP, 28), (1.80, 32), (2.15, 8), (2.40, 24)], "ntilt": [(0.9, 0), (1.20, -5), (1.80, 7), (2.4, -5)], "nturn": [(0.96, 0), (1.2, 6), (1.8, -8), (2.4, 5)],
        "htilt": [(0.18, 1), (0.60, -1), (0.90, 0), (1.42, 0), (1.80, 7), (2.10, 1), (2.40, -2)], "hyaw": [(1.0, 0), (1.42, 6), (1.80, -8), (2.15, 0)], "syaw": [(1.0, 0), (1.42, 8), (1.80, -10), (2.15, 4), (2.45, -5), (2.75, 3)], "stilt": [(0.18, 0), (1.42, 0), (1.80, 8), (2.15, 0)],
    }, {
        **{"a" + q: [(0.98, -62, 0.80, -0.26), (1.12, -22, 0.56, -0.40), (1.19, 24, 0.74, -0.24), (1.25, 46 + v, 0.98, -0.06), (1.31, 42 + v, 0.96, -0.02), (1.44, -34, 0.92, 0.26), (1.51, 4, 0.97, 0.06), (UP + 0.02, 48 + v, 0.99, -0.05), (1.80, 53 + 2 * v, 1.0, -0.02), (DOWN_, 46 + v, 0.98, -0.06), (2.15, 26, 0.82, -0.12), (2.40, 50 + v, 0.99, -0.10), (2.54, 30, 0.84, -0.14), (2.69, 50 - v, 0.99, -0.12), (2.85, 30, 0.84, -0.14)] for q, v in (("L", 5), ("R", -5))},
        **{"g" + q: [(0.80, 1.0), (1.05, 0.2), (1.24, W1["g" + q])] for q in "LR"}, **{"j" + q: [(0.80, 1.0), (1.00, 0.0)] for q in "LR"}, **{"c" + q: [(0.18, 16), (0.40, 6), (0.60, 16), (0.82, 8), (1.12, 20), (1.27, 64), (1.44, 0), (UP, 66), (2.03, 68), (2.15, 46), (2.40, 68), (2.54, 50), (2.69, 68), (2.85, 52)] for q in "LR"},
        "fL": [(UP + 0.04, 0.05, 0.10, 0.95), (1.70, 0.08, 0.36, 0.80), (1.80, 0.12, 0.56, 0.58), (1.90, 0.10, 0.26, 0.86)], "fR": [(UP + 0.04, 0.06, 0.04, 0.95), (1.70, 0.14, -0.06, 0.82), (1.80, 0.20, -0.14, 0.70), (1.92, 0.10, -0.02, 0.92)], **{"q" + q: [(1.50, 0), (UP + 0.05, -40), (1.80, -30), (1.96, -14), (DOWN_ + 0.02, 0)] for q in "LR"}, **{"k" + q: [(0.8, 0.16), (1.42, 0.18), (1.8, 0.4), (2.15, 0.22), (2.4, 0.3)] for q in "LR"},
    }, [("aL", 0.0, 0.80, KN["L"]), ("aR", 0.0, 0.80, KN["R"]), ("fL", 0.0, UP, GL0), ("fR", 0.0, UP, GR0), ("fL", DOWN_, 3.0, GL_), ("fR", DOWN_, 3.0, GR_)],
        contacts={"footL": [0, UP], "footR": [0, UP], "footL2": [DOWN_, 3.0], "footR2": [DOWN_, 3.0]}, marks={"jump": UP, "land": DOWN_})
    M.CHAINS += [("summit_win", "cheer_summit")]
