"""Pictures without a render: a small software renderer (numpy only) with the light of MTB-EXTREME.md: golden sun from the side, blue-violet shade, real shadows, haze.
It needs no place in the heavy queue (about 10 s a picture). Blender axes: x right, y ahead, z up.

  item = dict(V, N, F, C)          points, normals, triangles, linear colour per point      (or U + T: uv per point and a picture 0..255)
                                          (or fn: a function that gives the colours of points on the surface, for the ground)
         glow=1 own light · two=1 seen from both sides (else backs are left out, like in the game) · cast=0 throws no shadow · water=1 mirrors the sky
  render(items, eye, look, fov, W, H) -> picture 0..1        png(path, picture)        row([...]), col([...])
"""
import struct
import zlib

import numpy as np

h2 = lambda h: np.array([int(h.lstrip('#')[i:i + 2], 16) / 255 for i in (0, 2, 4)])
lin = lambda c: np.where(np.asarray(c) <= .04045, np.asarray(c) / 12.92, ((np.asarray(c) + .055) / 1.055) ** 2.4)
srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055)
unit = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
GOLD, SHADE, SKYUP, BOUNCE = lin(h2('FFCC94')), lin(h2('7379BA')), lin(h2('A6BCD8')), lin(h2('7E6E90'))
HAZE, HAZE_SUN, ZENITH = lin(h2('C9CDB2')), lin(h2('FFDC9C')), lin(h2('3F86C0'))


def raster(X, Y, D, F, W, H, keep):
    """the nearest triangle per pixel (largest D wins, D linear on the screen) -> D, triangle, two weights"""
    Z = np.full((H, W), -np.inf, 'f4')
    I = np.full((H, W), -1, 'i4')
    A, B = np.zeros((H, W), 'f4'), np.zeros((H, W), 'f4')
    x, y, d = X[F], Y[F], D[F]
    x0 = np.ceil(np.clip(x.min(1), 0, W) - .5).astype(int)
    x1 = np.ceil(np.clip(x.max(1), 0, W) - .5).astype(int)
    y0 = np.ceil(np.clip(y.min(1), 0, H) - .5).astype(int)
    y1 = np.ceil(np.clip(y.max(1), 0, H) - .5).astype(int)
    det = (y[:, 1] - y[:, 2]) * (x[:, 0] - x[:, 2]) + (x[:, 2] - x[:, 1]) * (y[:, 0] - y[:, 2])
    ok = keep & (x1 > x0) & (y1 > y0) & (np.abs(det) > 1e-9)
    for t in np.nonzero(ok)[0]:
        a0, a1, b0, b1 = x0[t], x1[t], y0[t], y1[t]
        (xa, xb, xc), (ya, yb, yc), (da, db, dc), q = x[t], y[t], d[t], det[t]
        px = np.arange(a0, a1) + .5 - xc
        py = (np.arange(b0, b1) + .5 - yc)[:, None]
        u = ((yb - yc) * px + (xc - xb) * py) / q
        v = ((yc - ya) * px + (xa - xc) * py) / q
        w = 1 - u - v
        z = u * da + v * db + w * dc
        S = Z[b0:b1, a0:a1]
        m = (u >= -1e-6) & (v >= -1e-6) & (w >= -1e-6) & (z > S)
        if m.any():
            S[m] = z[m]
            I[b0:b1, a0:a1][m] = t
            A[b0:b1, a0:a1][m], B[b0:b1, a0:a1][m] = u[m], v[m]
    return Z, I, A, B


def gather(items):
    V, N, C, U, F, tex, flag = [], [], [], [], [], [], []
    pics, k, fns, of = [], 0, [], []
    for it in items:
        n, m = len(it['V']), len(it['F'])
        V.append(np.asarray(it['V'], 'f8')), N.append(np.asarray(it['N'], 'f8')), F.append(np.asarray(it['F'], int).reshape(-1, 3) + k)
        C.append(np.asarray(it['C'], 'f8') if 'C' in it else np.ones((n, 3)))
        U.append(np.asarray(it['U'], 'f8') if 'U' in it else np.zeros((n, 2)))
        tex.append(np.full(m, len(pics) if 'U' in it else -1))
        if 'U' in it:
            pics.append(it['T'])
        flag.append(np.tile([it.get('glow', 0), it.get('two', 0), it.get('cast', 1), it.get('water', 0)], (m, 1)))
        of.append(np.full(m, len(fns) if 'fn' in it else -1))
        if 'fn' in it:
            fns.append(it['fn'])
        k += n
    flag = [np.concatenate([a, b[:, None]], 1) for a, b in zip(flag, of)]
    return *(np.concatenate(q) for q in (V, N, C, U, F, tex, flag)), pics, fns


def clip(V, N, C, U, F, tex, flag, z, near):
    """cut the triangles that reach behind the lens"""
    s = z[F] > near
    cut = np.nonzero(s.any(1) & ~s.all(1))[0]
    nv, nf, src = [], [], []
    k = len(V)
    for t in cut:
        ids = list(F[t])
        out = []
        for a, b in zip(ids, ids[1:] + ids[:1]):
            if z[a] > near:
                out.append(a)
            if (z[a] > near) != (z[b] > near):
                q = (near - z[a]) / (z[b] - z[a])
                nv.append((a, b, q))
                out.append(k)
                k += 1
        for i in range(1, len(out) - 1):
            nf.append((out[0], out[i], out[i + 1])), src.append(t)
    if nv:
        a, b, q = np.array([v[0] for v in nv]), np.array([v[1] for v in nv]), np.array([v[2] for v in nv])[:, None]
        V, N, C, U = (np.concatenate([Q, Q[a] * (1 - q) + Q[b] * q]) for Q in (V, N, C, U))
        F, tex, flag = np.concatenate([F, np.array(nf)]), np.concatenate([tex, tex[src]]), np.concatenate([flag, flag[src]])
    good = np.ones(len(F), bool)
    good[:len(s)] = s.all(1)
    return V, N, C, U, F, tex, flag, good


def sky(ray, sun, warm=1.0):
    up = np.clip(ray[..., 2:3], 0, 1)
    side = np.clip((ray[..., :2] * unit(sun[:2])).sum(-1, keepdims=True), 0, 1) ** 3 * warm
    low = HAZE * (1 - side) + HAZE_SUN * side
    c = low + (ZENITH - low) * (1 - (1 - np.minimum(up * 1.35, 1)) ** 2.2)
    g = np.clip((ray * sun).sum(-1, keepdims=True), 0, 1)
    return c + GOLD * (g ** 24 * .20 + g ** 300 * .55)


def render(items, eye, look, fov, W, H, ss=2, sun=(-.78, .42, .46), focus=None, reach=34, haze=(16, 120), grade=1.0, stats=None):
    W, H = W * ss, H * ss
    sun = unit(np.array(sun, float))
    p = np.array(eye, float)
    f = unit(np.array(look, float) - p)
    R = unit(np.cross(f, [0, 0, 1.]))
    Up = np.cross(R, f)
    s = H / 2 / np.tan(np.radians(fov / 2))
    V, N, C, U, F, tex, flag, pics, fns = gather(items)
    V, N, C, U, F, tex, flag, good = clip(V, N, C, U, F, tex, flag, (V - p) @ f, .12)
    # what the sun sees
    fc = np.array(focus if focus is not None else p + f * reach * .5, float)
    sx = unit(np.cross(sun, [0, 0, 1.]))
    sy = np.cross(sx, sun)
    M = 3000
    k = M / 2 / reach
    q = V - fc
    LX, LY, LZ = M / 2 + q @ sx * k, M / 2 + q @ sy * k, q @ sun
    SZ, *_ = raster(LX, LY, LZ, F, M, M, (flag[:, 2] > 0) & (flag[:, 0] == 0) & good)
    # what the lens sees
    q = V - p
    z = q @ f
    zz = np.where(z > .05, z, .05)
    X, Y = W / 2 + q @ R / zz * s, H / 2 - q @ Up / zz * s
    fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    front = ((p - V[F[:, 0]]) * fn).sum(1) > 0
    if stats is not None:
        a = X[F]
        b = Y[F]
        stats['tris'] = int((good & (a.max(1) > 0) & (a.min(1) < W) & (b.max(1) > 0) & (b.min(1) < H) & (flag[:, 0] >= 0)).sum())
    D, I, A, B = raster(X, Y, 1 / zz, F, W, H, good & (front | (flag[:, 1] > 0)))
    gy, gx = np.mgrid[0:H, 0:W]
    ray = unit(f + ((gx + .5 - W / 2) / s)[..., None] * R + ((H / 2 - gy - .5) / s)[..., None] * Up)
    pic = sky(ray, sun)
    on = I >= 0
    t = I[on]
    iz = 1 / D[on]
    w0, w1 = A[on] * iz / zz[F[t, 0]], B[on] * iz / zz[F[t, 1]]
    W3 = np.stack([w0, w1, 1 - w0 - w1], 1)[..., None]
    at = lambda Q: (Q[F[t]] * W3).sum(1)
    P, Nn, col, E = at(V), unit(at(N)), at(C), -ray[on]
    for i, T in enumerate(pics):
        m = tex[t] == i
        if m.any():
            uv = at(U)[m]
            col[m] = lin(T[(uv[:, 1] % 1 * T.shape[0]).astype(int) % T.shape[0], (uv[:, 0] % 1 * T.shape[1]).astype(int) % T.shape[1], :3] / 255.)
    fl = flag[t]
    for i, fn in enumerate(fns):
        m = fl[:, 4] == i
        if m.any():
            col[m] = fn(P[m])
    flip = (fl[:, 1] > 0) & ((Nn * E).sum(1) < -.2)
    Nn[flip] *= -1
    ndl = np.clip((Nn @ sun) * .92 + .08, 0, 1)
    g = P + Nn * .05 + sun * .03 - fc
    lit = np.zeros(len(P))
    r = np.random.default_rng(3).random((2, len(P)))
    for j in range(6):
        a = (j + r[0]) / 6 * np.pi * 2
        o = np.sqrt((j * .618 + r[1]) % 1) * .085 * k
        ix, iy = (M / 2 + g @ sx * k + np.cos(a) * o).astype(int), (M / 2 + g @ sy * k + np.sin(a) * o).astype(int)
        ins = (ix >= 0) & (iy >= 0) & (ix < M) & (iy < M)
        lit += np.where(ins, SZ[np.clip(iy, 0, M - 1), np.clip(ix, 0, M - 1)] < g @ sun, True) / 6
    u = Nn[:, 2:3]
    amb = np.where(u > 0, SHADE + (SKYUP - SHADE) * u, SHADE + (BOUNCE - SHADE) * -u)
    rim = (1 - np.clip((Nn * E).sum(1), 0, 1))[:, None] ** 3 * .30 * (.35 + .65 * np.clip(Nn @ sun + .4, 0, 1))[:, None]
    c = col * (amb * .54 + (ndl * lit)[:, None] * GOLD * 1.60) + rim * GOLD * .55
    wa = fl[:, 3] > 0
    if wa.any():
        fr = ((1 - np.clip(E[wa, 2], 0, 1)) ** 4)[:, None] * .8 + .10
        m = E[wa] * [-1, -1, 1]
        c[wa] = c[wa] * (1 - fr) + sky(unit(m), sun) * fr
    gl = fl[:, 0] > 0
    c[gl] = col[gl] * 1.02
    d = (1 - np.exp(-np.maximum(iz - haze[0], 0) / haze[1]))[:, None] * np.where(gl, .35, 1)[:, None] * .92
    hz = ray[on] * [1, 1, 0]
    c = c * (1 - d) + sky(unit(hz + [0, 0, .03]), sun) * d
    pic[on] = c
    if gl.any():                                                # what shines by itself has a halo
        L = np.zeros((H, W, 3))
        L[on] = np.where(gl[:, None], col[gl].mean(0) * .4 + col * .6, 0)
        q = max(1, H // 460)
        h_, w_ = H // q, W // q
        L = L[:h_ * q, :w_ * q].reshape(h_, q, w_, q, 3).mean((1, 3))
        for sg, k in ((3, .55), (10, .45)):
            x = np.arange(-3 * sg, 3 * sg + 1)
            kr = np.exp(-(x / sg) ** 2 / 2)
            kr /= kr.sum()
            B2 = np.apply_along_axis(lambda v: np.convolve(np.pad(v, 3 * sg), kr, 'valid'), 0, L)
            B2 = np.apply_along_axis(lambda v: np.convolve(np.pad(v, 3 * sg), kr, 'valid'), 1, B2)
            pic[:h_ * q, :w_ * q] += np.repeat(np.repeat(B2, q, 0), q, 1) * k * GOLD
    out = srgb(np.clip(pic * 1.10, 0, 1)).reshape(H // ss, ss, W // ss, ss, 3).mean((1, 3))
    if grade:                                                  # the guide's Adventure side: contrast +18, saturation +18
        out = np.clip(.46 + (out - .46) * (1 + .16 * grade), 0, 1)
        y = out @ [.299, .587, .114]
        out = np.clip(y[..., None] + (out - y[..., None]) * (1 + .18 * grade), 0, 1)
    return out


def png(path, I):
    a = (np.clip(I, 0, 1) * 255 + .5).astype(np.uint8)
    h, w = a.shape[:2]
    raw = b''.join(b'\0' + a[y].tobytes() for y in range(h))
    c = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d))
    with open(path, 'wb') as fh:
        fh.write(b'\x89PNG\r\n\x1a\n' + c(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)) + c(b'IDAT', zlib.compress(raw, 6)) + c(b'IEND', b''))


def row(ps, gap=10, bg=.11):
    bar = np.full((ps[0].shape[0], gap, 3), bg)
    return np.concatenate([q for p in ps for q in (p, bar)][:-1], 1)


def col(ps, gap=10, bg=.11):
    bar = np.full((gap, ps[0].shape[1], 3), bg)
    return np.concatenate([q for p in ps for q in (p, bar)][:-1], 0)
