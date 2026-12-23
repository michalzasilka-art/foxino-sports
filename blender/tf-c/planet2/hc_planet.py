"""the first and the last picture: the planet as an opened apple, its sleeping heart, and the closed planet that smiles.
planet-hot / planet-cold: half a world, radius 15, the cut is the plane x = 0 of the piece, hot half on +x. Side by side at the same place they are the whole planet; to open it turn them about y and move them apart.
Round the cut runs the zip: the teeth of both halves lock when the planet is whole."""
from hc_lib import *
import hc_land as D
from hc_zip import tooth
R0 = 15.0

def to_x(P, s): return s.tf(np.diag([P.sg, 1.0, 1.0]) @ rot("z", 90))               # +y of the half (out of the cut) -> towards the other half; the cold half is the hot one in the mirror. phi: 0 = top, 90 = back, 180 = bottom, 270 = front (its face)
def on(parts, phi, th, r=R0):
    """a piece of land on the round back: phi round the axis, th degrees behind the rim (before to_x)"""
    M = rot("y", -phi) @ rot("z", -(90 + th)); d = M @ np.array([0, 1.0, 0]); return [p.tf(M, d * (r - 0.28)) for p in parts]

def half(P, q=1):
    R, n = R0, (44 if q else 18); a = [rad(x) for x in ((-90, -74, -58, -42, -27, -13, -3.5) if q else (-90, -60, -30, -4))]; back = [(R * C(x) if x > -1.57 else 0, R * S(x)) for x in a]
    if q:
        prof = back + [(R - 0.10, -0.42), (R - 0.32, -0.02), (R - 1.5, -0.02), (R - 1.75, -0.30), (R - 1.85, -1.3), (R - 2.1, -1.5), (R - 4.3, -1.5), (R - 4.6, -1.7), (R - 4.7, -2.6), (R - 4.95, -2.8), (R - 6.1, -2.70), (R - 7.3, -2.8), (R - 7.5, -2.55), (R - 7.8, -2.5), (R - 9.4, -2.5), (R - 9.7, -2.75)]
        m = [P.top] * 6 + ["dark", P.top, P.top, P.top, P.r1, P.r1, P.r1, P.r1, P.r2, P.r2, P.liq, P.liq2, P.r2, P.r2, P.r2, P.r2]; o = [0.55, 0.65, 0.75, 0.88, 0.96, 1, 0.9, 1, 1, 1, 0.95, 0.72, 0.85, 1, 0.95, 0.7, 0.8, 1, 1, 0.85, 1, 1, 0.9]; h, bs = R - 9.7, (18, 38, 62, 90)
    else: prof = back + [(R - 0.3, -0.02), (R - 1.8, -0.3), (R - 2.0, -1.5), (R - 4.7, -1.6), (R - 4.9, -2.7), (R - 7.4, -2.7), (R - 9.7, -2.6)]; m = [P.top] * 5 + [P.r1, P.r1, P.r2, P.liq, P.r2]; o = [0.6, 0.8, 1, 1, 1, 1, 0.8, 1, 0.8, 1, 0.9]; h, bs = R - 9.7, (40, 90)
    z0 = prof[-1][1]
    for b in bs: prof.append((h * C(rad(b)) if b < 90 else 0, z0 - h * 0.85 * S(rad(b)))); m.append(P.deep); o.append(0.95 - b / 170)
    out = [lit_uv(lathe(prof, n, m, o, 46))]
    for i, (p, t, k) in enumerate(((350, 38, 0.95), (62, 24, 0.75), (126, 27, 0.8), (24, 16, 0.6), (205, 40, 0.8), (165, 18, 0.6), (285, 72, 0.7))): out += on(D.cone(P, 0, 2.4 * k, 3.2 * k, i), p, t)
    for i, (p, t) in enumerate(((78, 14), (110, 12), (143, 16), (42, 34), (192, 15), (335, 13), (232, 66))): out += on(D.mesa(P, 0, 2.1, 1.7, 1.5 + 0.5 * (i % 2), i, 1), p, t)
    for i, (p, t, k) in enumerate(((86, 30, 1), (118, 42, 1.2), (12, 60, 1), (182, 58, 1.1), (222, 30, 0.8), (322, 46, 1), (258, 62, 0.8))): out += on(D.dune(P, 0, 2.4 * k, 2.0 * k, 0.9 * k, i), p, t)
    if q:
        for i, (a, k) in enumerate(((18, 1), (66, 1.15), (112, 0.9), (166, 1.05), (208, 0.95), (252, 1.15), (300, 0.9), (342, 1))):      # small life on the first step inside
            r = R - 3.2; s_ = D.cluster(P, 0, [(0.42 * k, 1.5 * k, 6, -8, 0, 0), (0.32 * k, 1.0 * k, -14, 18, -0.55, 0.1), (0.28 * k, 0.75 * k, 16, -14, 0.5, -0.2)]); out += [p.tf(rot("y", 50 * i), (r * C(rad(a)), -1.5, r * S(rad(a)))) for p in s_]
    out = [to_x(P, p) for p in out]; N_ = 32; k = 1.40                               # the zip round the rim
    for i in range(N_ if q else 0):
        a = 2 * PI * (i + (0.25 if P.hot else 0.75)) / N_; c = tooth(P, 0).tf(k=(k, k, k)).tf(t=(1.42, 0.10 + R0, 0)).tf(rot("x", math.degrees(a))); out.append(c.tf(np.diag([P.sg, 1, 1.0])))
    return out

RH = 3.3
def heart(P, q=1):
    A = [rad(a) for a in ((3, 13, 23, 32, 34, 41, 43, 53, 62, 64, 71, 73, 82, 90) if q else (3, 28, 40, 62, 90))]; r = [RH if not (q and i in (4, 5, 9, 10)) else RH * 0.965 for i in range(len(A))]; e, l = P.skin, ("lava2" if P.hot else "snow")
    s = lathe([(k * C(a) if a < 1.565 else 0, k * S(a)) for k, a in zip(r, A)], 28 if q else 12, [e, e, e, l, l, l, e, e, l, l, l, e, e] if q else [e, l, e, e], 1, 40); return [lit_uv(to_x(P, s).tf(np.diag([-1.0, 1, 1])))]
def heart_ring(q=1): r = RH; p = [(0.93, -0.24), (1.09, -0.28), (1.16, -0.19), (1.16, -0.07), (1.145, -0.05), (1.145, 0.05), (1.16, 0.07), (1.16, 0.19), (1.09, 0.28), (0.93, 0.24)] if q else [(0.95, -0.26), (1.15, -0.2), (1.15, 0.2), (0.95, 0.26)]; return [lathe([(r * a, y) for a, y in p], 36 if q else 14, ["metal", "shell", "shell", "dark", "use", "dark", "shell", "shell", "metal"] if q else ["shell", "use", "shell"], 1, 50).tf(rot("z", 90))]

def arc(f, x0, w, y0, h, r, n=9, k=6):
    """a thick line bent over a round front: h > 0 = like a bridge (laughs), h < 0 = like a bowl (sleeps)"""
    T = np.linspace(0.06 * PI, 0.94 * PI, n); return tube([f(x0 + w * C(t), y0 + h * S(t)) for t in T], [r * (0.55 + 0.45 * S(t) ** 0.5) for t in T], k, "ink", ("ink", "ink"))
def face(r, awake, q=1, lift=0.0):
    """on a ball of radius r, looks to -z. Asleep: two bowls. Awake: two bridges, a wide smile, two round cheeks"""
    R = r * 1.012; f = lambda x, y: (x * r, y * r, -math.sqrt(max(0, R * R - (x * r) ** 2 - (y * r) ** 2))); n, k = (10, 6) if q else (5, 4); w = 0.034 * r
    if not awake: return [arc(f, sg * 0.42, 0.19, 0.12 + lift, -0.13, w, n, k) for sg in (1, -1)] + [arc(f, 0, 0.07, -0.14 + lift, -0.05, w * 0.8, n, k)]
    out = [arc(f, sg * 0.42, 0.17, 0.08 + lift, 0.20, w, n, k) for sg in (1, -1)] + [arc(f, 0, 0.24, -0.10 + lift, -0.20, w * 1.1, n + 3, k)]
    for sg in (1, -1): c = np.array(f(sg * 0.62, -0.14 + lift)); d = c / np.linalg.norm(c); u = np.cross([0, 1, 0], d); u /= np.linalg.norm(u); v = np.cross(d, u); M = np.stack([u, d, v], 1); out.append(lathe([(0.105 * r, -0.03 * r), (0.095 * r, 0.004 * r), (0, 0.012 * r)], 12 if q else 6, "cheek").tf(M if np.linalg.det(M) > 0 else M @ np.diag([-1.0, 1, 1]), c))
    return out

BOW = [f"bow-{i}" for i in range(1, 7)]
def bow_ring(q=1):
    """flat ring of six colours round the planet, both sides"""
    n = 64 if q else 28; s = Part(); A = [2 * PI * i / n for i in range(n)]; I = [s.add([((18.0 + 1.0 * k) * C(a), 0, (18.0 + 1.0 * k) * S(a)) for a in A]) for k in range(7)]
    for k in range(6): s.strip(I[k], I[k + 1], BOW[5 - k])
    up(s); b = s.copy(); b.tf(t=(0, -0.05, 0)).flip(); return [s, b]
def bow_arch(q=1):
    """rainbow over the closed zip: half a circle, outer radius 27, stands on y = 0, seen from both sides"""
    n = 40 if q else 18; A = [PI * i / n for i in range(n + 1)]; out = []
    for z, sg in ((0.0, -1), (0.05, 1)):
        s = Part(); I = [s.add([((27 - 1.15 * k) * C(a), (27 - 1.15 * k) * S(a), z) for a in A]) for k in range(7)]
        for k in range(6): s.strip(I[k], I[k + 1], BOW[k], False)
        s.F = [(I_, m, t) if newell(np.array([s.V[i] for i in I_]))[2] * sg > 0 else (I_[::-1], m, t) for I_, m, t in s.F]; out.append(s)
    return out
