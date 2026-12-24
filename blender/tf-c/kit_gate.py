"""THE WORD GATE: one friendly machine of three round barrels. The doors are eyelids that sleep with a smile, two eyes on stalks look about, three signs carry the words.
You come from -z. 8 m wide (two tiles), doors 2 m wide with their middles at x 2.5 (door 1, LEFT for the one who comes), 0, -2.5."""
from kit_lib import *

HZ, CX, CY = 0.45, [2.5, 0.0, -2.5], 0.92
RL = 1.05                                             # radius of the lids (their edge is inside the ring)


def arch(r, n, cy=CY): a0 = math.asin(max(-1, -cy / r)); return [(r * math.cos(a), cy + r * math.sin(a)) for a in [a0 + (math.pi - 2 * a0) * i / n for i in range(n + 1)]]


def look_front(s, sg=-1):
    """open pieces that stand on a front: every face looks to -z"""
    s.F = [(I, m, t) if newell(np.array([s.V[i] for i in I]))[2] * sg > 0 else (I[::-1], m, None if t is None else t[::-1]) for I, m, t in s.F]; return s


def turn_out(s, c):
    """every face looks away from c(its middle)"""
    F = []
    for I, m, t in s.F: P = np.array([s.V[i] for i in I]); p = P.mean(0); F.append((I, m, t) if np.dot(newell(P), p - np.array(c(p), float)) > 0 else (I[::-1], m, None if t is None else t[::-1]))
    s.F = F; return s


def sign_box(w, h, r, k, dz, rim="shell", bev=0.05, q=1):
    """glass panel with a soft line of light on both sides, middle in 0; -> body, front face, back face (uv 0..1, u to the right for the reader, v down)"""
    O = lambda i: rrect(w, h, r, k, i); s = Part(60); L = [s.add(front(O(i), z)) for i, z in (((0.10, -dz), (bev, -dz), (0, -dz + bev), (0, dz - bev), (bev, dz), (0.10, dz)) if q else ((0.10, -dz), (0, -dz), (0, dz), (0.10, dz)))]
    for i, m in enumerate(("glow", rim, rim, rim, "glow") if q else ("glow", rim, "glow")): s.strip(L[i], L[i + 1], m)
    s.cap(L[0], "dark"); s.cap(L[-1], "dark"); s.heal(); f = [x for x in s.F if x[1] == "dark"]; s.F = [x for x in s.F if x[1] != "dark"]; out = []
    for sg in (-1, 1):
        I = next(I for I, _, _ in f if s.V[I[0]][2] * sg > 0); p = Part(); J = p.add([s.V[i] for i in I]); p.face(J, "dark", [(0.5 + sg * p.V[j][0] / (w - 0.2), 0.5 - p.V[j][1] / (h - 0.2)) for j in J]); out.append(p)
    return s, out[0], out[1]


def hump(i, segs=(13, 9, 13)):
    """outline of the three barrels from the floor at +x over the top to the floor at -x, i = inset"""
    r = 1.5 - i; yb = 1.0; av = math.acos(min(1, 1.25 / r)); P = [(2.5 + r, 0.0)]
    for cx, a0, a1, n in ((2.5, 0, math.pi - av, segs[0]), (0, av, math.pi - av, segs[1]), (-2.5, av, math.pi, segs[2])): P += [(cx + r * math.cos(a0 + (a1 - a0) * k / n), yb + r * math.sin(a0 + (a1 - a0) * k / n)) for k in range(0 if cx > 2 else 1, n + 1)]
    return P + [(-2.5 - r, 0.0)]


def body(q=1, bev=0.26, n=24):
    segs = (13, 9, 13) if q else (6, 4, 6); n = n if q else 8; s = Part(60)
    rows = [(bev, -HZ), (bev * 0.29, -HZ + bev * 0.29), (0, -HZ + bev), (0, HZ - 0.16), (0.16, HZ)] if q else [(0.12, -HZ), (0, -HZ + 0.12), (0, HZ)]
    L = [s.add(front(hump(i, segs), z)) for i, z in rows]
    for i in range(len(rows) - 1): s.strip(L[i], L[i + 1], ("shell", "shell", "colour", "shell")[i] if q else ("shell", "colour")[i], False)
    turn_out(s, lambda p: (min((2.5, 0, -2.5), key=lambda c: abs(p[0] - c)), min(p[1], 1.0), 0)); f = Part()
    for z, sg, l in ((-HZ, -1, L[0]), (HZ, 1, L[-1])):
        A = []
        for cx in CX[::-1]: A += [(cx - x, y, z) for x, y in arch(1.10, n)]
        I = list(f.add([*[s.V[i] for i in l], *A])); f.cap(I if newell(np.array([f.V[i] for i in I]))[2] * sg > 0 else I[::-1], "shell")
    return [s, f]


def doorway(cx, q=1, n=24):
    """dark ring with the line of light in front, sleeve through the machine, a plainer ring behind"""
    if q: P = [(1.225, -HZ + 0.01, "dark", 0.75), (1.14, -HZ - 0.10, "glow", 1), (1.06, -HZ - 0.07, "metal", 1), (1.0, -HZ - 0.03, "dark", 0.8), (1.0, HZ + 0.03, "glow", 1), (1.09, HZ + 0.05, "dark", 1), (1.17, HZ - 0.01, None, 0.8)]
    else: P = [(1.17, -HZ - 0.02, "glow", 1), (1.0, -HZ - 0.03, "dark", 0.8), (1.0, HZ + 0.03, "glow", 1), (1.14, HZ + 0.02, None, 1)]
    s = Part(70); L = [s.add([(x, y, z) for x, y in arch(r, n if q else 8)], a) for r, z, _, a in P]; u = 0
    for i, (_, _, m, _) in enumerate(P[:-1]): s.strip(L[i], L[i + 1], m, False)
    def c(p): d = np.array([p[0], p[1] - CY]); d = d / np.linalg.norm(d) * 1.12; return (d[0], CY + d[1], np.clip(p[2], -HZ + 0.03, HZ - 0.03))
    return turn_out(s, c).tf(t=(cx, 0, 0))


def lids(mat, q=1):
    """upper and lower lid. Shapes: closed (as it is) = a smiling line, 'open' = both are gone into the ring, 'squeeze' = pressed together, the line is bent the other way with small folds"""
    n = 14 if q else 6; X = [math.cos(math.pi * i / n) for i in range(n + 1)]; ZF, ZB = -0.12, 0.06; low = 0.03
    line = lambda x: 0.36 * (1 - x * x) - 0.20
    tight = lambda x: -0.06 + 0.10 * x * x + (0.045 * math.cos(x * 9.42) if q else 0)
    z = lambda x, y, z0, sg, b: z0 + sg * b * max(0.0, 1 - (math.hypot(x, y) / RL) ** 2) ** 0.62
    out = []
    for up in (1, -1):
        s = Part(60)
        for z0, sg, b, U in ((ZF, -1, 0.30, ((0, 0.34, 0.68, 1) if up > 0 else (0, 0.46, 0.93, 1)) if q else ((0, 1) if up > 0 else (0, 0.88, 1))), (ZB, 1, 0.10, (0, 1))):
            C = []
            for u in U:
                A, B, D = [], [], []
                for x in X:
                    yr = up * math.sqrt(max(0, 1 - x * x)) * RL; yr = yr if up > 0 else min(yr, line(x)); xx = x * RL; y = yr + (line(x) - yr) * u; A.append((xx, max(CY + y, low), z(xx, y, z0, sg, b)))
                    a = math.atan2(yr, xx); r = RL - 0.035 * u; B.append((r * math.cos(a), max(CY + r * math.sin(a), low), z0 + sg * 0.03 * u))
                    y2 = yr + (tight(x) - yr) * u; D.append((xx, max(CY + y2, low), z(xx, y2, z0, sg, b * 1.18) - sg * 0.05 * u ** 4))
                C.append(s.add(A, 1, B, D))
            k0 = len(s.F); flat0 = lambda f: all(abs(s.V[i][1] - low) < 1e-6 for i in f[0])
            for k in range(len(U) - 1): s.strip(C[k], C[k + 1], "dark" if up < 0 and k == len(U) - 2 and sg < 0 else mat, False)
            for k in range(k0, len(s.F)):
                I, m, t = s.F[k]
                if newell(np.array([s.V[i] for i in I]))[2] * sg < 0: s.F[k] = (I[::-1], m, t)
            s.F = s.F[:k0] + [f for f in s.F[k0:] if not flat0(f)]                        # (what lies flat on the floor, under the step)
            if sg < 0: E1 = C[-1]
        if not q: out.append(s); continue                                                 # (far away nobody sees how thick a lid is)
        e0, e1 = E1, C[-1]; k0 = len(s.F); s.strip(e0, e1, "dark", False)                 # the edge of the lid, front to back
        for k in range(k0, len(s.F)):
            I, m, t = s.F[k]
            if newell(np.array([s.V[i] for i in I]))[1] * up > 0: s.F[k] = (I[::-1], m, t)
        out.append(s)
    return out


def stalk(i, x, q=1):
    """stalk (turns at its foot) > eye (turns about y, nods about x) > two lids (turn about x: 0 = wide open, 1 = shut for the upper one, see KIT.md)"""
    y0, y1 = 1.70, 2.40; r = 0.33
    neck = lathe([(0.24, 0.0), (0.21, 0.10), (0.10, 0.15), (0.085, 0.30), (0.10, y1 - y0 - 0.2)] if q else [(0.2, 0), (0.09, 0.15), (0.09, 0.6)], 8 if q else 3, ["metal", "metal", "dark", "dark"] if q else "dark", [0.6, 1, 0.8, 0.8, 0.7] if q else 1.0)
    ball = lathe([(0.0, r), (0.20, r * 0.8), (r, 0.06), (r * 0.97, -0.10), (0.27, -0.20)] if q else [(0, r), (r, 0), (0.27, -0.2)], 13 if q else 6, "shell", 1.0, 80).tf(rot("x", 90))
    eye = [ball, lathe([(0.27, 0.19), (0.258, 0.245), (0.20, 0.268)] if q else [(0.27, 0.19), (0.2, 0.268)], 13 if q else 6, ["metal", "glow"] if q else "glow", 1.0, 60).tf(rot("x", -90)), lathe([(0.20, 0.268), (0.125, 0.32), (0, 0.34)] if q else [(0.2, 0.268), (0, 0.33)], 13 if q else 6, "dark", 1.0, 80).tf(rot("x", -90))]
    if q: eye.append(lathe([(0.045, 0.0), (0.0, 0.006)], 6, "glow").tf(rot("x", -90)).tf(rot("x", 14)).tf(rot("y", 14)).tf(t=(0.072, 0.09, -0.330)))   # the spark in the eye
    def lid(a0, a1, m):
        s = Part(80); R = r * 1.2; k = 3 if q else 1; rows = []
        for j in range(k + 1):
            e = rad(a0 + (a1 - a0) * j / k); rows.append(s.add([(R * math.sin(rad(b)), R * math.cos(rad(b)) * math.sin(e), -R * math.cos(rad(b)) * math.cos(e)) for b in ([-75, -45, -15, 15, 45, 75] if q else [-70, 0, 70])]))
        for u, v in zip(rows, rows[1:]): s.strip(u, v, m, False)
        turn_out(s, lambda p: (0, 0, 0)); front_ = rows[0] if a0 > 0 else rows[-1]
        if q: E = s.add([s.V[i] * 0.88 for i in front_], 0.6); s.strip(front_, E, "dark", False); I0 = [s.F[-1 - j] for j in range(len(E) - 1)]; w = -1 if a0 > 0 else 1; s.F[-len(I0):] = [(I, m, t) if newell(np.array([s.V[i] for i in I]))[1] * w > 0 or newell(np.array([s.V[i] for i in I]))[2] < -abs(newell(np.array([s.V[i] for i in I]))[1]) else (I[::-1], m, None) for I, m, t in I0]      # (its front edge down to the ball)
        return [s]
    return Node(f"gate-stalk-{i}", [neck], (x, y0, 0), [Node(f"gate-eye-{i}", eye, (0, y1 - y0, 0), [Node(f"gate-eye-{i}-upper", lid(38, 128, "colour")), Node(f"gate-eye-{i}-lower", lid(-128, -48, "shell"))])])


def chevrons(z=-1.18):
    s = Part()
    for cx in CX:
        for k in range(2):
            zz = z + 0.24 * k; w, a, h = 0.34, 0.16, 0.13; I = s.add([(cx - w, 0.062, zz - a), (cx, 0.062, zz), (cx + w, 0.062, zz - a), (cx + w, 0.062, zz - a - h), (cx, 0.062, zz - h), (cx - w, 0.062, zz - a - h)])
            for f in ((0, 1, 4, 5), (1, 2, 3, 4)): s.face([I[q] for q in f], "glow", [(k * 0.24, 0)] * 4)
    s.F = [(I, m, t) if newell(np.array([s.V[i] for i in I]))[1] > 0 else (I[::-1], m, t) for I, m, t in s.F]; return s


def gate(q=1):
    pre = "gate" if q else "gate-far"; P = body(q); K = []
    for i, cx in enumerate(CX):
        P.append(doorway(cx, q)); u, l = lids(f"door-{i + 1}", q); K.append(Node(f"{pre}-door-{i + 1}", [], (cx, 0, 0), [Node(f"{pre}-door-{i + 1}-upper", [u]), Node(f"{pre}-door-{i + 1}-lower", [l])]))
        s, f, b = sign_box(2.2, 0.82, 0.36 if q else 0.30, 3 if q else 1, 0.16, q=q); up = 0.62; foot = [lathe([(0.17, 0.0), (0.15, 0.24)], 8 if q else 3, "dark", [0.6, 0.8]).tf(k=(1.5, 1, 1))]
        for x in (s, f, b): x.tf(t=(0, up, 0))
        K.append(Node(f"{pre}-sign-{i + 1}", [s] + foot, (cx, 2.52, 0), [Node(f"{pre}-word-{i + 1}", [f]), Node(f"{pre}-word-{i + 1}-back", [b])]))
        if q: P.append(lathe([(0.36, 2.40), (0.33, 2.50), (0.24, 2.545)], 12, "colour", [0.7, 1, 0.9], 60).tf(k=(1.4, 1, 1)).tf(t=(cx, 0, 0)))
    O = lambda i: rrect(7.96, 2.5, 0.4, 3 if q else 1, i) + np.array([0, -0.3]); P.append(Part(60).loft([flat(O(0), 0.0), flat(O(0), 0.02), flat(O(0.06), 0.05)] if q else [flat(O(0), 0.0), flat(O(0.03), 0.05)], ["metal", "metal"][:2 if q else 1], [0.7, 0.9, 1][:3 if q else 2], ("dark", "dark")).out())
    if q: K += [stalk(1, 1.25), stalk(2, -1.25), Node("gate-way", [chevrons()])]
    else: P += [x for i, sx in ((1, 1.25), (2, -1.25)) for n in stalk(i, sx, 0).all() for x in [p.tf(t=(sx, 1.70 if "stalk" in n.name else 2.40, 0)) for p in n.parts]]
    return Node(pre, P, kids=K)
