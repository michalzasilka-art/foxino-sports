"""gw_giant.py: the giant in three things: legs (with the hips), body (with the arms), head (with the hat). q = 2 near, 1 far (near on Low), 0 light. Every moving part = an own node, its place = its axis (Blender C)"""
from gw_lib import *

# ---------- shapes: rows (y, width, depth, z of the middle)
CHEST = smooth([(-3.6, 9.2, 8.6, 0.2), (-2.7, 12.6, 10.6, 0), (0.0, 14.4, 11.6, 0), (4.0, 14.8, 11.4, 0), (8.0, 14.6, 11.0, 0), (12.0, 14.4, 10.4, 0), (15.2, 13.6, 9.4, 0), (16.9, 12.4, 8.2, 0), (17.6, 11.0, 6.9, 0)], 2)
BELLY = smooth([(-2.4, 7.0, 4.6, -4.4), (-1.4, 10.6, 8.0, -5.2), (0.8, 12.6, 10.2, -5.7), (3.2, 13.0, 10.6, -5.8), (5.2, 12.2, 9.8, -5.6), (6.3, 10.6, 8.2, -5.4), (6.7, 9.2, 7.0, -5.3)], 2)
HEAD = smooth([(0.0, 6.2, 5.6, -0.5), (0.8, 9.8, 8.6, -0.8), (2.0, 12.4, 10.5, -0.6), (3.6, 13.2, 11.0, -0.4), (5.6, 12.4, 10.6, -0.4), (7.6, 10.4, 9.2, -0.3), (9.0, 6.0, 5.6, 0)], 2)
leg_rows = lambda R: np.array([(y, w, d, d / 2 - 3.1) for y, w, d in R])                                       # the front of the leg is one flat line: when he sits it is the way
THIGH = leg_rows([(1.4, 5.8, 5.9), (-0.2, 6.3, 6.2), (-3.0, 6.4, 6.2), (-6.0, 6.2, 6.1), (-8.6, 6.0, 6.0)]); SHIN = leg_rows([(0.7, 5.9, 5.95), (-2.0, 6.1, 6.05), (-4.6, 5.9, 5.9), (-7.4, 5.7, 5.8)])
SHIN[0, 3] += 0.14; EL = 4.4; W = []                                                                                                 # W: where one can walk: (id, thing, node, four corners in units of the node, a word)
SP = []                                                                                                          # SP: places on him where a thing can stand or hang
un = lambda thing: HU if thing == "giant-head" else U
def walk(i, thing, node, P, say): W.append((i, thing, node, [np.array(p, float) * un(thing) for p in P], say))
def spot_(i, thing, node, p, say): SP.append((i, thing, node, np.array(p, float) * un(thing), say))
Q3 = lambda q, a, b, c: (c, b, a)[q]
def rows_of(R, q): return R if q == 2 else R[::2] if q == 1 and len(R) % 2 else R if q == 1 else R[::4] if (len(R) - 1) % 4 == 0 else R[::2]
def seam(P, N, q, w=0.13, l=0.62, gap=0.42): return [dashes(P, N, w, l, gap)] if q == 2 else [dashes(P, N, w * 1.2, l * 2.2, gap * 2.0)] if q == 1 else []

# ---------- 1. hips, legs, boots
def sole(z, off=0.0):
    """half the width of the shoe at z (heel +3.4, toe -9.6)"""
    P = [(3.4, 0.0), (3.1, 1.5), (2.2, 2.4), (0.4, 2.65), (-2.0, 2.55), (-4.5, 2.95), (-6.6, 3.2), (-8.2, 3.0), (-9.1, 2.5), (-9.6, 1.7)]; Z = [-p[0] for p in P]; return np.interp(-z, Z, [p[1] for p in P]) + off
top = lambda z: float(np.interp(-z, [-3.3, -2.6, -1.0, 1.6, 4.0, 6.0, 8.0, 9.2, 9.6], [-1.6, -0.6, 0.3, 0.2, -1.6, -2.5, -3.2, -4.0, -5.0]))
TREAD = [3.6 - 1.65 * k for k in range(1, 8)]; LACE = [-6.9, -5.1, -3.3]
def boot(q, i, g):
    n = Q3(q, 12, 8, 5); Z = 3.4 - 13.0 * (1 - np.cos(np.linspace(0, PI, n + 1))) / 2; out = [(sole(z, 0.35) if k else 0.0, z) for k, z in enumerate(Z)]; ring = [(x, z) for x, z in out] + [(-x, z) for x, z in out[:0:-1]]; ring = [(x, z * 1.03 + 0.08 if z > -9.5 else -9.6) for x, z in ring]
    s = Part(30); a = s.add([(x, -5.4, z) for x, z in ring]); b = s.add([(x, -6.5, z) for x, z in ring], 0.85); s.strip(a, b, "cream"); s.cap(b, "plum2"); s.cap(a[::-1], "cream"); parts = [s.heal().outward()]
    m = Q3(q, 12, 6, 4); u = Part(70); R = []; ZZ = Z[1:-1] if q else Z[1:]                                       # the upper: arches one behind the other from heel to toe
    if q == 0: ZZ = np.array([3.0, 0.5, -3.0, -6.5, -9.2])
    ZZ = np.append(ZZ[ZZ > -9.0], -9.25)
    for z in ZZ: w, t = sole(z, -0.05), top(z) + 5.4; R.append(u.add([(w * pw(C(a), 2.9), -5.4 + t * pw(S(a), 2.9), z) for a in np.linspace(0, PI, m + 1)]))
    for r0, r1, z in zip(R, R[1:], (ZZ[:-1] + ZZ[1:]) / 2): u.strip(r0, r1, "sun" if z < -7.2 else "plum", False)
    u.cap(R[0], "plum"); u.cap(R[-1], "sun"); parts.append(u.outward())
    cuff = np.array([(y, w, d, d / 2 - 3.12 - e) for y, w, d, e in ((-1.6, 5.4, 5.6, -0.1), (0.1, 5.7, 5.9, 0.0), (0.7, 6.5, 6.5, 0.0), (1.5, 6.4, 6.4, 0.0))]); parts.append(skin(cuff, Q3(q, 20, 10, 6), lambda y: "plum" if y < 0.4 else "cream", EL, None, 0, (None, "plum2")))
    if q:                                                                                                        # grooves in the sole: arrows that point up
        v = Part(20)
        for z in [t + 0.85 for t in TREAD[1:]] + [-8.95]:
            w = min(sole(z), 2.9) * 0.78
            for sg in (1, -1): I = v.add([(0, -6.515, z - 0.42), (sg * w, -6.515, z + 0.30), (sg * w, -6.515, z + 0.62), (0, -6.515, z - 0.10)]); v.face(I, "plum")
        parts.append(look(v, (0, -1, 0)))
    for k, z in enumerate(TREAD):                                                                                # the tread: seven ledges, 2.475 m apart, left and right in turn: over the outer end of each the way up is free, there stands the jelly step
        full = min(sole(z), sole(z + 0.8)) * 1.90; w = full * 0.66; ox = (1 if (k + i) % 2 else -1) * full * 0.17; b = rbox(w, 1.3, 0.42, 0.13, "moss3") if q == 2 else rbox(w, 1.3, 0.42, 0.09, "moss3") if q == 1 else slab(w, 1.3, 0.42, "moss3"); parts.append(b.tf(None, (ox, -7.0 if q else -7.65, z + 0.21)))
        if q: parts.append(look(quad([(ox + x, y, z - 0.012) for x, y in ((-w / 2 + 0.25, -7.5), (w / 2 - 0.25, -7.5), (w / 2 - 0.25, -7.36), (-w / 2 + 0.25, -7.36))], "way", 1, [(0, 0.5)] * 4), (0, 0, -1)))
        if q == 2: walk(f"tread-{i}-{k + 1}", "giant-legs", f"boot-{i}", [(ox - w / 2 + 0.1, -7.6, z), (ox + w / 2 - 0.1, -7.6, z), (ox + w / 2 - 0.1, -6.5, z), (ox - w / 2 + 0.1, -6.5, z)], "ledge of the sole"); spot_(f"tread-{i}-{k + 1}-jelly", "giant-legs", f"boot-{i}", (ox + np.sign(ox) * (w / 2 - 0.85), -7.05, z), "a jelly step stands here: over it the way up is free")
    parts.append((rbox(4.1, 1.35, 0.3, 0.12, "moss3") if q else slab(4.1, 1.35, 0.3, "moss3")).tf(None, (0, -5.72 if q else -6.4, -9.62))); parts += seam([(x, -6.05, -9.775) for x in np.linspace(-1.6, 1.6, 4)], [(0, 0, -1)] * 4, q)
    if q == 2: walk(f"toe-{i}", "giant-legs", f"boot-{i}", [(-1.9, -6.35, -9.77), (1.9, -6.35, -9.77), (1.9, -5.1, -9.77), (-1.9, -5.1, -9.77)], "top of the toe")
    if q:                                                                                                        # laces: three shelves down to the leg
        for k, z in enumerate(LACE):
            y = top(z) + 0.15; b = rbox(4.5, 1.4, 0.55, 0.16, "moss3").tf(None, (0, y + 0.2, z + 0.275)); parts.append(b)
            if q == 2:
                parts += [rbox(0.75, 0.9, 0.95, 0.2, "sun2").tf(None, (sg * 2.35, y - 0.15, z + 0.3)) for sg in (1, -1)]; walk(f"lace-{i}-{k + 1}", "giant-legs", f"boot-{i}", [(-1.9, y - 0.02, z), (1.9, y - 0.02, z), (1.9, y + 0.82, z), (-1.9, y + 0.82, z)], "lace, a shelf on the way down")
    if q == 2:                                                                                                    # the bow lies beside the way
        y, z = 0.5, -2.2
        for sg in (1, -1): parts.append(tube([(sg * (1.9 + 2.5 * S(PI * k / 10)), y - 0.45 - 0.35 * S(PI * k / 10) + 0.95 * S(2 * PI * k / 10), z - 0.3 * S(PI * k / 10)) for k in range(11)], 0.24, 6, "cream"))
    return parts
def stocking(R, q, y0, name, i):
    Y = [y0 - 1.25 * k for k in range(9) if R[-1, 0] + 0.3 < y0 - 1.25 * k < R[0, 0] - 0.3] if q else [y0 - 2.5 * k for k in range(4) if R[-1, 0] + 0.6 < y0 - 2.5 * k < R[0, 0] - 0.6]; Y = [R[0, 0]] + Y + [R[-1, 0]]; w = 1.25 if q else 2.5
    out = [skin(np.array([at(R, y) for y in Y]), Q3(q, 24, 12, 8), lambda y: "moss" if int(math.floor((y0 - y) / w)) % 2 else "moss3", EL, None, 0, ("moss2", "moss2"))]
    Z = np.linspace(R[0, 0] - 1.0, R[-1, 0] + 0.1, 6)
    for sg in (1, -1): out += seam([(sg * 1.95, y, -3.13) for y in Z], [(0, 0, -1)] * 6, q)
    if q == 2: walk(f"{name}-{i}", "giant-legs", f"{name}-{i}", [(-1.8, R[0, 0] - (1.0 if name == "thigh" else 0.7), -3.1), (1.8, R[0, 0] - (1.0 if name == "thigh" else 0.7), -3.1), (1.8, R[-1, 0], -3.1), (-1.8, R[-1, 0], -3.1)], "top of the leg, striped")
    return out
def legs(q, g):
    kids = []
    for i, sg in ((1, 1), (2, -1)):
        b = Node(f"{g}-boot-{i}", boot(q, i, g), (0, -8.0, 0)); s = Node(f"{g}-shin-{i}", stocking(SHIN, q, 0.0, "shin", i), (0, -8.0, 0), [b]); kids.append(Node(f"{g}-thigh-{i}", stocking(THIGH, q, 0.75, "thigh", i), (sg * 4.4, 0, 0), [s]))
    hip = CHEST[CHEST[:, 0] <= 0.01].copy(); hip[:, 1:3] += 0.35; return Node(g, [skin(rows_of(hip, q) if q else hip[::2], Q3(q, 28, 14, 8), "moss2", 2.6, None, 0, ("moss2", "moss2"))] if q else [skin(hip[[0, 2, -1]], 8, "moss2", 2.6, None, 0, ("moss2", "moss2"))], (0, 0, 0), kids)

# ---------- 2. body, belly, arms, hands
def finger(name, p, l1, l2, r, q):
    n = Q3(q, 10, 6, 4); seg = lambda l, m: lathe([(0, 0.55 * r), (r * 0.9, 0.2 * r), (r, -0.3 * r), (r * 0.94, -l + 0.3 * r), (r * 0.62, -l - 0.12 * r), (0, -l - 0.2 * r)] if q == 2 else [(0, 0.5 * r), (r, 0), (r * 0.9, -l), (0, -l - 0.3 * r)] if q else [(r, 0.4 * r), (r * 0.9, -l)], n, m, 1, 70 if q else 40)
    a, b = seg(l1, "sun"), seg(l2, "sun2")
    if q == 0: b.cap(list(range(n, 2 * n)), "sun2"); b.outward()
    return Node(name, [a], p, [Node(name + "-tip", [b], (0, -l1 - 0.15, 0))])
def arm(i, q, g):
    sg = 1 if i == 1 else -1; n = Q3(q, 18, 10, 6); PL = np.array([(0.5, 3.0, 2.0, 0), (-0.5, 4.5, 2.4, 0), (-2.8, 5.3, 2.5, 0), (-4.7, 5.0, 2.2, 0), (-5.2, 4.0, 1.4, 0)]); palm = [skin(PL if q else PL[[0, 2, 4]], n, "sun", 3.2, None, 0, ("sun", "sun"))]
    palm.append(lathe([(1.95, 0), (1.85, 0.12), (0, 0.16)], Q3(q, 18, 10, 6), "moss3", 1, 40).tf(rot("x", -90)).tf(None, (0, -2.75, -1.18)))                                # the palm is a place to stand: green
    if q == 2: walk(f"palm-{i}", "giant-body", f"hand-{i}", [(-1.32, -4.05, -1.3), (1.32, -4.05, -1.3), (1.32, -1.45, -1.3), (-1.32, -1.45, -1.3)], "his open hand (it moves: the dreaming hand)")
    F = [finger(f"{g}-finger-{i}{k + 1}", (x, -5.0 + 0.1 * abs(k - 1), 0), l, l * 0.92, 0.80, q) for k, (x, l) in enumerate(((1.65, 2.1), (0, 2.4), (-1.65, 2.1)))] + [finger(f"{g}-thumb-{i}", (-sg * 2.4, -1.5, -0.2), 1.9, 1.7, 0.85, q)]
    fr = [(0.8, 2.6, 2.6, 0), (-1.0, 3.6, 3.6, 0), (-5.0, 4.8, 4.7, 0), (-7.2, 5.3, 5.1, 0), (-7.9, 4.7, 4.5, 0)]; fr = smooth(fr, 2) if q == 2 else np.array(fr) if q else np.array([fr[1], fr[3], fr[4]])
    fore = [skin(fr, n, lambda y: "sun" if y > -6.2 else "sun2", 2.3, None, 0, ("sun", "plum2")), ball(1.75, Q3(q, 12, 8, 5), "plum2", (1, 1, 1), (0, 0.2, 0), Q3(q, 6, 4, 3))]
    return Node(f"{g}-arm-{i}", [ball(2.9, n, "sun", (1, 1, 1), (0, 0, 0), Q3(q, 8, 5, 3)), concertina(1.6, 8.0, Q3(q, 6, 4, 1), Q3(q, 12, 8, 5))], (sg * 8.2, 14.4, 0.2), [Node(f"{g}-fore-{i}", fore, (0, -8.0, 0), [Node(f"{g}-hand-{i}", palm, (0, -8.6, 0), F)])])
def shelf(w, d, h, y, z0, m, r, q): return (rbox(w, h, d, r, m) if q else slab(w, h, d, m)).tf(None, (0, y - h / 2 if q else y - h, z0 - d / 2))
def body(q, g):
    n = Q3(q, 32, 16, 10); B = rows_of(CHEST, q)[1 if q == 2 else 0:]; F0 = -5.55; out = [skin(B, n, "sun", 2.6, None, 0, (None, "sun2"))]
    if q == 2: out += [belt_(y0, y1, n) for y0, y1 in ((1.0, 1.8), (15.6, 16.2))]
    bib = Part(50); X = np.linspace(-4.7, 4.7, Q3(q, 9, 5, 3)); Yb = (5.0, 9.0, 13.0) if q else (5.0, 13.0); fz = lambda x, y, o: spot(at(CHEST, y), math.degrees(math.atan2(-1, 0)) + math.degrees(math.asin(max(-1, min(1, x / (at(CHEST, y)[1] / 2 + o))))) * 1.0, 2.6, o)
    def zf(x, y, o): r = at(CHEST, y); a, b = r[1] / 2 + o, r[2] / 2 + o; return r[3] - b * max(0.0, 1 - abs(x / a) ** 2.6) ** (1 / 2.6)
    G = [bib.add([(x, y, zf(x, y, 0.3)) for x in X]) for y in Yb]
    for a, b in zip(G, G[1:]): bib.strip(a, b, "moss", False)
    turned(bib); e = Part(20)
    for sg in (1, -1): p = e.add([(sg * 4.7, y, zf(4.7, y, 0.3)) for y in Yb]); r = e.add([(sg * 4.7, y, zf(4.7, y, -0.15)) for y in Yb], 0.7); e.strip(p, r, "moss", False)
    look_side(e); out += [bib, e]
    for sg in (1, -1): out += seam([(sg * 4.2, y, zf(4.2, y, 0.33)) for y in (6.9, 9.5, 12.4)], [(sg * 0.3, 0, -1)] * 3, q)
    # the pocket: a balcony. Its top is closed: one stands on it
    z = zf(0, 8.4, 0.2); out.append(shelf(8.2, 1.75, 2.8, 9.3, z + 0.3, "moss3", 0.3, q)); out += seam([(x, 8.75, z - 1.462) for x in np.linspace(-3.7, 3.7, 5)], [(0, 0, -1)] * 5, q)
    if q:                                                                                                        # two patches: he mends his things himself
        def patch_(cx, cy, w, h, deg, f, m, st):
            M = rot("z", deg)[:2, :2]; pt = lambda x, y, o: (lambda p: (cx + p[0], cy + p[1], f(cx + p[0], cy + p[1]) - o))(M @ np.array([x, y])); s = Part(40); X_ = np.linspace(-w / 2, w / 2, 4); G_ = [s.add([pt(x, y, 0.05) for x in X_]) for y in (-h / 2, h / 2)]; s.strip(G_[0], G_[1], m, False); out.append(look(s, (0, 0, -1)))
            if q == 2:
                t = Part(20); E_ = [(x, sy * h / 2, 0, 1) for sy in (1, -1) for x in np.linspace(-w / 2 + 0.25, w / 2 - 0.25, 5)] + [(sx * w / 2, y, 1, 0) for sx in (1, -1) for y in np.linspace(-h / 2 + 0.25, h / 2 - 0.25, 3)]
                for x, y, a, b in E_: I = t.add([pt(x - (0.05 if b else 0.17), y - (0.17 if b else 0.05), 0.075), pt(x + (0.05 if b else 0.17), y - (0.17 if b else 0.05), 0.075), pt(x + (0.05 if b else 0.17), y + (0.17 if b else 0.05), 0.075), pt(x - (0.05 if b else 0.17), y + (0.17 if b else 0.05), 0.075)]); t.face(I, st)
                out.append(look(t, (0, 0, -1)))
        patch_(-1.9, 7.75, 2.3, 1.5, 9, lambda x, y: z - 1.45, "sun", "cream"); patch_(1.7, 11.1, 2.6, 1.9, -8, lambda x, y: zf(x, y, 0.30), "moss3", "cream")
    zb = zf(0, 13.0, 0.2); out.append(shelf(5.9, 1.35, 0.7, 13.2, zb + 0.35, "moss3", 0.22, q))                                                            # the upper hem of the apron: a ledge
    if q == 2: walk("pocket", "giant-body", "torso", [(-3.75, 9.3, z - 1.3), (3.75, 9.3, z - 1.3), (3.75, 9.3, z - 0.05), (-3.75, 9.3, z - 0.05)], "the pocket, a balcony"); walk("hem", "giant-body", "torso", [(-2.65, 13.2, zb - 0.9), (2.65, 13.2, zb - 0.9), (2.65, 13.2, zb - 0.05), (-2.65, 13.2, zb - 0.05)], "upper hem of the apron")
    for sg in (1, -1):                                                                                                                                   # straps: over the shoulder, the way to the hat. Three columns follow the chest
        x = sg * 4.15; w = 1.3; YF = (13.0, 14.6, 15.9, 16.8) if q else (13.0, 16.4); YB = (16.8, 14.0, 8.0, 3.0, 0.6) if q else (16.4, 0.6); XC = (-w, 0, w) if q else (-w, w); s = Part(40); R = []
        for y in YF: R.append(s.add([(x + d, y, zf(x + d, y, 0.28)) for d in XC]))
        for z_ in (-3.15, 0, 3.15) if q else (-3.0, 3.0): R.append(s.add([(x + d, 17.8, z_) for d in XC]))
        for y in YB: R.append(s.add([(x + d, y, 2 * at(CHEST, y)[3] - zf(x + d, y, 0.28)) for d in XC]))
        for r0, r1 in zip(R, R[1:]): s.strip(r0, r1, "moss3", False)
        c = np.array([0, 9.0, 0])
        if q:
            for j in (0, 2):
                P_ = [s.V[r[j]] for r in R]; p = s.add(P_); r = s.add([v - np.array([0, 0.4, 0]) if v[1] > 17.5 else np.array([v[0], v[1], v[2] - 0.5 * np.sign(v[2])]) for v in P_], 0.7); s.strip(p, r, "moss3", False)
        for k, (I, m, t) in enumerate(s.F):
            V_ = np.array([s.V[v] for v in I]); n_ = newell(V_); side = abs(n_[0]) > 0.9 * np.linalg.norm(n_) and np.ptp(V_[:, 0]) < 0.02; good = n_[0] * (V_[:, 0].mean() - x) > 0 if side else np.dot(n_, V_.mean(0) - np.array([x, min(V_[:, 1].mean(), 12.0), 0])) > 0; s.F[k] = (I, m, t) if good else (I[::-1], m, t)
        out.append(s); out += seam([(x + sg * 0.95, 17.808, z_) for z_ in (-2.9, 0, 2.9)], [(0, 1, 0)] * 3, q)
        if q == 2: walk(f"shoulder-{1 if sg > 0 else 2}", "giant-body", "torso", [(min(sg * 3.75, sg * 5.4), 17.8, -3.0), (max(sg * 3.75, sg * 5.4), 17.8, -3.0), (max(sg * 3.75, sg * 5.4), 17.8, 3.0), (min(sg * 3.75, sg * 5.4), 17.8, 3.0)], "strap on the shoulder")
    col = lathe([(2.85, -0.3), (2.8, 0.35), (2.5, 0.55), (0, 0.5)] if q else [(2.8, 0.4), (0, 0.5)], Q3(q, 18, 10, 6), "sun2", 1, 40).tf(None, (0, 17.6, 0)); hz = zf(0, 14.9, 0.42)
    heart = Node(f"{g}-heart", [lathe([(1.35, -0.6), (1.35, 0.1), (1.15, 0.24), (1.02, 0.08)] if q == 2 else [(1.35, -0.6), (1.35, 0.15), (1.02, 0.08)], Q3(q, 18, 10, 6), "sun2", 1, 30).tf(rot("x", -90)), lathe([(1.06, 0.05), (0.75, 0.3), (0, 0.42)] if q == 2 else [(1.06, 0.05), (0, 0.4)], Q3(q, 18, 10, 6), "lit", 1, 70).tf(rot("x", -90))], (0, 14.95, hz))
    btn = []
    for i, sg in ((1, 1), (2, -1)):
        k = Q3(q, 20, 12, 6); P = knob(1.15, 0.6, k, ["sun2", "sun2", "use", "sun2", "sun2"]) if q else lathe([(1.15, 0), (1.05, 0.55), (0, 0.55)], k, ["sun2", "use"], 1, 40); a = rot("x", -90); P.tf(a); hol = [up(lathe([(0.14, 0.47), (0, 0.47)], 6, "soot")).tf(a).tf(None, (x, y, 0)) for x in (0.24, -0.24) for y in (0.24, -0.24)] if q == 2 else []
        btn.append(Node(f"{g}-button-{i}", [P] + hol, (sg * 4.2, 12.6, zf(4.2, 12.6, 0.30))))
    bl = rows_of(BELLY, q) if q else BELLY[[0, 4, 8, 12]]; bm = (0, -1.0, -3.0); mv = lambda P: [p.tf(None, tuple(-v for v in bm)) for p in P]; r = at(BELLY, 6.7); deck = lambda y: "moss3" if y > 5.75 else "moss"
    bp = [skin(bl, Q3(q, 30, 16, 10), deck, 2.6, None, 0, ("moss2", "moss3"))]
    if q: bp += seam([spot(at(BELLY, 5.7), a, 2.6, 0.05) for a in np.linspace(186, 354, 12)], [(C(rad(a)), 0.6, S(rad(a))) for a in np.linspace(186, 354, 12)], q); Yb = np.linspace(5.4, -0.6, 7); bp += [s for x in (258, 282) for s in seam([spot(at(BELLY, y), x, 2.6, 0.05) for y in Yb], [(0, 0, -1)] * 7, q)]
    if q == 2: walk("belly", "giant-body", "belly", [(-3.7, 7.7, -5.4), (3.7, 7.7, -5.4), (3.7, 7.7, -2.75), (-3.7, 7.7, -2.75)], "top of the belly: a lift when he breathes deep")
    belly = Node(f"{g}-belly", mv(bp), bm); return Node(g, [], (0, 0, 0), [Node(f"{g}-torso", out + [col], (0, 0, 0), [heart] + btn), belly, arm(1, q, g), arm(2, q, g)])
def belt_(y0, y1, n): return skin(np.array([at(CHEST, y) for y in (y0, y0 + 0.1, y1 - 0.1, y1)]), n, "sun2", 2.6, None, 0.14, soft=30)
def look_side(e):
    for k, (I, m, t) in enumerate(e.F):
        P = np.array([e.V[v] for v in I]); e.F[k] = (I, m, t) if newell(P)[0] * np.sign(P[:, 0].mean()) > 0 else (I[::-1], m, t)
    return e

# ---------- 3. head: big warm eyes with lids and brows, round cheeks, a small smile that opens, the lamp shade
EX, EY, EZ, ER = 2.55, 5.1, -5.45, 1.62                                                                             # his eyes: two round glass lamps
def facing(P, n, m, s=60): return lathe(P, n, m, 1, s).tf(rot("x", -90))                                           # a round thing that looks to -z: (radius, how far it stands out)
def eye(i, q, g):
    """a lamp: the glass (two tones of light) with a dark middle, it turns to what he looks at; over it a brass lid, under it a small one. giant.js makes the light brighter and darker. The ring round it belongs to the head"""
    sg = 1 if i == 1 else -1; r = ER; n = Q3(q, 22, 12, 8); cap = lambda a0, a1, k, rr: [(rr * S(rad(a)), rr * C(rad(a))) for a in np.linspace(a0, a1, k)]
    ball_ = [facing(cap(88, 52, Q3(q, 5, 3, 3), r), n, "iris", 80), facing(cap(52, 24, Q3(q, 3, 2, 2), r), n, "lit", 80), facing(cap(24, 0, Q3(q, 4, 3, 2), r + 0.03), n, "soot", 80)]
    if q: ball_.append(facing([(0.24, 0), (0, 0.03)], Q3(q, 9, 6, 5), "glow").tf(None, (0, 0, -r - 0.045)).tf(rot("x", 14)).tf(rot("y", 13)))
    def lid(a0, a1, w):
        s = Part(80); R = r * Q3(q, 1.10, 1.14, 1.2); k = Q3(q, 5, 3, 3 if w > 0 else 1); B = np.linspace(-88, 88, Q3(q, 13, 7, 6));      # (fewer pieces and the pupil comes through the closed lid)
        I = [s.add([(R * S(rad(b)), R * C(rad(b)) * S(rad(a)), -R * C(rad(b)) * C(rad(a))) for b in B]) for a in np.linspace(a0, a1, k + 1)]
        for a, b in zip(I, I[1:]): s.strip(a, b, "sun", False)
        for j, (J, m, t) in enumerate(s.F):
            P = np.array([s.V[v] for v in J]); s.F[j] = (J, m, t) if np.dot(newell(P), P.mean(0)) > 0 else (J[::-1], m, t)
        if q:                                                                                                    # its edge is a thick brass lip
            e = Part(30); F_ = [s.V[v] for v in (I[0] if w > 0 else I[-1])]; p = e.add(F_); o = e.add([v * 1.055 for v in F_]); h = e.add([v * 0.95 for v in F_], 0.75); u = np.array([0, 0.24 * w, 0]); d = e.add([v * 1.055 + u for v in F_]); e.strip(d, o, "sun2", False); e.strip(o, h, "sun2", False)
            for j, (J, m, t) in enumerate(e.F):
                P = np.array([e.V[v] for v in J]); N_ = newell(P); want = np.array([0, -w, 0]) if j >= len(B) - 1 else P.mean(0); e.F[j] = (J, m, t) if np.dot(N_, want) > 0 else (J[::-1], m, t)
            return [s, e]
        return [s]
    return Node(f"{g}-eye-{i}", ball_, (sg * EX, EY, EZ), []), Node(f"{g}-lid-{i}", lid(-4, 112, 1), (sg * EX, EY, EZ)), Node(f"{g}-under-{i}", lid(-92, -42, -1), (sg * EX, EY, EZ))
def lamp_ring(q, sg): return facing([(2.24, 3.6), (2.24, 6.05), (2.1, 6.32), (1.94, 6.32), (1.84, 5.4)] if q == 2 else [(2.24, 3.8), (2.2, 6.22), (1.92, 6.22), (1.86, 5.4)] if q else [(2.2, 3.8), (2.1, 6.2), (1.7, 6.2)], Q3(q, 24, 12, 8), "sun2", 35).tf(None, (sg * EX, EY, 0))
def fz(x, y): r = at(HEAD, y); return r[3] - r[2] / 2 * max(0.0, 1 - abs(x / (r[1] / 2)) ** 2.8) ** (1 / 2.8)
def gap(L, w=0.075, off=0.02):
    """a gap between two plates of his head: a dark line on the skin. L = [(angle, height), ...]"""
    s = Part(40); P = np.array([spot(at(HEAD, y), a, 2.8, off) for a, y in L]); T_ = np.gradient(P, axis=0); A = []; B = []; N_ = []
    for (a, y), p, t in zip(L, P, T_): m = spot(at(HEAD, y), a, 2.8, 0); n = np.cross(spot(at(HEAD, min(y + 0.1, 8.9)), a, 2.8) - m, spot(at(HEAD, y), a - 2, 2.8) - m); n = n / np.linalg.norm(n); n = n if np.dot(n, m - np.array([0, 4.3, -0.4])) > 0 else -n; x = np.cross(t, n); x = x / np.linalg.norm(x) * w; A.append(p - x); B.append(p + x); N_.append(n)
    a, b = s.add(A), s.add(B); s.strip(a, b, "plum2", False); s.F = [(I, m, t) if np.dot(newell(np.array([s.V[v] for v in I])), N_[min(k, len(N_) - 1)]) > 0 else (I[::-1], m, t) for k, (I, m, t) in enumerate(s.F)]; return s
def rivet(a, y, r=0.3):
    m = spot(at(HEAD, y), a, 2.8, -0.02); d = m - np.array([0, 4.3, -0.4]); d[1] *= 0.35; d = d / np.linalg.norm(d); return lathe([(r, 0), (r * 0.8, r * 0.42), (0, r * 0.62)], 7, "sun2", 1, 60).tf(rot("x", math.degrees(math.asin(-d[1])) + 90)).tf(rot("y", math.degrees(math.atan2(d[0], d[2])))).tf(None, m)
def mouth(q, g):
    """two nodes. Smile: one curved line of warm light in a dark groove. Mouth: the same smile, open while he snores or laughs (it grows from 0.3 to 1 in height)"""
    yc, w, d = 2.3, 1.85, 1.25; k = Q3(q, 13, 7, 5); X = np.linspace(-w, w, k); zz = lambda x: min(fz(x, y) for y in (1.3, 1.8, 2.2)); Z = [zz(x) - 0.05 for x in X]; low = lambda x, h: -h * (1 - (x / w) ** 2) ** 0.8
    def band(a, b, m, dz): s = Part(40); p = s.add([(x, a(x), z - dz) for x, z in zip(X, Z)]); r = s.add([(x, b(x), z - dz) for x, z in zip(X, Z)]); s.strip(p, r, m, False); return look(s, (0, 0, -1))
    if q: line = [tube([(x, low(x, 0.62), z - 0.03) for x, z in zip(X, Z)], 0.13, Q3(q, 6, 4, 3), "lit", ("lit", "lit")), band(lambda x: low(x, 0.62) + 0.27, lambda x: low(x, 0.62) - 0.27, "soot", 0)]
    else: line = [band(lambda x: low(x, 0.62) + 0.13, lambda x: low(x, 0.62) - 0.13, "lit", 0.02)]
    out = [band(lambda x: 0.10, lambda x: low(x, d) - 0.10, "soot", 0)]
    if q: up_ = [(x, 0.0, z - 0.04) for x, z in zip(X, Z)]; dn = [(x, low(x, d), z - 0.04) for x, z in zip(X, Z)]; out.append(tube(dn + up_[-2:0:-1], 0.12, Q3(q, 6, 4, 3), "lit", closed=True, up=(0, 0, 1)))
    else: out.append(band(lambda x: low(x, d) + 0.24, lambda x: low(x, d), "lit", 0.03))
    return Node(f"{g}-smile", line, (0, yc, 0)), Node(f"{g}-mouth", out, (0, yc, 0))
def head(q, g):
    n = Q3(q, 30, 16, 10); H1 = HEAD if q == 2 else HEAD[::2] if q else HEAD[[0, 4, 8, 12]]; s = skin(H1, n, "sun", 2.8, None, 0, ("sun", "sun")); P = [s]
    for k, (I, m, t) in enumerate(s.F):                                                                            # the plate of his face is a little lighter than the rest
        c = np.array([s.V[v] for v in I]).mean(0); s.F[k] = (I, "face" if len(I) <= 4 and c[2] < -0.4 and abs(math.degrees(math.atan2(pw(c[0] / 6.6, 1 / 1.4 * 2), pw(-(c[2] + 0.4) / 5.5, 1 / 1.4 * 2)))) < 60 else m, t)
    P += [knob(1.45, 0.95, Q3(q, 16, 10, 6), ["sun2", "sun2", "sun2", "plum2", "plum2"]).tf(rot("z", -90 * sg)).tf(None, (sg * 6.3, 4.0, 0.2)) for sg in (1, -1)] if q else []
    P += [lamp_ring(q, sg) for sg in (1, -1)]
    if q:                                                                                                          # plates, gaps, rivets
        Y = np.linspace(1.2, 7.4, Q3(q, 8, 4, 2)); P += [gap([(270 + sg * 60, y) for y in Y]) for sg in (1, -1)] + [gap([(a, 1.2) for a in np.linspace(210, 330, Q3(q, 13, 7, 2))]), gap([(a, 4.0) for a in np.linspace(-30, 210, Q3(q, 21, 11, 2))])]
        P += [rivet(270 + sg * a, y) for sg in (1, -1) for a, y in (((26, 1.62), (51, 4.35), (51, 5.7), (47, 7.1), (70, 5.4), (70, 2.4)) if q == 2 else ((26, 1.62), (51, 4.35)))]
    for sg in (1, -1):                                                                                             # cheeks: two round plates of enamel in a thin ring
        P.append(facing([(1.12, -0.5), (1.12, 0.12), (0.98, 0.2), (0.88, 0.14), (0, 0.24)] if q == 2 else [(1.12, -0.5), (1.05, 0.14), (0, 0.24)] if q else [(1.1, 0.0), (0, 0.2)], Q3(q, 18, 10, 6), ["sun2", "sun2", "sun2", "blush"] if q == 2 else ["sun2", "blush"] if q else "blush", 40).tf(rot("y", -sg * 34)).tf(None, (sg * 4.6, 2.4, fz(4.6, 2.4) - 0.02)))
    P.append(concertina(2.25, 3.6, Q3(q, 3, 2, 1), Q3(q, 16, 10, 6)).tf(None, (0, 0.9, -0.2)))
    bolt = [facing([(0.56, -0.3), (0.56, 0.3), (0.42, 0.46), (0, 0.5)] if q else [(0.56, 0), (0, 0.45)], Q3(q, 12, 8, 5), "sun2", 40)] + ([rbox(0.70, 0.13, 0.06, 0.02, "plum2").tf(None, (0, -0.065, -0.50)).tf(rot("z", 24))] if q == 2 else [])      # a bolt with a slot in the middle of his face
    K_ = [Node(f"{g}-nose", bolt, (0, 3.3, fz(0, 3.3)))]
    for i in (1, 2): K_ += list(eye(i, q, g))
    K_ += list(mouth(q, g))
    # the shade: enamel outside, cream inside, a flat brim to walk on
    k = Q3(q, 36, 20, 12); prof = [(9.9, -1.55), (7.85, -1.5), (7.2, -0.7), (6.4, 0.9), (4.9, 2.4), (3.2, 3.5), (2.3, 4.6)] if q == 2 else [(9.9, -1.55), (7.85, -1.5), (6.4, 0.9), (4.6, 2.6), (2.3, 4.6)] if q else [(9.9, -1.55), (7.6, -1.4), (4.6, 2.6), (2.3, 4.6)]
    shade = lathe(prof, k, ["moss3"] + ["enamel"] * (len(prof) - 2), 1, 45); inn = lathe([(4.2, 2.0), (6.9, -1.35), (7.9, -1.76), (9.7, -1.85)] if q else [(4.2, 2.0), (7.4, -1.7), (9.7, -1.85)], k, "cream", [0.8, 0.88, 0.95, 1] if q else [0.8, 0.9, 1], 60); turned(inn, -1); lidc = lathe([(4.2, 2.0), (0, 2.1)], k, "cream", 0.8); lidc.F = [(I[::-1] if newell(np.array([lidc.V[v] for v in I]))[1] > 0 else I, m, t) for I, m, t in lidc.F]
    edge = lathe([(9.7, -1.85), (10.1, -1.82), (10.25, -1.6), (10.1, -1.42), (9.9, -1.55)] if q == 2 else [(9.7, -1.85), (10.2, -1.65), (9.9, -1.55)], k, "cream", 1, 50); neck = lathe([(2.35, 4.4), (2.55, 4.6), (2.55, 5.9), (2.2, 6.2), (1.3, 6.2), (1.1, 7.0), (0, 7.2)] if q == 2 else [(2.5, 4.4), (2.5, 6.0), (1.2, 6.2), (0, 7.2)] if q else [(2.5, 4.4), (0, 6.6)], Q3(q, 16, 10, 6), "sun2", 1, 30)
    HP = [shade, inn, lidc, edge, neck]
    if q: A = np.linspace(0, 360, 25); HP += seam([(9.45 * C(rad(a)), -1.5, 9.45 * S(rad(a))) for a in A], [(0, 1, 0)] * 25, q, 0.11, 1.0, 0.7)
    if q: HP.append(lathe([(0.55, -0.2), (0.55, 0.35), (0.3, 0.45), (0, 0.45)], 10, "sun2", 1, 30).tf(None, (0, -1.6, -10.05)) if q == 2 else rbox(1, 0.6, 1, 0.1, "sun2").tf(None, (0, -1.5, -10.05)))                                                                  # here hangs the cord
    if q == 2:
        for j in range(8):
            a0, a1 = rad(270 + 45 * j - 22.5), rad(270 + 45 * j + 22.5); r0, r1 = 8.0 / C(rad(22.5)), 10.0; walk(f"brim-{j + 1}", "giant-head", "hat", [(r1 * C(a0), -1.52, r1 * S(a0)), (r1 * C(a1), -1.52, r1 * S(a1)), (r0 * C(a1), -1.52, r0 * S(a1)), (r0 * C(a0), -1.52, r0 * S(a0))], "brim of the lamp shade, part of a ring" + (" (here hangs the cord)" if j == 0 else ""))
    shine = lathe([(0, 1.7), (3.9, 1.6), (6.7, -1.45), (7.7, -1.88)], k, "lit", 1, 60); turned(shine, -1); K_.append(Node(f"{g}-hat", HP, (0, 7.4, 0.3), [Node(f"{g}-shine", [shine])]))
    return Node(g, P, (0, 0, 0), K_)
SEAT = {"giant-body": (0, 0, 0), "giant-head": (0, 19.5, 0.1)}                                                                                              # where a thing sits: on the hips
def scaled(n):
    k = un(n.name[:10])
    for q in n.all():
        q.at = tuple(np.array(q.at, float) * k)
        for p in q.parts: p.tf(k=k)
    return n
def three(name, f): return [scaled(f(2, name)), scaled(f(1, name + "-far")), scaled(f(0, name + "-low"))]
# the cord hangs here, the scarf of light is behind the shade
spot_("cord", "giant-head", "hat", (0, -1.75, -10.05), "here hangs the cord of the lamp"); spot_("dream", "giant-head", None, (7.5, 9.0, -1.0), "here his dream comes out")
def giant(): return three("giant-legs", legs) + three("giant-body", body) + three("giant-head", head)
