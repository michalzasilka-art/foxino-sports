"""THE ZIP. Its line is x = 0. Closed: the hems lie at x = +-2. Open: 4 m further out, at +-6. Every piece reaches to x = +-8 (the grid), there the ground goes on.
Pieces are 4 m long (z -2 .. 2), half and the bends 8 m (z -4 .. 4). Pitch of the teeth: 3 on each side in 4 m, hot ones at a quarter, cold ones at three quarters of a step.
Everything nearer than 7.5 m to the line moves when it opens, the line at 8 m stands still: zip.js does the same in the game while the slider runs."""
from hc_lib import *

OUT, HEM, GAP, STEP = 8.0, 2.0, 4.0, 4 / 3
# the cut through one side (distance from the line, height), from the ground over the hem and the tape down the wall
CUT = [(2.78, 0.0), (2.62, 0.10), (2.24, 0.12), (2.05, 0.02), (2.0, -0.20), (0.0, -0.20), (0.0, -0.40), (1.62, -0.46), (1.48, -1.45), (1.78, -1.62), (1.76, -1.95), (1.50, -2.15), (1.62, -3.35), (2.3, -4.0), (5.0, -5.6)]
MAT = ["top", "skin", "skin", "skin", "dark", "dark", "deep", "r1", "r1", "band", "r2", "r2", "deep", "deep"]
AO = [1, 1, 1, 0.9, 0.66, 0.85, 0.7, 0.5, 0.8, 0.74, 0.9, 0.7, 0.72, 0.55, 0.42]
FCUT = [(2.78, 0.0), (2.42, 0.13), (2.0, -0.20), (0.0, -0.20), (0.0, -0.42), (1.55, -1.75), (1.55, -2.05), (2.0, -4.0), (5.0, -5.6)]
FMAT = ["skin", "skin", "dark", "dark", "r1", "band", "r2", "deep"]
FAO = [1, 1, 0.75, 0.8, 0.6, 0.76, 0.76, 0.6, 0.42]


def tooth(P, q=1):
    """from its foot at 0 to its tip at -1.95 (towards the other side), its top at y 0"""
    m = P.skin if P.hot else "ice"
    if not q: A = np.array([(0, 0.26), (1.05, 0.30), (1.85, 0.30), (1.85, -0.30), (1.05, -0.30), (0, -0.26)])[[0, 2, 3, 5]]; s = Part(30); s.loft([flat(A * [-1, 1], -0.26), flat(A * [-1, 1], 0.0)], [m], [0.7, 1], (None, m)); return s.out()
    A = np.array([(0, 0.27), (1.02, 0.25), (1.26, 0.325), (1.68, 0.325), (1.92, 0.20), (1.92, -0.20), (1.68, -0.325), (1.26, -0.325), (1.02, -0.25), (0, -0.27)]); B = np.array([(0, 0.19), (1.02, 0.17), (1.31, 0.25), (1.64, 0.25), (1.82, 0.13), (1.82, -0.13), (1.64, -0.25), (1.31, -0.25), (1.02, -0.17), (0, -0.19)]); s = Part(50)
    s.loft([flat(A * [-1, 1], -0.34), flat(A * [-1, 1], -0.07), flat(B * [-1, 1], 0.0)], [m, m], [0.62, 1, 1], (None, m)); return s.out()


def side(P, z0, z1, gap, line=lambda z: 0.0, q=1, segs=None, out=None):
    """one side between z0 and z1: gap(z) = how far open, line(z) = where the line lies, out = where the ground ends"""
    n = segs or max(1, round((z1 - z0) / (1.3334 if q else 4))); Z = np.linspace(z0, z1, n + 1); sg = P.sg; cut, mat, ao = (CUT, MAT, AO) if q else (FCUT, FMAT, FAO); f = lambda m: getattr(P, m, m); out = (lambda z: line(z) + sg * OUT) if out is None else out; s = Part(46 if P.hot else 30)
    wob = lambda x, y, z: x + ((0.10 * S(PI * (z - z0) / 2 + y) if y < -1 and q else 0))
    R = [s.add([(line(z) + sg * (wob(x, y, z) + gap(z)), y, z) for x, y in cut], ao) for z in Z]; E = [s.add([(out(z), 0, z)])[0] for z in Z]
    for i in range(n):
        a, b = R[i], R[i + 1]; F = [([E[i], a[0], b[0], E[i + 1]], P.top)] + [([a[j], a[j + 1], b[j + 1], b[j]], f(m)) for j, m in enumerate(mat)]
        for I, m in F: s.face(I if sg > 0 else I[::-1], m)
    if newell(np.array([s.V[i] for i in s.F[0][0]]))[1] < 0: s.flip()
    lit_uv(s); T = []
    for k in range(round((z1 - z0) / STEP)):                                     # counted from the start of the piece: the rhythm goes on in the next piece, 4 m or 8 m
        z = z0 + (k + (0.25 if sg > 0 else 0.75)) * STEP
        t = tooth(P, q).tf(np.diag([sg, 1, 1.0])).tf(t=(sg * 1.38, 0.05, z)); T.append(t.warp(lambda v: (v[0] + line(v[2]) + sg * gap(v[2]), v[1], v[2])))      # every point goes sideways only: the teeth of both sides can never touch each other
    return [s] + T


def end(P, q=1, front=1):
    """the zip ends in a round hem with a metal stop; front = 1: at the far end, -1: at the near one. The ground closes round it up to z = 2"""
    sg = P.sg; c0 = -0.95; k = 6 if q else 3; cut, mat, ao = (CUT, MAT, AO) if q else (FCUT, FMAT, FAO); f = lambda m: getattr(P, m, m); s = Part(46 if P.hot else 30); deep = 6 if q else 4
    places = [(-2.0, None)] + [(c0, rad(90 * i / k)) for i in range(k + 1)]; R = []
    for z, a in places: R.append(s.add([((sg * x, y, z * front) if a is None else (sg * max(x * C(a), 0), y, (c0 + x * S(a)) * front)) for x, y in cut[:deep]], ao[:deep]))
    for a, b in zip(R, R[1:]):
        for j in range(deep - 1):
            I = [a[j], a[j + 1], b[j + 1], b[j]]
            if j < deep - 1: s.face(I, f(mat[j]))
    o = s.add([(sg * OUT, 0, -2.0 * front), (sg * OUT, 0, 2.0 * front), (0, 0, 2.0 * front)]); s.face([o[0]] + [r[0] for r in R] + [o[2], o[1]], P.top); up(s); lit_uv(s)
    T = []
    for i in (0, 1, 2):
        z = (i + (0.25 if sg > 0 else 0.75)) * STEP - 2
        if front < 0: z = z if z > -0.6 else None
        elif z > 0.0: z = None
        if z is not None and (front > 0 and z < -0.35 or front < 0 and z > 0.35): T.append(tooth(P, q).tf(np.diag([sg, 1, 1.0])).tf(t=(sg * 1.38, 0.05, z)))
    w = Part(P.soft); R = [w.add([(0, y, -2.0 * front), (sg * (x + (0.10 * S(y) if y < -1 and q else 0)), y, -2.0 * front)], a) for (x, y), a in list(zip(cut, ao))[deep:]]      # the wall under the end: looking along the open zip one does not see through under it
    for i, (a, b) in enumerate(zip(R, R[1:])): I = [a[0], a[1], b[1], b[0]]; N_ = newell(np.array([w.V[v] for v in I])); w.face(I if N_[2] * front < 0 else I[::-1], f(mat[deep + i]))
    return [s, lit_uv(w)] + T

def stop(q=1, front=1):
    O_ = rrect(2.1, 0.85, 0.3, 4 if q else 1, 0); O2 = rrect(2.1, 0.85, 0.3, 4 if q else 1, 0.09); O3 = rrect(2.1, 0.85, 0.3, 4 if q else 1, 0.2); s = Part(50); s.loft([flat(O_, -0.38), flat(O_, 0.12), flat(O2, 0.22), flat(O3, 0.24)] if q else [flat(O_, -0.38), flat(O2, 0.22)], ["metal", "metal", "shell"] if q else ["metal"], [0.6, 1, 1, 1] if q else [0.6, 1], (None, "shell" if q else "metal")); return s.out().tf(t=(0, 0, 0.28 * front))


SMOOTH = lambda z: GAP * sm(-4, 4, z)
def pieces(q=1):
    """name -> (parts of both sides, hot, cold)"""
    sh = lambda k: (lambda z: k * 4.0 * sm(-4, 4, z)); R = {}
    R["zip-closed"] = ([], *[side(P, -2, 2, lambda z: 0.0, q=q) for P in (HOT, COLD)])
    R["zip-open"] = ([], *[side(P, -2, 2, lambda z: GAP, q=q) for P in (HOT, COLD)])
    R["zip-half"] = ([], *[side(P, -4, 4, SMOOTH, q=q, segs=8 if q else 4) for P in (HOT, COLD)])
    for nm, k in (("left", 1), ("right", -1)):                                  # the ground of a bend is as wide as both its ends together
        R[f"zip-bend-{nm}"] = ([], *[side(P, -4, 4, lambda z: 0.0, sh(k), q, 8 if q else 4, out=lambda z, sg=P.sg: sg * OUT + (4.0 * k if sg * k > 0 else 0.0)) for P in (HOT, COLD)])
    for nm, f in (("end", 1), ("start", -1)): R[f"zip-{nm}"] = ([stop(q, f)], *[end(P, q, f) for P in (HOT, COLD)])
    return R
