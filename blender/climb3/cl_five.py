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

    def make(name, dur, p0, r0, p1, r1, body, limb, pins, hang=(), fps=60, contacts=None, marks=None, up_split=None):
        """p0, r0 / p1, r1: first and last pose and how far the root is up; body: channel -> keys, "tz" = the hips' height over their rest, rise included;
        limb: channel -> keys; "aL" [(t, deg, reach, y)], "fL" [(t, out, back, down)] free places
        pins: [(limb "aL".., t0, t1, place or function of t)]
        hang: [(side, place or function, t0, t1, keys (t, side deg, out deg, arm lengths), ease in s, ease out s)]"""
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

        def base(t):
            """the body, the limbs' plain numbers, and how far the root is up"""
            c = st["c"]
            p = dict(p0)
            for k, f in c.items():
                if not isinstance(f, list) and k != "tz":
                    p[k] = f(t)
            H = Vector((p["hx"], p["hy"], c["tz"](t)))
            for s, at, t0, t1, f, e0, e1 in st["hang"]:
                a = 1.0 if t0 <= 0 else sm((t - t0) / e0)
                b = 1.0 if t1 >= dur else sm((t1 - t) / e1)
                w = min(a, b)
                if w > 0:
                    x, y, l = (g(t) for g in f)
                    v = Vector((math.tan(rad(x)), math.tan(rad(y)), -1.0)).normalized() * l * ARM
                    H = H.lerp(at(t) + v - shoulder(p, s), w)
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
