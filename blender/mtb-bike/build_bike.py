# build_bike.py - the low-poly faceted MTB bike for the four Mountain Bike riders (FoxSports, sport=mtb).
# Run in Blender 5.2 (live through the MCP, or headless):
#   blender -b --factory-startup -P build_bike.py -- --points DIR --riders foxino,rob,bear,hare [--blend OUT.blend] [--glb-dir DIR]
# DIR holds old-<rider>.json from points.mjs (contact points + the bike nodes' rest TRS, measured on the current ride files).
# Everything is modelled in glTF bike-local space (mtb_bike's frame before its scale: +Y up, -Z = the bike's front, +X = the
# rider's right / drive side), then each part is moved into its own node's local space, so the node TRS of the ride files stay.
# One material "Bike": white base colour, the colours live in a corner colour attribute "Col" (COLOR_0), flat shading.
import bpy, bmesh, json, math, os, sys
from mathutils import Vector, Matrix, Quaternion

# ---------------------------------------------------------------- colours (sRGB hex; no pure black or white)
HEX = {
    'white': 0xECECEF, 'orange': 0xF28A1E, 'dark': 0x2A2A30, 'tyre': 0x303036, 'rim': 0x8C9099, 'spoke': 0xB8BCC4,
    'silver': 0xC4C8D0, 'grey': 0x7E828C, 'chain': 0x5A5D66, 'purple': 0x7A2FB2, 'black2': 0x3A3A42,
}
FRAME_HEX = {'foxino': 0xECECEF, 'rob': 0xF28A1E, 'bear': 0xF28A1E, 'hare': 0xF28A1E}   # rob/bear/hare: their old Bike palette, cell 0


def lin(h):
    c = [((h >> 16) & 255) / 255, ((h >> 8) & 255) / 255, (h & 255) / 255]
    return tuple((v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4) for v in c) + (1.0,)


# ---------------------------------------------------------------- tiny mesh builder (bike-local glTF coordinates)
class Part:
    def __init__(self):
        self.v, self.f, self.c = [], [], []

    def add(self, verts, faces, col):
        o = len(self.v)
        self.v += [Vector(p) for p in verts]
        for fc in faces:
            self.f.append(tuple(o + i for i in fc))
            self.c.append(col if not callable(col) else col(len(self.f) - 1))
        return o


def frame_of(t, side=None):
    """two unit vectors u, w across direction t; u is the lateral (x) direction when t is not along x."""
    t = Vector(t).normalized()
    ref = Vector((1, 0, 0)) if abs(t.x) < 0.9 else Vector((0, 1, 0))
    u = (ref - t * ref.dot(t)).normalized()
    w = t.cross(u).normalized()
    return u, w


def ring(c, t, rx, ry, n, rot=0.0, u=None, w=None):
    if u is None:
        u, w = frame_of(t)
    return [Vector(c) + u * (rx * math.cos(rot + 2 * math.pi * k / n)) + w * (ry * math.sin(rot + 2 * math.pi * k / n)) for k in range(n)]


def loft(P, rings, col, cap0=True, cap1=True, colf=None):
    """side quads between consecutive rings (+ n-gon caps); colf(i_segment) can colour segments differently."""
    n = len(rings[0]); verts = [p for r in rings for p in r]; faces = []; cols = []
    for s in range(len(rings) - 1):
        for k in range(n):
            a, b = s * n + k, s * n + (k + 1) % n
            faces.append((a, b, b + n, a + n)); cols.append(colf(s) if colf else col)
    if cap0:
        faces.append(tuple(reversed(range(n)))); cols.append(colf(0) if colf else col)
    if cap1:
        L = (len(rings) - 1) * n; faces.append(tuple(L + k for k in range(n))); cols.append(colf(len(rings) - 2) if colf else col)
    o = len(P.v); P.v += verts
    for fc, cc in zip(faces, cols):
        P.f.append(tuple(o + i for i in fc)); P.c.append(cc)


def tube(P, a, b, r, col, n=6, rb=None, ry=None, ryb=None, rot=None, caps=(True, True), u=None, w=None):
    a, b = Vector(a), Vector(b); t = b - a
    if u is None:
        u, w = frame_of(t)
    rot = (math.pi / n) if rot is None else rot
    rb = r if rb is None else rb; ry = r if ry is None else ry; ryb = (ry * rb / r) if ryb is None else ryb
    loft(P, [ring(a, t, r, ry, n, rot, u, w), ring(b, t, rb, ryb, n, rot, u, w)], col, caps[0], caps[1])


def path_tube(P, pts, rs, col, n=6, rot=None, caps=(True, True), squash=1.0, colf=None):
    """a tube through several points (mitred by averaging the directions)."""
    pts = [Vector(p) for p in pts]; rings = []
    rot = (math.pi / n) if rot is None else rot
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        u, w = frame_of(d)
        rings.append(ring(p, d, rs[i], rs[i] * squash, n, rot, u, w))
    loft(P, rings, col, caps[0], caps[1], colf=colf)


def box(P, c, size, col, axes=None):
    """axis-aligned (or given axes) box: size = full extents along the axes."""
    c = Vector(c); X, Y, Z = axes or (Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1)))
    hx, hy, hz = size[0] / 2, size[1] / 2, size[2] / 2
    vs = [c + X * sx * hx + Y * sy * hy + Z * sz * hz for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    faces = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    P.add(vs, faces, col)


def disc_x(P, cx, cy, cz, r_out, thick, n, col, r_in=None, teeth=False):
    """a solid disc around the x axis (star outline when teeth)."""
    pts = []
    for k in range(n):
        ang = 2 * math.pi * k / n
        rr = r_out if (not teeth or k % 2 == 0) else r_in
        pts.append((math.cos(ang) * rr, math.sin(ang) * rr))
    vs = [(cx - thick / 2, cy + y, cz + z) for (y, z) in pts] + [(cx + thick / 2, cy + y, cz + z) for (y, z) in pts]
    faces = [tuple(range(n)), tuple(reversed(range(n, 2 * n)))]
    faces += [(k, n + k, n + (k + 1) % n, (k + 1) % n) for k in range(n)]
    P.add(vs, faces, col)


# ---------------------------------------------------------------- the bike
def build(points, nodes, rider):
    C = {k: lin(v) for k, v in HEX.items()}
    FR = lin(FRAME_HEX[rider]); DK = C['dark']
    pt = points
    N = {k: (Vector(v['t']), Quaternion((v['r'][3], v['r'][0], v['r'][1], v['r'][2])), Vector(v['s'])) for k, v in nodes.items()}
    BB = N['crank'][0]
    H0 = N['fork_bars'][0]
    FA = H0 + N['wheel_front'][0]
    RA = N['wheel_rear'][0]
    A = (H0 - FA).normalized()                         # head-tube / steering axis (the front axle lies on it)
    ST = Vector(pt['saddleTop']); ST.x = 0.0
    SD = (ST - BB).normalized()                        # seat-tube direction
    parts = {k: Part() for k in ('frame', 'fork_bars', 'wheel_front', 'wheel_rear', 'crank', 'pedal_L', 'pedal_R', 'pegs')}
    F = parts['frame']

    # ---- frame: head tube, top tube (kinked), down tube, seat tube, rear end, shock
    ht0, ht1 = H0 - A * 0.045, H0 + A * 0.045
    tube(F, ht0, ht1, 0.024, FR, n=8)
    tt0 = H0 + A * 0.022; tt_mid = Vector((0, 0.150, -0.005)); st_y = 0.082
    tt1 = BB + SD * ((st_y - BB.y) / SD.y)
    path_tube(F, [tt0 + Vector((0, 0, 0.012)), tt_mid, tt1 + SD * 0.004], [0.019, 0.018, 0.016], FR, n=6, squash=1.25)
    dt0 = H0 - A * 0.025; dt1 = BB + Vector((0, 0.016, -0.018))
    dmid = dt0.lerp(dt1, 0.5) + Vector((0, 0.008, 0)); d0 = dt0 + Vector((0, 0, 0.012))
    # (the purple stripe is one segment of the down tube itself: flush, no extra faces)
    path_tube(F, [d0, d0.lerp(dmid, 0.35), d0.lerp(dmid, 0.85), dmid, dt1], [0.024, 0.025, 0.026, 0.026, 0.024], FR, n=6, squash=1.2,
              colf=lambda seg: C['purple'] if seg == 1 else FR)
    st_top = BB + SD * 0.205
    tube(F, BB - SD * 0.012, st_top, 0.019, FR, n=6)
    tube(F, st_top - SD * 0.010, st_top + SD * 0.012, 0.022, DK, n=6)                    # seat clamp
    post_top = ST - Vector((0, 0.020, 0)) - SD * 0.004
    tube(F, st_top + SD * 0.004, post_top, 0.012, DK, n=6)                               # seatpost
    # brace from the top tube down to the shock mount (like the reference's front triangle strut)
    sh0 = Vector((0, 0.128, -0.040)); sh1 = BB + SD * 0.150
    tube(F, tt_mid + Vector((0, 0.004, -0.030)), sh0 + Vector((0, -0.010, 0.004)), 0.012, FR, n=6, ry=0.016)
    # BB shell
    tube(F, BB + Vector((-0.036, 0, 0)), BB + Vector((0.036, 0, 0)), 0.023, FR, n=8, rot=0)
    # rocker link: from the seat tube to behind it, where the seat stays meet
    rk0 = BB + SD * 0.150; rk1 = Vector((0, 0.058, 0.178))
    for sx in (-1, 1):
        tube(F, rk0 + Vector((0.021 * sx, 0, 0)), rk1 + Vector((0.030 * sx, 0, 0)), 0.010, FR, n=4, ry=0.016, rot=math.pi / 4)
    tube(F, rk1 + Vector((-0.040, 0, 0)), rk1 + Vector((0.040, 0, 0)), 0.011, DK, n=6)          # rocker pivot bar
    # rear triangle: chain stays (BB -> rear axle) and seat stays (rear axle -> rocker), dropouts at the axle
    for sx in (-1, 1):
        cs0 = BB + Vector((0.028 * sx, -0.004, 0.012)); cs1 = RA + Vector((0.046 * sx, -0.002, -0.006))
        path_tube(F, [cs0, cs0.lerp(cs1, 0.5) + Vector((0.020 * sx, 0.004, 0)), cs1], [0.013, 0.012, 0.010], FR, n=6, squash=1.2)
        ss0 = RA + Vector((0.046 * sx, 0.006, -0.004)); ss1 = rk1 + Vector((0.036 * sx, 0, 0))
        path_tube(F, [ss0, ss0.lerp(ss1, 0.5) + Vector((0.008 * sx, 0, 0)), ss1], [0.010, 0.011, 0.011], FR, n=6, squash=1.2)
        box(F, RA + Vector((0.046 * sx, 0, 0)), (0.010, 0.030, 0.036), FR)                       # dropout plate
    # shock: dark body, purple spring rings on the shaft (Foxino's purple accent)
    sd = (sh1 - sh0).normalized()
    tube(F, sh0, sh0 + sd * 0.085, 0.0135, DK, n=6)
    tube(F, sh0 + sd * 0.080, sh1, 0.0065, C['silver'], n=6)
    for k in range(2):
        a0 = sh0 + sd * (0.094 + k * 0.026)
        tube(F, a0, a0 + sd * 0.016, 0.0165, C['purple'], n=6)
    tube(F, sh1 - sd * 0.004, sh1 + sd * 0.012, 0.010, DK, n=6)                         # shock eye at the rocker
    # decal stripe on the down tube (purple), a thin raised band, kid-simple (no letters)
    # saddle: tapered wedge, nose forward (-z), top at the measured saddle top
    sy = ST.y; nose, tail = ST.z - 0.077, ST.z + 0.053; mid = ST.z - 0.005
    sv = [(-0.012, sy - 0.020, nose), (0.012, sy - 0.020, nose), (0.012, sy - 0.004, nose - 0.004), (-0.012, sy - 0.004, nose - 0.004),
          (-0.034, sy - 0.022, tail), (0.034, sy - 0.022, tail), (0.034, sy - 0.001, tail + 0.004), (-0.034, sy - 0.001, tail + 0.004),
          (-0.026, sy - 0.020, mid), (0.026, sy - 0.020, mid), (0.026, sy, mid), (-0.026, sy, mid)]
    sf = [(0, 1, 2, 3), (4, 7, 6, 5), (0, 8, 9, 1), (8, 4, 5, 9), (3, 2, 10, 11), (11, 10, 6, 7), (0, 3, 11, 8), (8, 11, 7, 4), (1, 9, 10, 2), (9, 5, 6, 10)]
    F.add(sv, sf, DK)
    # rear brake caliper on the left chain stay (static, so it does not spin with the wheel)
    cdir = Vector((0, 0.30, -0.954)).normalized()
    cc = RA + cdir * 0.058 + Vector((-0.040, 0, 0))
    box(F, cc, (0.020, 0.026, 0.034), DK, axes=(Vector((1, 0, 0)), cdir.cross(Vector((1, 0, 0))).normalized(), cdir))
    # derailleur (right / drive side) hanging under the axle, and its lower pulley
    dr0 = RA + Vector((0.050, -0.004, 0.004)); dr1 = RA + Vector((0.054, -0.046, 0.010))
    tube(F, dr0, dr1, 0.009, DK, n=4, ry=0.014, rot=math.pi / 4)
    pul = RA + Vector((0.052, -0.072, -0.004))
    tube(F, dr1 + Vector((0, 0.006, 0)), pul + Vector((0, -0.006, 0)), 0.006, DK, n=4, ry=0.012, rot=math.pi / 4)
    disc_x(F, 0.050, pul.y, pul.z, 0.012, 0.008, 6, C['grey'])
    # chain (drive side): top run chainring -> cassette, bottom run chainring -> pulley
    cx = 0.047; CR = 0.056; CS = 0.041
    tube(F, Vector((cx, BB.y + CR, BB.z)), Vector((0.033, RA.y + 0.034, RA.z)), 0.0035, C['chain'], n=4, ry=0.0035, rot=math.pi / 4)
    tube(F, Vector((cx, BB.y - CR, BB.z)), Vector((cx, pul.y - 0.010, pul.z + 0.004)), 0.0035, C['chain'], n=4, ry=0.0035, rot=math.pi / 4)

    # ---- fork + bars (fork_bars): fork legs along the steering axis, crown, riser/stem, bar, grips, levers, front caliper
    B = parts['fork_bars']
    crown = H0 - A * 0.058
    for sx in (-1, 1):
        top = crown + Vector((0.050 * sx, 0, 0)); low = top - A * 0.095; axl = FA + Vector((0.050 * sx, 0, 0))
        tube(B, top + A * 0.008, low, 0.0115, C['black2'], n=6)                                   # stanchion
        tube(B, low + A * 0.012, axl - A * 0.010, 0.0155, DK, n=6)                               # lower leg
        box(B, axl, (0.012, 0.028, 0.034), DK)                                                    # dropout
    box(B, crown, (0.126, 0.020, 0.036), DK, axes=(Vector((1, 0, 0)), A, Vector((1, 0, 0)).cross(A).normalized()))
    arch = crown - A * 0.112 + A.cross(Vector((1, 0, 0))).normalized() * 0.012
    tube(B, arch + Vector((-0.052, 0, 0)), arch + Vector((0.052, 0, 0)), 0.008, DK, n=4, ry=0.012, rot=math.pi / 4)
    tube(B, crown, H0 + A * 0.050, 0.0145, DK, n=6)                                              # steerer (inside the head tube)
    tube(B, H0 + A * 0.039, H0 + A * 0.060, 0.0215, DK, n=8)                                     # headset cap
    gL, gR = Vector(pt['gripL']), Vector(pt['gripR'])
    Bc = (gL + gR) / 2; bd = (gR - gL).normalized()
    tq = (Bc - H0).dot(A) - 0.018
    Q = H0 + A * max(0.062, tq)
    tube(B, H0 + A * 0.055, Q, 0.0145, DK, n=6)                                                  # riser column
    fwd = Bc - Q
    if fwd.length > 0.012:
        tube(B, Q - fwd.normalized() * 0.010, Bc + fwd.normalized() * 0.012, 0.014, DK, n=4, ry=0.017, rot=math.pi / 4)
    else:
        box(B, Bc - A * 0.010, (0.036, 0.040, 0.034), DK)
    tube(B, Bc - bd * 0.026, Bc + bd * 0.026, 0.0155, DK, n=6)                                   # bar clamp
    glen = 0.064
    tube(B, gL + bd * (glen / 2 - 0.004), gR - bd * (glen / 2 - 0.004), 0.0105, DK, n=6, caps=(False, False))   # bar (ends hidden in the grips)
    for g, s in ((gL, -1), (gR, 1)):
        inner = g - bd * s * (glen / 2)
        tube(B, inner, g + bd * s * (glen / 2), 0.0165, C['black2'], n=6)                        # grip
        lv0 = Bc + bd * s * 0.112
        lv1 = lv0 + Vector((0, -0.014, -0.040)) + bd * s * 0.024
        tube(B, lv0 + Vector((0, 0, 0.004)), lv1, 0.004, DK, n=4, ry=0.007, rot=math.pi / 4)     # brake lever
        box(B, lv0, (0.016, 0.024, 0.024), DK)                                                    # lever clamp
    fc_dir = (A * 0.55 + Vector((0, 0, 1)) * 0.83).normalized()
    fcc = FA + fc_dir * 0.060 + Vector((-0.040, 0, 0))
    box(B, fcc, (0.020, 0.026, 0.032), DK, axes=(Vector((1, 0, 0)), fc_dir.cross(Vector((1, 0, 0))).normalized(), fc_dir))
    tube(B, fcc + Vector((-0.004, 0, 0)), fcc.lerp(FA + Vector((-0.050, 0, 0)), 0.6) + A * 0.02, 0.006, DK, n=4)  # caliper mount to leg

    # ---- wheels (in bike axes, centred on the axle): tyre + rim (one faceted torus), spokes, hub, rotor (+ cassette rear)
    def wheel(P, centre, rear, hub):
        R, ry, rx, seg = 0.19, 0.026, 0.031, 20
        Rm = R - ry
        sec = []
        for k in range(6):                                # hexagon section, flat tread outward
            ang = math.pi / 6 + k * math.pi / 3
            sec.append((math.cos(ang) * ry, math.sin(ang) * rx))
        # scale the section so the tread vertices sit exactly at R
        tread = Rm + max(s[0] for s in sec)
        k_ = (R - Rm) / (tread - Rm); sec = [(a * k_, b) for a, b in sec]
        rings_ = []
        for i in range(seg):
            ang = 2 * math.pi * i / seg; dr = Vector((0, math.cos(ang), math.sin(ang)))
            rings_.append([centre + dr * (Rm + a) + Vector((b, 0, 0)) for a, b in sec])
        verts = [p for r in rings_ for p in r]; faces = []; cols = []
        for i in range(seg):
            j = (i + 1) % seg
            for k in range(6):
                a, b = i * 6 + k, i * 6 + (k + 1) % 6
                faces.append((a, j * 6 + k, j * 6 + (k + 1) % 6, b))
                ang_mid = math.pi / 6 + (k + 0.5) * math.pi / 3
                cols.append(C['rim'] if math.cos(ang_mid) < -0.9 else C['tyre'])
        o = len(P.v); P.v += verts
        for fc, cc in zip(faces, cols):
            P.f.append(tuple(o + i for i in fc)); P.c.append(cc)
        r_in = Rm + min(s[0] for s in sec)                # rim inner radius (vertices)
        tube(P, centre + Vector((-hub, 0, 0)), centre + Vector((hub, 0, 0)), 0.016, DK, n=6, rot=0)   # hub + axle
        disc_x(P, centre.x + 0.022, centre.y, centre.z, 0.024, 0.006, 6, C['grey'])                       # spoke flanges
        disc_x(P, centre.x - 0.022, centre.y, centre.z, 0.024, 0.006, 6, C['grey'])
        ns = 10
        for i in range(ns):
            ang = 2 * math.pi * (i + 0.5) / ns; dr = Vector((0, math.cos(ang), math.sin(ang)))
            side = 0.022 if i % 2 else -0.022
            a = centre + dr * 0.018 + Vector((side, 0, 0)); b = centre + dr * (r_in + 0.006) + Vector((side * 0.15, 0, 0))
            u = Vector((1, 0, 0)); w = (b - a).normalized().cross(u).normalized()
            tube(P, a, b, 0.0026, C['spoke'], n=3, caps=(False, False), u=u, w=w)
        disc_x(P, centre.x - 0.033, centre.y, centre.z, 0.064 if not rear else 0.060, 0.003, 8, C['silver'])   # rotor (left)
        if rear:                                                                                        # cassette (right)
            loft(P, [ring(centre + Vector((0.029, 0, 0)), Vector((1, 0, 0)), CS, CS, 8, 0, Vector((0, 1, 0)), Vector((0, 0, 1))),
                     ring(centre + Vector((0.046, 0, 0)), Vector((1, 0, 0)), 0.020, 0.020, 8, 0, Vector((0, 1, 0)), Vector((0, 0, 1)))],
                 C['silver'])
    wheel(parts['wheel_front'], FA, False, 0.047)
    wheel(parts['wheel_rear'], RA, True, 0.043)

    # ---- crank: spindle, two arms to the pedal axles, toothed chainring (drive side)
    K = parts['crank']
    pL = BB + N['pedal_L'][0]; pR = BB + N['pedal_R'][0]
    tube(K, BB + Vector((-0.064, 0, 0)), BB + Vector((0.064, 0, 0)), 0.0085, C['grey'], n=6, rot=0)
    for p, s in ((pL, -1), (pR, 1)):
        a0 = Vector((BB.x + 0.058 * s, BB.y, BB.z)); a1 = Vector((p.x - 0.006 * s, p.y, p.z))
        tube(K, a0 - (a1 - a0).normalized() * 0.012, a1 + (a1 - a0).normalized() * 0.012, 0.0085, C['grey'], n=4, ry=0.013, rot=math.pi / 4,
             u=Vector((1, 0, 0)), w=Vector((1, 0, 0)).cross((a1 - a0).normalized()).normalized())
    disc_x(K, 0.044, BB.y, BB.z, CR + 0.004, 0.004, 24, C['silver'], r_in=CR - 0.003, teeth=True)
    disc_x(K, 0.044, BB.y, BB.z, 0.022, 0.012, 6, C['grey'])                                           # spider

    # ---- pedals: flat platform (octagon in the x-z plane), the axle node at its inner edge, top 9 mm above the axle
    for nm, p, s in (('pedal_L', pL, -1), ('pedal_R', pR, 1)):
        P = parts[nm]
        x0, x1 = p.x + 0.004 * s, p.x + 0.0725 * s
        oc = []
        for k in range(8):
            ang = math.pi / 8 + k * math.pi / 4
            oc.append((math.cos(ang) * 0.0375, math.sin(ang) * 0.034))
        xm = (x0 + x1) / 2; hx = abs(x1 - x0) / 2
        top = [Vector((xm + a * hx / 0.0375 * 0.97, p.y + 0.0090, p.z + b)) for a, b in oc]
        bot = [Vector((xm + a * hx / 0.0375 * 0.97, p.y - 0.0090, p.z + b)) for a, b in oc]
        vs = bot + top
        faces = [tuple(reversed(range(8))), tuple(range(8, 16))] + [(k, (k + 1) % 8, 8 + (k + 1) % 8, 8 + k) for k in range(8)]
        P.add(vs, faces, C['black2'])
        tube(P, Vector((p.x + 0.0015 * s, p.y, p.z)), Vector((x0 + 0.010 * s, p.y, p.z)), 0.0055, C['grey'], n=6, rot=0)

    # ---- pegs (rob's e-bike foot plank across the down tube): one chamfered plank, same place and size as the old one
    if 'pegs' in nodes:
        G = parts['pegs']
        y0, y1, z0, z1 = -0.001, 0.032, -0.053, 0.016
        cy, cz, hy, hz = (y0 + y1) / 2, (z0 + z1) / 2, (y1 - y0) / 2, (z1 - z0) / 2
        sec = [(hy, hz * 0.7), (hy * 0.7, hz), (-hy * 0.7, hz), (-hy, hz * 0.7), (-hy, -hz * 0.7), (-hy * 0.7, -hz), (hy * 0.7, -hz), (hy, -hz * 0.7)]
        rings_ = [[Vector((x, cy + a, cz + b)) for a, b in sec] for x in (-0.088, 0.088)]
        loft(G, rings_, C['black2'])
    return parts, N


def part_matrix(N, name):
    """rest matrix of a bike node in bike-local space."""
    def m(k):
        t, q, s = N[k]
        return Matrix.Translation(t) @ q.to_matrix().to_4x4() @ Matrix.Diagonal((s.x, s.y, s.z, 1))
    chain = {'frame': ['frame'], 'pegs': ['frame', 'pegs'], 'crank': ['crank'], 'pedal_L': ['crank', 'pedal_L'], 'pedal_R': ['crank', 'pedal_R'],
             'fork_bars': ['fork_bars'], 'wheel_front': ['fork_bars', 'wheel_front'], 'wheel_rear': ['wheel_rear']}[name]
    M = Matrix.Identity(4)
    for k in chain:
        M = M @ m(k) if k in N else M
    return M


G2B = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))       # glTF (x, y, z) -> Blender (x, -z, y)


def get_mat():
    m = bpy.data.materials.get('Bike')
    if m is None:
        m = bpy.data.materials.new('Bike')
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled'); ca = nt.nodes.new('ShaderNodeVertexColor')
    ca.layer_name = 'Col'; bsdf.inputs['Base Color'].default_value = (1, 1, 1, 1)
    bsdf.inputs['Roughness'].default_value = 0.55; bsdf.inputs['Metallic'].default_value = 0.0
    nt.links.new(ca.outputs['Color'], bsdf.inputs['Base Color']); nt.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
    out.location = (300, 0); ca.location = (-300, 0)
    return m


def to_blender(parts, N, rider, coll):
    """mesh objects named <node>.<rider>, parented like the ride file, each in its node's local space."""
    mat = get_mat(); objs = {}
    parent = {'frame': 'mtb_bike', 'pegs': 'frame', 'crank': 'mtb_bike', 'pedal_L': 'crank', 'pedal_R': 'crank', 'fork_bars': 'mtb_bike', 'wheel_front': 'fork_bars', 'wheel_rear': 'mtb_bike'}
    root = bpy.data.objects.new('mtb_bike.' + rider, None); coll.objects.link(root); root.empty_display_size = 0.1
    root.matrix_basis = G2B.copy()   # bike-local glTF -> Blender world
    objs['mtb_bike'] = root
    order = ['frame', 'pegs', 'crank', 'pedal_L', 'pedal_R', 'fork_bars', 'wheel_front', 'wheel_rear']
    for name in order:
        P = parts[name]
        if not P.f:
            continue
        Mi = part_matrix(N, name).inverted()
        me = bpy.data.meshes.new(name + '.' + rider)
        bm = bmesh.new()
        vs = [bm.verts.new(Mi @ p) for p in P.v]
        cl = bm.loops.layers.float_color.new('Col')
        for fc, col in zip(P.f, P.c):
            try:
                f = bm.faces.new([vs[i] for i in fc])
            except ValueError:
                continue
            f.smooth = False
            for l in f.loops:
                l[cl] = col
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        bmesh.ops.triangulate(bm, faces=bm.faces[:], quad_method='BEAUTY', ngon_method='BEAUTY')
        bm.to_mesh(me); bm.free()
        me.color_attributes.active_color_name = 'Col'; me.color_attributes.render_color_index = me.color_attributes.active_color_index
        me.materials.append(mat)
        ob = bpy.data.objects.new(name + '.' + rider, me); coll.objects.link(ob)
        objs[name] = ob
    for name in order:
        if name not in objs:
            continue
        ob = objs[name]; par = objs[parent[name]]
        ob.parent = par
        # local transform = the node's TRS (glTF), expressed in Blender's axes; meshes are already in that node's space
        t, q, s = N[name] if name in N else (Vector(), Quaternion(), Vector((1, 1, 1)))
        Mloc = Matrix.Translation(t) @ q.to_matrix().to_4x4() @ Matrix.Diagonal((s.x, s.y, s.z, 1))
        if parent[name] == 'mtb_bike':
            ob.matrix_parent_inverse = Matrix.Identity(4)
            ob.matrix_basis = Mloc @ G2B.inverted()       # child of root (which holds G2B): world = G2B @ Mloc @ G2B^-1 @ mesh(Blender axes)
        else:
            ob.matrix_parent_inverse = Matrix.Identity(4)
            ob.matrix_basis = G2B @ Mloc @ G2B.inverted()
    # mesh data were built in glTF axes: convert them to Blender axes so the exporter's +Y-up conversion gives them back
    for name, ob in objs.items():
        if ob.type == 'MESH':
            ob.data.transform(G2B)
    return objs


def tri_count(ob):
    return sum(len(p.vertices) - 2 for p in ob.data.polygons)


def main(argv):
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('--points', required=True); ap.add_argument('--riders', default='foxino,rob,bear,hare')
    ap.add_argument('--blend', default=''); ap.add_argument('--glb-dir', default=''); ap.add_argument('--scene', default='MTB_Bike')
    a = ap.parse_args(argv)
    if not bpy.app.background:                  # live window: its own scene
        sc = bpy.data.scenes.get(a.scene) or bpy.data.scenes.new(a.scene)
        bpy.context.window.scene = sc
    else:                                       # headless (--factory-startup): reuse the start scene, drop its cube, camera, light
        sc = bpy.context.scene; sc.name = a.scene
        for o in list(sc.objects):
            if o.name in ('Cube', 'Camera', 'Light'):
                bpy.data.objects.remove(o)
        for m in list(bpy.data.materials):
            if m.users == 0 or m.name == 'Material':
                bpy.data.materials.remove(m)
    report = {}
    for rider in a.riders.split(','):
        d = json.load(open(os.path.join(a.points, 'old-%s.json' % rider)))
        cname = 'Bike_' + rider
        old = bpy.data.collections.get(cname)
        if old:
            for o in list(old.objects):
                me = o.data if o.type == 'MESH' else None
                bpy.data.objects.remove(o)
                if me and me.users == 0:
                    bpy.data.meshes.remove(me)
            coll = old
        else:
            coll = bpy.data.collections.new(cname); sc.collection.children.link(coll)
        parts, N = build(d['points'], d['nodes'], rider)
        objs = to_blender(parts, N, rider, coll)
        report[rider] = {k: tri_count(o) for k, o in objs.items() if o.type == 'MESH'}
        report[rider]['total'] = sum(report[rider].values())
        if a.glb_dir:
            os.makedirs(a.glb_dir, exist_ok=True)
            for o in bpy.data.objects:
                try:
                    o.select_set(False)
                except RuntimeError:
                    pass
            for o in objs.values():
                o.select_set(True)
            bpy.ops.export_scene.gltf(filepath=os.path.join(a.glb_dir, 'bike-%s.glb' % rider), export_format='GLB', use_selection=True,
                                      export_vertex_color='MATERIAL', export_all_vertex_colors=False, export_normals=True,
                                      export_animations=False, export_yup=True, export_apply=False, export_extras=False, export_materials='EXPORT')
    if a.blend:
        bpy.ops.wm.save_as_mainfile(filepath=a.blend, compress=True)
    print('BIKE_REPORT ' + json.dumps(report))
    return report


if __name__ == '__main__':
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    main(argv)
