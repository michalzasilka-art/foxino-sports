"""The five dragon heads and tails (PADDLING, Blender D). Each head is a solid volume (vol.py), so skull, brows, cheeks and snout run softly into each other; then few triangles with the normals of the volume;
then the colours are cut in along clean lines (pdl.split). Coordinates: the boat's own (x = left, y up, z ahead)."""
import math
import numpy as np
import vol
from vol import Grid, smin, smax
from pdl import hexl, unit, lerp, sst, mesh, join, face, both, mirror, grid, sweep, tuft, cone, eye, split, tint, facet, tidy, move, rot, ring, tube, UP
from hull import belly as _belly

WHITE, PUPIL, TONGUE, MOUTH, MOUTH2 = hexl("#FFFDF6"), hexl("#1B1236"), hexl("#FF6B7F"), hexl("#A8243F"), hexl("#5C1230")


FAR = False                                                                                         # True: the same heads for the boats from 22 m on
_tuft, _cone, _eye, _sweep = tuft, cone, eye, sweep


def tuft(b, d, L, w, th, root, tip, bend=(0, 0, 0), side=None, st=(0, 0.35, 0.7), prof=(0.75, 1.0, 0.68)):  # noqa: F811
    return _tuft(b, d, L, w, th, lerp(root, tip, 0.35), tip, bend, side, (0,), (0.95,)) if FAR else _tuft(b, d, L, w, th, root, tip, bend, side, st, prof)


def cone(base, tip, r, col, sides=4, blunt=0.0, tipcol=None, mid=None):  # noqa: F811
    return _cone(base, tip, r, col, 3, blunt, tipcol) if FAR else _cone(base, tip, r, col, sides, blunt, tipcol, mid)


def sweep(Q, sec, K, ref=UP, out=None, caps=(None, None), flat=False):  # noqa: F811
    if not FAR:
        return _sweep(Q, sec, K, ref, out, caps, flat)
    n, K = len(Q), np.asarray(K, float)
    i = [0, n // 2, n - 1] if n > 2 else [0, n - 1]
    return _sweep(np.asarray(Q, float)[i], np.broadcast_to(np.asarray(sec, float), (n, *np.shape(sec)[-2:]))[i][:, ::2], K[i] if K.ndim > 1 else K, ref, out, caps, flat)


def belly(Q, wid, thick, T, **k):
    return _belly([Q[0], Q[len(Q) // 2], Q[-1]], [wid[0], wid[len(Q) // 2], wid[-1]], [thick[0]] * 3, T, **{**k, "back": 4.0}) if FAR else _belly(Q, wid, thick, T, **k)


def ell(p, c, r, turn=0.0):
    """an egg: c = middle, r = half sizes, turn = nose up (radians)"""
    x, y, z = p[0] - c[0], p[1] - c[1], p[2] - c[2]
    if turn:
        k, s = math.cos(turn), math.sin(turn)
        y, z = y * k - z * s, y * s + z * k
    a = np.sqrt((x / r[0]) ** 2 + (y / r[1]) ** 2 + (z / r[2]) ** 2)
    b = np.sqrt((x / r[0] ** 2) ** 2 + (y / r[1] ** 2) ** 2 + (z / r[2] ** 2) ** 2)
    return a * (a - 1) / np.maximum(b, 1e-4)


def cap(p, a, b, ra, rb, flat=1.0):
    """a rod from a to b, thick ra and rb. flat < 1: lower than wide"""
    a, b = np.array(a, float), np.array(b, float)
    d = b - a
    q = [p[i] - a[i] for i in range(3)]
    t = np.clip((q[0] * d[0] + q[1] * d[1] + q[2] * d[2]) / (d @ d), 0, 1)
    return np.sqrt((q[0] - d[0] * t) ** 2 + ((q[1] - d[1] * t) / flat) ** 2 + (q[2] - d[2] * t) ** 2) - (ra + (rb - ra) * t)


def pair(p):
    """both sides at once"""
    return [np.abs(p[0]), p[1], p[2]]


def sculpt(f, lo, hi, vox, tris, blur=1):
    """volume -> [P, N, K, I], the same on both sides"""
    tris = {True: max(48, int(tris * 0.30)), False: tris}[FAR]
    g = Grid(lo, hi, vox).fill(lambda x, y, z: f([x, y, z])).blur(blur)
    import openvdb as vdb
    import bpy
    v = vdb.FloatGrid(9.0)
    D = g.D
    if FAR:                                                                                          # (few triangles: one half, closed with a flat wall in the middle, and later its mirror image; Decimate's own symmetry folds one side)
        D = np.maximum(D, (0.5 * g.v - (g.lo[0] + np.arange(g.n[0]) * g.v)).astype(np.float32)[:, None, None])
    v.copyFromArray(np.ascontiguousarray(D))
    P, Q = v.convertToQuads(isovalue=0.0)
    P, Q = np.asarray(P, np.float32) * g.v + g.lo, np.asarray(Q, np.int64)
    tris = tris / 2 + 8 if FAR else tris
    me = bpy.data.meshes.new("t")
    me.from_pydata(P.tolist(), [], Q.tolist())
    ob = bpy.data.objects.new("t", me)
    bpy.context.scene.collection.objects.link(ob)
    m = ob.modifiers.new("d", "DECIMATE")
    m.ratio = min(1.0, tris / (2 * len(Q)))
    m.use_symmetry, m.symmetry_axis, m.use_collapse_triangulate = not FAR, "X", True
    e = ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    r = e.to_mesh()
    r.calc_loop_triangles()
    p, t = np.empty(len(r.vertices) * 3, np.float32), np.empty(len(r.loop_triangles) * 3, np.int32)
    r.vertices.foreach_get("co", p)
    r.loop_triangles.foreach_get("vertices", t)
    e.to_mesh_clear()
    bpy.data.objects.remove(ob)
    bpy.data.meshes.remove(me)
    P, T = p.reshape(-1, 3).astype(float), t.reshape(-1, 3).astype(int)
    rim = np.abs(P[:, 0]) < vox * (1.1 if FAR else 0.6)
    P[rim, 0] = 0.0
    if FAR:
        T = T[~rim[T].all(1)]                                                                        # (the flat wall goes)
    for _ in range(2):                                                                               # back onto the volume (the decimation cuts corners)
        n, d = g.grad(P), g.at(P)
        P = P - n * np.clip(d, -vox, vox)[:, None] * 0.8
    nb = [np.unique(T[(T == i).any(1)]) for i in range(len(P))]
    for _ in range(0 if FAR else 12):                                                                              # (triangles that folded over on the way: their corners go to the middle of their neighbours)
        f = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
        k = np.unique(T[np.einsum("ij,ij->i", unit(f), unit(g.grad(P[T].mean(1)))) < 0.15])
        if not len(k):
            break
        Q = P.copy()
        for i in k:
            Q[i] = lerp(P[i], P[nb[i]].mean(0), 0.6)
        Q[P[:, 0] == 0, 0] = 0
        P = Q - g.grad(Q) * np.clip(g.at(Q), -vox, vox)[:, None] * 0.8
        P[Q[:, 0] == 0, 0] = 0
    if FAR:
        P[rim, 0] = 0
        P[~rim, 0] = np.maximum(P[~rim, 0], vox * 0.3)
        o = np.where(rim, np.arange(len(P)), np.arange(len(P)) + len(P))
        P, T = np.concatenate([P, P * (-1, 1, 1)]), np.concatenate([T, o[T][:, ::-1]])
    N = unit(g.grad(P, 1.2) * 0.45 + g.grad(P, 3.2) * 0.55)                                           # (partly from farther round: calm highlights)
    ao = np.clip(g.at(P + N * 0.09) / 0.09, 0, 1) * 0.5 + np.clip(g.at(P + N * 0.2) / 0.2, 0, 1) * 0.5
    f = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])                                     # (all triangles the same way round, as the closed surface has them: turning single ones would open holes)
    if np.einsum("ij,ij->", f, N[T].sum(1)) < 0:
        T = T[:, ::-1]
    return tidy([P, unit(N), np.repeat(np.clip(ao, 0.0, 1.0)[:, None], 3, 1), T])


def mouth(m, line, z0, edge=0.022, reach=0.09):
    """cuts the roof of the mouth out of a head: what lies under the lip line, and the faces that look down there"""
    roof, rest = split(m, lambda P: np.maximum(line(P[:, 1], P[:, 2]) - edge * (0.7 if FAR else 1.0), z0 - P[:, 2]))
    if FAR:
        return roof, rest
    P, N, K, I = rest
    c, n = P[I].mean(1), unit(np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]))
    k = (n[:, 1] < -0.80) & (c[:, 2] > z0) & (line(c[:, 1], c[:, 2]) < reach)
    return join([roof, tidy([P, N, K, I[k]])]) or [P[:0], N[:0], K[:0], I[:0]], tidy([P, N, K, I[~k]])


def shade(m, col, dark, up=0.25):
    """colour with its own soft light: lighter on top, `dark` in the creases (the sculpture carries how open each point is in K)"""
    o = m[2][:, :1]
    c = col(m[0], m[1]) if callable(col) else np.repeat(np.asarray(col, float)[None], len(m[0]), 0)
    c = lerp(dark, c, sst(0.35, 0.92, o))
    m[2] = np.clip(c * (1 + up * (np.clip(m[1][:, 1:2], -1, 1) * 0.5)), 0, 1)
    return m


def eyes(T, c, d, r, iris, lid=0.0, tilt=0.0, seg=9, pupil=29, irisr=54):
    """alive: big, dark pupil, two-tone iris, a white spark; the lid gives the look (tilt > 0: determined)"""
    c, d = np.asarray(c, float), unit(d)
    if FAR:
        return [("M_ToyShiny", eye(c, d, r, [(32, PUPIL, PUPIL), (56, iris[0], iris[1]), (105, WHITE, WHITE * 0.84)], 5))]
    A = unit(np.cross(UP, d))
    B = np.cross(d, A)
    out = [("M_ToyShiny", eye(c, d, r, [(pupil, PUPIL, PUPIL), (irisr, iris[0], iris[1]), (125, WHITE, WHITE * 0.80)], seg))]
    for u, v, q, k in ((-0.26, 0.24, 0.17, 6), (0.20, -0.22, 0.09, 5)):                              # (two white sparks just over the ball)
        e = unit(d + A * u + B * v)
        a1 = unit(np.cross(UP, e))
        b1, a = np.cross(e, a1), np.arange(k) / k * 2 * math.pi
        P = c + r * 1.03 * e + r * (np.cos(a)[:, None] * a1 + np.sin(a)[:, None] * b1) * q
        out.append(("M_ToyShiny", face(mesh(P, UP, (1, 1, 1), [(0, i, i + 1) for i in range(1, k - 1)]), out=e)))
    if lid is not None:                                                                              # a shell over the upper part of the ball. lid = where its edge is over the middle (radians), tilt > 0: lower at the nose
        az, G, K = np.linspace(-0.12, 1.12, 8) * math.pi, [], []
        for i in range(3):
            el = lid + tilt * np.cos(az)
            el = lerp(el, 1.5, i / 2)
            G.append([c + r * (1.14 if i == 0 else 1.1) * (math.cos(h) * (math.cos(w) * A + math.sin(w) * d) + math.sin(h) * B) for w, h in zip(az, el)])
            K.append([T["plate"] * (0.62, 1.0, 1.05)[i]] * 8)
        out.append(("M_ToyShiny", grid(np.array(G), np.array(K), lambda X: X - c)))
    return out


def lip(z0, y0, k, bow):
    """a mouth line that smiles: how far a point lies over y = y0 + k (z - z0) + bow (z - z0)^2"""
    c = 1 / math.hypot(1, k)
    return lambda y, z: ((y - y0) - (k + bow * (z - z0)) * (z - z0)) * c


def teeth(L, col=WHITE, r=0.028, big=0.07):
    """[(x, y, z, length, (dx, dy, dz)) ..] on the left side, both sides made"""
    out = []
    for x, y, z, h, d in L:
        d = unit(d)
        if FAR:
            if h >= big:
                out.append(cone(np.array((x, y, z)) - d * 0.02, np.array((x, y, z)) + d * h, r * 1.3, col, 3))
            continue
        out.append(cone(np.array((x, y, z)) - d * 0.02, np.array((x, y, z)) + d * h, r * (0.8 + 2.2 * h), col, 5, tipcol=col * 0.96, mid=0.55 if h >= big else None))
    return both(join(out)) if out else None


def fox(T):
    up, lo = lip(5.38, 1.700, -0.25, 0.38), lip(5.38, 1.665, -0.36, 0.22)
    E = (0.146, 2.045, 5.590)

    def f(p):
        q = pair(p)
        d = cap(p, (0, 0.80, 4.66), (0, 1.08, 4.88), 0.165, 0.178)
        d = smin(d, cap(p, (0, 1.08, 4.88), (0, 1.42, 5.04), 0.178, 0.165), 0.05)
        d = smin(d, cap(p, (0, 1.42, 5.04), (0, 1.80, 5.18), 0.165, 0.20), 0.06)
        d = smin(d, ell(p, (0, 1.95, 5.34), (0.250, 0.250, 0.33), 0.1), 0.10)
        d = smin(d, ell(q, (0.135, 2.015, 5.50), (0.135, 0.150, 0.17)), 0.07)
        d = smin(d, cap(p, (0, 1.85, 5.55), (0, 1.775, 6.02), 0.170, 0.115, 0.95), 0.10)
        d = smin(d, ell(p, (0, 1.815, 6.16), (0.195, 0.120, 0.150), 0.1), 0.06)
        d = smin(d, ell(q, (0.098, 1.910, 6.17), (0.078, 0.064, 0.088), 0.3), 0.04)
        d = smin(d, cap(q, (0.055, 2.126, 5.712), (0.226, 2.238, 5.495), 0.042, 0.050), 0.075)                      # brows: inner ends down, outer ends up = bold
        d = smin(d, ell(q, (0.185, 1.775, 5.40), (0.120, 0.135, 0.19)), 0.07)
        d = smin(d, cap(q, (0.145, 1.735, 5.50), (0.120, 1.775, 6.12), 0.062, 0.050), 0.04)
        d = smax(d, -np.maximum(up(p[1], p[2]), 5.40 - p[2]), 0.02)
        return smax(d, -(np.sqrt((q[0] - E[0]) ** 2 + (q[1] - E[1]) ** 2 + (q[2] - E[2]) ** 2) - 0.121), 0.015)

    def g(p):
        q = pair(p)
        d = cap(p, (0, 1.61, 5.34), (0, 1.455, 6.00), 0.165, 0.140, 0.80)
        d = smin(d, ell(p, (0, 1.42, 6.03), (0.130, 0.085, 0.105)), 0.05)
        d = smin(d, cap(q, (0.135, 1.62, 5.42), (0.115, 1.50, 5.98), 0.045, 0.042), 0.04)
        d = smax(d, lo(p[1], p[2]) - 0.03, 0.02)
        return smax(d, -ell(p, (0, 1.585, 5.72), (0.096, 0.080, 0.38), -0.22), 0.02)
    skull = sculpt(f, (-0.42, 0.45, 4.6), (0.42, 2.40, 6.42), 0.02, 520, 2)
    jaw = sculpt(g, (-0.30, 1.15, 5.10), (0.30, 1.80, 6.24), 0.016, 140)
    # colours: gold snout, purple skull, red mouth
    roof, rest = mouth(skull, up, 5.385)
    skin, snout = split(rest, lambda P: (P[:, 2] - 5.84) + 0.55 * (P[:, 1] - 1.86) - 0.9 * np.abs(P[:, 0]))
    shade(skin, T["plate"] * 1.05, T["shade"] * 0.8)
    shade(snout, T["trim"], T["trim2"] * 0.85)
    tint(roof, lambda P, N: lerp(MOUTH2, MOUTH, sst(5.4, 6.0, P[:, 2])[:, None]))
    floor, lower = split(jaw, lambda P: np.maximum(np.maximum(np.abs(P[:, 0]) - 0.118 + 0.05 * (P[:, 2] - 5.4), P[:, 2] - 6.06), -(lo(P[:, 1], P[:, 2]) + 0.075)))
    shade(lower, T["trim"], T["trim2"] * 0.8)
    tint(floor, lambda P, N: lerp(MOUTH2, MOUTH, sst(5.4, 5.95, P[:, 2])[:, None]))
    tz = np.array((5.42, 5.62, 5.82, 5.97))
    tongue = sweep([(0, y, z) for z, y in zip(tz, (1.575, 1.555, 1.525, 1.50))], np.array([ring(6, w, h, 0.0) for w, h in ((0.055, 0.03), (0.075, 0.034), (0.068, 0.030), (0.028, 0.012))]), TONGUE)
    H = [("M_ToyShiny", m) for m in (skin, snout, roof)]
    H += [(a, both(m)) for a, m in eyes(T, E, (0.30, 0.10, 0.95), 0.118, (hexl("#39D6C4"), hexl("#1487B8")), lid=0.60, tilt=0.38)]
    if not FAR:
        H.append(("M_ToyShiny", both(eye((0.106, 1.915, 6.230), (0.35, 0.30, 0.90), 0.036, [(82, hexl("#5A2A12"), hexl("#8A4A12"))], 6))))
    H.append(("M_ToyShiny", teeth([(0.122, 1.740, 6.10, 0.100, (0, -1, 0.05)), (0.148, 1.690, 5.86, 0.055, (0, -1, 0)), (0.162, 1.668, 5.68, 0.055, (0, -1, 0)), (0.048, 1.760, 6.230, 0.05, (0, -1, 0.1))])))
    J = [("M_ToyShiny", m) for m in (lower, floor, tongue)] + [("M_ToyShiny", teeth([(0.104, 1.515, 6.00, 0.075, (0, 1, 0.15)), (0.128, 1.560, 5.80, 0.045, (0, 1, 0.1))]))]
    # the mane: flames, gold and orange over purple, swept back by the speed
    O, O2, G, P1, P2 = hexl("#FF7A1C"), hexl("#D6402A"), T["trim"], T["plate"], hexl("#B06BFF")
    side = [((0.185, 2.03, 5.24), (0.42, 0.42, -0.80), 0.36, 0.080, O2, O), ((0.21, 1.88, 5.28), (0.52, 0.12, -0.80), 0.40, 0.085, T["trim2"], G), ((0.20, 1.72, 5.28), (0.50, -0.12, -0.84), 0.36, 0.080, O2, O), ((0.17, 1.58, 5.24), (0.42, -0.40, -0.80), 0.28, 0.066, T["trim2"], G)]
    H += [("M_ToyShiny", both(join([tuft(b, d, L, w, 0.036, a, c, bend=(-0.10, 0.12, -0.05), side=(0.25, 1, 0.2)) for b, d, L, w, a, c in side])))]
    crest = [((0, 2.14, 5.24), (0, 0.42, -0.90), 0.40, O2, O), ((0, 1.97, 5.08), (0, 0.30, -0.95), 0.38, T["trim2"], G), ((0, 1.72, 4.99), (0, 0.22, -0.97), 0.33, O2, O), ((0, 1.47, 4.90), (0, 0.20, -0.98), 0.28, T["trim2"], G), ((0, 1.24, 4.79), (0, 0.20, -0.98), 0.22, O2, O)]
    H += [("M_ToyShiny", join([tuft(b, d, L, 0.088, 0.045, a, c, bend=(0, 0.22, 0), side=(0, 1, 0.3)) for b, d, L, a, c in crest]))]
    H += [("M_ToyShiny", both(tuft((0.115, 2.16, 5.38), (0.22, 0.32, -0.92), 0.46, 0.046, 0.046, T["trim2"], np.minimum(G * 1.15, 1), bend=(0.02, 0.10, 0), side=(1, 0, 0), prof=(1.0, 0.8, 0.5))))]
    H.append(("M_ToyShiny", belly([(0, 0.86, 5.150), (0, 1.03, 5.135), (0, 1.20, 5.140), (0, 1.36, 5.180), (0, 1.50, 5.250), (0, 1.61, 5.33)], [0.150, 0.146, 0.140, 0.134, 0.13, 0.115], [0.05] * 6, T, over=(0, -0.1, 1))))
    return dict(head=H, jaw=J, at=(0, 0.92, 4.80), hinge=(0, 1.66, 5.38))


def tail_fox(T):
    O, O2, G = hexl("#FF7A1C"), hexl("#D6402A"), T["trim"]
    Q = [(0, 0.86, -4.80), (0, 0.99, -5.06), (0, 1.09, -5.28), (0, 1.10, -5.46)]
    L = [sweep(Q, np.array([ring(6, r, r * 0.9, 0.5) for r in (0.125, 0.105, 0.080, 0.055)]), np.array([T["plate"] * 0.8, T["plate"], T["plate"], T["bright"]]))]
    for y, z, d, l, a, c in ((1.08, -5.36, (0, 0.45, -0.9), 0.40, O2, O), (1.08, -5.36, (0, -0.10, -1), 0.44, T["trim2"], G), (1.06, -5.34, (0, -0.55, -0.85), 0.34, O2, O)):
        L.append(tuft((0, y, z), d, l, 0.085, 0.04, a, c, bend=(0, 0.10, 0), side=(0, 1, -0.3)))
    L.append(both(tuft((0.03, 1.08, -5.34), (0.5, 0.1, -0.86), 0.30, 0.06, 0.03, O2, O, bend=(-0.1, 0.1, 0), side=(0, 1, 0))))
    for y, z in ((0.99, -4.88), (1.08, -5.10)):
        L.append(tuft((0, y, z), (0, 0.75, -0.66), 0.17, 0.05, 0.03, T["trim2"], G, side=(0, 0.6, 0.8)))
    return dict(mesh=[("M_ToyShiny", join(L))], at=(0, 0.86, -4.80))


# ---- the bears: coral, broad, short horns, round ears, a big nose, two tusks from below
def bear(T):
    up, lo = lip(5.40, 1.70, -0.20, 0.46), lip(5.40, 1.665, -0.34, 0.28)
    E = (0.172, 2.040, 5.585)
    CR, CR2, DK, DK2 = T["trim"], T["trim2"], hexl("#B32A45"), hexl("#7A1B3C")

    def f(p):
        q = pair(p)
        d = cap(p, (0, 0.80, 4.66), (0, 1.08, 4.88), 0.175, 0.195)
        d = smin(d, cap(p, (0, 1.08, 4.88), (0, 1.42, 5.04), 0.195, 0.185), 0.05)
        d = smin(d, cap(p, (0, 1.42, 5.04), (0, 1.80, 5.18), 0.185, 0.22), 0.06)
        d = smin(d, ell(p, (0, 1.95, 5.32), (0.285, 0.255, 0.31), 0.1), 0.10)
        d = smin(d, ell(q, (0.155, 2.010, 5.48), (0.140, 0.150, 0.17)), 0.07)
        d = smin(d, cap(p, (0, 1.845, 5.58), (0, 1.815, 5.95), 0.215, 0.195, 0.80), 0.10)
        d = smin(d, ell(q, (0.105, 1.815, 6.00), (0.135, 0.110, 0.130)), 0.05)
        d = smin(d, ell(q, (0.215, 1.780, 5.42), (0.130, 0.140, 0.19)), 0.07)
        d = smin(d, cap(q, (0.085, 2.205, 5.63), (0.245, 2.190, 5.46), 0.045, 0.050), 0.05)
        d = smax(d, -np.maximum(up(p[1], p[2]), 5.42 - p[2]), 0.02)
        return smax(d, -(np.sqrt((q[0] - E[0]) ** 2 + (q[1] - E[1]) ** 2 + (q[2] - E[2]) ** 2) - 0.115), 0.015)

    def g(p):
        q = pair(p)
        d = cap(p, (0, 1.60, 5.36), (0, 1.47, 5.94), 0.190, 0.185, 0.72)
        d = smin(d, ell(p, (0, 1.43, 5.99), (0.165, 0.090, 0.110)), 0.05)
        d = smin(d, cap(q, (0.160, 1.62, 5.44), (0.150, 1.53, 5.92), 0.048, 0.045), 0.04)
        d = smax(d, lo(p[1], p[2]) - 0.03, 0.02)
        return smax(d, -ell(p, (0, 1.60, 5.70), (0.130, 0.080, 0.34), -0.18), 0.02)
    skull = sculpt(f, (-0.44, 0.45, 4.4), (0.44, 2.40, 6.30), 0.02, 380, 2)
    jaw = sculpt(g, (-0.34, 1.15, 5.10), (0.34, 1.80, 6.24), 0.016, 110)
    roof, rest = mouth(skull, up, 5.405)
    skin, snout = split(rest, lambda P: (P[:, 2] - 5.72) - 0.55 * (P[:, 1] - 1.86) - 0.25 * np.abs(P[:, 0]))
    shade(skin, T["plate"] * 1.02, T["shade"] * 0.8)
    shade(snout, CR, CR2 * 0.8)
    tint(roof, lambda P, N: lerp(MOUTH2, MOUTH, sst(5.4, 6.0, P[:, 2])[:, None]))
    floor, lower = split(jaw, lambda P: np.maximum(np.maximum(np.abs(P[:, 0]) - 0.148 + 0.02 * (P[:, 2] - 5.4), P[:, 2] - 6.02), -(lo(P[:, 1], P[:, 2]) + 0.075)))
    shade(lower, CR, CR2 * 0.75)
    tint(floor, lambda P, N: lerp(MOUTH2, MOUTH, sst(5.4, 5.95, P[:, 2])[:, None]))
    tongue = sweep([(0, y, z) for z, y in zip((5.44, 5.62, 5.80, 5.93), (1.585, 1.565, 1.545, 1.53))], np.array([ring(6, w, h, 0.0) for w, h in ((0.075, 0.03), (0.100, 0.036), (0.092, 0.032), (0.040, 0.012))]), TONGUE)
    H = [("M_ToyShiny", m) for m in (skin, snout, roof)]
    H += [(a, both(m)) for a, m in eyes(T, E, (0.28, 0.06, 0.96), 0.112, (hexl("#FFB52E"), hexl("#B8561A")), lid=0.50, tilt=0.20)]
    nose = sweep([(0, 1.955, 6.045), (0, 1.935, 6.105), (0, 1.895, 6.145)], np.array([ring(8, a, b, 0.5, 2.6) for a, b in ((0.080, 0.050), (0.105, 0.060), (0.070, 0.040))]), hexl("#3A1626"), caps=(None, hexl("#5A2A3C")))
    H.append(("M_ToyShiny", nose))
    H.append(("M_ToyShiny", teeth([(0.075, 1.755, 6.060, 0.070, (0, -1, 0.05)), (0.165, 1.715, 5.95, 0.060, (0, -1, 0)), (0.185, 1.690, 5.74, 0.050, (0, -1, 0))])))
    e = np.array((0.248, 2.175, 5.235))                                                              # round ears with a light middle
    ear = sweep([e + (0, 0, z) for z in (-0.050, -0.010, 0.030)], np.array([ring(8, a, b) for a, b in ((0.055, 0.060), (0.100, 0.108), (0.082, 0.090))]), np.array([T["shade"], T["plate"], T["bright"]]), caps=(T["shade"], None))
    R = lambda a, b, z: e + (0, 0, z) + np.pad(ring(8, a, b), ((0, 0), (0, 1)))
    cup = face(mesh(np.concatenate([R(0.082, 0.090, 0.030), R(0.056, 0.062, 0.012)]), (0, 0, 1), [T["bright"]] * 8 + [T["shade"]] * 8, [f for i in range(8) for j in [(i + 1) % 8] for f in ((i, j, 8 + j), (i, 8 + j, 8 + i))]))
    H.append(("M_ToyShiny", both(join([ear, cup, face(mesh(np.concatenate([[e + (0, 0, 0.026)], R(0.056, 0.062, 0.012)]), (0, 0, 1), [hexl("#FFD0B8")] + [hexl("#F08A72")] * 8, [(0, 1 + i, 1 + (i + 1) % 8) for i in range(8)]))]))))
    J = [("M_ToyShiny", m) for m in (lower, floor, tongue)] + [("M_ToyShiny", teeth([(0.150, 1.540, 5.93, 0.125, (0.10, 1, 0.05)), (0.055, 1.520, 6.04, 0.045, (0, 1, 0.1))], big=0.1))]
    H.append(("M_ToyShiny", both(cone((0.125, 2.150, 5.36), (0.165, 2.375, 5.24), 0.058, CR2, 6, tipcol=np.minimum(CR * 1.1, 1), mid=0.5))))
    fur = [((0.215, 2.02, 5.18), (0.42, 0.35, -0.84), 0.25, DK2, DK), ((0.240, 1.86, 5.20), (0.52, 0.05, -0.85), 0.27, CR2, CR), ((0.225, 1.70, 5.20), (0.48, -0.20, -0.85), 0.26, DK2, DK), ((0.190, 1.56, 5.14), (0.42, -0.45, -0.78), 0.23, CR2, CR)]
    fat = dict(st=(0, 0.35, 0.72), prof=(0.85, 1.12, 0.92))
    H.append(("M_ToyShiny", both(join([tuft(b, d, L, 0.105, 0.055, a, c, bend=(-0.15, 0.05, 0), side=(0.25, 1, 0.2), **fat) for b, d, L, a, c in fur]))))
    H.append(("M_ToyShiny", join([tuft(b, d, L, 0.115, 0.065, a, c, bend=(0, 0.15, 0), side=(0, 1, 0.3), **fat) for b, d, L, a, c in (((0, 2.12, 5.16), (0, 0.42, -0.90), 0.27, DK2, DK), ((0, 1.90, 5.02), (0, 0.25, -0.95), 0.28, CR2, CR), ((0, 1.62, 4.94), (0, 0.20, -0.97), 0.26, DK2, DK), ((0, 1.34, 4.83), (0, 0.20, -0.98), 0.22, CR2, CR))])))
    H.append(("M_ToyShiny", belly([(0, 0.86, 5.150), (0, 1.03, 5.140), (0, 1.20, 5.155), (0, 1.36, 5.197), (0, 1.50, 5.265), (0, 1.61, 5.34)], [0.160, 0.158, 0.152, 0.148, 0.145, 0.130], [0.05] * 6, T, over=(0, -0.1, 1))))
    return dict(head=H, jaw=J, at=(0, 0.92, 4.80), hinge=(0, 1.66, 5.40))


def tail_bear(T):
    CR, CR2, DK, DK2 = T["trim"], T["trim2"], hexl("#B32A45"), hexl("#7A1B3C")
    Q = [(0, 0.86, -4.80), (0, 0.98, -5.04), (0, 1.02, -5.24)]
    L = [sweep(Q, np.array([ring(6, r, r * 0.9, 0.5) for r in (0.125, 0.100, 0.085)]), np.array([T["plate"] * 0.8, T["plate"], T["plate"] * 0.7]))]
    fat = dict(st=(0, 0.35, 0.72), prof=(0.80, 1.12, 0.92))                                          # a short, thick tuft of fur
    for d, l, a, c in (((0, 0.72, -0.70), 0.27, DK2, DK), ((0, -0.62, -0.78), 0.25, DK2, DK), ((0.72, 0.05, -0.70), 0.26, CR2, CR), ((-0.72, 0.05, -0.70), 0.26, CR2, CR), ((0, 0.05, -1.0), 0.32, CR2, CR)):
        L.append(tuft((0, 1.02, -5.17), d, l, 0.115, 0.075, a, c, bend=(-0.20 * d[0], -0.15 * d[1], 0), side=(0, 1, 0.3) if abs(d[0]) > 0.5 else (1, 0, 0), **fat))
    return dict(mesh=[("M_ToyShiny", join(L))], at=(0, 0.86, -4.80))


# ---- the hares: green, slim, long ears laid back by the speed, two front teeth, leaves
def hare(T):
    up, lo = lip(5.40, 1.715, -0.30, 0.46), lip(5.40, 1.685, -0.40, 0.30)
    E = (0.138, 2.065, 5.560)
    G, G2, LG, DG = T["trim"], T["trim2"], hexl("#B6F27C"), hexl("#157A52")

    def f(p):
        q = pair(p)
        d = cap(p, (0, 0.80, 4.66), (0, 1.08, 4.88), 0.155, 0.160)
        d = smin(d, cap(p, (0, 1.08, 4.88), (0, 1.44, 5.04), 0.160, 0.145), 0.05)
        d = smin(d, cap(p, (0, 1.44, 5.04), (0, 1.84, 5.18), 0.145, 0.180), 0.06)
        d = smin(d, ell(p, (0, 1.985, 5.32), (0.225, 0.250, 0.32), 0.15), 0.10)
        d = smin(d, ell(q, (0.122, 2.050, 5.46), (0.130, 0.150, 0.17)), 0.07)
        d = smin(d, cap(p, (0, 1.885, 5.52), (0, 1.80, 6.02), 0.160, 0.085, 1.0), 0.10)
        d = smin(d, ell(q, (0.060, 1.805, 6.075), (0.090, 0.082, 0.095)), 0.05)
        d = smin(d, ell(q, (0.175, 1.805, 5.42), (0.115, 0.135, 0.18)), 0.07)
        d = smin(d, cap(q, (0.060, 2.215, 5.60), (0.200, 2.265, 5.40), 0.032, 0.042), 0.06)
        d = smax(d, -np.maximum(up(p[1], p[2]), 5.42 - p[2]), 0.02)
        return smax(d, -(np.sqrt((q[0] - E[0]) ** 2 + (q[1] - E[1]) ** 2 + (q[2] - E[2]) ** 2) - 0.112), 0.015)

    def g(p):
        q = pair(p)
        d = cap(p, (0, 1.63, 5.34), (0, 1.50, 5.90), 0.140, 0.095, 0.85)
        d = smin(d, ell(p, (0, 1.500, 5.93), (0.095, 0.085, 0.085)), 0.05)
        d = smin(d, cap(q, (0.112, 1.65, 5.42), (0.074, 1.55, 5.86), 0.040, 0.034), 0.04)
        d = smax(d, lo(p[1], p[2]) - 0.03, 0.02)
        return smax(d, -ell(p, (0, 1.625, 5.60), (0.074, 0.070, 0.30), -0.26), 0.02)
    skull = sculpt(f, (-0.40, 0.45, 4.4), (0.40, 2.40, 6.30), 0.02, 380, 2)
    jaw = sculpt(g, (-0.30, 1.15, 5.10), (0.30, 1.85, 6.14), 0.015, 150, 2)
    roof, rest = mouth(skull, up, 5.405, 0.024, 0.06)
    light, green = split(rest, lambda P: np.maximum((P[:, 1] - 1.845) + 0.16 * (P[:, 2] - 5.6), 5.52 - P[:, 2]))
    shade(green, T["plate"] * 1.02, T["shade"] * 0.8)
    shade(light, hexl("#E6FFC2"), hexl("#6FB85A"))
    tint(roof, lambda P, N: lerp(MOUTH2, MOUTH, sst(5.4, 5.95, P[:, 2])[:, None]))
    floor, lower = split(jaw, lambda P: np.maximum(np.maximum(np.abs(P[:, 0]) - 0.092 + 0.085 * (P[:, 2] - 5.4), P[:, 2] - 5.87), -(lo(P[:, 1], P[:, 2]) + 0.070)))
    shade(lower, hexl("#E6FFC2"), hexl("#6FB85A"))
    tint(floor, lambda P, N: lerp(MOUTH2, MOUTH, sst(5.4, 5.9, P[:, 2])[:, None]))
    tongue = sweep([(0, y, z) for z, y in zip((5.44, 5.60, 5.76, 5.88), (1.60, 1.575, 1.55, 1.535))], np.array([ring(6, w, h, 0.0) for w, h in ((0.045, 0.028), (0.060, 0.032), (0.054, 0.028), (0.022, 0.012))]), TONGUE)
    H = [("M_ToyShiny", m) for m in (green, light, roof)]
    H += [(a, both(m)) for a, m in eyes(T, E, (0.34, 0.08, 0.94), 0.120, (hexl("#C78BFF"), hexl("#6A34C8")), lid=0.78, tilt=0.10)]
    if not FAR:
        H.append(("M_ToyShiny", both(eye((0.046, 1.862, 6.128), (0.35, 0.45, 0.82), 0.026, [(82, hexl("#12503A"), hexl("#1D6B4C"))], 6))))
    b = []
    for s in (-1, 1):                                                                                 # the two front teeth
        b.append(move(slab_tooth(0.066, 0.125, 0.032), (s * 0.036, 1.765, 6.085), rot("x", -0.10)))
    H.append(("M_ToyShiny", join(b)))
    H.append(("M_ToyShiny", teeth([(0.100, 1.725, 5.76, 0.078, (0, -1, 0))])))
    J = [("M_ToyShiny", m) for m in (lower, floor, tongue)] + [("M_ToyShiny", teeth([(0.078, 1.580, 5.80, 0.045, (0, 1, 0.1))]))]
    ear = [tuft((0.105, 2.115, 5.30), (0.24, 0.16, -0.96), 1.00, 0.108, 0.040, DG, T["plate"], bend=(0.03, -0.06, 0), side=(0.45, 1, 0), st=(0, 0.22, 0.62), prof=(0.50, 1.0, 0.88)),
           tuft((0.140, 2.122, 5.25), (0.24, 0.16, -0.96), 0.86, 0.068, 0.034, hexl("#4FAE4E"), hexl("#F6FFC4"), bend=(0.03, -0.06, 0), side=(0.45, 1, 0), st=(0, 0.25, 0.65), prof=(0.45, 1.0, 0.85))]
    H.append(("M_ToyShiny", both(join(ear))))
    fin = [((0.170, 1.90, 5.24), (0.48, 0.10, -0.87), 0.40, G2, G), ((0.165, 1.74, 5.24), (0.50, -0.16, -0.85), 0.38, DG, LG), ((0.140, 1.60, 5.18), (0.42, -0.42, -0.80), 0.30, G2, G)]
    H.append(("M_ToyShiny", both(join([tuft(b_, d, L, 0.075, 0.026, a, c, bend=(-0.12, 0.10, 0), side=(0.25, 1, 0.2)) for b_, d, L, a, c in fin]))))
    H.append(("M_ToyShiny", join([tuft(b_, d, L, 0.075, 0.034, a, c, bend=(0, 0.25, 0), side=(0, 1, 0.3)) for b_, d, L, a, c in (((0, 2.02, 5.06), (0, 0.10, -0.98), 0.34, DG, LG), ((0, 1.76, 5.00), (0, 0.20, -0.97), 0.32, G2, G), ((0, 1.50, 4.93), (0, 0.20, -0.98), 0.28, DG, LG), ((0, 1.25, 4.82), (0, 0.20, -0.98), 0.22, G2, G))])))
    H.append(("M_ToyShiny", belly([(0, 0.86, 5.150), (0, 1.03, 5.130), (0, 1.20, 5.125), (0, 1.38, 5.165), (0, 1.52, 5.235), (0, 1.63, 5.32)], [0.135, 0.132, 0.126, 0.118, 0.112, 0.100], [0.05] * 6, T, over=(0, -0.1, 1))))
    return dict(head=H, jaw=J, at=(0, 0.92, 4.80), hinge=(0, 1.68, 5.40))


def slab_tooth(w, h, t):
    """a broad front tooth, rounded below: origin in the middle of its root"""
    P = [(-w * 0.44, 0.02, t / 2), (w * 0.44, 0.02, t / 2), (w / 2, -h * 0.7, t / 2), (w * 0.28, -h, t / 2), (-w * 0.28, -h, t / 2), (-w / 2, -h * 0.7, t / 2)]
    N = [(-0.4, 0, 1), (0.4, 0, 1), (0.5, -0.2, 1), (0.2, -0.6, 1), (-0.2, -0.6, 1), (-0.5, -0.2, 1)]
    F = mesh(P, unit(N), WHITE, [(0, i, i + 1) for i in range(1, 5)])
    B = mesh(np.array(P) * (1, 1, -1), unit(np.array(N) * (1, 1, -1)), WHITE * 0.9, [(0, i, i + 1) for i in range(1, 5)])
    S = grid(np.array([[p, (p[0], p[1], -p[2])] for p in P[1:] + P[:1]]), WHITE * 0.92, lambda X: X * (1, 1, 0) + (0, h * 0.4, 0))
    return join([face(F, out=(0, 0, 1)), face(B, out=(0, 0, -1)), S])


def tail_hare(T):
    G, G2, LG, DG = T["trim"], T["trim2"], hexl("#B6F27C"), hexl("#157A52")
    Q = [(0, 0.86, -4.80), (0, 0.98, -5.06), (0, 1.03, -5.28)]
    L = [sweep(Q, np.array([ring(6, r, r * 0.9, 0.5) for r in (0.115, 0.085, 0.050)]), np.array([T["plate"] * 0.8, T["plate"], T["bright"]]))]
    for d, l, a, c in (((0, 0.42, -0.90), 0.36, DG, LG), ((0, -0.42, -0.90), 0.34, DG, LG), ((0.62, 0.05, -0.78), 0.40, G2, G), ((-0.62, 0.05, -0.78), 0.40, G2, G), ((0, 0.0, -1.0), 0.46, DG, T["bright"])):
        L.append(tuft((0, 1.03, -5.24), d, l, 0.090, 0.024, a, c, bend=(-0.25 * d[0], 0.12, 0), side=(0, 1, 0) if d[0] else (1, 0, 0), st=(0, 0.4, 0.75), prof=(0.35, 1.0, 0.7)))
    L.append(sweep([(0, 1.03, -5.20), (0, 1.03, -5.26), (0, 1.03, -5.32)], np.array([ring(7, r) for r in (0.050, 0.092, 0.050)]), hexl("#F7FFE6")))
    return dict(mesh=[("M_ToyShiny", join(L))], at=(0, 0.86, -4.80))


# ---- the robots: ice, all edges. Every part is a cut stone (the hull of a few points), horns and mane are crystals
def gem(P, K, dark=None):
    """the hull of the points P, hard edges; K: colour or function(middle, normal)"""
    import bmesh
    bm = bmesh.new()
    for p in np.asarray(P, float):
        bm.verts.new(p)
    r = bmesh.ops.convex_hull(bm, input=bm.verts)
    bmesh.ops.delete(bm, geom=list({e for e in r["geom_interior"] + r["geom_unused"] if isinstance(e, bmesh.types.BMVert)}), context="VERTS")
    bmesh.ops.dissolve_limit(bm, angle_limit=0.03, verts=bm.verts, edges=bm.edges)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.normal_update()
    V, I = [], []
    for f_ in bm.faces:
        I.append([len(V) + i for i in range(3)])
        V += [tuple(v.co) for v in f_.verts]
    bm.free()
    m = face(mesh(V, UP, (1, 1, 1), I), out=lambda X: X - np.asarray(P, float).mean(0))
    m = facet(m)
    c = m[0][m[3]].mean(1)
    n = m[1][m[3][:, 0]]
    k = np.array([K(a, b) if callable(K) else np.asarray(K, float) * (0.84 + 0.20 * b[1]) for a, b in zip(c, n)])
    m[2] = np.clip(np.repeat(k, 3, 0), 0, 1)
    return m


def sym(P):
    P = np.asarray(P, float)
    return np.concatenate([P, P * (-1, 1, 1)])


def crystal(b, d, L, r, K0, K1, sides=5):
    """a crystal: straight sides, a cut tip"""
    b, d = np.asarray(b, float), unit(d)
    if FAR:
        return facet(tuft(b, d, L, r, r, K0, K1))
    A, B = frame_of(d)
    a = np.arange(sides) / sides * 2 * math.pi + 0.3
    R = np.cos(a)[:, None] * A + np.sin(a)[:, None] * B
    P0, P1, T_ = b + R * r * 0.7, b + d * L * 0.62 + R * r, b + d * L + A * r * 0.2
    P = np.concatenate([P0, P1, [T_]])
    I = [f for i in range(sides) for j in [(i + 1) % sides] for f in ((i, j, sides + j), (i, sides + j, sides + i), (sides + i, sides + j, 2 * sides))]
    m = face(mesh(P, UP, np.concatenate([np.repeat(np.asarray(K0)[None], sides, 0), np.repeat(lerp(K0, K1, 0.7)[None], sides, 0), [K1]]), I), out=lambda X: _away(X, b, d))
    return facet(m)


def _away(X, b, d):
    q = X - b
    return q - d * np.minimum(q @ d, 0.62)[:, None]


def frame_of(d):
    A = unit(np.cross(d, UP if abs(d[1]) < 0.9 else (1.0, 0, 0)))
    return A, np.cross(A, d)


def rob(T):
    IC, WH, BL, NV, SN = T["ice"], hexl("#FFFFFF"), hexl("#4FA8E8"), hexl("#2A4FA8"), hexl("#E4F6FF")
    ice = lambda a, b, lo=0.62: (lambda c, n: lerp(b, a, np.clip(lo + 0.45 * n[1] + 0.12 * math.sin(c[0] * 31 + c[1] * 17 + c[2] * 23), 0, 1)))
    H = []
    if FAR:
        H.append(_sweep([(0, 0.80, 4.68), (0, 1.19, 4.94), (0, 1.62, 5.11)], np.array([ring(5, r) for r in (0.185, 0.184, 0.176)]), np.array([IC, WH, BL]), flat=True))
    for i, (y, z, r) in enumerate(() if FAR else ((0.80, 4.68, 0.185), (1.00, 4.83, 0.190), (1.19, 4.94, 0.184), (1.37, 5.02, 0.176), (1.55, 5.085, 0.176))):   # the neck: rings of steel, one in the other
        t = unit((0, 0.86, 0.40) if i > 1 else (0, 0.72, 0.62))
        H.append(sweep([np.array((0, y, z)) - t * 0.085, np.array((0, y, z)) + t * 0.05, np.array((0, y, z)) + t * 0.115], np.array([ring(6, r * 0.92, r * 0.92, 0.0), ring(6, r * 1.04, r * 1.04, 0.0), ring(6, r * 0.80, r * 0.80, 0.0)]), np.array([BL if i % 2 else IC, WH if i % 2 else IC, NV]), flat=True))
    skull = sym([(0.13, 1.66, 5.06), (0.20, 1.86, 5.04), (0.13, 2.13, 5.10), (0.245, 1.72, 5.34), (0.27, 1.92, 5.32), (0.165, 2.20, 5.34), (0.215, 1.70, 5.56), (0.185, 1.92, 5.60), (0.110, 2.12, 5.60), (0.04, 2.24, 5.28)])
    H.append(gem(skull, ice(IC, BL)))
    snout = sym([(0.180, 1.700, 5.44), (0.165, 1.93, 5.50), (0.085, 2.02, 5.56), (0.145, 1.745, 5.98), (0.120, 1.860, 6.02), (0.060, 1.905, 5.98), (0.105, 1.780, 6.24), (0.085, 1.875, 6.20), (0.045, 1.905, 6.12)])
    H.append(gem(snout, ice(SN, IC, 0.7)))
    H.append(both(gem([(0.040, 1.880, 5.98), (0.120, 1.870, 6.00), (0.040, 1.860, 6.225), (0.108, 1.850, 6.205), (0.052, 1.955, 6.06), (0.106, 1.945, 6.07), (0.056, 1.940, 6.165), (0.098, 1.930, 6.150)], ice(IC, BL, 0.75))))   # the nostrils' housings
    H.append(both(face(mesh([(0.056, 1.922, 6.186), (0.096, 1.913, 6.171), (0.100, 1.874, 6.205), (0.050, 1.883, 6.221)], (0.1, 0.35, 0.9), NV, [(0, 1, 2), (0, 2, 3)]))))
    H.append(both(sweep([(0.150, 1.690, 5.36), (0.240, 1.690, 5.36), (0.252, 1.690, 5.36)], np.array([ring(6, 0.085), ring(6, 0.085), ring(6, 0.055)]), np.array([BL, BL, WH]), caps=(None, NV), flat=True)))   # the bolt of the jaw
    H.append(both(gem([(0.035, 2.070, 5.70), (0.230, 2.175, 5.60), (0.255, 2.215, 5.36), (0.050, 2.165, 5.60), (0.060, 2.205, 5.45), (0.215, 2.240, 5.42), (0.225, 2.13, 5.60)], ice(SN, IC, 0.7))))   # brows
    roof = np.array([(0.165, 1.695, 5.46), (0.140, 1.738, 5.98), (0.100, 1.772, 6.22), (-0.100, 1.772, 6.22), (-0.140, 1.738, 5.98), (-0.165, 1.695, 5.46)])
    H.append(face(mesh(roof - (0, 0.006, 0), -UP, [MOUTH2, MOUTH, MOUTH, MOUTH, MOUTH, MOUTH2], [(0, i, i + 1) for i in range(1, 5)]), out=(0, -1, 0)))
    ey = []
    for a, m in eyes(T, (0.158, 2.020, 5.585), (0.36, 0.08, 0.93), 0.118, (hexl("#3BE3FF"), hexl("#1468D8")), lid=None, seg=6):
        ey.append(m)
    H += [both(m) for m in ey]
    H.append(both(join([cone((x, y + 0.01, z), (x, y - h, z + 0.01), r, WH, 4, tipcol=IC) for x, y, z, r, h in ((0.095, 1.775, 6.19, 0.030, 0.085), (0.130, 1.750, 6.00, 0.030, 0.060), (0.145, 1.730, 5.80, 0.030, 0.060))])))
    H.append(both(join([crystal((0.120, 2.170, 5.36), (0.20, 0.32, -0.92), 0.52, 0.060, BL, WH), crystal((0.185, 2.060, 5.18), (0.42, 0.28, -0.86), 0.36, 0.052, NV, IC), crystal((0.215, 1.880, 5.16), (0.52, 0.02, -0.85), 0.36, 0.055, BL, WH), crystal((0.185, 1.720, 5.12), (0.48, -0.26, -0.84), 0.30, 0.048, NV, IC)])))
    H.append(join([crystal(b, d, L, r, a, c) for b, d, L, r, a, c in (((0, 2.17, 5.14), (0, 0.36, -0.93), 0.42, 0.058, BL, WH), ((0, 1.90, 5.08), (0, 0.26, -0.96), 0.40, 0.054, NV, IC), ((0, 1.60, 4.95), (0, 0.24, -0.97), 0.32, 0.050, BL, WH), ((0, 1.32, 4.84), (0, 0.24, -0.97), 0.26, 0.046, NV, IC))]))
    H.append(gem(sym([(0.100, 1.62, 5.18), (0.110, 1.72, 5.18), (0.110, 1.63, 5.34), (0.135, 1.72, 5.42)]), MOUTH2))                        # the throat
    H.append(gem(sym([(0.040, 0.58, 5.045), (0.100, 1.00, 5.150), (0.075, 1.17, 5.135), (0.150, 0.99, 4.98), (0.115, 1.16, 4.99), (0.080, 0.62, 4.93), (0.050, 0.88, 5.140)]), ice(SN, IC, 0.7)))   # the breast plate over the stem
    J = []
    J.append(gem(sym([(0.150, 1.665, 5.20), (0.120, 1.560, 5.20), (0.165, 1.690, 5.36), (0.120, 1.505, 5.38), (0.185, 1.660, 5.52), (0.120, 1.440, 5.72), (0.135, 1.575, 5.96), (0.100, 1.420, 5.98), (0.085, 1.560, 6.10), (0.070, 1.450, 6.10)]), ice(IC, BL, 0.75)))
    fl = np.array([(0.140, 1.654, 5.50), (0.108, 1.584, 5.94), (0.064, 1.572, 6.06), (-0.064, 1.572, 6.06), (-0.108, 1.584, 5.94), (-0.140, 1.654, 5.50)])
    J.append(face(mesh(fl + (0, 0.006, 0), UP, [MOUTH2, MOUTH, MOUTH, MOUTH, MOUTH, MOUTH2], [(0, i, i + 1) for i in range(1, 5)]), out=(0, 1, 0)))
    J.append(gem([(-0.05, 1.668, 5.54), (0.05, 1.668, 5.54), (-0.068, 1.642, 5.80), (0.068, 1.642, 5.80), (0, 1.620, 5.95), (0, 1.682, 5.70), (0, 1.58, 5.60)], TONGUE))
    J.append(both(join([cone((x, y - 0.01, z), (x, y + h, z + 0.01), 0.028, WH, 4, tipcol=IC) for x, y, z, h in ((0.092, 1.590, 6.02, 0.085), (0.120, 1.610, 5.84, 0.055))])))
    return dict(head=[("M_ToyShiny", m) for m in H], jaw=[("M_ToyShiny", m) for m in J], at=(0, 0.92, 4.80), hinge=(0, 1.66, 5.40))


def tail_rob(T):
    IC, WH, BL, NV, SN = T["ice"], hexl("#FFFFFF"), hexl("#4FA8E8"), hexl("#2A4FA8"), hexl("#E4F6FF")
    L = []
    for i, (y, z, r) in enumerate(((0.86, -4.82, 0.120), (0.95, -4.98, 0.104), (1.02, -5.14, 0.088))):
        t = unit((0, 0.45, -0.9))
        L.append(sweep([np.array((0, y, z)) - t * 0.09, np.array((0, y, z)) + t * 0.05, np.array((0, y, z)) + t * 0.10], np.array([ring(6, r * 0.92, None, 0.0), ring(6, r * 1.04, None, 0.0), ring(6, r * 0.76, None, 0.0)]), np.array([BL if i % 2 else IC, WH if i % 2 else IC, NV]), flat=True))
    for d, l, r, a, c in (((0, 0.55, -0.83), 0.32, 0.055, BL, WH), ((0, 0.0, -1), 0.44, 0.060, NV, IC), ((0.55, 0.2, -0.8), 0.34, 0.050, BL, WH), ((-0.55, 0.2, -0.8), 0.34, 0.050, BL, WH), ((0, -0.5, -0.85), 0.28, 0.046, NV, IC)):
        L.append(crystal((0, 1.05, -5.18), d, l, r, a, c))
    return dict(mesh=[("M_ToyShiny", join(L))], at=(0, 0.86, -4.80))


# ---- the owls: midnight blue, a round face with a silver disc, big amber eyes, a hooked beak, ear tufts, feathers instead of flames
def owl(T):
    up0, lo = lip(5.40, 1.715, -0.26, 0.42), lip(5.40, 1.680, -0.34, 0.28)
    up = lambda y, z: np.maximum(up0(y, z), z - 5.99)                                                # (the hook of the beak hangs lower than the mouth)
    E = (0.150, 2.030, 5.560)
    S, S2, NV, NV2, AM, AM2 = T["trim"], T["trim2"], T["plate"], T["shade"], hexl("#FFB52E"), hexl("#C8701A")

    def f(p):
        q = pair(p)
        d = cap(p, (0, 0.80, 4.66), (0, 1.08, 4.88), 0.165, 0.180)
        d = smin(d, cap(p, (0, 1.08, 4.88), (0, 1.42, 5.04), 0.180, 0.170), 0.05)
        d = smin(d, cap(p, (0, 1.42, 5.04), (0, 1.80, 5.18), 0.170, 0.22), 0.06)
        d = smin(d, ell(p, (0, 1.96, 5.30), (0.300, 0.270, 0.30), 0.1), 0.09)
        d = smin(d, ell(q, (0.150, 1.995, 5.45), (0.175, 0.190, 0.150)), 0.05)
        d = smin(d, cap(p, (0, 1.875, 5.55), (0, 1.830, 5.90), 0.150, 0.110, 0.95), 0.08)
        d = smin(d, cap(p, (0, 1.830, 5.90), (0, 1.700, 6.13), 0.110, 0.034), 0.05)
        d = smin(d, ell(q, (0.190, 1.775, 5.40), (0.110, 0.120, 0.17)), 0.07)
        d = smin(d, cap(q, (0.045, 2.130, 5.66), (0.250, 2.235, 5.44), 0.034, 0.046), 0.05)
        d = smax(d, -np.maximum(np.maximum(up0(p[1], p[2]), 5.42 - p[2]), p[2] - 5.99), 0.02)
        return smax(d, -(np.sqrt((q[0] - E[0]) ** 2 + (q[1] - E[1]) ** 2 + (q[2] - E[2]) ** 2) - 0.138), 0.015)

    def g(p):
        q = pair(p)
        d = cap(p, (0, 1.63, 5.34), (0, 1.54, 5.84), 0.155, 0.095, 0.80)
        d = smin(d, cap(q, (0.125, 1.64, 5.42), (0.075, 1.575, 5.82), 0.042, 0.034), 0.04)
        d = smax(d, lo(p[1], p[2]) - 0.03, 0.02)
        return smax(d, -ell(p, (0, 1.630, 5.58), (0.082, 0.070, 0.27), -0.22), 0.02)
    skull = sculpt(f, (-0.44, 0.45, 4.4), (0.44, 2.40, 6.30), 0.02, 380, 2)
    jaw = sculpt(g, (-0.30, 1.15, 5.10), (0.30, 1.85, 6.10), 0.015, 150, 2)
    roof, rest = mouth(skull, up, 5.405)
    skin, beak = split(rest, lambda P: (P[:, 2] - 5.66) - 0.35 * (P[:, 1] - 1.86) - 0.35 * np.abs(P[:, 0]))
    if FAR:                                                                                          # (its large triangles would miss the pale face altogether: cut the ones there into four)
        P, N, K, I = skin
        c = P[I]
        k = (c[..., 2].max(1) > 5.44) & (c[..., 1].max(1) > 1.80) & (np.abs(c[..., 0]).min(1) < 0.30)
        t, o = I[k], len(P)
        n = len(t)
        mid = lambda A: np.concatenate([(A[t[:, i]] + A[t[:, (i + 1) % 3]]) / 2 for i in range(3)])
        m = [o + i * n + np.arange(n) for i in range(3)]
        skin = tidy([np.concatenate([P, mid(P)]), np.concatenate([N, unit(mid(N))]), np.concatenate([K, mid(K)]), np.concatenate([I[~k]] + [np.stack(q, 1) for q in ((t[:, 0], m[0], m[2]), (m[0], t[:, 1], m[1]), (m[2], m[1], t[:, 2]), (m[0], m[1], m[2]))])])
    disc, skin = split(skin, lambda P: np.maximum(((np.abs(P[:, 0]) - 0.135) / 0.185) ** 2 + ((P[:, 1] - 1.985) / 0.205) ** 2 - 1, (5.44 - P[:, 2]) * 8))
    shade(skin, NV * 1.05, NV2 * 0.8)
    shade(disc, S, S2 * 0.8)
    shade(beak, AM, AM2 * 0.85)
    tint(roof, lambda P, N: lerp(MOUTH2, MOUTH, sst(5.4, 5.9, P[:, 2])[:, None]))
    floor, lower = split(jaw, lambda P: np.maximum(np.maximum(np.abs(P[:, 0]) - 0.104 + 0.10 * (P[:, 2] - 5.4), P[:, 2] - 5.80), -(lo(P[:, 1], P[:, 2]) + 0.070)))
    shade(lower, AM, AM2 * 0.75)
    tint(floor, lambda P, N: lerp(MOUTH2, MOUTH, sst(5.4, 5.85, P[:, 2])[:, None]))
    tongue = sweep([(0, y, z) for z, y in zip((5.44, 5.58, 5.72, 5.83), (1.605, 1.590, 1.572, 1.562))], np.array([ring(6, w, h, 0.0) for w, h in ((0.050, 0.028), (0.066, 0.032), (0.058, 0.028), (0.024, 0.012))]), TONGUE)
    H = [("M_ToyShiny", m) for m in (skin, disc, beak, roof)]
    H += [(a, both(m)) for a, m in eyes(T, E, (0.26, 0.04, 0.97), 0.135, (hexl("#FFC63A"), hexl("#E0701A")), lid=0.72, tilt=0.22, seg=10, pupil=27, irisr=60)]
    J = [("M_ToyShiny", m) for m in (lower, floor, tongue)]
    wide = dict(st=(0, 0.35, 0.74), prof=(0.60, 1.05, 0.95))                                          # (a feather: broad, round end)
    H.append(("M_ToyShiny", both(join([tuft((0.200, 2.150, 5.42), (0.52, 0.72, -0.46), 0.290, 0.075, 0.036, NV2, NV, bend=(0.05, -0.05, -0.2), side=(1, -0.6, 0.2)),
                                      tuft((0.190, 2.150, 5.385), (0.40, 0.70, -0.62), 0.225, 0.060, 0.030, S2, S, bend=(0.05, -0.05, -0.2), side=(1, -0.6, 0.2))]))))
    fe = [((0.235, 2.02, 5.20), (0.50, 0.30, -0.82), 0.30, S2, S), ((0.245, 1.88, 5.22), (0.54, 0.06, -0.84), 0.33, NV2, NV), ((0.225, 1.73, 5.22), (0.50, -0.18, -0.85), 0.31, S2, S), ((0.185, 1.59, 5.16), (0.42, -0.42, -0.80), 0.26, NV2, NV)]
    H.append(("M_ToyShiny", both(join([tuft(b, d, L, 0.085, 0.026, a, c, bend=(-0.15, 0.06, 0), side=(0.25, 1, 0.2), **wide) for b, d, L, a, c in fe]))))
    H.append(("M_ToyShiny", join([tuft(b, d, L, 0.092, 0.036, a, c, bend=(0, 0.18, 0), side=(0, 1, 0.3), **wide) for b, d, L, a, c in (((0, 2.13, 5.14), (0, 0.38, -0.92), 0.32, NV2, NV), ((0, 1.92, 5.01), (0, 0.25, -0.95), 0.32, S2, S), ((0, 1.65, 4.94), (0, 0.20, -0.97), 0.30, NV2, NV), ((0, 1.38, 4.85), (0, 0.20, -0.98), 0.27, S2, S))])))
    H.append(("M_ToyShiny", belly([(0, 0.86, 5.150), (0, 1.03, 5.132), (0, 1.20, 5.142), (0, 1.38, 5.190), (0, 1.52, 5.255), (0, 1.63, 5.34)], [0.148, 0.146, 0.140, 0.134, 0.130, 0.115], [0.05] * 6, T, over=(0, -0.1, 1))))
    return dict(head=H, jaw=J, at=(0, 0.92, 4.80), hinge=(0, 1.68, 5.40))


def tail_owl(T):
    S, S2, NV, NV2 = T["trim"], T["trim2"], T["plate"], T["shade"]
    Q = [(0, 0.86, -4.80), (0, 0.97, -5.02), (0, 1.02, -5.18)]
    L = [sweep(Q, np.array([ring(6, r, r * 0.9, 0.5) for r in (0.122, 0.095, 0.070)]), np.array([NV * 0.8, NV, NV]))]
    wide = dict(st=(0, 0.4, 0.78), prof=(0.45, 1.0, 1.0))
    for a_, l, a, c, dy in ((-0.95, 0.38, NV2, NV, 0.0), (0.95, 0.38, NV2, NV, 0.0), (-0.48, 0.44, S2, S, 0.014), (0.48, 0.44, S2, S, 0.014), (0.0, 0.48, NV2, T["bright"], 0.028)):   # a fan
        d = (math.sin(a_), 0.12, -math.cos(a_))
        L.append(tuft((0.02 * math.sin(a_), 1.02 + dy, -5.14), d, l, 0.092, 0.022, a, c, bend=(0, 0.10, 0), side=(math.cos(a_), 0, math.sin(a_)), **wide))
    return dict(mesh=[("M_ToyShiny", join(L))], at=(0, 0.86, -4.80))
