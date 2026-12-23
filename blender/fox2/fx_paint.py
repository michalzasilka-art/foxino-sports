"""Foxino's head, step 3 (plain python): paints his face anew, sharp and clean, in the new unwrap. Where a colour ends comes from his old picture (smoothed in space, left and right the same); eyes, brows, nose and the light are drawn.
python fx_paint.py head3.npz podtex.npy out.npy [shut]   (shut: the same face with closed eyes, for the blink)"""
import sys, numpy as np
from fx_lib import normals, unit
h2 = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]); lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055)
st = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); mixc = lambda a, b, t: a + (b - a) * t[..., None]
SIZE = 2048
def raster(Q, S=SIZE):
    V, F, uv, old = Q['V'], Q['F'], Q['uv'] * S, Q['old']; N = normals(V, F); own = np.full((S, S), -1, np.int32); BC = np.zeros((S, S, 2), np.float32); D = np.full((S, S), 1e9, np.float32)
    for t in range(len(F)):          # every texel up to 5 beside a piece is filled too, so nothing of the neighbour shows at an edge
        q = uv[t]; x0, y0 = np.maximum(np.floor(q.min(0)).astype(int) - 5, 0); x1, y1 = np.minimum(np.ceil(q.max(0)).astype(int) + 5, S - 1); d = (q[1, 1] - q[2, 1]) * (q[0, 0] - q[2, 0]) + (q[2, 0] - q[1, 0]) * (q[0, 1] - q[2, 1])
        if abs(d) < 1e-9: continue
        X, Y = np.meshgrid(np.arange(x0, x1 + 1) + .5, np.arange(y0, y1 + 1) + .5); u = ((q[1, 1] - q[2, 1]) * (X - q[2, 0]) + (q[2, 0] - q[1, 0]) * (Y - q[2, 1])) / d; v = ((q[2, 1] - q[0, 1]) * (X - q[2, 0]) + (q[0, 0] - q[2, 0]) * (Y - q[2, 1])) / d; w = 1 - u - v
        uu = np.maximum(np.stack([u, v, w], -1), 0); uu /= uu.sum(-1, keepdims=True); px = uu @ q; dist = np.hypot(px[..., 0] - X, px[..., 1] - Y); o = D[y0:y1 + 1, x0:x1 + 1]; m = (dist < 5.) & (dist < o)
        if m.any(): o[m] = dist[m]; own[y0:y1 + 1, x0:x1 + 1][m] = t; BC[y0:y1 + 1, x0:x1 + 1][m] = uu[m][:, :2]
    at = own >= 0; t = own[at]; b = BC[at]; b = np.concatenate([b, 1 - b.sum(1, keepdims=True)], 1); g = lambda A_: (A_ * b[..., None]).sum(1).astype(np.float32); return at, t, g(V[F[t]]), unit(g(N[F[t]])).astype(np.float32), g(old[t]), D[at]
def bil(tx, uv):
    h, w = tx.shape[:2]; x = uv[:, 0] * w - .5; y = uv[:, 1] * h - .5; i = np.floor(x).astype(int); j = np.floor(y).astype(int); a = (x - i)[:, None]; b = (y - j)[:, None]; T = lambda q, p: tx[q % h, p % w].astype(np.float32) / 255; return (T(j, i) * (1 - a) + T(j, i + 1) * a) * (1 - b) + (T(j + 1, i) * (1 - a) + T(j + 1, i + 1) * a) * b
class Vox:
    """values spread in space: put() them in, blur, read anywhere. Front and back of thin parts (ears) are kept apart by the way they face"""
    def __init__(s, P, h): s.h = h; s.o = P.min(0) - 6 * h; s.o[0] = -(abs(P[:, 0]).max() + 6 * h); s.n = np.ceil((np.maximum(P.max(0), -s.o * [1, 0, 0]) + 6 * h - s.o) / h).astype(int) + 1; s.n[0] = int(round(-2 * s.o[0] / h)) + 1; s.o[0] = -(s.n[0] - 1) / 2 * h
    def put(s, P, N, vals, sig):
        q = (P - s.o) / s.h; i = np.floor(q).astype(int); f = q - i; f = f.astype(np.float32); k = vals.shape[1]; s.G = []
        for sd in (1, -1):
            wn = np.clip(.5 + sd * N[:, 2] * 1.6, 0, 1); A_ = np.zeros((k + 1, *s.n), np.float32); V1 = np.concatenate([vals, np.ones((len(P), 1), np.float32)], 1) * wn[:, None]
            for c in range(8):
                o = np.array([c >> 2 & 1, c >> 1 & 1, c & 1]); w = np.prod(np.where(o, f, 1 - f), 1); ix = np.ravel_multi_index(tuple((i + o).T), s.n)
                for m in range(k + 1): A_[m] += np.bincount(ix, w * V1[:, m], minlength=int(np.prod(s.n))).reshape(s.n).astype(np.float32)
            r = int(np.ceil(3 * sig / s.h)); g = np.exp(-.5 * (np.arange(-r, r + 1) * s.h / sig) ** 2); g /= g.sum()
            for ax in (1, 2, 3): A_ = sum(np.roll(A_, j - r, ax) * g[j] for j in range(2 * r + 1)).astype(np.float32)
            s.G.append(A_)
        return s
    def mirror(s, where):
        """left and right made the same where `where(y, z)` says so (the grid is symmetric about x = 0)"""
        y = s.o[1] + np.arange(s.n[1]) * s.h; z = s.o[2] + np.arange(s.n[2]) * s.h; w = where(y[:, None], z[None])[None, None]; s.G = [a * (1 - w / 2) + a[:, ::-1] * w / 2 for a in s.G]; return s
    def get(s, P, N):
        q = np.clip((P - s.o) / s.h, 0, s.n - 1.001); i = np.floor(q).astype(int); f = (q - i).astype(np.float32); out = 0
        for sd, A_ in zip((1, -1), s.G):
            wn = np.clip(.5 + sd * N[:, 2] * 1.6, 0, 1)[:, None] + 1e-4; r = 0
            for c in range(8): o = np.array([c >> 2 & 1, c >> 1 & 1, c & 1]); w = np.prod(np.where(o, f, 1 - f), 1)[:, None]; j = i + o; r = r + A_[:, j[:, 0], j[:, 1], j[:, 2]].T * w
            out = out + r * wn
        return out[:, :-1] / np.maximum(out[:, -1:], 1e-9), out[:, -1]
def spline(P, n=14, closed=True):
    P = np.asarray(P, float); m = len(P); o = []
    for i in range(m if closed else m - 1):
        g = lambda k: P[k % m] if closed else P[min(max(k, 0), m - 1)]; a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2)
        for t in np.arange(n) / n: o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(o if closed else o + [P[-1]])
def sdf(X, L, closed=True):
    """distance to a line; inside a closed one it is negative"""
    d = np.full(len(X), 1e9, np.float32); ins = np.zeros(len(X), bool); n = len(L)
    for i in range(n if closed else n - 1):
        a, b = L[i], L[(i + 1) % n]; e = b - a; t = np.clip((X - a) @ e / max(e @ e, 1e-15), 0, 1); q = X - a - t[:, None] * e; d = np.minimum(d, (q * q).sum(1))
        if closed: c = (a[1] > X[:, 1]) != (b[1] > X[:, 1]); ins ^= c & (X[:, 0] < (b[0] - a[0]) * (X[:, 1] - a[1]) / ((b[1] - a[1]) if b[1] != a[1] else 1e-12) + a[0])
    d = np.sqrt(d); return np.where(ins, -d, d) if closed else d
px = lambda *q: np.array([((x - 700) / 5000, .21 - y / 5000) for x, y in q])          # measured on a square-on picture, 5000 pixels = 1
EYE = px((1030, 503), (1108, 530), (1163, 588), (1188, 655), (1184, 718), (1148, 768), (1078, 802), (985, 814), (897, 804), (868, 765), (860, 692), (878, 618), (930, 548)); IRIS = px((974, 686))[0]; RI, RP = .0232, .0138
BROW = px((866, 322), (900, 303), (965, 290), (1050, 294), (1125, 325), (1185, 378), (1222, 434), (1160, 392), (1075, 358), (975, 352), (905, 372), (874, 390)); NOSE = px((705, 838), (762, 846), (806, 880), (820, 922), (792, 962), (748, 1000), (703, 1016), (658, 1000), (614, 962), (586, 922), (600, 880), (644, 846))
LABELS = ('purple', 'orange', 'cream', 'ear', 'other')
def run(npz, texf, S=SIZE, shut=False):
    Q = np.load(npz); tx = np.load(texf); at, tri, P, N, ouv, D = raster(Q, S); kind = Q['kind'][tri]; C = bil(tx, ouv); L = C @ np.array([.299, .587, .114], np.float32); mx = C.max(1); mn = C.min(1); d = mx - mn + 1e-6; r, g, b = C.T
    hue = np.where(mx == r, (60 * (g - b) / d) % 360, np.where(mx == g, 120 + 60 * (b - r) / d, 240 + 60 * (r - g) / d)); sat = d / np.maximum(mx, 1e-6); X = P[:, :2].copy(); X[:, 0] = abs(X[:, 0]); x, y, z = P.T
    front = (N[:, 2] > .05) & (abs(x) < .125) & (y > -.06) & (y < .16) & (z > .03); eye = sdf(X, spline(EYE)); near = front & (eye < .012); brow = sdf(X, spline(BROW)); mouth = front & (kind != 1) & ((z > .085) | ((z > .045) & (y > -.018))) & (y < .012) & (abs(x) < .085) & (y > -.045 + 6 * x * x)
    lab = np.zeros((len(P), 5), np.float32); pu = (hue > 235) & (hue < 335) & (sat > .28); cr = (sat < .42) & (mx > .62) & ((hue < 60) | (hue > 330)); og = (hue > 8) & (hue < 48) & (sat >= .42) & (mx > .45) & (y > .002); inear = og & (y > .085) & (abs(x) > .075) & (z < .042); lab[pu, 0] = 1; lab[cr & ~pu, 2] = 1; lab[og & ~pu & ~inear, 1] = 1; lab[inear & ~pu, 3] = 1
    skip = (lab.sum(1) == 0) | near | (front & (brow < .008)) | mouth | (kind == 1) | (D > .1); ring = front & (kind == 0) & ((brow < .008) | ((eye < .0092) & (eye > -.004))); lab[ring, :] = [1, 0, 0, 0, 0]; use = ~skip | ring; u = np.nonzero(use)[0][::2]
    print('texels', len(P), 'used for the borders', len(u)); W = Vox(P, .0028).put(P[u], N[u], lab[u], .0030); hairy = lambda Y, Z: st(.150, .135, Y); W.mirror(hairy); fld, wt = W.get(P, N)
    # shade of the old picture against the average of its colour: soft light and strokes stay, spots go
    who = lab.argmax(1); ok = use & (lab.sum(1) > 0); avg = np.array([L[ok & (who == k)].mean() if (ok & (who == k)).any() else .5 for k in range(5)]); rel = np.clip(L / avg[who], .45, 1.7)[:, None]; so = Vox(P, .0040).put(P[ok][::2], N[ok][::2], rel[ok][::2].astype(np.float32), .0075).mirror(hairy).get(P, N)[0][:, 0]; fi = np.where(ok, rel[:, 0] / np.maximum(so, .2), 1.)
    # ---------- colours
    pal = {k: lin(h2(v)) for k, v in dict(pu0='5A2596', pu1='8A3CCB', pu2='A95BE0', or0='D2430A', or1='FF6F10', or2='FF9430', cr0='E2A878', cr1='FFDDB6', cr2='FFECD2', ea0='C23A0A', ea1='FF6A18').items()}
    k = np.clip((y + .05) / .33, 0, 1); so = np.minimum(so, 1.12); sh = np.clip(.5 + (so - 1) * 1.1 + (fi - 1) * .55 + (k - .5) * .30, 0, 1); three = lambda a, m, c, t: np.where((t < .5)[:, None], mixc(a, m, np.clip(t * 2, 0, 1)), mixc(m, c, np.clip(t * 2 - 1, 0, 1)))
    pu_c = three(pal['pu0'], pal['pu1'], pal['pu2'], sh); hairk = st(.125, .16, y) * (abs(x) < .11); or_c = three(pal['or0'], pal['or1'], pal['or2'], np.clip(sh + .04 + hairk * ((fi - 1) * .9 + (so - 1) * .8), 0, 1)); cr_c = three(pal['cr0'], pal['cr1'], pal['cr2'], np.clip(.62 + (so - 1) * 1.6 + (fi - 1) * .4 - st(-.01, -.06, y) * .30, 0, 1)); ea_c = mixc(pal['ea0'], pal['ea1'], np.clip(.55 + (so - 1) * 1.6 + (fi - 1) * .6, 0, 1))
    w = np.maximum(fld[:, :4], 0) + 1e-6; w = w / w.max(1, keepdims=True); w = w ** 14; w /= w.sum(1, keepdims=True); Cx = pu_c * w[:, :1] + or_c * w[:, 1:2] + cr_c * w[:, 2:3] + ea_c * w[:, 3:4]
    # neck and under the chin: cream in front, purple behind
    nk = kind == 1; t = st(-.008, .008, z - .012 - .35 * abs(x) + .02 * st(-.02, -.05, y)); sk = np.clip(.42 + (k - .1) * .4, 0, 1); Cn = mixc(three(pal['pu0'], pal['pu1'], pal['pu2'], sk * .8), three(pal['cr0'], pal['cr1'], pal['cr2'], sk + .05), t); Cx = np.where(nk[:, None], Cn, Cx)
    # the mouth: his own picture, a little cleaner and richer
    mo = np.where(mouth, st(.075, .062, abs(x)) * st(.012, .004, y - .9 * abs(x) * 0) , 0.); dark = np.clip(1.05 - L * 1.02 - .0, 0, 1); inside = mouth & ((L < .60) | (sat > .55) | ((sat < .16) & (mx > .5))); IN = Vox(P, .0016).put(P[mouth & (D < .1)], N[mouth & (D < .1)], inside[mouth & (D < .1)][:, None].astype(np.float32), .0011) if mouth.any() else None
    mi = np.where(mouth, IN.get(P, N)[0][:, 0], 0.); mi = st(.38, .62, mi) * mouth; Cm = lin(np.clip((C - .5) * 1.12 + .5, 0, 1)); teeth = (sat < .22) & (mx > .55); Cm = np.where(teeth[:, None], mixc(Cm, np.broadcast_to(lin(h2('FFF6E6')), Cm.shape), np.full(len(P), .7)), Cm); Cx = mixc(Cx, Cm, mi)
    aa = .00035          # half a pixel of the finished picture
    cov = lambda q: np.clip(.5 - q / (2 * aa), 0, 1) * front
    # brows
    Cx = mixc(Cx, np.broadcast_to(lin(h2('260630')), Cx.shape), np.clip(.5 - brow / .0014, 0, 1) * front)
    # soft shadow round the eyes, then the lid line, the white, the iris
    Cx = Cx * (1 - .34 * np.exp(-np.maximum(eye, 0) / .0055) * front)[:, None]; top = st(-.012, .030, y - .078 + .12 * (X[:, 0] - .065)); lid = .0014 + .0022 * top; Cx = mixc(Cx, np.broadcast_to(lin(h2('2A0C38')), Cx.shape), cov(eye - lid))
    wh = mixc(np.broadcast_to(lin(h2('FFFDF8')), Cx.shape), np.broadcast_to(lin(h2('C6BEE4')), Cx.shape), np.clip(np.exp(eye / .0050) * (.35 + .75 * top), 0, 1)); e = X - IRIS; R = np.hypot(e[:, 0], e[:, 1]); up = np.clip(.5 + e[:, 1] / (2 * RI), 0, 1)
    ir = three(lin(h2('92EA84')), lin(h2('34B455')), lin(h2('116C40')), up); an = np.arctan2(e[:, 1], e[:, 0]); ray = .5 + .5 * np.sin(an * 23 + 1.7 * np.sin(an * 5)); ir = ir * (.90 + .20 * ray * st(RP, RI * .8, R))[:, None]; ir = mixc(ir, np.broadcast_to(lin(h2('064228')), ir.shape), st(RI * .84, RI * 1.0, R)); ir = mixc(ir, np.broadcast_to(lin(h2('0C0A14')), ir.shape), np.clip(.5 - (R - RP) / .0010, 0, 1)); wh = mixc(wh, ir * (1 - .45 * top * np.exp(eye / .006))[:, None], np.clip(.5 - (R - RI) / (2 * aa), 0, 1))
    for (hx, hy), hr, a in (((.0098, .0100), .0050, 1.), ((-.0085, -.0098), .0026, .85)): dd = np.hypot(P[:, 0] - np.sign(P[:, 0]) * IRIS[0] - hx, P[:, 1] - IRIS[1] - hy); wh = mixc(wh, np.broadcast_to(lin(h2('FFFFFF')) * .97, wh.shape), np.clip(.5 - (dd - hr) / .0009, 0, 1) * a)
    if not shut: Cx = mixc(Cx, wh, cov(eye))
    else:          # the blink: a round purple lid, its lash line low down
        q = (X[:, 0] - .0648) / .0325; yl = .0590 + .0105 * abs(q) ** 2.2 - .0015 * q; up = (P[:, 1] - yl) / .045; lc = three(pal['pu0'], pal['pu1'], pal['pu2'], np.clip(.50 + .42 * np.sin(np.clip(up, 0, 1) * np.pi) - .35 * (up < 0), 0, 1)); Cx = mixc(Cx, lc, np.clip(.5 - (eye - .0035) / .003, 0, 1) * front); Cx = Cx * (1 - .30 * np.exp(-((eye + .001) / .0022) ** 2) * (up > .55) * front)[:, None]
        wl = .0026 * (1 - .5 * np.clip(abs(q), 0, 1) ** 3); Cx = mixc(Cx, np.broadcast_to(lin(h2('2A0C38')), Cx.shape), np.clip(.5 - (abs(P[:, 1] - yl) - wl) / .0008, 0, 1) * (abs(q) < 1.04) * front)
    # nose
    no = sdf(P[:, :2], spline(NOSE)); nm = np.clip(.5 - no / .0010, 0, 1) * (N[:, 2] > -.4) * (z > .105) * (y < .05) * (y > -.002); nc = three(lin(h2('4A0F22')), lin(h2('8A2438')), lin(h2('B5455A')), np.clip((y - .008) / .034, 0, 1)); gl = np.exp(-(((x + .004) / .0085) ** 2 + ((y - .0335) / .0032) ** 2)); nc = nc + gl[:, None] * np.array([.55, .42, .42]); nst = np.minimum(np.hypot((abs(x) - .0105) / 1.5, y - .0195), 1) - .0021; nc = mixc(nc, np.broadcast_to(lin(h2('2A0614')), nc.shape), np.clip(.5 - nst / .0010, 0, 1)); Cx = mixc(Cx, nc, nm)
    Cx = Cx * (1 - .30 * np.exp(-np.maximum(no, 0) / .003) * (nm < .5) * (z > .10) * front)[:, None]
    I = np.zeros((S, S, 3), np.float32); I[at] = np.clip(Cx, 0, 1); return I, at
if __name__ == '__main__':
    I, at = run(sys.argv[1], sys.argv[2], shut='shut' in sys.argv); S = SIZE; w = at.astype(np.float32); h = S // 2; q = I.reshape(h, 2, h, 2, 3).sum((1, 3)); c = w.reshape(h, 2, h, 2).sum((1, 3)); J = q / np.maximum(c, 1)[..., None]; fill = c > 0
    for _ in range(8):          # a margin round every piece
        a = np.zeros_like(J); n = np.zeros(fill.shape, np.float32)
        for s in ((0, 1), (0, -1), (1, 0), (-1, 0)): a += np.roll(J * fill[..., None], s, (0, 1)); n += np.roll(fill, s, (0, 1))
        k = ~fill & (n > 0); J[k] = a[k] / n[k][:, None]; fill |= k
    J[~fill] = lin(h2('8A3CCB')); np.save(sys.argv[3], (np.clip(srgb(J), 0, 1) * 255 + .5).astype(np.uint8)); print('done', J.shape)
