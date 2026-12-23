"""packs uv pieces into the unit square by their true outlines (a bitmap and a search for the first free place). pack(uv (t,3,2), isl, gap) -> uv, scale. The sizes of the pieces to each other stay."""
import numpy as np
def mask(tr, s, res, gap):
    """tr: triangles of one piece from 0,0, in units; s: cells per unit"""
    p = tr * s + gap; w, h = (np.ceil(p.reshape(-1, 2).max(0)) + gap).astype(int); M = np.zeros((h, w), bool)
    for q in p:
        x0, y0 = np.floor(q.min(0)).astype(int); x1, y1 = np.ceil(q.max(0)).astype(int); X, Y = np.meshgrid(np.arange(x0, x1 + 1) + .5, np.arange(y0, y1 + 1) + .5); d = np.cross(q[1] - q[0], q[2] - q[0]); d = d if abs(d) > 1e-9 else 1e-9; k = np.ones(X.shape, bool)
        for i in range(3): a, b = q[i], q[(i + 1) % 3]; l = np.hypot(*(b - a)) + 1e-9; k &= ((b[0] - a[0]) * (Y - a[1]) - (b[1] - a[1]) * (X - a[0])) * np.sign(d) / l > -(gap + .75)
        yy, xx = np.nonzero(k); yy = yy + y0; xx = xx + x0; o = (yy >= 0) & (yy < h) & (xx >= 0) & (xx < w); M[yy[o], xx[o]] = True
    return M
def attempt(P, s, res, gap):
    occ = np.zeros((res, res), np.float32); fo = None; out = []
    for tr in P:
        best = None; dirty = True
        for rot in (0, 1):
            q = np.stack([tr[..., 1].max() - tr[..., 1], tr[..., 0]], -1) if rot else tr; q = q - q.reshape(-1, 2).min(0); M = mask(q, s, res, gap); h, w = M.shape
            if h > res or w > res: continue
            if fo is None: fo = np.fft.rfft2(occ)
            c = np.fft.irfft2(fo * np.conj(np.fft.rfft2(M.astype(np.float32), (res, res))), (res, res))[:res - h + 1, :res - w + 1]; y, x = np.nonzero(c < .5)
            if len(y): i = np.argmin(np.maximum(y + h, x + w) * 1000 + y + x); v = max(y[i] + h, x[i] + w)
            if len(y) and (best is None or v < best[0]): best = (v, rot, y[i], x[i], M)
        if best is None: return None
        _, rot, y, x, M = best; occ[y:y + M.shape[0], x:x + M.shape[1]] += M; fo = None; out.append((rot, x, y))
    return out
def pack(uv, isl, res=512, gap=1):
    ids = np.unique(isl); P = [uv[isl == i] for i in ids]; P = [p - p.reshape(-1, 2).min(0) for p in P]; o = sorted(range(len(ids)), key=lambda i: -max(P[i].reshape(-1, 2).max(0)) * 1.); Q = [P[i] for i in o]; ar = sum(abs(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])).sum() / 2 for p in P); hi = res / np.sqrt(ar); lo = hi * .4; best = None
    for _ in range(7):
        s = (lo + hi) / 2; r = attempt(Q, s, res, gap)
        if r: lo = s; best = (s, r)
        else: hi = s
    s, r = best; out = uv.copy()
    for i, (rot, x, y) in zip(o, r): p = P[i]; q = np.stack([p[..., 1].max() - p[..., 1], p[..., 0]], -1) if rot else p; q = q - q.reshape(-1, 2).min(0); out[isl == ids[i]] = (q * s + gap + [x, y]) / res
    return out, s / res
if __name__ == '__main__':
    import sys; Q = dict(np.load(sys.argv[1])); uv = Q['uv']; V, F = Q['V'], Q['F']; uv, s = pack(Q['raw'], Q['isl']); Q['uv'] = uv; a = abs(np.cross(uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0])); e = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); ar = np.linalg.norm(e, axis=1); mid = V[F].mean(1); f = (e[:, 2] > .6 * ar) & (abs(mid[:, 0]) < .1) & (mid[:, 1] > -.05) & (mid[:, 1] < .13) & (Q['kind'] == 0) & (mid[:, 2] > .05)
    print('box', uv.reshape(-1, 2).min(0).round(3), uv.reshape(-1, 2).max(0).round(3), 'used', (a.sum() / 2).round(3), 'face texels per 0.1 at 1024', (np.sqrt(a[f].sum() / ar[f].sum()) * 102.4).round(1)); np.savez(sys.argv[2], **Q)
