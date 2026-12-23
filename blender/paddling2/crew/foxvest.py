"""Foxino's life vest of the Paddling poster, fitted to the shipped body (penalty/models/foxino-football.glb, unchanged): python foxvest.py <body.glb> <out.glb>
Orange padded panels, V neck, two dark violet straps with buckles in the seams, white reflecting patches on the chest, a darker binding round every edge, armholes wide open.
One mesh, colours in the points, JOINTS_0 / WEIGHTS_0 numbered like the body's own skeleton, no skin in the file (the game binds it, as foxgear.glb)."""
import json, os, struct, sys
sys.dont_write_bytecode = True; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np
import foxlook as F
from pc_lib import corners, rays, unit, lin, hx
BODY, OUT = sys.argv[1:3]
PAL = dict(orange='FF7A14', panel='F0640C', seam='B8400A', bind='C94A08', inner='8A3208', lining='B4480E', strap='2C1C52', strap2='1E143C', buckle='3A2A66', clip='5A4890', white='F4F2FA', white2='D8D4E8', zip='A33A0A')
CX = .088

# ---- the body
B = F.mesh(BODY); nm = [B['j']['nodes'][k]['name'].split(':')[-1] for k in B['j']['skins'][0]['joints']]; P = B['POSITION'].astype(float); I = B['I']; W = np.zeros((len(P), len(nm)))
for k in range(4): np.add.at(W, (np.arange(len(P)), B['JOINTS_0'][:, k].astype(int)), B['WEIGHTS_0'][:, k])
W /= W.sum(1, keepdims=True); has = lambda *s: W[:, [i for i, x in enumerate(nm) if any(q in x for q in s)]].sum(1); arm, low, head, leg = has('Arm', 'Hand'), has('ForeArm', 'Hand'), has('Head'), has('Leg', 'Foot', 'Toe'); c = P[I].mean(1)
TAIL = (c[:, 2] < .128) & (c[:, 1] < .5); TOR = I[(arm[I].mean(1) < .5) & (head[I].mean(1) < .5) & ~TAIL & (c[:, 1] > .36)]; SHO = I[(low[I].mean(1) < .3) & (head[I].mean(1) < .5) & ~TAIL & (c[:, 1] > .36)]


def ray(o, d, T, first=False):
    a, b, q3 = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]; e1, e2 = b - a, q3 - a; p = np.cross(d, e2); dt = (e1 * p).sum(1); ok = np.abs(dt) > 1e-14; iv = 1 / np.where(ok, dt, 1); s = o - a; u = (s * p).sum(1) * iv; q = np.cross(s, e1); v = (q * d).sum(1) * iv; t = (e2 * q).sum(1) * iv
    ok &= (u > -1e-6) & (v > -1e-6) & (u + v < 1.00001) & (t > 0); return (t[ok].min() if first else t[ok].max()) if ok.any() else np.nan


# ---- the torso as a smooth barrel: radius over angle and height (holes closed, small dents ignored, never inside the shirt)
AZ, YY = np.arange(0, 360, 6), np.arange(.41, .561, .01); zc = .207
R0 = np.array([[ray(np.array([CX, y, zc]), np.array([np.sin(np.radians(a)), 0, np.cos(np.radians(a))]), TOR) for a in AZ] for y in YY])
for r in R0: ok = np.isfinite(r); r[~ok] = np.interp(AZ[~ok], np.r_[AZ[ok] - 360, AZ[ok], AZ[ok] + 360], np.tile(r[ok], 3))
R0 = (R0 + R0[:, -np.arange(len(AZ)) % len(AZ)]) / 2; S = R0.copy()
for _ in range(6): S = (np.roll(S, 1, 1) + 2 * S + np.roll(S, -1, 1)) / 4; S = (np.vstack([S[:1], S[:-1]]) + 2 * S + np.vstack([S[1:], S[-1:]])) / 4; S = np.maximum(S, R0 - .001)


def barrel(a, y):
    a = a % 360; i = a / 6; i0 = int(i) % len(AZ); f = i - int(i); j = np.clip((y - YY[0]) / .01, 0, len(YY) - 1.001); j0 = int(j); g = j - j0; r = (S[j0, i0] * (1 - f) + S[j0, (i0 + 1) % len(AZ)] * f) * (1 - g) + (S[j0 + 1, i0] * (1 - f) + S[j0 + 1, (i0 + 1) % len(AZ)] * f) * g; t = np.radians(a)
    return np.array([CX + r * np.sin(t), y, zc + r * np.cos(t)])


def flat(x, y, side):
    """a point of the chest (side 1) or the back (-1), left and right alike"""
    q = [ray(np.array([CX + s * abs(x), y, zc if side < 0 else .195]), np.array([0, 0, float(side)]), SHO) for s in (1, -1)]; return np.array([CX + x, y, (zc if side < 0 else .195) + side * np.nanmax(q)])


def top(x, z): q = [ray(np.array([CX + s * abs(x), .52, z]), np.array([0, 1., 0]), SHO) for s in (1, -1)]; return np.array([CX + x, .52 + np.nanmax(q), z])


# ---- the net: every point = its place on the shirt and how far the vest stands off there
V, OFF, Q, KEY = [], [], [], {}
def pt(k, p, d):
    if k not in KEY: KEY[k] = len(V); V.append(p); OFF.append(d)
    return KEY[k]
def quad(a, b, c_, d, col): Q.append(((a, b, c_, d), col))


COLS = [4, 27, 50, 71, 91, 110, 128, 146, 164, 180, 196, 214, 232, 250, 269, 289, 310, 333, 356]; NC = len(COLS)
hem = lambda a: .417 + .017 * (.5 + .5 * np.cos(np.radians(a)))                                  # (the front a little higher: he sits)
ROWS = [(0, .0135), (.010, .0195), (.0195, .0128), 'strap', (.0325, .0128), (.044, .0200), (.0555, .0128), 'strap', (.0685, .0128), (.081, .0200), (.0925, .0135), (.0955, .0135), (.106, .0170)]     # over the hem: height, stand-off
SIDE = lambda a: np.clip((np.cos(np.radians(2 * (a - 92 if a < 180 else a - 268))) - .72) / .28, 0, 1)      # 1 under the arm
yr = lambda h, a: hem(a) + h * (.530 - .016 * SIDE(a) * (h > .09) - hem(a)) / .106; STR = []
BUMP = lambda a: .0075 * np.exp(-((abs((a + 180) % 360 - 180) - 118) / 14) ** 2)               # behind the armpit his shirt follows the arm: more room there
prev = None; k = 0
for r in ROWS:
    if r == 'strap': STR.append(prev); prev = None; continue
    row = [pt(('r', k, i), barrel(a, yr(r[0], a)), r[1] - (.0035 if i in (0, NC - 1) else 0) + .005 * SIDE(a) * (r[0] > .06) + (BUMP(a) if .05 < r[0] < .1 else 0)) for i, a in enumerate(COLS)]
    if prev is not None:
        groove = r[0] == .0955
        for i in range(NC): j = (i + 1) % NC; quad(prev[i], prev[j], row[j], row[i], 'zip' if i == NC - 1 else 'seam' if groove else ('orange' if k < 12 else 'panel') if (i in (0, 1, NC - 2, NC - 3) or 5 < i < 12) else 'panel')
    prev = row; k += 1
TOPR = prev
ROWSET = set(range(len(V)))
# chest and shoulders: three points wide on each side, over the shoulder, down the back
for s in (1, -1):
    c_ = lambda i: TOPR[i] if s > 0 else TOPR[NC - 1 - i]; f = lambda a, b, c1, d, col: quad(a, b, c1, d, col) if s > 0 else quad(b, a, d, c1, col); last = [c_(0), c_(1), c_(2)]
    FR = [(.553, (.013, .032, .053), (.0135, .0195, .0135)), (.578, (.024, .040, .056), (.0130, .0190, .0130))]
    for n, (y, xs, ds) in enumerate(FR):
        row = [pt(('f', s, n, i), flat(s * x, y, 1), d) for i, (x, d) in enumerate(zip(xs, ds))]; [f(last[i], last[i + 1], row[i + 1], row[i], 'orange') for i in (0, 1)]; last = row
    for n, (z, xs) in enumerate([(.212, (.032, .044, .0565)), (.187, (.034, .045, .0570)), (.162, (.034, .045, .0565))]):
        row = [pt(('t', s, n, i), top(s * x, z), d) for i, (x, d) in enumerate(zip(xs, (.0105, .0150, .0105)))]; [f(last[i], last[i + 1], row[i + 1], row[i], 'orange') for i in (0, 1)]; last = row
    BK = [(.587, (.0275, .042, .0560), (.0135, .0185, .0130)), (.555, (.021, .040, .0545), (.0190, .0195, .0135))]
    mid = None
    for n, (y, xs, ds) in enumerate(BK):
        row = [pt(('b', s, n, i), flat(s * x, y, -1), d) for i, (x, d) in enumerate(zip(xs, ds))]; m = pt(('bm', n), flat(0, y + (-.012 if n == 0 else 0), -1), (.0135, .0190)[n]); [f(last[i], last[i + 1], row[i + 1], row[i], 'orange') for i in (0, 1)]
        if mid is not None: f(mid, last[0], row[0], m, 'orange')
        last, mid = row, m
    row = [c_(8), c_(7), c_(6)]; [f(last[i], last[i + 1], row[i + 1], row[i], 'orange') for i in (0, 1)]; f(mid, last[0], row[0], c_(9), 'orange')
V, OFF = np.array(V), np.array(OFF)


def normals(v, fs):
    n = np.zeros_like(v)
    for f in fs: q = np.cross(v[f[2]] - v[f[0]], v[f[3]] - v[f[1]]); n[list(f)] += unit(q) if np.linalg.norm(q) > 1e-12 else 0
    return unit(n)


FS = [q for q, _ in Q] + [(a, b, c1, d) for lo in STR for i in range(NC) for a, b, c1, d in [(lo[i], lo[(i + 1) % NC], KEY[('r', 3 if lo is STR[0] else 6, (i + 1) % NC)], KEY[('r', 3 if lo is STR[0] else 6, i)])]]; NN = normals(V, FS)
if np.mean([(NN[i] @ (V[i] - [CX, V[i][1], zc])) for i in TOPR]) < 0: raise SystemExit('inside out')
X = V + NN * OFF[:, None]


class Bit:
    def __init__(s, name, v, f, col, deg): s.name, s.v, s.f, s.col, s.deg, s.nrm = name, np.array(v, float), np.array(f), list(col), deg, None


def tri(qs, v):
    T, C = [], []
    for (a, b, c1, d), col in qs:
        if np.linalg.norm(v[a] - v[c1]) <= np.linalg.norm(v[b] - v[d]): T += [(a, b, c1), (a, c1, d)]
        else: T += [(a, b, d), (b, c1, d)]
        C += [col, col]
    return T, C


T, C = tri(Q, X); BITS = [Bit('panels', X, T, C, 70)]
# the binding: round every open edge (hem, armholes, neck) a rounded lip down to the shirt
E = {}
for f in FS:
    for i in range(4): E[(f[i], f[(i + 1) % 4])] = f
open_ = {a: b for (a, b) in E if (b, a) not in E}; loops = []
while open_:
    a = next(iter(open_)); l = [a]; b = open_.pop(a)
    while b != l[0]: l.append(b); b = open_.pop(b)
    loops.append(l)
bv, bq = [], []
for l in loops:
    n = len(l); o = len(bv)
    for i, a in enumerate(l): t = unit(X[l[(i + 1) % n]] - X[l[i - 1]]); out = unit(np.cross(t, NN[a])); bv += [X[a], V[a] + NN[a] * OFF[a] * .62 + out * .0045, V[a] - NN[a] * .003 + out * .0030]
    for i in range(n): a, b = o + 3 * i, o + 3 * ((i + 1) % n); bq += [((b, a, a + 1, b + 1), 'bind'), ((b + 1, a + 1, a + 2, b + 2), 'inner')]
bv = np.array(bv); T, C = tri(bq, bv); BITS.append(Bit('binding', bv, T, C, 50))
# the lining: the inner side of chest, back and shoulders down to the upper strap. With an arm forward the hole stands open, and there is cloth to see and not the water behind him
ROWA = [KEY[('r', 6, i)] for i in range(NC)]; up_ = [(q, c1) for q, c1 in Q if not all(k in ROWSET for k in q)]; lv = V - NN * .003; ed = [a for l in loops for a in l]; lv[ed] = bv[2::3]          # (its edge is the inner edge of the binding: no slit between them)
T, C = tri([((q[0], q[3], q[2], q[1]), 'lining') for q, _ in up_] + [((ROWA[i], TOPR[i], TOPR[(i + 1) % NC], ROWA[(i + 1) % NC]), 'lining') for i in range(NC)], lv); BITS.append(Bit('lining', lv, T, C, 60))
# the straps: a flat belt in each seam, over the edges of the panels
for lo in STR:
    hi = [KEY[('r', 3 if lo is STR[0] else 6, i)] for i in range(NC)]; v, q = [], []
    for i in range(NC): m, e = (V[lo[i]] + V[hi[i]]) / 2, (V[hi[i]] - V[lo[i]]) / 2; n = unit(NN[lo[i]] + NN[hi[i]]); w = .0127 + (BUMP(COLS[i]) if lo is STR[1] else 0); v += [m - e * 1.02 + n * (w - .003), m - e * .92 + n * (w + .0022), m + e * .92 + n * (w + .0022), m + e * 1.02 + n * (w - .003)]
    for i in range(NC): a, b = 4 * i, 4 * ((i + 1) % NC); q += [((a, b, b + 1, a + 1), 'strap2'), ((a + 1, b + 1, b + 2, a + 2), 'strap'), ((a + 2, b + 2, b + 3, a + 3), 'strap2')]
    v = np.array(v); T, C = tri(q, v); BITS.append(Bit('strap', v, T, C, 35))
    # the buckle in front: a rounded block with a lighter clip
    ctr = (v[1] + v[2] + v[4 * (NC - 1) + 1] + v[4 * (NC - 1) + 2]) / 4; up = unit(v[2] - v[1]); n = unit(np.cross(np.array([1., 0, 0]), up)); r = np.cross(up, n)

    def block(cx, w, h, d, z, col, side, ch=.0022):
        o = ctr + r * cx + n * z; v = [o + r * sx * w + up * sy * h - n * .003 for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + [o + r * sx * w + up * sy * h + n * (d - ch) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + [o + r * sx * (w - ch) + up * sy * (h - ch) + n * d for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        q = [((i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i), side) for i in range(4)] + [((4 + i, 4 + (i + 1) % 4, 8 + (i + 1) % 4, 8 + i), side) for i in range(4)] + [((8, 9, 10, 11), col)]; v = np.array(v); T, C = tri(q, v); BITS.append(Bit('buckle', v, T, C, 20))
    block(0, .0145, .0085, .0062, 0, 'buckle', 'strap2'); block(0, .0050, .0050, .0085, 0, 'clip', 'buckle', .0015)
# the white patches: they lie on the padded panel like a sticker with a thickness; two on the chest, a long stripe over the back (seen in the whole race)
def patch(xs, ys, side):
    v, n, nx = [], [], len(xs)
    for y in ys:
        for x in xs:
            o = np.array([CX + x, y, 0]); best = None
            for a, b, c1 in BITS[0].f:                                                             # where a ray along z meets the panel
                A, B_, C1 = X[a], X[b], X[c1]; nn = np.cross(B_ - A, C1 - A)
                if nn[2] * side <= 1e-9: continue
                z = A[2] - (nn[0] * (o[0] - A[0]) + nn[1] * (o[1] - A[1])) / nn[2]; p = np.array([o[0], o[1], z])
                if all(np.cross(e1 - e0, p - e0) @ nn >= -1e-10 for e0, e1 in ((A, B_), (B_, C1), (C1, A))) and (best is None or z * side > best[0] * side): best = (z, unit(nn))
            v.append([o[0], o[1], best[0]]); n.append(best[1])
    v, n = np.array(v), np.array(n); v2 = np.r_[v - n * .0015, v + n * .0024]; o6 = len(v); q = [((o6 + i, o6 + i + 1, o6 + nx + i + 1, o6 + nx + i), 'white') for i in range(nx - 1)]; rim = list(range(nx)) + list(range(2 * nx - 1, nx - 1, -1)); q += [((rim[i], rim[(i + 1) % len(rim)], o6 + rim[(i + 1) % len(rim)], o6 + rim[i]), 'white2') for i in range(len(rim))]
    if side * (xs[-1] - xs[0]) < 0: q = [((b, a, d, c1), col) for (a, b, c1, d), col in q]
    T, C = tri(q, v2); BITS.append(Bit('patch', v2, T, C, 30))


for s in (1, -1): patch([s * x for x in (.0235, .032, .040, .0485)], (.5545, .5675), 1)
patch((-.046, -.040, -.030, -.021, 0, .021, .030, .040, .046), (.5455, .5585), -1)

# ---- the bones: as the shirt under it, but the arms only pull a little
def near(p, T):
    a, ab, ac = P[T[:, 0]], P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]; best = None                 # nearest point: inside the triangle or on its edges
    n = np.cross(ab, ac); nn = (n * n).sum(1); w = p - a; g = (np.cross(ab, w) * n).sum(1) / nn; b = (np.cross(w, ac) * n).sum(1) / nn; ins = (g >= 0) & (b >= 0) & (g + b <= 1); d = np.where(ins, np.abs((w * n).sum(1)) / np.sqrt(nn), 9.); i = d.argmin(); best = (d[i], T[i], np.array([1 - b[i] - g[i], b[i], g[i]]))
    for e in ((0, 1), (1, 2), (2, 0)):
        A, D = P[T[:, e[0]]], P[T[:, e[1]]] - P[T[:, e[0]]]; t = np.clip(((p - A) * D).sum(1) / np.maximum((D * D).sum(1), 1e-18), 0, 1); d = np.linalg.norm(A + D * t[:, None] - p, axis=1); i = d.argmin()
        if d[i] < best[0]: u = np.zeros(3); u[e[0]], u[e[1]] = 1 - t[i], t[i]; best = (d[i], T[i], u)
    return best


ARMK = float(os.environ.get('ARMK', .25)); ix = {n: i for i, n in enumerate(nm)}
def bones(p):
    d, t, u = near(p, SHO); w = (W[t] * u[:, None]).sum(0)
    for s in ('Left', 'Right'):
        for b in [i for i, n in enumerate(nm) if n.startswith(s) and ('Arm' in n or 'Hand' in n)]: x = w[b]; w[b] = 0; w[ix[s + 'Arm']] += 0; w[ix['Spine2']] += x * (1 - ARMK); w[ix[s + 'Shoulder']] += x * ARMK
        for b in [i for i, n in enumerate(nm) if n.startswith(s) and ('Leg' in n or 'Foot' in n or 'Toe' in n)]: w[ix['Hips']] += w[b]; w[b] = 0
    w[ix['Spine2']] += w[ix['Neck']] + w[ix['Head']]; w[ix['Neck']] = w[ix['Head']] = 0; return w


# the net first, made even; then every piece takes its bones from the net's nearest points
WN = np.array([bones(p) for p in V]); nb = [set() for _ in V]
for f in FS: [nb[f[i]].update((f[(i + 1) % 4], f[i - 1])) for i in range(4)]
mir = np.array([np.linalg.norm(V - (np.array([2 * CX, 0, 0]) + p * [-1, 1, 1]), axis=1).argmin() for p in V]); sw = [ix[n.replace('Left', '#').replace('Right', 'Left').replace('#', 'Right')] for n in nm]
for _ in range(3): WN = np.array([WN[i] * .5 + WN[list(nb[i])].mean(0) * .5 for i in range(len(V))]); WN = (WN + WN[mir][:, sw]) / 2


def wear(p): d = np.linalg.norm(X - p, axis=1); i = np.argsort(d)[:3]; k = 1 / (d[i] + 1e-5) ** 2; return (WN[i] * k[:, None]).sum(0) / k.sum()


# ---- one mesh: normals, soft shade in the creases, colours
P0, N0, C0, W0, F0 = [], [], [], [], []; n0 = 0; rng = np.random.default_rng(3); H = unit(rng.normal(size=(48, 3))); ALL = np.concatenate([b.v[b.f] for b in BITS] + [P[SHO]]); VIO = lin(hx('6A3FC0')); cnt = {}
for b in BITS:
    v, m, c1, src, f = corners(b); w = WN[src] if b.name == 'panels' else np.array([wear(p) for p in v]); w = np.tile(w.mean(0), (len(w), 1)) if b.name == 'buckle' else w; ao = np.zeros(len(v))
    for i in range(len(v)): d = H[(H @ m[i]) > .15]; ao[i] = (rays(np.tile(v[i] + m[i] * .003, (len(d), 1)), d, ALL, .09) * (d @ m[i])).sum() / (d @ m[i]).sum()
    base = np.array([lin(hx(PAL[k])) for k in c1]); a = np.clip(ao * .9, 0, .7)[:, None]; P0.append(v); N0.append(m); C0.append(base * (1 - a + a * (.35 + .65 * VIO / VIO.max()))); W0.append(w); F0.append(f + n0); n0 += len(v); cnt[b.name] = cnt.get(b.name, 0) + len(f)
P0, N0, C0, W0, F0 = (np.concatenate(x) for x in (P0, N0, C0, W0, F0)); jo = np.argsort(-W0, 1)[:, :4]; we = np.take_along_axis(W0, jo, 1); we = np.where(we < .02, 0, we); we /= we.sum(1, keepdims=True); jo = np.where(we > 0, jo, 0)
parts = [P0.astype('<f4'), N0.astype('<f4'), np.clip(C0, .003, .97).astype('<f4'), jo.astype('u1'), we.astype('<f4'), F0.reshape(-1).astype('<u2')]; views, B_, o = [], bytearray(), 0
for p in parts: views.append(dict(buffer=0, byteOffset=len(B_), byteLength=p.nbytes)); B_.extend(p.tobytes()); B_.extend(b'\0' * (-len(B_) % 4))
n = len(P0); acc = [dict(bufferView=i, componentType=ct, count=c1, type=t) for i, (ct, c1, t) in enumerate(((5126, n, 'VEC3'), (5126, n, 'VEC3'), (5126, n, 'VEC3'), (5121, n, 'VEC4'), (5126, n, 'VEC4'), (5123, F0.size, 'SCALAR')))]; acc[0].update(min=[float(x) for x in parts[0].min(0)], max=[float(x) for x in parts[0].max(0)])
js = json.dumps(dict(asset=dict(version='2.0', generator='foxvest.py'), scene=0, scenes=[dict(nodes=[0])], nodes=[dict(name='FoxVest', mesh=0)], meshes=[dict(name='FoxVest', primitives=[dict(attributes=dict(POSITION=0, NORMAL=1, COLOR_0=2, JOINTS_0=3, WEIGHTS_0=4), indices=5, material=0)])], materials=[dict(name='M_Toy', pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=.6))], accessors=acc, bufferViews=views, buffers=[dict(byteLength=len(B_))]), separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4)
open(OUT, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(B_)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(B_), 0x004E4942) + bytes(B_))
print('foxvest', len(F0), 'triangles', n, 'points', cnt, 'edges', [len(l) for l in loops], os.path.getsize(OUT), 'bytes; bones', {nm[i]: round(float(W0[:, i].mean()), 3) for i in np.argsort(-W0.mean(0))[:7]})
