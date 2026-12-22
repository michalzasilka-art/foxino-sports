"""The snow tunnel of Q6, s 506 .. 566: a cave of broken ice. Big plates of ice, an arch of ice blocks every 5 m (he shoots through one after the other), three places where the roof has fallen in, a gate of rock at its mouth, three steel bars.
Free inside: a tube of radius 4.3 round the line 1.9 m over the snow (icicles alone hang in a little, never lower than 5 m)."""
import math
import numpy as np
from rv_lib import C, M, Straight, Block, Roof, wedge, stone, noise, sst, lerp, hexl, unit, turn_to, sheet, voronoi, snap, scatter, icicles, tube, box, parts, bent, tris, points, save, moved, ICE_T, ICE_M, ICE_B, STEEL, DARK, CORAL

T = C.C["tunnel"]
AX, RI = T["axis"], T["inner"]
CUTS = [506, 511.5, 517.5, 522.5, 528, 533.5, 538.5, 544, 549.5, 554.5, 560, 566]
HOLES = (2, 5, 8)                                                                   # the segments without a roof
HOLE_A = math.radians(47)
ROCKY = {1: (1, 2), 4: (6, 7), 6: (0, 1), 7: (6, 7), 9: (0, 1, 2)}                   # segment: plates of dark rock between the ice
S0 = 536.0


def daylight(z):
    """how near a hole in the roof or a mouth is"""
    e = np.zeros(len(z))
    for a, b, k in [(CUTS[i], CUTS[i + 1], 1.0) for i in HOLES] + [(500, 507, 0.8), (565, 572, 1.0)]:
        q = np.maximum(np.maximum(a - S0 - z, z - (b - S0)), 0)
        e = np.maximum(e, k * np.exp(-(q / 3.2) ** 2))
    return e


def ice(P, seed=1, tone=1.0):
    x, h, z = P[:, 0], P[:, 1], P[:, 2]
    t, L = np.clip((h - 0.4) / 5.6, 0, 1), daylight(z)
    q = 0.5 + 0.5 * noise(x / 2.6, h / 1.2, z / 2.6, seed)
    c = lerp(lerp(np.broadcast_to(ICE_B, P.shape), ICE_M, 0.12 + 0.36 * t + 0.62 * L + 0.18 * (q - 0.5)), ICE_T, L * (0.25 + 0.75 * t) * 0.95 + 0.20 * (q - 0.6))
    return c * (tone * (0.72 + 0.34 * q + 0.10 * L))[:, None]


def rock(P, seed=1, tone=1.0):
    q = 0.5 + 0.5 * noise(P[:, 0] / 3, P[:, 1] / 1.2, P[:, 2] / 3, seed)
    return lerp(np.broadcast_to(M.ROCK, P.shape), M.ROCK_W, 0.35 * q) * (tone * (0.62 + 0.45 * daylight(P[:, 2])))[:, None]


RU = 4.9                                                                             # the walls are cut flat at this radius


def walls(s0, s1, a0, a1, seed, fine):
    """the wall of the cave: broken plates of ice, each with a dark crack round it, a light worn edge and its own height; some are bare rock"""
    rs, out = np.random.RandomState(seed), []
    box_ = (a0 * RU, a1 * RU, s0 - S0, s1 - S0)
    P0 = scatter(rs, box_, 2.7 if fine else 4.0)

    def world_(u, z, r):
        a = u / RU
        return np.stack([np.sin(a) * r, AX + np.cos(a) * r, z], 1)
    for i, Q in enumerate(snap(voronoi(P0, box_))):
        if len(Q) < 3:
            continue
        m, c = len(Q), Q.mean(0)
        ac = c[0] / RU
        stony = noise(np.array(c[0] / 5.2), c[1] / 7.5, seed=31) > 0.34 and abs(ac) > 0.45
        rp, tilt = rs.uniform(0.27, 0.80), rs.uniform(-0.16, 0.16, 2)
        if rs.uniform() < 0.22:
            rp, tilt = rs.uniform(0.25, 0.4), rs.uniform(-0.30, 0.30, 2)                 # a block that stands out
        near = min(abs(c[1] + S0 - q) for q in CUTS)                                 # beside an arch the plates stay behind it
        if near < 1.5:
            rp, tilt = max(rp, 0.78), tilt * 0.4
        rc = RI + 1.02 + 0.22 * noise(Q[:, 0] / 1.3, Q[:, 1] / 1.3, seed=5)
        V0 = world_(Q[:, 0], Q[:, 1], rc)
        e = np.linalg.norm(Q - c, axis=1, keepdims=True)
        R = c + (Q - c) * np.maximum(1 - (0.30 + rs.uniform(-0.06, 0.10, (m, 1))) / e, 0.3)
        rr = np.maximum(RI + rp + (R - c) @ tilt, RI + 0.24)
        V1 = world_(R[:, 0], R[:, 1], rr)
        V2 = world_(c[None, 0], c[None, 1], np.maximum(rr.mean(keepdims=True), RI + 0.2))
        n = -np.array((math.sin(ac), math.cos(ac), 0))
        f = unit(np.cross(V1 - V2, np.roll(V1, -1, 0) - V2).sum(0))
        f = f * (1 if f @ n > 0 else -1)
        side = unit(V0 - V2)
        tone = rs.uniform(0.80, 1.16)
        col = (lambda q: rock(q, 3, tone)) if stony else (lambda q: ice(q, 3, tone))
        edge = M.ROCK_L if stony else ICE_T
        if fine:
            V, N = np.concatenate([V0, V1, V2]), np.concatenate([unit(f * 0.45 + side), unit(f + side * 0.28), f[None]])
            K = np.concatenate([col(V0) * 0.34, lerp(col(V1), edge, np.full(m, 0.38 if not stony else 0.30)) * 1.04, col(V2) * 0.92])
            I = [g for j in range(m) for g in ((j, (j + 1) % m, m + (j + 1) % m), (j, m + (j + 1) % m, m + j), (m + j, m + (j + 1) % m, 2 * m))]
        else:
            V, N, K, I = V1 + side * 0.32, np.repeat(f[None], m, 0), col(V1) * 0.86, [(0, j, j + 1) for j in range(1, m - 1)]
        out.append((float(c[1]) + S0, turn_to([V, N, K, np.array(I)], None)))
    return out


def arch(k, fine):
    """where the roof broke: a frame of ice wedges that point into the way. They come at him one after the other"""
    rs, B = np.random.RandomState(300 + k), []
    z, n = CUTS[k] - S0, 8
    open_ = [s for s in (k - 1, k) if s in HOLES]
    e = np.radians(np.linspace(-112, 112, n + 1)) + np.r_[0, rs.uniform(-0.13, 0.13, n - 1), 0]
    stony = {0: (0, 1, 2, 5, 6, 7), 3: (0, 1, 2), 5: (6, 7), 6: (5, 6, 7), 8: (0, 1), 9: (0, 7), 11: (0, 1, 2, 5, 6, 7)}.get(k, ())
    for i in range(n):
        a0, a1 = e[i] - 0.05, e[i + 1] + 0.05
        am = (a0 + a1) / 2 + rs.uniform(-0.08, 0.08)
        rad, tan = np.array((math.sin(am), math.cos(am), 0)), np.array((math.cos(am), -math.sin(am), 0))
        c, w, zc = np.array((0, AX, z)), rs.uniform(0.34, 0.62), rs.uniform(-0.25, 0.25)
        q = 0.0 if rs.uniform() < 0.55 else rs.uniform(0.10, 0.26)                      # how far its point stays back
        top = 7.15 if open_ and abs(am) < HOLE_A + 0.15 else 5.9
        tip = c + rad * (RI + 0.10 + q) + tan * rs.uniform(-0.3, 0.3)
        g0, g1 = rs.uniform(0.10, 0.34), rs.uniform(0.10, 0.34)
        pl = [(-rad - tan * g0, (-rad - tan * g0) @ tip), (-rad + tan * g1, (-rad + tan * g1) @ tip), (rad, rad @ c + top)]
        for a, sg in ((a0, -1), (a1, 1)):
            t = np.array((math.cos(a), -math.sin(a), 0)) * sg
            pl.append((t, t @ c))
        for sg in (-1, 1):
            m = unit(np.array((0, 0, float(sg))) - rad * rs.uniform(0.10, 0.42) + tan * rs.uniform(-0.18, 0.18))   # it gets thinner towards its point
            pl.append((m, m @ (c + rad * (RI + 0.7) + (0, 0, zc + sg * w))))
        B.append(Roof(pl, edge=0.17))

    def paint(P, N, c, A, edge):
        b = min(range(n), key=lambda i: abs(math.atan2(*(P.mean(0)[:2] - (0, AX))) - (e[i] + e[i + 1]) / 2))
        r = np.hypot(P[:, 0], P[:, 1] - AX)
        q = rock(P, k, 1.05) if b in stony else ice(P, k, 1.12)
        if edge:
            q = lerp(q, M.ROCK_L if b in stony else ICE_T, np.full(len(P), 0.66))
        q = q * (0.50 + 0.50 * A)[:, None]
        return lerp(q, M.SNOW, sst(5.2, 6.6, r) * (0.9 if open_ else 0.0))                # in a hole the ice turns into the snow over it
    r = lambda P: np.hypot(P[:, 0], P[:, 1] - AX)
    keep = lambda P: ((r(P) < 5.35).any() and P[:, 1].max() > -0.4) or (bool(open_) and P[:, 1].min() > AX + 3.0 and r(P).min() < 6.6)
    m = stone.build(B, None, seed=k, fine=fine, paint=paint, mat="M_ToyShiny", keep=keep, ao_k=0.7)
    L = [m1 for _, m1 in m]
    if fine:
        ic = []
        for _ in range(9 if k else 0):
            a = rs.uniform(-0.8, 0.8)
            if open_ and rs.uniform() < 0.3:
                continue
            ic.append((math.sin(a) * (RI + 0.5), AX + math.cos(a) * (RI + 0.5), z + rs.uniform(-0.35, 0.35), rs.uniform(0.06, 0.14), min(rs.uniform(0.45, 1.5), AX + math.cos(a) * (RI + 0.5) - 5.05)))
        L += icicles([q for q in ic if q[4] > 0.25])
    return L


def hill(fine):
    """the snow over the ice, with the three holes; their walls show how thick it is"""
    rs = np.random.RandomState(9)
    zs = sorted(set([506.0 - 0.6, 508.5] + [float(c) + (0.35 if i in HOLES else -0.35 if i - 1 in HOLES else 0) for i, c in enumerate(CUTS)][1:-1] + [563.0, 566.6]))
    a = np.radians([-104, -84, -64, -47, -24, 0, 24, 47, 64, 84, 104]) if fine else np.radians([-104, -72, -47, 0, 47, 72, 104])
    n, m = len(zs), len(a)
    P, K = np.empty((n, m, 3)), np.empty((n, m, 3))
    for i, s in enumerate(zs):
        hole = any(CUTS[h] - 0.1 < s < CUTS[h + 1] + 0.1 for h in HOLES)
        for j, q in enumerate(a):
            r = 7.0 + 0.45 * noise(np.array(s / 5.0), q * 2.0, seed=4) + (0.25 * rs.uniform(-1, 1) if hole and abs(q) < 0.9 else 0) + 0.7 * math.exp(-((s - 506) / 3) ** 2) * 0
            P[i, j] = (math.sin(q) * r, AX + math.cos(q) * r, s - S0)
            K[i, j] = M.SNOW
    N = unit(P - np.stack([np.zeros((n, m)), np.full((n, m), AX), P[..., 2]], 2) + 0.0)
    jj = [j for j in range(m - 1)]
    full = sheet(P, K, None, N=N)
    # take the quads over the holes out again
    q = P.reshape(-1, 3)
    c = full[0][full[3]].mean(1)
    ang = np.arctan2(c[:, 0], c[:, 1] - AX)
    inh = np.zeros(len(c), bool)
    for h in HOLES:
        inh |= (c[:, 2] > CUTS[h] + 0.3 - S0) & (c[:, 2] < CUTS[h + 1] - 0.3 - S0) & (np.abs(ang) < HOLE_A)
    full[3] = full[3][~inh]
    out = [stone.tidy(full)]
    for i, sg in ((0, -1), (n - 1, 1)):                                              # both ends: the snow is thick, one sees its cut face over the gate
        E, KK = np.empty((m, 3, 3)), np.empty((m, 3, 3))
        for j, q in enumerate(a):
            r0 = float(np.hypot(P[i, j, 0], P[i, j, 1] - AX))
            for k, (r, dz, c) in enumerate(((r0, 0.0, 0.05), (r0 - 0.45, -0.18, 0.35), (5.2, -0.9, 0.95))):
                E[j, k] = (math.sin(q) * r, AX + math.cos(q) * r, P[i, j, 2] + sg * dz)
                KK[j, k] = lerp(M.SNOW[None], hexl("#7FA6E6")[None], [c])[0]
        out.append(sheet(E, KK, (0, 0, sg)))
    for h in HOLES:                                                                 # the long sides of a hole: from the ice up to the snow outside
        z0, z1 = CUTS[h] - S0, CUTS[h + 1] - S0
        for sg in (-1, 1):
            nz = 5 if fine else 2
            W, KK = np.empty((nz, 3, 3)), np.empty((nz, 3, 3))
            for i, z in enumerate(np.linspace(z0 - 0.1, z1 + 0.1, nz)):
                for j, (r, da, k) in enumerate(((4.75, 0.10, 0.9), (5.9, 0.05 + 0.05 * rs.uniform(-1, 1), 0.45), (7.05, 0.0, 0.05))):
                    q1 = sg * (HOLE_A + da)
                    W[i, j] = (math.sin(q1) * r, AX + math.cos(q1) * r, z)
                    KK[i, j] = lerp(M.SNOW[None], hexl("#7FA6E6")[None], [k])[0]
            out.append(sheet(W, KK, (-sg, 0.5, 0)))
    return out


def gate(z, sg, fine, big):
    """rock at a mouth. sg = -1: the way in (its face looks up the hill), +1 the way out"""
    rs, B = np.random.RandomState(40 + sg), []
    g = Straight("tunnel").ground(z - 9, z + 9, 26)
    lim = RI + 0.16

    def add(x, dz, r, top, lean=(0, 0), **k):
        b = wedge(rs, x, z + dz, r, -5, top, k.pop("top_", "step"), 5, slope=(2, 8), lean=lean, snow=1.1, edge=0.20, **k)
        B.append(b)
    if big:
        add(7.6, 0.4, 2.7, 10.4, (-0.10, -0.03), top_="point"), add(-7.4, 0.2, 2.5, 8.6, (0.13, -0.03))
        add(10.6, 1.4, 3.0, 12.6, (-0.05, 0), top_="point"), add(-10.6, 1.6, 2.9, 9.6, (0.06, 0), top_="point")
        add(6.2, -1.5, 1.5, 4.7, (0.02, 0), small=True), add(-6.3, -1.3, 1.4, 3.6, (0, 0), small=True), add(9.4, -2.2, 2.0, 7.6, (0, 0.03)), add(-9.2, -2.0, 1.9, 5.6, (0, 0.03))
        add(14.2, 0.2, 2.9, 14.0, (0, 0)), add(-13.8, 0.8, 2.6, 8.8, (0, 0))
    else:
        add(7.2, 0.0, 2.3, 7.4, (-0.10, 0.02)), add(-7.0, 0.0, 2.1, 6.0, (0.12, 0.02)), add(9.8, -0.6, 2.4, 9.0, (0, 0), top_="point"), add(6.4, 1.4, 1.3, 3.2, (0, 0), small=True)
    for b in B:                                                                      # nothing in the free tube
        s = 1 if np.mean([p[0] for _, P in stone.solid(b.planes) for p in P]) > 0 else -1
        b.planes.append((np.array((-s, 0.0, 0.0)), -(lim + rs.uniform(0, 0.15))))
        b.__init__(b.planes, b.edge, b.snow, b.tone, b.light, b.small)
    if big:                                                                          # the great slab that lies across: broken in two, a thick load of snow on it
        for x0, x1, t0, t1, seed in ((-6.6, 0.9, 7.55, 8.5, 1), (0.6, 7.4, 8.45, 8.9, 2)):
            k = (t1 - t0) / (x1 - x0)
            pl = [(unit((-k, 1, -0.06)), unit((-k, 1, -0.06)) @ ((x0 + x1) / 2, (t0 + t1) / 2, z)), (unit((k * 0.8, -1, 0.05)), unit((k * 0.8, -1, 0.05)) @ ((x0 + x1) / 2, (t0 + t1) / 2 - 1.75 + 0.2 * seed, z)),
                  ((-1, 0.12, 0.05), 0.12 * t0 - x0), ((1, 0.10, -0.08), 0.10 * t1 + x1), ((0.06, 0.10, -1), -(z - 1.45 - 0.25 * seed)), ((0, 0, 1), z + 1.6)]
            B.append(Roof(pl, 0.22, 1.5, 1.05, 1.0))
    m = stone.build([b for b in B if fine or not b.small], g, 0.8, 7 + sg, fine=fine, warm=0.45, snow_h=0.62)
    L = [(a, q) for a, q in m]
    if big and fine:                                                                 # teeth of ice under the slab
        ic = []
        for x in np.linspace(-4.4, 4.6, 19):
            x = x + rs.uniform(-0.18, 0.18)
            y = 6.35 + 0.10 * (x + 4.4) + (0.55 if x > 0.7 else 0)
            low = max(5.0, AX + math.sqrt(max(0, 4.45 ** 2 - x * x)) - 0.75)
            ic.append((x, y, z - 1.15 + rs.uniform(-0.25, 0.35), rs.uniform(0.08, 0.17), max(0.35, min(rs.uniform(0.5, 1.9), y - low))))
        L.append(("M_ToyShiny", M.join(icicles(ic, 5))))
    return L


def bars(fine=True):
    R, out = C.jump("q6")["rail"], []
    y = lambda s: R["y0"] + (R["y1"] - R["y0"]) * (s - R["s0"]) / (R["s1"] - R["s0"]) - C.y(s)
    r = R["r"]
    for name, d, col in (("Rail_L", -2.3, STEEL), ("Rail_M", 0.0, CORAL), ("Rail_R", 2.3, STEEL)):
        end = R["s1"] - (0.5 if name == "Rail_R" else 0)                          # (the lens comes past the end of the right bar with wrong answers)
        s = [R["s0"], *(np.arange(R["s0"] + 2, end - 0.5, 2) if fine else ()), end]
        P = [(-d, y(q) - r, q - S0) for q in s]
        P = [(-d, P[0][1] - 0.62, P[0][2] - 0.75), (-d, P[0][1] - 0.20, P[0][2] - 0.42)] + P + [(-d, P[-1][1] - 0.18, P[-1][2] + 0.42), (-d, P[-1][1] - 0.60, P[-1][2] + 0.75)]
        if not fine:
            P = P[1:-1]
        L = [tube(P, r, col, 7 if fine else 4, end=DARK, caps=fine)]
        for q in np.arange(R["s0"] + 0.9, R["s1"], 4.0):
            h, z = y(q) - 2 * r, q - S0
            if not fine:
                L.append(box((-d, (h - 0.2) / 2, z), (0.13, h + 0.2, 0.18), DARK, drop=((1, -1), (1, 1))))
                continue
            L += [box((-d, (h - 0.5) / 2, z), (0.11, h + 0.5, 0.16), DARK, drop=((1, -1),)), box((-d, h - 0.03, z), (0.26, 0.07, 0.34), DARK), tube([(-d, h - 0.10, z + 0.06), (-d, -0.25, z + 0.62)], 0.045, DARK, 4, caps=False), box((-d, 0.03, z + 0.12), (0.46, 0.08, 0.78), STEEL, drop=((1, -1),))]
        out.append((name, M.join(L)))
    return out


def make(out):
    S, nodes = Straight("tunnel"), []
    WALL, A = {}, math.radians(110)
    for fine in (True, False):
        WALL[fine] = [q for s0, s1, k in ((506, 517.5, 1), (522.5, 533.5, 2), (538.5, 549.5, 3), (554.5, 566, 4)) for q in walls(s0, s1, -A, A, 50 + k, fine)]
        WALL[fine] += [q for h in HOLES for sg in (-1, 1) for q in walls(CUTS[h], CUTS[h + 1], *sorted((sg * (HOLE_A + 0.02), sg * A)), 60 + h + sg, fine)]
    for name, segs, ribs in (("cave_a", (0, 1, 2), (0, 1, 2)), ("cave_b", (3, 4, 5), (3, 4, 5)), ("cave_c", (6, 7, 8), (6, 7, 8)), ("cave_d", (9, 10), (9, 10, 11))):
        at = S.p.loc((CUTS[segs[0]] + CUTS[segs[-1] + 1]) / 2, 0, C.y((CUTS[segs[0]] + CUTS[segs[-1] + 1]) / 2))
        for e, fine in (("", True), ("_LOD1", False)):
            L = [q for s, q in WALL[fine] if CUTS[segs[0]] <= s < CUTS[segs[-1] + 1]] + [q for k in ribs for q in arch(k, fine)]
            m = moved(bent(S, parts(*[("M_ToyShiny", q) for q in L])), at)
            nodes.append(dict(name=name + e, at=at, mesh=m))
            print(name + e, tris(m), flush=True)
    z0, z1 = CUTS[0] - S0, CUTS[-1] - S0
    for name, z, sg, big in (("gate_in", z0, -1, True), ("gate_out", z1, 1, False)):
        at = S.p.loc(S0 + z, 0, C.y(S0 + z))
        for e, fine in (("", True), ("_LOD1", False)):
            m = moved(bent(S, parts(*gate(z, sg, fine, big))), at)
            nodes.append(dict(name=name + e, at=at, mesh=m))
            print(name + e, tris(m), flush=True)
    for e, fine in (("", True), ("_LOD1", False)):
        nodes.append(dict(name="hill" + e, mesh=bent(S, parts(*[("M_ToySnow", q) for q in hill(fine)]))))
        print("hill" + e, tris(nodes[-1]["mesh"]), flush=True)
    for e, fine in (("", True), ("_LOD1", False)):
        for name, m in bars(fine):
            nodes.append(dict(name=name + e, mesh=[("M_ToyMetal", S.bend(m))]))
            print(name + e, len(m[3]), flush=True)
    # what is nearest to the middle of the tube (without the icicles)
    for n in nodes:
        P = points(n["mesh"]) + np.asarray(n.get("at", (0, 0, 0)))
        if n["name"].startswith(("cave", "gate")):
            q = np.array([(C.y(S0 + z),) for z in P[:, 2]])[:, 0] - S.p.y
            r = np.hypot(P[:, 0], P[:, 1] - q - AX)
            up = P[:, 1] - q > 0.3
            print("   nearest to the axis", n["name"], round(float(r[up].min()), 2), "lowest of what is nearer than", RI, ":", round(float((P[:, 1] - q)[up & (r < RI)].min()), 2) if (up & (r < RI)).any() else "-")
    save(out, "tunnel", nodes)
