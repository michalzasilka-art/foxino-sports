"""The banks of the last stretch (u 482 .. 566): race arches, feather flags, pennant lines, strings over the river, and where the people stand (Blender H's crowd kit).
Places come from ground.json, so everything stands ON Michal's sand and grass. r = metres to his right."""
from aq_lib import *

U0, U1 = 483, 603                                                  # (past the finish into the first bend of the next lap: u 568 = u 0)
W = json.load(open(os.path.join(HERE, 'shore.json')))
BLOCK = {}
for _u, _r in W['block']:
    BLOCK.setdefault(_u, set()).add(_r)
N_ = len(W['L'])


def taken(u, r, wide=0.45, along=0):
    """does a palm, a bush or a rock stand there?"""
    return any(abs(q - r) < wide for d in range(-along, along + 1) for q in BLOCK.get((round(u) + d) % N_, ()))


def ground(u, r):
    """height and kind (1 water, 2 sand, 3 grass, 0 nothing) of the bank there"""
    row = GROUND[int(round(u)) % len(GROUND)]
    q = (r + 15) / .5
    i = int(clamp(math.floor(q), 0, 59))
    a, b = row[i], row[i + 1]
    if a[1] in (0, 4) or b[1] in (0, 4) or abs(a[0] - b[0]) > 0.6:
        return (a[0], a[1]) if a[1] not in (0, 4) else (b[0], b[1])
    return lerp(a[0], b[0], q - i), a[1] if q - i < .5 else b[1]


def shore(u, s):
    """how far out the water ends on side s (1 = right)"""
    L = W['L' if s < 0 else 'R']
    i = int(math.floor(u))
    return lerp(L[i % N_], L[(i + 1) % N_], u - i)


def clear(want, foot, wide=1.0, along=3, reach=12):
    """the nearest place along the river where both feet stand free"""
    for d in sorted(range(-reach, reach + 1), key=abs):
        if all(not taken(want + d, s * foot, wide, along) and ground(want + d, s * foot)[1] in (2, 3) for s in (-1, 1)):
            return want + d
    print('NO FREE PLACE', want)
    return want


ARCH, CROSS = [clear(u, 9.3) for u in (494, 527)], [507, 556, 572, 594]      # (places without a palm: aq_where.py Cross u=505-597)
print('ARCH', ARCH, 'CROSS', CROSS)

def arch():
    """an inflated arch over the river: coral and white, a gold star on top. Feet at x +-9.3"""
    n = (40, 22, 12)[Q.l]
    W, H, R = 9.3, 7.7, 0.55
    P = []
    for i in range(n + 1):
        a = math.pi * i / n
        c, s = math.cos(a), math.sin(a)
        P.append(V3((W * math.copysign(abs(c) ** 0.72, c), 0, H * s ** 0.72 if s > 0 else 0)))
    # even steps
    L = [0]
    for p, q in zip(P, P[1:]):
        L.append(L[-1] + (q - p).length)
    E, j = [], 0
    for i in range(n + 1):
        d = L[-1] * i / n
        while j < n - 1 and L[j + 1] < d:
            j += 1
        E.append(P[j].lerp(P[j + 1], (d - L[j]) / max(1e-6, L[j + 1] - L[j])))
    bands = 11
    sides = (12, 8, 6)[Q.l]
    g = Geo()
    # one band after another, so the colours have clean edges; a small waist where they meet
    m = [max(1, round(n / bands))] * bands
    k = n // bands
    pts = lambda t: E[int(min(n - 1, t * n))].lerp(E[int(min(n - 1, t * n)) + 1], t * n - int(min(n - 1, t * n)))
    seg = (4, 2, 1)[Q.l]
    for b in range(bands):
        ts = [lerp(b / bands, (b + 1) / bands, i / seg) for i in range(seg + 1)]
        path = [pts(t) for t in ts]
        rad = [R * (1 - 0.13 * (abs(2 * i / seg - 1) ** 4 if Q.l < 2 else 0)) for i in range(seg + 1)]
        T0 = [(pts(min(1, t + 1e-3)) - pts(max(0, t - 1e-3))).normalized() for t in ts]
        rows_ = []
        for p, r, t in zip(path, rad, T0):
            y = V3((0, 1, 0))
            w = t.cross(y).normalized()
            row = []
            for q in range(sides):
                a = math.tau * q / sides
                d = y * math.cos(a) + w * math.sin(a)
                e = path.index(p) / seg
                nn = d + t * (0.45 * (2 * e - 1) ** 3 if Q.l < 2 else 0)
                row.append(g.v(p + d * r, nn))
            rows_.append(row)
        for A_, B_ in zip(rows_, rows_[1:]):
            g.strip(A_, B_)
        for i in range(len(g.V)):
            if g.M[i] is None:
                ramp = 'coral2' if b % 2 == 0 else 'creamr'
                g.M[i] = (ramp, 0, 1, 0.5, 1, None, lambda p, nrm, h, d, ramp=ramp: (ramp, clamp(0.45 + 0.35 * nrm.z), d))
    # feet: round pads on the bank
    for s in (-1, 1):
        f = lathe([(1.02, -1.3), (1.05, 0.0), (0.92, 0.20), (0.60, 0.30), (0.0, 0.31)] if Q.l < 2 else [(1.0, -1.3), (1.0, 0.1), (0.0, 0.25)], (14, 9, 6)[Q.l])
        g.add(f.look('navy', ao=0.6).move(loc=(s * W, 0, 0)))
    if Q.l < 2:
        star = [(0.95 * (1 if i % 2 == 0 else 0.5) * math.cos(math.pi / 2 + i * math.pi / 5), 0.95 * (1 if i % 2 == 0 else 0.5) * math.sin(math.pi / 2 + i * math.pi / 5)) for i in range(10)]
        st = extrude(round_outline(star, 0.10, 2 if Q.l == 0 else 0) if Q.l == 0 else round_outline(star, 0.0), 0.34, 0.07 if Q.l == 0 else 0.02, back=True)
        g.add(st.look('gold2', ao=0.3, mat='M_ToyShiny').move(loc=(0, -0.17, H + 0.45 + 0.30)))
    return turned(g)


FLAGS = ('coral2', 'turq', 'gold2', 'violet')


def feather(ramp):
    """a beach flag: a bent pole and a sail-shaped cloth, 4.3 m"""
    def f():
        g = Geo()
        n = (9, 6, 4)[Q.l]
        pole = lambda t: V3((0.95 * sstep(0.45, 1.05, t) ** 1.4 * (t > 0.45), 0, 4.3 * (t if t < 0.7 else 0.7 + 0.3 * math.sin((t - 0.7) / 0.3 * math.pi / 2) * 0.93)))
        P = [pole(i / n) for i in range(n + 1)]
        g.add(tube(P, [lerp(0.05, 0.022, i / n) for i in range(n + 1)], (6, 4, 3)[Q.l]).look('creamr', ao=0.2, h=0.6))
        g.add(lathe([(0.20, -0.1), (0.20, 0.10), (0.10, 0.17), (0.0, 0.18)], (10, 6, 5)[Q.l]).look('navy', ao=0.5))
        # the cloth: from the pole to a round free edge
        m, w = (10, 6, 3)[Q.l], (3, 2, 1)[Q.l]
        rows_ = []
        # a cream stripe with clean edges: two rows of points on each edge, one in either colour
        ks = [(i / m, False) for i in range(m + 1) if not 0.26 < i / m < 0.48]
        ks = [q for q in ks if q[0] < 0.3] + [(0.30, False), (0.30, True), (0.44, True), (0.44, False)] + [q for q in ks if q[0] > 0.4]
        for k, cream in ks:
            t = lerp(0.20, 1.0, k)
            p = pole(t)
            wide = 0.92 * math.sin(math.pi * min(1, k * 0.5 + 0.17)) * (1 - 0.94 * k ** 3.2)
            row = []
            for j in range(w + 1):
                x = p.x + 0.02 + wide * j / w
                y = 0.09 * math.sin(k * 5 + j * 1.1) * j / w
                e = g.v((x, y, p.z - 0.10 * j / w * k), (-0.25 * math.cos(k * 5 + j), -1, 0.05))
                c = T.shade_of(ramp, 0.40 + 0.5 * k + 0.12 * (j / w), 0.0)
                if cream:
                    c = T.shade_of('creamr', 0.62 + 0.2 * (j / w), 0.0)
                g.M[e] = own(c)
                row.append(e)
            rows_.append(row)
        k0 = len(g.mat)
        for i, (A_, B_) in enumerate(zip(rows_, rows_[1:])):
            if ks[i][0] != ks[i + 1][0]:                           # (nothing between the two rows of an edge)
                g.strip(A_, B_, closed=False)
        g.mat[k0:] = ['M_ToyCloth'] * (len(g.mat) - k0)
        return turned(g)
    return f


def pennon(g, p, d, size, ramp, down=V3((0, 0, -1)), wave=0.0):
    """a small three-cornered flag on a line: from p along d"""
    a, b, c = p, p + d * size * 0.82, p + d * size * 0.41 + down * size
    n = d.cross(down).normalized()
    I = [g.v(a, n + V3((0, 0, 0.1))), g.v(b, n + V3((0, 0, 0.1))), g.v(c + n * wave, n)]
    for i, h in zip(I, (0.75, 0.75, 0.35)):
        g.M[i] = own(T.shade_of(ramp, h, 0))
    k = len(g.mat)
    g.tri(*I)
    g.mat[k:] = ['M_ToyCloth'] * (len(g.mat) - k)


def line_of(g, p0, p1, sag, n, size, seed=0, r=0.018):
    """a line with pennants between two points"""
    at = lambda t: V3(p0).lerp(V3(p1), t) + V3((0, 0, -sag * 4 * t * (1 - t)))
    m = (max(6, n), max(4, n // 2), 3)[Q.l]
    g.add(tube([at(i / m) for i in range(m + 1)], r * (1, 1.3, 2)[Q.l], (4, 3, 3)[Q.l], dome=False).look('creamr', ao=0, h=0.7))
    if Q.l == 2:
        n = n // 2
        size *= 1.5
    bent = at
    at = lambda t: bent(math.floor(min(t, 0.9999) * m) / m).lerp(bent((math.floor(min(t, 0.9999) * m) + 1) / m), min(t, 0.9999) * m % 1)      # (on the line as it is drawn)
    for i in range(n):
        t = (i + 0.5) / n
        d = (at(t + 0.02) - at(t - 0.02)).normalized()
        pennon(g, at(t) - d * size * 0.41, d, size, FLAGS[(i + seed) % 4], wave=0.05 * math.sin(i * 2.3))


RAIL = 3.5


def rail():
    """3.5 m of pennant line in front of the people, a post at its beginning (y = along, x 0)"""
    g = Geo()
    L = RAIL
    g.add(lathe([(0.075, -0.4), (0.075, 1.05), (0.0, 1.12)], (7, 5, 4)[Q.l]).look('pole', z0=-0.2, z1=1.2, ao=0.4))
    g.add(lathe([(0.0, 1.06), (0.115, 1.14), (0.115, 1.22), (0.0, 1.30)], (8, 5, 4)[Q.l]).look('coral2', ao=0.2, h=0.6))
    line_of(g, (0, 0.03, 1.06), (0, L - 0.03, 1.06), 0.09, 6, 0.42, 1)
    return turned(g)


def cross():
    """two masts (x +-9.8) and a string of pennants over the river"""
    g = Geo()
    for s in (-1, 1):
        m = tube([V3((s * 9.8, 0, -0.8)), V3((s * 9.85, 0, 3.6)), V3((s * 9.95, 0, 7.6))], [0.13, 0.11, 0.08], (8, 5, 4)[Q.l])
        g.add(m.look('pole', z0=-0.5, z1=8, ao=0.4))
        g.add(blob((s * 9.95, 0, 7.72), 0.19, (2, 1, 1)[Q.l], ramp='gold2'))
        for z in (1.2, 2.0) if Q.l < 2 else ():
            g.add(lathe([(0.135, z), (0.135, z + 0.4)], (8, 5, 4)[Q.l]).look('coral2', ao=0.2, h=0.6).move(loc=(s * (9.8 + 0.05 * z / 3.6), 0, 0)))
    line_of(g, (-9.93, 0, 7.45), (9.93, 0, 7.45), 1.15, 24, 0.72)
    return turned(g)


def flag_places():
    A = {f: [] for f in FLAGS}
    i = 0
    for u in range(U0 + 3, U1 - 2, 8):
        for s in (-1, 1):
            if abs(u - 551.7) < 3:
                continue
            r = shore(u + (2 if s > 0 else 0), s) + 0.75
            h, k = ground(u + (2 if s > 0 else 0), s * r)
            if k not in (2, 3) or taken(u + (2 if s > 0 else 0), s * r, 0.6, 0):
                continue
            A[FLAGS[i % 4]].append(dict(u=u + (2 if s > 0 else 0), r=s * r, y=h - 0.02, turn=0.35 * s + (0 if s < 0 else math.pi)))
            i += 1
    return A


def rail_places():
    L = []
    for s in (-1, 1):
        u = float(U0 + 4)
        while u < U1 - RAIL:
            r0, r1 = shore(u, s) + 1.5, shore(u + RAIL, s) + 1.5
            p, q = K.route2(u, -s * r0), K.route2(u + RAIL, -s * r1)
            y0 = ground(u, s * r0)[0]
            if any(u - 1.4 < a < u + RAIL + 1.4 for a in ARCH) or not 0.05 < y0 < 1.5:      # (an arch stands there)
                u += RAIL
                continue
            yaw = math.pi / 2 - math.atan2(q[1] - p[1], q[0] - p[0])
            here = math.pi / 2 - K.angle(K.old(u)[0])
            L.append(dict(u=u, r=s * r0, y=y0, turn=math.atan2(math.sin(yaw - here), math.cos(yaw - here)), k=round(math.dist(p, q) / RAIL, 4)))
            u += RAIL
    return L


def people():
    """[u, r, y]: three rows on each bank, from the pennant line up the grass"""
    rnd = random.Random(12)
    L = []
    for s in (-1, 1):
        for row in range(3):
            u = U0 + 5.0 + row * 0.3
            while u < U1 - 1:
                r = shore(u, s) + 2.35 + row * 0.92 + rnd.uniform(-0.12, 0.12)
                h, k = ground(u, s * r)
                a, b = ground(u, s * (r - 0.5))[0], ground(u, s * (r + 0.5))[0]
                if k in (2, 3) and h > 0.12 and h < 1.5 and abs(a - b) < 0.75 and not taken(u, s * r) and all(abs(u - a) > 1.7 or abs(r - 9.3) > 1.9 for a in ARCH) and all(abs(u - a) > 0.7 or abs(r - 9.85) > 0.8 for a in CROSS) and rnd.random() > 0.04 and not (26 < (u - N_) and u > N_):
                    L.append([round(u, 2), round(s * r, 2), round(h, 2)])
                u += rnd.uniform(0.86, 1.05)
    return L


bank_y = lambda u: max(0.25, min(ground(u, -9.3)[0], ground(u, 9.3)[0]))
F = flag_places() if GROUND else {f: [] for f in FLAGS}
PIECES = {
    'Arch': (arch, 3, dict(reach=0.4, ground=False), [dict(u=u, y=round(max(ground(u, s * 10.0)[0] for s in (-1, 1)) - 0.05, 2)) for u in ARCH], dict(detail=[26, 60], hide=190)),
    'Cross': (cross, 3, dict(reach=0.3, ground=False), [dict(u=u, y=0.1) for u in CROSS], dict(detail=[22, 50], hide=150)),
    'Rail': (rail, 3, dict(reach=0.2, ground=False), rail_places() if GROUND else [], dict(detail=[16, 34], hide=85)),
}
for f in FLAGS:
    PIECES['Flag_' + f] = (feather(f), 3, dict(reach=0.2, ground=False), F[f], dict(detail=[18, 40], hide=105))
PEOPLE = people() if GROUND else []
