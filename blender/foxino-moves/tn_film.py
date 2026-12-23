"""python tn_film.py <folder of tn_sim.mjs> out.png [cols] [width] [game|fox|rob] [from,to,...]: draws the pictures that tn_sim.mjs wrote down (SHOTS=...), through the lens the game had at that moment.
game = the whole picture as on the phone; fox / rob = the same lens, turned to him and zoomed in; side = from his side, 5 m away"""
import json, sys, os
from fm_draw import *
import zlib
ROOT = os.path.normpath(os.path.join(HERE, '../..'))
KITS = dict(violet=dict(shirt='ffffff', trim='8d3df0', shorts='ffffff', socks='ffffff', boots='a44cf2'), orange=dict(shirt='ff8a2c', trim='ffffff', shorts='ffffff', socks='ffffff', boots='ff7d22'))
def mask_png(p):
    b = open(p, 'rb').read(); o = 8; d = b''
    while o < len(b):
        n = int.from_bytes(b[o:o + 4], 'big'); k = b[o + 4:o + 8]; c = b[o + 8:o + 8 + n]; o += 12 + n
        if k == b'IHDR': w, h, bits, typ = int.from_bytes(c[:4], 'big'), int.from_bytes(c[4:8], 'big'), c[8], c[9]
        if k == b'PLTE': pal = np.frombuffer(c, np.uint8).reshape(-1, 3)
        if k == b'IDAT': d += c
    ch = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[typ]; raw = np.frombuffer(zlib.decompress(d), np.uint8); bw = (w * ch * bits + 7) // 8; raw = raw.reshape(h, bw + 1); out = np.zeros((h, bw), np.uint8); bpp = max(1, ch * bits // 8)
    for y in range(h):
        f, r = raw[y, 0], raw[y, 1:].astype(int); up = out[y - 1].astype(int) if y else np.zeros(bw, int)
        if f == 0: v = r
        elif f == 2: v = r + up
        else:
            v = np.zeros(bw, int)
            for x in range(bw):
                a = v[x - bpp] if x >= bpp else 0; u = up[x]; c = up[x - bpp] if x >= bpp else 0
                if f == 1: q = a
                elif f == 3: q = (a + u) // 2
                else: pa, pb, pc = abs(u - c), abs(a - c), abs(a + u - 2 * c); q = a if pa <= pb and pa <= pc else u if pb <= pc else c
                v[x] = (r[x] + q) & 255
        out[y] = v & 255
    if bits < 8: out = np.unpackbits(out, axis=1).reshape(h, -1, bits); out = (out * (1 << np.arange(bits)[::-1])).sum(-1)[:, :w]; out = out if typ == 3 else out * (255 // (2 ** bits - 1))
    else: out = out.reshape(h, w, ch)[..., 0]
    return pal[out][..., 0] if typ == 3 else out
def kitted(px, kit):
    """setKit() of foxino-glb.js"""
    m = mask_png(os.path.join(ROOT, 'penalty/models/kit-mask.png')); h, w = px.shape[:2]; m = m[(np.arange(h) * m.shape[0] // h)][:, (np.arange(w) * m.shape[1] // w)]; m = np.round(m / 40.).astype(int); o = px[..., :3].astype(float); l = o @ [.299, .587, .114]
    for i, n in enumerate(('shirt', 'trim', 'shorts', 'socks', 'boots')):
        k = m == i + 1
        if k.any(): c = np.array([int(KITS[kit][n][j:j + 2], 16) for j in (0, 2, 4)], float); o[k] = np.minimum(255, c * ((l[k] / l[k].mean()) ** .85)[:, None])
    return o.astype(np.uint8)
def quad(x0, z0, x1, z1, col, y=.004): V = np.array([[x0, y, z0], [x1, y, z0], [x1, y, z1], [x0, y, z1]], float); return V, np.tile([0, 1., 0], (4, 1)), np.array([[0, 2, 1], [0, 3, 2]]), np.tile(K.lin(K.h2(col)), (4, 1)), 0.
def bar(a, b, r, col): return tube([np.array(a, float), (np.array(a, float) + b) / 2, np.array(b, float)], r, col, n=5)
def court():
    W, L, SW, SV = 4., 8.6, 3., 4.6; out = [quad(-6, -11.5, 6, 11.5, '4E6FD6', .001), quad(-W, -L, W, L, '4FA8EA', .002)]; ln = lambda x0, z0, x1, z1: out.append(quad(min(x0, x1) - .035, min(z0, z1) - .035, max(x0, x1) + .035, max(z0, z1) + .035, 'FFFFFF'))
    for s in (-1, 1): ln(s * W, -L, s * W, L); ln(s * SW, -L, s * SW, L); ln(-W, s * L, W, s * L); ln(-SW, s * SV, SW, s * SV)
    ln(0, -SV, 0, SV); return out
def net(): return [bar((-4.6, .7, 0), (4.6, .7, 0), .035, 'FFFFFF')] + [bar((s * 4.6, 0, 0), (s * 4.6, .8, 0), .08, '7A3FD6') for s in (-1, 1)] + [bar((x, .02, 0), (x, .68, 0), .006, '2B2670') for x in np.arange(-4.4, 4.5, .28)] + [bar((-4.6, y, 0), (4.6, y, 0), .006, '2B2670') for y in (.1, .28, .46)]


class Film:
    def __init__(s, folder):
        s.D = json.load(open(folder + '/frames.json')); s.b = np.memmap(folder + '/mesh.bin', np.uint8, 'r'); s.R = Rider(BODY); s.body = next(i for i, n in enumerate(s.R.N) if 'mesh' in n); uv, px = K.picture(s.R, s.body); s.px = {k: kitted(purple(px), k) for k in KITS}; s.st = {}; s.court = court(); s.net = net()
    def arr(s, o, n, t): return np.frombuffer(s.b[o:o + n * np.dtype(t).itemsize].tobytes(), t)
    def stat(s, i):
        if i not in s.st: m = s.D['stat'][i]; F = s.arr(m['i'], m['ni'], '<u4').reshape(-1, 3).astype(int); s.st[i] = (m['n'], F, s.arr(m['c'], m['n'] * 3, '<f4').reshape(-1, 3).astype(float) if m['c'] is not None else None, s.arr(m['u'], m['n'] * 2, '<f4').reshape(-1, 2).astype(float) if m['u'] is not None else None)
        return s.st[i]
    def items(s, shot, who='ab'):
        out = []; row = s.D['rows'][shot['row']]
        for f in shot['figs']:
            if f['w'] not in who: continue
            for p in f['parts']:
                n, F, C, U = s.stat(p['id']); V = s.arr(p['v'], n * 3, '<f4').reshape(-1, 3).astype(float); q = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
                if U is not None and p['id'] not in s.st['key'] if 'key' in s.st else True: s.st.setdefault('key', {})[p['id']] = np.unique(np.round(V * 4000).astype(int), axis=0, return_inverse=True)[1].ravel()
                k = s.st['key'][p['id']] if U is not None else np.arange(n); S = np.zeros((k.max() + 1, 3)); [np.add.at(S, k[F[:, j]], q) for j in range(3)]; N = S[k]; N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
                out.append((V, N, F, (U, s.px[f['kit'] if f['kit'] in KITS else 'violet']) if U is not None else (C if C is not None else np.full((n, 3), .5)), .08))
            g, y, z, sw = f['rk']; k = sw / SWEET; out += [(np.array(g) + (V - g) * k, N, F, C, gl) for V, N, F, C, gl in racket(np.array(g), np.array(y), np.array(z))]
        return out + [ball(row['ball'], .11, 'DCF23A')]
    def shot(s, i, W, mode='game', H=None):
        sh = s.D['shots'][i]; row = s.D['rows'][sh['row']]; c = row['cam']; e, l, f = np.array(c['p']), np.array(c['l']), c['f']; H = H or int(W * s.D['h'] / s.D['w'])
        if mode == 'game': it = s.court + s.net + s.items(sh); return K.render(it, e, l, f, W, H, ss=2, sky=('5B2BB0', '7B48D8'), snow=('6CBF4B', '5FAF45'), shadow=False)
        w = 'a' if mode in ('fox', 'side') else 'b'; h = np.array(row[w]['J']['Hips']); t = np.array([row[w]['x'], .80 + max(0, h[1] - .75) * .8, row[w]['z']])
        if mode == 'side': e = t + np.array([5., .5, 0.])
        d = np.linalg.norm(t - e); return K.render(s.court + s.items(sh, w), e, t, float(2 * np.degrees(np.arctan(1.08 / d))), W, H, ss=2, sky=('5B2BB0', '7B48D8'), snow=('6CBF4B', '5FAF45'), shadow=False)


if __name__ == '__main__':
    F = Film(sys.argv[1]); cols = int(sys.argv[3]) if len(sys.argv) > 3 else 6; W = int(sys.argv[4]) if len(sys.argv) > 4 else 200; modes = (sys.argv[5] if len(sys.argv) > 5 else 'game').split('+'); n = len(F.D['shots']); rows = []
    for a in range(0, n, cols):
        for m in modes: rows.append([F.shot(i, W, m, None if m == 'game' else int(W * 1.12)) for i in range(a, min(n, a + cols))])
    w = max(len(r) for r in rows); rows = [r + [np.ones_like(r[0]) * .5] * (w - len(r)) for r in rows]; K.sheet(sys.argv[2], rows); print(n, 'pictures;', ' | '.join(f"{F.D['rows'][s['row']]['t']:.2f} {F.D['rows'][s['row']]['view']} {F.D['rows'][s['row']]['a']['n']} {F.D['rows'][s['row']]['a']['ft']}" for s in F.D['shots']))
