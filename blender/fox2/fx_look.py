"""Pictures without Blender's render queue: a small z-buffer renderer with the toy light (warm sun, blue-violet shade, soft rim), numpy only.
render(items, eye, look, fov, W, H): items = [(positions, normals, triangles, colours per vertex or (uv, texture))], world y up, ground at y 0."""
import numpy as np
SUN = np.array([.78, .55, .34]); SUN = SUN / np.linalg.norm(SUN); h2 = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])
lin = lambda c: np.where(np.asarray(c) <= .04045, np.asarray(c) / 12.92, ((np.asarray(c) + .055) / 1.055) ** 2.4); srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055)
TOP, MID, GND, WARM, RIM = (lin(h2(h)) for h in ('BFE3FF', 'C9B8F0', '8A78C8', 'FFF1CF', 'FFEDC7'))


def shade(N, E, C, glow=None):
    t = np.clip((N @ SUN + .15) / .70, 0, 1); d = (t * t * (3 - 2 * t))[:, None]; u = N[:, 1:2]; amb = np.where(u > 0, MID + (TOP - MID) * u, MID + (GND - MID) * -u); h = SUN + E; h /= np.linalg.norm(h, axis=1, keepdims=True)
    sp = np.clip((N * h).sum(1), 0, 1)[:, None] ** 26 * .20; rim = (1 - np.clip((N * E).sum(1), 0, 1))[:, None] ** 3 * .22
    c = C * (amb * .56 + d * WARM * .78) + (sp + rim * (.4 + .6 * np.clip(u + .3, 0, 1))) * RIM
    return c if glow is None else np.where(glow[:, None] > .5, C * 1.05, c)


def render(items, eye, look, fov, W, H, ss=2, path=.62, ground=('2FA7B8', '2FA7B8'), sky=('8FCBEF', 'FFEED8'), shadow=True):
    W, H = W * ss, H * ss; p = np.array(eye, float); f = np.array(look, float) - p; f /= np.linalg.norm(f); R = np.cross(f, [0, 1, 0]); R /= np.linalg.norm(R); U = np.cross(R, f); s = H / 2 / np.tan(np.radians(fov / 2))
    gy, gx = np.mgrid[0:H, 0:W]; ray = f + ((gx + .5 - W / 2) / s)[..., None] * R + ((H / 2 - gy - .5) / s)[..., None] * U; hit = ray[..., 1] < -1e-5; tw = np.where(hit, -p[1] / np.where(hit, ray[..., 1], -1), 1e9); wp = p + ray * np.minimum(tw, 1e4)[..., None]; Z = tw.copy()
    g0, g1 = lin(h2(ground[0])), lin(h2(ground[1])); on = np.clip((path - np.abs(wp[..., 0])) / .02 + .5, 0, 1)[..., None]; st = (np.floor(wp[..., 2] / 1.5) % 2)[..., None] * .06; G = g0 * (1 - st) * (1 - on) + g1 * on; G = G * (TOP * .5 + WARM * .55); fog = np.clip(tw / 70, 0, 1)[..., None]
    up = np.clip(ray[..., 1] / np.linalg.norm(ray, axis=-1) * 2.2, 0, 1)[..., None]; I = np.where(hit[..., None], G * (1 - fog) + lin(h2(sky[1])) * fog, lin(h2(sky[1])) * (1 - up) + lin(h2(sky[0])) * up)

    def raster(X, Y, z, F, fn):
        A = X[F]; Bb = Y[F]; ok = (A.max(1) > 0) & (A.min(1) < W) & (Bb.max(1) > 0) & (Bb.min(1) < H) & (z[F].min(1) > .02)
        for t in np.nonzero(ok)[0]:
            x, y = A[t], Bb[t]; x0, x1, y0, y1 = int(max(x.min(), 0)), int(min(x.max() + 1, W)), int(max(y.min(), 0)), int(min(y.max() + 1, H)); d = (y[1] - y[2]) * (x[0] - x[2]) + (x[2] - x[1]) * (y[0] - y[2])
            if abs(d) < 1e-9 or x0 >= x1 or y0 >= y1: continue
            px = np.arange(x0, x1) + .5; py = (np.arange(y0, y1) + .5)[:, None]; u = ((y[1] - y[2]) * (px - x[2]) + (x[2] - x[1]) * (py - y[2])) / d; v = ((y[2] - y[0]) * (px - x[2]) + (x[0] - x[2]) * (py - y[2])) / d; w = 1 - u - v; m = (u >= -.001) & (v >= -.001) & (w >= -.001)
            if m.any(): fn(F[t], m, u, v, w, slice(y0, y1), slice(x0, x1), z)
    proj = lambda V: ((W / 2 + (V - p) @ R / ((V - p) @ f) * s), (H / 2 - (V - p) @ U / ((V - p) @ f) * s), (V - p) @ f)
    if shadow:
        S = np.zeros((H, W), bool)
        for V, N, F, C in items:
            Q = V - SUN * (V[:, 1:2] / SUN[1]); X, Y, z = proj(Q)
            def sh(ii, m, u, v, w, ys, xs, z): S[ys, xs] |= m
            raster(X, Y, z, F, sh)
        I = np.where((S & hit)[..., None], I * [.46, .47, .72], I)
    for V, N, F, C in items:
        X, Y, z = proj(V); tex = isinstance(C, tuple); F = np.asarray(F); F = F[(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]) * (p - V[F[:, 0]])).sum(1) > 0]          # (back sides are not drawn, as in the game)
        def paint(ii, m, u, v, w, ys, xs, z):
            zz = 1 / (u / z[ii[0]] + v / z[ii[1]] + w / z[ii[2]]); mm = m & (zz < Z[ys, xs]) & (zz > 0)
            if not mm.any(): return
            a = (u * zz / z[ii[0]])[mm][:, None]; b = (v * zz / z[ii[1]])[mm][:, None]; c = 1 - a - b; n = a * N[ii[0]] + b * N[ii[1]] + c * N[ii[2]]; n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); P = a * V[ii[0]] + b * V[ii[1]] + c * V[ii[2]]; e = p - P; e /= np.linalg.norm(e, axis=1, keepdims=True)
            if tex: t = a * C[0][ii[0]] + b * C[0][ii[1]] + c * C[0][ii[2]]; T = C[1]; col = lin(T[(t[:, 1] % 1 * T.shape[0]).astype(int) % T.shape[0], (t[:, 0] % 1 * T.shape[1]).astype(int) % T.shape[1]] / 255.); col = col * (a * C[2][ii[0]] + b * C[2][ii[1]] + c * C[2][ii[2]]) if len(C) > 2 else col
            else: col = a * C[ii[0]] + b * C[ii[1]] + c * C[ii[2]]
            D = Z[ys, xs]; D[mm] = zz[mm]; I[ys, xs][mm] = shade(n, e, col)
        raster(X, Y, z, F, paint)
    return srgb(np.clip(I, 0, 1).reshape(H // ss, ss, W // ss, ss, 3).mean((1, 3)))


def png(path, I):
    import struct, zlib
    a = (np.clip(I, 0, 1) * 255 + .5).astype(np.uint8); h, w = a.shape[:2]; raw = b''.join(b'\0' + a[y].tobytes() for y in range(h)); c = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d))
    open(path, 'wb').write(b'\x89PNG\r\n\x1a\n' + c(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)) + c(b'IDAT', zlib.compress(raw, 6)) + c(b'IEND', b''))


def sheet(path, rows, gap=4): png(path, np.concatenate([np.concatenate(r, 1) for r in rows], 0))
