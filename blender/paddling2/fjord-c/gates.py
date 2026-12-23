"""The two gates of the fjord: Gate_start (s 0: two purple dragons wind round a coral pole and look at a glowing pearl) and Gate_finish (s 450: a chequered band, two golden dragons lie on it and look at a star).
   blender -b --factory-startup -P gates.py -- <out.glb>
A gate's own axes: x = left as he sees it, y up from the water, z ahead. He comes from -z; front and back are equally good. The right half is the left one mirrored."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import fj_lib as L  # noqa: E402
from fj_lib import Mesh, hexl, mix, unit  # noqa: E402
from ice import quat  # noqa: E402

SH, GLOW = "M_ToyShiny", "M_ToyGlow"
V = np.array
PURPLE, PURPLE2, PLUM = hexl("#7a3fe0"), hexl("#6a32cf"), hexl("#3b1d8c")
GOLD, GOLD2, GOLD3 = hexl("#ffc22e"), hexl("#f5a81c"), hexl("#ffdd72")
CORAL, CORAL2 = hexl("#ff6b5e"), hexl("#e34a4a")
ORANGE, FLAME = hexl("#ff8a1f"), hexl("#e2472c")
WHITE, CREAM, INK, RED, RED2 = hexl("#fffdf6"), hexl("#fff0c4"), hexl("#1b1236"), hexl("#ff6b7f"), hexl("#8a1b3a")
START = dict(top=PURPLE, top2=PURPLE2, belly=GOLD, belly2=GOLD2, snout=GOLD, snout2=GOLD2, horn=GOLD3, fire=(FLAME, ORANGE), fire2=(GOLD2, GOLD3), iris=(hexl("#39d6c4"), hexl("#1487b8")), brow=PLUM)
FINISH = dict(top=GOLD, top2=GOLD2, belly=CREAM, belly2=hexl("#ffdf9a"), snout=GOLD3, snout2=GOLD, horn=PURPLE, fire=(CORAL2, CORAL), fire2=(PURPLE2, hexl("#a274ff")), iris=(hexl("#8a5bff"), hexl("#4a1fb0")), brow=hexl("#d9821a"))


# ------------------------------------------------------------------ shapes
def sweep(M, Q, S, col, ref=(0, 1, 0), mat=SH, caps=(None, None), flat=False):
    """a skin along the points Q; S[i] = [(to the side, up), ...] all the way round; col(i, j) = one colour, or (colour here, colour at the next ring), for the face between ring i and i + 1, side j; ref = up (one or one per point)"""
    Q = V(Q, float)
    n, k = len(Q), len(S[0])
    ref = np.tile(V(ref, float), (n, 1)) if np.ndim(ref) == 1 else V(ref, float)
    T = V([unit(Q[min(i + 1, n - 1)] - Q[max(i - 1, 0)]) for i in range(n)])
    P = np.zeros((n, k, 3))
    for i in range(n):
        s = unit(np.cross(T[i], ref[i]))
        u = np.cross(s, T[i])
        for j, (a, b) in enumerate(S[i]):
            P[i, j] = Q[i] + s * a + u * b
    N = np.zeros_like(P)
    F = []
    for i in range(n - 1):
        for j in range(k):
            q = [(i, j), (i, (j + 1) % k), (i + 1, (j + 1) % k), (i + 1, j)]
            m = np.cross(P[q[2]] - P[q[0]], P[q[3]] - P[q[1]])
            F.append((q, m))
    vol = sum(m @ (sum(P[x] for x in q) / 4 - (Q[q[0][0]] + Q[q[2][0]]) / 2) for q, m in F)
    sg = 1 if vol > 0 else -1
    for q, m in F:
        for x in q:
            N[x] += m * sg
    for (q, m) in F:
        i, j = q[0]
        c = col(i, j)
        a, b = c if isinstance(c, tuple) else (c, c)
        p, nn, cc = [P[x] for x in q], [unit(m * sg) if flat else unit(N[x]) for x in q], [a, a, b, b]
        if sg < 0:
            p, nn, cc = p[::-1], nn[::-1], cc[::-1]
        M.poly(p, nn, cc, mat)
    for end, c in ((0, caps[0]), (n - 1, caps[1])):
        if c is None:
            continue
        ring, t = P[end], T[end] * (-1 if end == 0 else 1)
        a = np.cross(ring[1] - ring[0], ring[2] - ring[1])
        M.poly(ring if a @ t > 0 else ring[::-1], t, c, mat)
    return P


def oval(k, w, up, down=None, turn=.5, p=2.4):
    """a rounded cross-section: w = half width, up / down = how far above and below"""
    down = up if down is None else down
    out = []
    for j in range(k):
        a = 2 * math.pi * (j + turn) / k
        c, s = math.cos(a), math.sin(a)
        r = (abs(c) ** p + abs(s) ** p) ** (-1 / p)
        out.append((c * r * w, s * r * (up if s > 0 else down)))
    return out


def flame(M, b, d, h, w, th, c, side, bend=(0, 0, 0), mat=SH):
    """a tongue of the mane: from b along d, h long, w wide across `side`, pointed, thick in the middle"""
    b, d, bend = V(b, float), unit(d), V(bend, float)
    s = unit(V(side, float) - d * (V(side, float) @ d))
    u = np.cross(d, s)
    ring = lambda t, k: [b + d * h * t + bend * h * t * t + q for q in (s * w * k, u * th * k, -s * w * k, -u * th * k)]
    A, B, tip = ring(-.06, .72), ring(.38, 1.0), b + d * h + bend * h
    for X, Y, a, e in ((A, B, c[0], mix(c[0], c[1], .55)),):
        for j in range(4):
            k = (j + 1) % 4
            tri_out(M, [X[j], X[k], Y[k], Y[j]], b + d * h * .2 + bend * h * .04, [a, a, e, e], mat)
    for j in range(4):
        k = (j + 1) % 4
        tri_out(M, [B[j], B[k], tip], b + d * h * .55 + bend * h * .3, [mix(c[0], c[1], .55)] * 2 + [c[1]], mat)


def tri_out(M, P, c, C, mat, N=None):
    """a face turned away from the point c"""
    P = V(P, float)
    n = unit(np.cross(P[1] - P[0], P[2] - P[0]))
    if n @ (P.mean(axis=0) - c) < 0:
        P, n, C = P[::-1], -n, C[::-1]
    M.poly(P, n, C, mat)


def eye(M, c, d, r, T, lod):
    """one skin: pupil, iris and white are rings of the same ball, so nothing can poke through; a glint lies on top"""
    c, d = V(c, float), unit(d)
    u = unit(np.cross((0, 1, 0), d))
    w = np.cross(d, u)
    k = 8 if lod == 0 else 6
    an = [2 * math.pi * i / k for i in range(k)]
    R = [(.38, .945), (.66, .77), (.90, .44), (.97, -.25)]         # (how far out, how high) of each ring
    g = [[c + r * (d * h + (u * math.cos(a) + w * math.sin(a)) * q) for a in an] for q, h in R]
    top = c + d * r * 1.02
    for i in range(k):
        e = (i + 1) % k
        M.poly([top, g[0][i], g[0][e]], [unit(p - c) for p in (top, g[0][i], g[0][e])], INK, SH)
        for n, (a, b) in enumerate((T["iris"], (WHITE, WHITE), (WHITE, WHITE * .86))):
            p = [g[n][i], g[n + 1][i], g[n + 1][e], g[n][e]]
            M.poly(p, [unit(q - c) for q in p], [a, b, b, a], SH)
    if lod == 0:
        p = [c + d * r * (1.032 - .075 * math.hypot(x, y) / .38) + (u * x + w * y) * r for x, y in ((-.27, .16), (-.15, .05), (-.04, .17), (-.16, .28))]
        M.poly(p if np.cross(p[1] - p[0], p[2] - p[0]) @ d > 0 else p[::-1], d, WHITE, SH)


# ------------------------------------------------------------------ a dragon's head: x ahead, y up, z to its side; the neck comes from -x; about 1.9 m long
def head(T, lod):
    M = Mesh()
    k = 8 if lod == 0 else 6
    X = [(-.62, .02, .34, .34, .34), (-.20, .06, .43, .43, .36), (.12, .06, .42, .40, .14), (.48, .03, .32, .20, .13), (.86, .03, .30, .15, .13), (1.10, .05, .31, .19, .13), (1.27, .03, .19, .11, .08)]
    if lod:
        X = [X[i] for i in (0, 1, 2, 3, 5, 6)]
    S = [oval(k, w, a, b) for x, y, w, a, b in X]
    Q = [(x, y, 0) for x, y, *_ in X]

    def col(i, j):
        low = math.sin(2 * math.pi * (j + 1) / k) < -.6
        x = (X[i][0] + X[i + 1][0]) / 2
        if low and x > .2:
            return (RED2, RED2) if x < .5 else (RED2, mix(RED2, RED, .5))
        if x > .45:
            return (T["snout2"] if low else T["snout"])
        if low:
            return T["belly2"]
        return (T["top2"], T["top"]) if i == 0 else T["top"]
    sweep(M, Q, S, col, caps=(None, T["snout"]))
    # lower jaw, open
    a = -.36
    ax, ay = V((math.cos(a), math.sin(a), 0)), V((-math.sin(a), math.cos(a), 0))
    h0 = V((-.10, -.16, 0))
    Y = [(-.06, .31, .10, .20), (.40, .27, .07, .13), (.82, .24, .06, .12), (1.06, .15, .05, .09)]
    if lod:
        Y = [Y[i] for i in (0, 1, 3)]
    kj = 6

    def cj(i, j):
        up = math.sin(2 * math.pi * (j + 1) / kj) > .6
        return (RED2, mix(RED2, RED, .9)) if up else T["snout2"] if i else (T["belly2"], T["snout2"])
    sweep(M, [h0 + ax * x for x, *_ in Y], [oval(kj, w, u, d, turn=.5) for x, w, u, d in Y], cj, ref=ay, caps=(None, T["snout2"]))
    if lod == 0:                                                    # tongue
        sweep(M, [h0 + ax * x + ay * y for x, y in ((.10, .085), (.50, .080), (.84, .068))], [oval(4, w, .035, .05, turn=0) for w in (.12, .13, .05)], lambda i, j: RED, ref=ay, caps=(None, RED))
        for z in (-1, 1):                                          # teeth: two above, one below on each side
            for p, d, h in (((1.08, -.05, .20 * z), (.05, -1, 0), .20), ((.62, -.06, .235 * z), (0, -1, 0), .13)):
                spike(M, p, d, h, .055)
            spike(M, h0 + ax * .92 + ay * .03 + V((0, 0, .15 * z)), ay + ax * .15, .15, .045)
        for z in (-1, 1):                                          # nostrils
            c = V((1.13, .205, .13 * z))
            p = [c + V((x * .07, -.02 * abs(x) - .02 * abs(y) + .012, y * .05)) for x, y in ((-1, 0), (0, 1), (1, 0), (0, -1))]
            M.poly(p if np.cross(p[1] - p[0], p[2] - p[0])[1] > 0 else p[::-1], (0, 1, 0), hexl("#8a4a12"), SH)
    for z in (-1, 1):
        eye(M, (.13, .27, .285 * z), (.34, .22, .90 * z), .185, T, lod)
        # brow: bold, inner end down
        flame(M, (.36, .37, .20 * z), (-.80, .34, .22 * z), .62, .085, .07, (T["brow"], T["brow"]), (0, .3, z))
        # horns
        Q = [(-.10, .40, .17 * z), (-.42, .68, .26 * z), (-.80, .80, .33 * z), (-1.10, .78, .34 * z)] if lod == 0 else [(-.10, .40, .17 * z), (-.50, .72, .28 * z), (-1.10, .78, .34 * z)]
        R = (.115, .085, .055, .012) if lod == 0 else (.115, .08, .014)
        sweep(M, Q, [oval(4, r, r, p=2) for r in R], lambda i, j: (T["horn"] * (.84 + .08 * i), T["horn"] * (.92 + .08 * i)), caps=(None, None))
        # the mane: flames, swept back
        F = [((-.26, .22, .40 * z), (-.80, .34, .42 * z), .66, .13, "fire"), ((-.30, -.02, .41 * z), (-.86, -.02, .50 * z), .74, .14, "fire2"), ((-.26, -.24, .36 * z), (-.76, -.44, .40 * z), .60, .125, "fire")]
        for p, d, h, w, c in F[:3 if lod == 0 else 2]:
            flame(M, p, d, h, w, .055, T[c], (0, 1, .1 * z), bend=(-.12, .14, -.05 * z))
    for p, d, h in (((-.12, .46, 0), (-.62, .78, 0), .44), ((-.42, .36, 0), (-.80, .60, 0), .42)):
        flame(M, p, d, h, .14, .06, T["fire"], (1, .4, 0), bend=(-.1, .12, 0))
    return M


def spike(M, p, d, h, r):
    p, d = V(p, float), unit(d)
    u = unit(np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0)))
    w = np.cross(d, u)
    ring = [p - d * .03 + (u * math.cos(a) + w * math.sin(a)) * r for a in (0, 2.094, 4.189)]
    for i in range(3):
        tri_out(M, [ring[i], ring[(i + 1) % 3], p + d * h], p + d * h * .3, [WHITE] * 3, SH)


def look(M, H, at, ahead, up=(0, 1, 0), s=1.0):
    """the head at `at`, looking along `ahead`"""
    f = unit(ahead)
    z = unit(np.cross(f, up))
    M.add(H, at, np.stack([f, np.cross(z, f), z], axis=1), s)


# ------------------------------------------------------------------ parts both gates have
def post(M, x, col, band, lod):
    """a stout pillar in the water: foot, column, band, head with a roof of snow"""
    k = 8 if lod == 0 else 6
    PR = [(1.02, -1.5, PLUM), (1.02, .55, PLUM), (.80, .85, band), (.80, 1.25, band), (.60, 1.40, col), (.56, 4.30, col), (.72, 4.40, band), (.72, 4.85, band), (.56, 4.95, col), (.54, 8.74, col), (.90, 8.96, band), (.90, 9.32, band)]
    if lod:
        PR = [PR[i] for i in (0, 1, 2, 3, 4, 9, 10, 11)]
    ring = lambda r, y: V([(x + r * math.cos(2 * math.pi * (j + .5) / k), y, r * math.sin(2 * math.pi * (j + .5) / k)) for j in range(k)])
    for (r0, y0, c0), (r1, y1, c1) in zip(PR, PR[1:]):
        A, B = ring(r0, y0), ring(r1, y1)
        c = c0 if abs(r0 - r1) < .05 else c1 if y1 - y0 < .5 else c0
        e = unit((y1 - y0, r0 - r1))
        nn = [unit((math.cos(2 * math.pi * (j + .5) / k) * e[0], e[1], math.sin(2 * math.pi * (j + .5) / k) * e[0])) for j in range(k)]
        for j in range(k):
            q = (j + 1) % k
            M.poly([A[j], B[j], B[q], A[q]], [nn[j], nn[j], nn[q], nn[q]], [c * .94, c, c, c * .94], SH)
    top = ring(.90, 9.32)
    M.poly(top[::-1], (0, 1, 0), band, SH)
    sn, lo = L.hexl("#eef5ff"), L.hexl("#cfe2f8")
    M.grid([ring(.92, 9.30), ring(1.00, 9.45), ring(.68, 9.72)] if lod == 0 else [ring(.96, 9.30), ring(.68, 9.72)], [[lo] * k, [sn] * k, [sn] * k][-3 if lod == 0 else -2:], "M_ToySnow", close=True, flip=True)
    for j in range(k):
        q = ring(.68, 9.72)
        M.poly([q[(j + 1) % k], q[j], V((x, 9.86, 0))], (0, 1, 0), sn, "M_ToySnow")
    if lod == 0:                                                    # snow on the foot
        M.grid([[p for p in ring(1.05, .50)], [p for p in ring(1.0, .74)], [p for p in ring(.78, .92)]], [[L.hexl("#cfe2f8")] * k, [L.hexl("#eef5ff")] * k, [L.hexl("#eef5ff")] * k], "M_ToySnow", close=True, flip=True)


def body(T, i, j, k, lo):
    """colours of a dragon's body: back and belly, every second ring a touch darker = plates"""
    s = math.sin(2 * math.pi * (j + 1) / k)
    return T["belly" if i % 2 else "belly2"] if s < lo else T["top" if i % 2 else "top2"]


def crest(M, Q, U, r, T, step, a, b, h=.44):
    """flames along the back"""
    n = 0
    for i in range(a, b, step):
        t = unit(Q[i - 1] - Q[i + 1])                              # (towards the tail)
        u = unit(U[i])
        flame(M, Q[i] + u * r[i] * .86, t * .75 + u, h * r[i] / .4, .15 * r[i] / .4, .055, T["fire" if n % 2 else "fire2"], t, bend=t * .15)
        n += 1


def tail(M, p, d, T, lod, s=1.0):
    d = unit(d)
    u = unit(np.cross(d, (0, 0, 1)))
    for a, h, c in ((0, .95, "fire2"), (.62, .70, "fire"), (-.62, .70, "fire"))[:3 if lod == 0 else 1]:
        flame(M, p, d + u * a, h * s, .17 * s, .07 * s, T[c], u, bend=u * a * -.2)


# ------------------------------------------------------------------ the start: dragons round a pole
def start_gate(lod):
    """the pole is cut open in the middle: between the two necks hangs the pearl in a golden ring"""
    T = START
    H = Mesh()
    post(H, 13.0, PURPLE, GOLD, lod)
    Y, k = 8.40, 8 if lod == 0 else 6
    ps = [(12.62, .46), (12.10, .46), (12.10, .33), (0, .33)]
    sweep(H, [(x, Y, 0) for x, q in ps], [oval(k, q, q, p=2) for x, q in ps], lambda i, j: GOLD if i < 2 else CORAL)
    n = 21 if lod == 0 else 13
    turns, x0, x1 = 1.5, 11.2, 3.95
    Q, U, r = [], [], []
    for i in range(n + 1):
        t = i / n
        a = -math.pi / 2 - (1 - t) * turns * 2 * math.pi           # (ends under the pole)
        rr = .20 + .28 * L.sst(0, .55, t)
        o = V((0, math.sin(a), math.cos(a)))
        Q.append(V((x0 + (x1 - x0) * t, Y, 0)) + o * (.30 + rr)), U.append(-o if False else o), r.append(rr)
    # the neck: from under the pole ahead, a little down, the back turns from below to above by way of the front
    m = 4 if lod == 0 else 3
    end, d0 = V((2.66, 7.62, 0)), Q[-1] - Q[-2]
    for i in range(1, m + 1):
        t = i / m
        Q.append(Q[n] * (1 - t) ** 3 + 3 * t * (1 - t) ** 2 * (Q[n] + unit(d0) * .62) + 3 * t * t * (1 - t) * (end + V((.60, 0, 0))) + end * t ** 3), r.append(.48 - .06 * t)
        U.append(None)
    ks = 7 if lod == 0 else 5
    # the belly lies on the pole while it winds; on the neck it must look down: the frame turns by half a circle over the last turn
    for i in range(n - (8 if lod == 0 else 5), n + m + 1):
        t = L.sst(0, 1, (i - (n - (8 if lod == 0 else 5))) / (m + (8 if lod == 0 else 5) - 1))
        base = U[i] if U[i] is not None else V((0, -1., 0))
        ax = unit(Q[min(i + 1, n + m)] - Q[i - 1])
        U[i] = L.rot(ax, math.pi * t) @ base
    sweep(H, Q, [oval(ks, q, q, p=2.1) for q in r], lambda i, j: body(T, i, j, ks, -.55), ref=U)
    crest(H, Q, U, r, T, 2 if lod == 0 else 3, 3, n + m - 1)
    tail(H, Q[0], Q[0] - Q[1], T, lod)
    look(H, head(T, lod), end + V((-.50, .02, 0)), (-1, -.05, 0), s=1.14)
    M = Mesh().add(H).add(H, flipx=True)
    # the pearl on its golden hook
    c = V((0, 7.46, 0))
    k, m = (12, 6) if lod == 0 else (8, 4)                          # a lantern: ribs in two warm colours, a golden cap above and below
    ang = [math.pi * (.12 + .76 * i / m) for i in range(m + 1)]
    A, B = hexl("#ffe08a"), hexl("#ffb648")
    lit = lambda i, j: tuple(mix(B if j % 2 else A, hexl("#fff8dc"), .38 - .30 * abs((i + e) / m - .45) * 2) for e in (0, 1))
    sweep(M, [c + V((0, .56 * math.cos(a), 0)) for a in ang], [oval(k, .60 * math.sin(a), .60 * math.sin(a), p=2) for a in ang], lit, ref=(0, 0, 1), mat=GLOW)
    for ps in (((.50, .25), (.62, .20), (.76, .08)), ((-.50, .25), (-.60, .20), (-.74, .05))):
        sweep(M, [c + V((0, y, 0)) for y, _ in ps], [oval(6 if lod == 0 else 5, q, q, p=2) for _, q in ps], lambda i, j: GOLD if i else GOLD2, ref=(0, 0, 1), caps=(GOLD2, GOLD))
    return M


def box(M, lo, hi, c, sides="xyzXYZ", mat=SH):
    (a, b, e), (d, f, g) = lo, hi
    for k, n, p in (("X", (1, 0, 0), ((d, b, e), (d, f, e), (d, f, g), (d, b, g))), ("x", (-1, 0, 0), ((a, b, g), (a, f, g), (a, f, e), (a, b, e))), ("Y", (0, 1, 0), ((a, f, g), (d, f, g), (d, f, e), (a, f, e))),
                    ("y", (0, -1, 0), ((a, b, e), (d, b, e), (d, b, g), (a, b, g))), ("Z", (0, 0, 1), ((a, b, g), (d, b, g), (d, f, g), (a, f, g))), ("z", (0, 0, -1), ((d, b, e), (a, b, e), (a, f, e), (d, f, e)))):
        if k in sides:
            M.poly(p, n, c, mat)


# ------------------------------------------------------------------ the finish: a chequered band, dragons on top, the star
def finish_gate(lod):
    T = FINISH
    H = Mesh()
    post(H, 13.0, GOLD, PURPLE, lod)
    y0, y1, d, n0 = 6.92, 8.12, .24, 10
    A, B = hexl("#fbf8ff"), hexl("#4a22a8")
    for y in (y0 - .20, y1):                                        # golden rails with soft edges
        sweep(H, [(0, y + .10, 0), (12.62, y + .10, 0)], [oval(8 if lod == 0 else 4, .36, .13, p=5)] * 2, lambda i, j: GOLD)
    # the dragon: lies on the rail in three waves, the neck lifted, looks at the star
    n = 15 if lod == 0 else 10
    Q, r = [], []
    for i in range(n + 1):
        t = i / n
        rr = .19 + .26 * L.sst(0, .5, t)
        x = 11.2 + (3.10 - 11.2) * t
        y = 8.30 + rr * .92 + .22 * (.5 - .5 * math.cos(2 * math.pi * 2.5 * t))
        Q.append(V((x, y, .16 * math.sin(2 * math.pi * 2.5 * t))))
        r.append(rr)
    end = V((2.56, 8.98, 0))
    Q.append(end), r.append(.42)
    U = [V((0, 1., 0))] * len(Q)
    ks = 7 if lod == 0 else 5
    sweep(H, Q, [oval(ks, q, q, p=2.1) for q in r], lambda i, j: body(T, i, j, ks, -.55), ref=(0, 1, 0))
    crest(H, Q, U, r, T, 2 if lod == 0 else 3, 2, len(Q) - 2, h=.38)
    tail(H, Q[0], Q[0] - Q[1], T, lod, .9)
    look(H, head(T, lod), end + V((-.42, .03, 0)), (-1, .02, 0), s=1.02)
    M = Mesh().add(H).add(H, flipx=True)
    w = 12.5 / n0                                                  # squares, front and back; they shine by themselves: he always comes from the shady side, and a flat shiny face turns pale all over
    for i in range(-n0, n0):
        for j in range(2):
            c = A if (i + j) % 2 else B
            box(M, (i * w, y0 + .6 * j, -d), ((i + 1) * w, y0 + .6 * (j + 1), d), c, "zZ", GLOW)
    # the star, fat, both faces cut like a gem
    c, R, q, th = V((0, 9.00, 0)), 1.0, .49, .30
    P = [c + V((math.sin(a) * z, math.cos(a) * z, 0)) for a, z in [(math.pi * i / 5, R if i % 2 == 0 else q) for i in range(10)]]
    for s in (-1, 1):
        rim = [p + V((0, 0, .09 * s)) for p in P]
        for i in range(10):
            e = (i + 1) % 10
            tri_out(M, [rim[i], rim[e], c + V((0, 0, th * s))], c, [hexl("#ffe58a") if (i % 2) == (s > 0) else hexl("#ffb81f")] * 3, GLOW)
    for i in range(10):
        e = (i + 1) % 10
        tri_out(M, [P[i] - V((0, 0, .09)), P[e] - V((0, 0, .09)), P[e] + V((0, 0, .09)), P[i] + V((0, 0, .09))], c, [GOLD2] * 4, SH)
    return M


# ------------------------------------------------------------------ the floating start pontoon behind the boats: five pieces, one for each lane
def pontoon(lod):
    """its own middle is s -15; deck 0.30 m over the water, the highest snow 0.35 (the lens flies over it)"""
    M, rng = Mesh(), np.random.default_rng(5)
    WOOD, w0, w1, dark = "M_ToyWood", hexl("#c98a52"), hexl("#b5763f"), hexl("#5a3524")
    sn, lo = hexl("#eef5ff"), hexl("#cfe2f8")
    for n in range(-2, 3):
        x, h, d = n * 4.2, 2.02, 1.30
        c, c2 = ((PURPLE, GOLD), (CORAL, WHITE))[n % 2]
        # the frame with soft edges, one skin all round
        k = 8 if lod == 0 else 4
        ring = lambda o, y: [(x + sx * (h - .16 * (1 - o)) + ax * .16 * o, y, sz * (d - .16 * (1 - o)) + az * .16 * o) for sx, sz, A in ((1, 1, ((1, 0), (.7, .7), (0, 1))), (-1, 1, ((0, 1), (-.7, .7), (-1, 0))), (-1, -1, ((-1, 0), (-.7, -.7), (0, -1))), (1, -1, ((0, -1), (.7, -.7), (1, 0)))) for ax, az in (A[::2] if lod == 0 else A[1:2])]
        prof = [(.6, -.30, PLUM), (.6, .02, PLUM), (1.0, .05, c), (1.0, .22, c), (.55, .30, c)] if lod == 0 else [(1.0, -.30, c), (1.0, .30, c)]
        for (a, ya, ca), (b, yb, cb) in zip(prof, prof[1:]):
            A, B = ring(a, ya), ring(b, yb)
            for i in range(k):
                e = (i + 1) % k
                p = [V(A[i]), V(B[i]), V(B[e]), V(A[e])]
                m = unit(np.cross(p[1] - p[0], p[2] - p[0]))
                if m @ (sum(p) / 4 - V((x, 0, 0))) < 0:
                    p, m = p[::-1], -m
                M.poly(p, m, cb if abs(yb - ya) > .05 else c2, SH)
        top = [V(p) for p in ring(.55 if lod == 0 else 1.0, .30)]
        M.poly(top[::-1] if np.cross(top[1] - top[0], top[2] - top[0])[1] < 0 else top, (0, 1, 0), dark, WOOD)
        # planks
        q = 7 if lod == 0 else 3
        for i in range(q):
            z0, z1 = -1.18 + 2.36 * i / q + .02, -1.18 + 2.36 * (i + 1) / q - .02
            e0, e1 = x - 1.90 + rng.uniform(0, .05), x + 1.90 - rng.uniform(0, .05)
            col = mix(w0, w1, rng.uniform(0, 1))
            box(M, (e0, .295, z0), (e1, .325, z1), col, "YZz" if lod == 0 else "YZ", WOOD)
        if lod == 0:
            for sx in (-1, 1):                                      # two golden mooring knobs at the front of each lane
                p = V((x + sx * 1.55, .325, .92))
                for r0, y0, r1, y1, cc in ((.10, 0, .10, .02, GOLD2), (.10, .02, 0, .025, GOLD)):
                    A = [p + V((math.cos(a) * r0, y0, math.sin(a) * r0)) for a in np.arange(6) * math.pi / 3]
                    B = [p + V((math.cos(a) * r1, y1, math.sin(a) * r1)) for a in np.arange(6) * math.pi / 3]
                    for i in range(6):
                        e = (i + 1) % 6
                        tri_out(M, [A[i], B[i], B[e], A[e]] if r1 else [A[i], p + V((0, y1, 0)), A[e]], p - V((0, .1, 0)), [cc] * (4 if r1 else 3), SH)
            # snow blown together at the back
            m = 7
            back = [V((x - 1.86 + 3.72 * i / m, .322, -1.20)) for i in range(m + 1)]
            g = [[p + V((0, 0, .0)) for p in back], [p + V((0, .034, .10)) for p in back], [p + V((0, .003, .24 + rng.uniform(0, .34) * (0 < i < m))) for i, p in enumerate(back)]]
            M.grid(g, [[sn] * (m + 1), [sn] * (m + 1), [lo] * (m + 1)], "M_ToySnow", flip=True)
        if n < 2:                                                   # joint to the next piece
            box(M, (x + 2.0, .02, -.75), (x + 2.2, .17, -.45), GOLD2, "YzZ")
            box(M, (x + 2.0, .02, .45), (x + 2.2, .17, .75), GOLD2, "YzZ")
    if sum(N[0][1] for P, N, C, m in M.T if m == "M_ToySnow") < 0:
        M.T = [(P[::-1], -N[::-1], C[::-1], m) if m == "M_ToySnow" else (P, N, C, m) for P, N, C, m in M.T]
    return M


def lantern(M, D):
    """the finish's gold on the shady side (he comes from there the whole sprint): lit from inside like a festival dragon, else it turns brown"""
    T, warm = [], hexl("#f08a12")
    for (P, N, C, m), d in zip(M.T, D):
        n, c = N.mean(0), C.mean(0)
        if m == SH and n[2] < -.12 and P[:, 1].mean() > 6.6 and np.abs(P[:, 0]).max() < 12.7 and c[0] > .8 and c[1] > .22 and c[2] < .8 * c[1]:
            C = V([mix(q, warm, .55 * (.5 - .5 * w[1]) + .30 * e) for q, w, e in zip(C, N, d)])
            m = GLOW
        T.append((P, N, C, m))
    M.T = T


def main(path):
    G, tri = L.GLB(), {}
    deep = {SH: hexl("#2a1670"), "M_ToySnow": hexl("#8fb2ea"), "M_ToyWood": hexl("#3a2030")}
    for name, s, make in (("Gate_start", 0, start_gate), ("Gate_finish", 450, finish_gate), ("Pontoon_start", -15, pontoon)):
        x, z, a = L.at(s)
        for lod in (0, 1):
            M = make(lod)
            D = L.dark(M, L.tree([M]), .9, lift=.02)
            if name == "Gate_finish":
                lantern(M, D)
            M.T = [(P, N, C if m == GLOW else V([mix(c, deep[m] if c.max() < .9 or m != SH else mix(deep[m], c, .45), .62 * e ** 1.15) for c, e in zip(C, d)]), m) for (P, N, C, m), d in zip(M.T, D)]
            G.add(name + ("_LOD1" if lod else ""), M, t=(x, 0, z), q=quat(a))
            tri[name + ("_LOD1" if lod else "")] = M.count()
            if "Gate" in name:
                print("   free height under the beam", round(min(P[:, 1].min() for P, _, _, _ in M.T if np.abs(P[:, 0]).max() < 11.9), 2))
            W = L.winding(M)
            if W:
                print("   winding", name, lod, len(W), W[:2])
    G.save(path)
    print("GATES", tri)
    for n, m in zip(G.j["nodes"], G.j["meshes"]):
        lo = np.min([G.j["accessors"][p["attributes"]["POSITION"]]["min"] for p in m["primitives"]], axis=0)
        hi = np.max([G.j["accessors"][p["attributes"]["POSITION"]]["max"] for p in m["primitives"]], axis=0)
        print("  ", n["name"], "from", np.round(lo, 2).tolist(), "to", np.round(hi, 2).tolist())


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1])
