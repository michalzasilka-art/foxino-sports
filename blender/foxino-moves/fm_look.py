"""Pictures without the render queue: a small z-buffer renderer (numpy only) with a winter evening light: warm low sun, blue-violet shade, snow ground.
Taken from Blender A's tb_look.py (toy/a), made faster, any ground plane, the rider's own picture (WebP through Blender's OpenImageIO).
render(items, eye, look, fov, W, H): items = [(positions, normals, triangles, colours per vertex or (uv, texture))], world y up."""
import struct, zlib, sys, os
import numpy as np
sys.dont_write_bytecode = True
SUN = np.array([-.62, .62, -.42]); SUN = SUN / np.linalg.norm(SUN); h2 = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])
lin = lambda c: np.where(np.asarray(c) <= .04045, np.asarray(c) / 12.92, ((np.asarray(c) + .055) / 1.055) ** 2.4)
srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055)
TOP, MID, GND, WARM, RIM = (lin(h2(h)) for h in ('BFE3FF', 'C9B8F0', 'B4A8E2', 'FFE9BE', 'FFEDC7'))


SIDE_LIT = 1.


def shade(N, E, C, gloss=.20):
    d = np.clip(N @ SUN * .85 + .15, 0, 1)[:, None]; u = N[:, 1:2]; amb = np.where(u > 0, MID + (TOP - MID) * u, MID + (GND - MID) * -u); h = SUN + E; h /= np.linalg.norm(h, axis=1, keepdims=True)
    sp = np.clip((N * h).sum(1), 0, 1)[:, None] ** 26 * gloss; rim = (1 - np.clip((N * E).sum(1), 0, 1))[:, None] ** 3 * .24
    return C * (amb * .56 + d * WARM * .80) + (sp + rim * (.4 + .6 * np.clip(u + .3, 0, 1))) * RIM


def frags(X, Y, z, F, W, H, near=.03):
    """all pixels of all triangles at once: (triangle, py, px, bary u, v, w), in groups of equal box size"""
    A, B = X[F], Y[F]; ok = (z[F].min(1) > near) & (A.max(1) > 0) & (A.min(1) < W) & (B.max(1) > 0) & (B.min(1) < H)
    d = (B[:, 1] - B[:, 2]) * (A[:, 0] - A[:, 2]) + (A[:, 2] - A[:, 1]) * (B[:, 0] - B[:, 2]); ok &= np.abs(d) > 1e-9; t = np.nonzero(ok)[0]
    if not len(t): return
    x0 = np.clip(np.floor(A[t].min(1)), 0, W - 1).astype(int); x1 = np.clip(np.ceil(A[t].max(1)), 1, W).astype(int); y0 = np.clip(np.floor(B[t].min(1)), 0, H - 1).astype(int); y1 = np.clip(np.ceil(B[t].max(1)), 1, H).astype(int)
    w_ = np.maximum(x1 - x0, 1); h_ = np.maximum(y1 - y0, 1); s = np.maximum(w_, h_); k = np.ceil(np.log2(np.maximum(s, 4))).astype(int)
    for q in np.unique(k):
        n = 2 ** q; ii = np.nonzero(k == q)[0]; st = max(1, int(1e6 // (n * n)))
        for a in range(0, len(ii), st):
            i = ii[a:a + st]; T = t[i]; gx = x0[i][:, None, None] + np.arange(n)[None, None, :]; gy = y0[i][:, None, None] + np.arange(n)[None, :, None]; px, py = gx + .5, gy + .5; e = lambda v: v[:, None, None]; ax, ay, D = A[T], B[T], e(d[T])
            u = (e(ay[:, 1] - ay[:, 2]) * (px - e(ax[:, 2])) + e(ax[:, 2] - ax[:, 1]) * (py - e(ay[:, 2]))) / D; v = (e(ay[:, 2] - ay[:, 0]) * (px - e(ax[:, 2])) + e(ax[:, 0] - ax[:, 2]) * (py - e(ay[:, 2]))) / D; w = 1 - u - v
            m = (u >= -.001) & (v >= -.001) & (w >= -.001) & (gx < W) & (gy < H) & (gx <= e(x1[i])) & (gy <= e(y1[i])); j = np.nonzero(m); yield T[j[0]], np.broadcast_to(gy, m.shape)[m], np.broadcast_to(gx, m.shape)[m], u[m], v[m], w[m]


def render(items, eye, look, fov, W, H, ss=2, plane=((0, 0, 0), (0, 1, 0)), sky=('4A78D6', 'FFD3A6'), snow=('FFF1DC', '9FACEA'), shadow=True, up=(0, 1, 0), track=None, extra=None, back=True, ground=True, ridge=0., puffs=None):
    """plane = (point, normal) of the snow; track = list of (x0, x1) tracks along z on the snow; extra(I, Z, proj, wp) may paint more (snow clouds)"""
    W, H = W * ss, H * ss; p = np.array(eye, float); f = np.array(look, float) - p; f /= np.linalg.norm(f); R = np.cross(f, up); R /= np.linalg.norm(R); U = np.cross(R, f); s = H / 2 / np.tan(np.radians(fov / 2)); O, N0 = np.array(plane[0], float), np.array(plane[1], float); N0 = N0 / np.linalg.norm(N0)
    gy, gx = np.mgrid[0:H, 0:W]; ray = f + ((gx + .5 - W / 2) / s)[..., None] * R + ((H / 2 - gy - .5) / s)[..., None] * U; dn = ray @ N0; hit = (dn < -1e-5) & ground; tw = np.where(hit, ((O - p) @ N0) / np.where(hit, dn, -1), 1e9); hit &= tw > 0; tw = np.where(hit, tw, 1e9); wp = p + ray * np.minimum(tw, 1e4)[..., None]; Z = tw.copy()
    a = wp[..., 0]; b = wp[..., 2]; wave = np.sin(a * 1.7 + np.sin(b * .9) * 1.4) * .5 + np.sin(b * .55 + a * .3) * .5; fine = np.sin(a * 13 + np.sin(b * 3) * 2) * np.sin(b * 2.1 + a); near = np.exp(-tw / 22); lit = np.clip(.66 + .26 * wave * (.35 + .65 * near) + .07 * fine * near, 0, 1)
    for x0, x1 in track or []: c = np.minimum(np.abs(a - x0), np.abs(a - x1)); lit = np.where((a > x0) & (a < x1) & (b < .1), lit - .16, lit); lit = np.where((c < .012) & (b < .1), lit + .10, lit)
    S1, S2 = lin(h2(snow[0])), lin(h2(snow[1])); G = S2 + (S1 - S2) * lit[..., None]; fog = np.clip(tw / 90, 0, 1)[..., None]
    el = np.clip(ray @ np.array(up, float) / np.linalg.norm(ray, axis=-1) * 1.7, 0, 1)[..., None]; I = np.where(hit[..., None], G * (1 - fog) + lin(h2(sky[1])) * .92 * fog, lin(h2(sky[1])) * (1 - el) + lin(h2(sky[0])) * el)
    if ridge:                                                                            # high peaks far away: wedges with one lit and one shaded side, in the haze at the foot
        az = np.degrees(np.arctan2(ray[..., 0], ray[..., 2])); e = np.degrees(np.arctan2(ray @ np.array(up, float), np.hypot(ray[..., 0], ray[..., 2]))); warm, cool, low = lin(h2('FFE6C6')), lin(h2('6F78C8')), lin(h2(sky[1])) * .95
        for seed, step, hi, mixf in ((3, 7.5, 1.0, .42), (11, 9.5, .62, .12)):
            rng = np.random.default_rng(seed); best = np.full(az.shape, -99.); wl = np.zeros(az.shape)
            for k in range(-26, 27):
                c = k * step + rng.uniform(-.3, .3) * step; h = rng.uniform(.45, 1) * ridge * hi; w = step * rng.uniform(.8, 1.15); u = (az - c) / w; top = h * (1 - np.abs(u) ** .9) + .05 * h * np.abs(((az * .55 + k * 1.7) % 2) - 1) - .3; d = (h - e) / max(h, 1e-6); m = top > best; best = np.where(m, top, best)
                wl = np.where(m, np.clip(.5 + (u * SIDE_LIT + .20 * d * (np.abs(((d * 2.6 + k * .37) % 2) - 1) * 2 - 1)) * w * 1.6, 0, 1), wl)
            m = (e < best) & ~hit; fade = np.clip(mixf + .50 * (1 - np.clip(e / (ridge * hi * .8), 0, 1)) + np.clip(-e / 1.5, 0, 1), 0, 1)[..., None]; col = (cool + (warm - cool) * wl[..., None]) * (1 - fade) + low * fade; I = np.where(m[..., None], col, I)
    proj = lambda V: ((W / 2 + (V - p) @ R / ((V - p) @ f) * s), (H / 2 - (V - p) @ U / ((V - p) @ f) * s), (V - p) @ f)
    if shadow and ground:
        S = np.zeros((H, W), bool)
        for V, N, F, C, *_ in items:
            Q = V - SUN * (((V - O) @ N0) / (SUN @ N0))[:, None]
            for T, y, x, u, v, w in frags(*proj(Q), F, W, H): S[y, x] = True
        I = np.where((S & hit)[..., None], I * [.50, .54, .80], I)
    for V, N, F, C, *g in items:
        X, Y, z = proj(V); tex = isinstance(C, tuple)
        for T, y, x, u, v, w in frags(X, Y, z, F, W, H):
            if not len(T): continue
            ii = F[T]; zz = 1 / (u / z[ii[:, 0]] + v / z[ii[:, 1]] + w / z[ii[:, 2]]); o = np.lexsort((zz, y * W + x)); key = (y * W + x)[o]; first = np.r_[True, key[1:] != key[:-1]]; o = o[first]; o = o[zz[o] < Z[y[o], x[o]]]
            if not len(o): continue
            ii, y, x, u, v, w, zz = ii[o], y[o], x[o], u[o], v[o], w[o], zz[o]; Z[y, x] = zz; a = (u * zz / z[ii[:, 0]])[:, None]; b = (v * zz / z[ii[:, 1]])[:, None]; c = 1 - a - b
            n = a * N[ii[:, 0]] + b * N[ii[:, 1]] + c * N[ii[:, 2]]; n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); P = a * V[ii[:, 0]] + b * V[ii[:, 1]] + c * V[ii[:, 2]]; e = p - P; e /= np.linalg.norm(e, axis=1, keepdims=True)
            if back: fl = np.einsum('ij,ij->i', np.cross(V[ii[:, 1]] - V[ii[:, 0]], V[ii[:, 2]] - V[ii[:, 0]]), e) < 0; 
            if tex: t = a * C[0][ii[:, 0]] + b * C[0][ii[:, 1]] + c * C[0][ii[:, 2]]; T_ = C[1]; col = lin(T_[(t[:, 1] % 1 * T_.shape[0]).astype(int) % T_.shape[0], (t[:, 0] % 1 * T_.shape[1]).astype(int) % T_.shape[1]] / 255.)
            else: col = a * C[ii[:, 0]] + b * C[ii[:, 1]] + c * C[ii[:, 2]]
            sh = shade(n, e, col, g[0] if g else .20)
            if back == 'show': sh[fl] = [1, 0, 1]                                         # (faces seen from behind: magenta)
            I[y, x] = sh
    if puffs is not None and len(puffs):                                                 # clouds of snow: soft balls (x, y, z, radius, strength)
        q = np.array(puffs, float); X, Y, z = proj(q[:, :3]); SL = np.array([SUN @ R, SUN @ U, -SUN @ f]); lit, dark = lin(h2('FFF8EA')), lin(h2('8F9DE6'))
        for i in np.argsort(-z):
            if z[i] < .05: continue
            rp = q[i, 3] / z[i] * s; x0, x1, y0, y1 = int(max(X[i] - rp, 0)), int(min(X[i] + rp + 1, W)), int(max(Y[i] - rp, 0)), int(min(Y[i] + rp + 1, H))
            if x0 >= x1 or y0 >= y1: continue
            yy, xx = np.mgrid[y0:y1, x0:x1]; a, b = (xx + .5 - X[i]) / rp, (Y[i] - yy - .5) / rp; r2 = a * a + b * b; m = r2 < 1; c = np.sqrt(np.clip(1 - r2, 0, 1)); w = q[i, 4] * (c ** 2.6 if q[i, 3] > .028 else np.clip(c * 1.5, 0, 1) ** .5) * np.clip((Z[y0:y1, x0:x1] - (z[i] - q[i, 3] * .4 * c)) / (q[i, 3] * .8), 0, 1) * m
            big = q[i, 3] > .028; l = np.clip((a * SL[0] + b * SL[1] + c * SL[2]) * (.20 if big else .55) + (.42 + .9 * q[i, 1] if big else .55) + .16 * np.sin(i * 7.3), 0, 1)[..., None]; I[y0:y1, x0:x1] = I[y0:y1, x0:x1] * (1 - w[..., None]) + (dark + (lit - dark) * l) * w[..., None]
    if extra: I = extra(I, Z, proj, (p, f, R, U, s, ss))
    return srgb(np.clip(I, 0, 1)).reshape(H // ss, ss, W // ss, ss, 3).mean((1, 3))


def picture(r, i, k=0):
    """the colour picture of node i as an array, and its texture coordinates"""
    import OpenImageIO as oiio, tempfile
    p = r.j['meshes'][r.N[i]['mesh']]['primitives'][k]; t = r.j['materials'][p['material']]['pbrMetallicRoughness']['baseColorTexture']; tx = r.j['textures'][t['index']]; src = tx.get('source', tx.get('extensions', {}).get('EXT_texture_webp', {}).get('source')); im = r.j['images'][src]; v = r.j['bufferViews'][im['bufferView']]; o = v.get('byteOffset', 0)
    f = os.path.join(tempfile.gettempdir(), f'hr{os.getpid()}' + {'image/webp': '.webp', 'image/png': '.png', 'image/jpeg': '.jpg'}[im['mimeType']]); open(f, 'wb').write(r.bin[o:o + v['byteLength']]); a = oiio.ImageInput.open(f); px = a.read_image('uint8'); a.close(); os.remove(f)
    e = t.get('extensions', {}).get('KHR_texture_transform', {}); uv = r.acc(p['attributes']['TEXCOORD_%d' % t.get('texCoord', 0)]).astype(float) * e.get('scale', [1, 1]) + e.get('offset', [0, 0]); return uv, np.asarray(px)[..., :3]


def png(path, I):
    a = (np.clip(I, 0, 1) * 255 + .5).astype(np.uint8); h, w = a.shape[:2]; raw = b''.join(b'\0' + a[y].tobytes() for y in range(h)); c = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d))
    open(path, 'wb').write(b'\x89PNG\r\n\x1a\n' + c(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)) + c(b'IDAT', zlib.compress(raw, 6)) + c(b'IEND', b''))


def sheet(path, rows, gap=4):
    rows = [np.concatenate(r, 1) for r in rows]; w = max(r.shape[1] for r in rows); png(path, np.concatenate([np.pad(r, ((0, 0), (0, w - r.shape[1]), (0, 0)), constant_values=255) for r in rows], 0))
