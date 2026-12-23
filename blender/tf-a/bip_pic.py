"""Quick pictures of the Bips with numpy only (no Blender, no browser, little memory):  python bip_pic.py <out.png> <height in px> <spec> [<spec> …]      spec = distance:colour[:pose[:turned by[:top[:zoom]]]]      '/' as a spec = a new row"""
import sys, zlib, struct; import bip as B, bip_glb as G; from bip_lib import *
lin = lambda h: np.array([(c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))])
COL = {k: lin(v) for k, v in dict(red='E8402C', green='3DB65A', blue='2F6FE4', coral='FF7A6B', berry='D0327F', gold='F0A81C', mint='3FCB9E', lava='F0662B', ice='7CC8F5').items()}; MAT = {k: lin(v) for k, v in dict(shell='F3EFEC', dark='262A45', metal='DDE0E8', glow='FFD978', leaf='56C24A').items()}
POSE = dict(rest={}, happy=dict(T=.0, U=.26, l=140, lean=(-6, 0), Y=5), sad=dict(T=.42, l=6, lean=(13, 0), Y=-14), sleep=dict(T=1, l=6, lean=(10, 6)), cross=dict(T=.40, U=.22, l=40, k=30, lean=(8, 0)), look=dict(T=0, l=20, lean=(-8, -4), Y=16, X=16), wave=dict(T=.02, U=.10, l=150, r=12, lean=(-2, -8)), hold=dict(T=.06, l=78, k=-14, Y=4), blink=dict(T=.6, U=.45))
def posed(parts, ps, yaw):
    """the same turns as in tinyteam2/bips.js"""
    c = A(0, B.RB, 0); lx, lz = ps.get('lean', (0, 0)); L = rot(X3, lx) @ rot(Z3, lz); Y = rot(Y3, yaw); out = []
    for k, (m, o) in parts.items():
        R = np.eye(3)
        if k == 'lidT': R = rot(X3, np.degrees(-1 + 2.52 * ps.get('T', .08)))
        if k == 'lidB': R = rot(X3, np.degrees(1.1 - 2.2 * ps.get('U', 0)))
        if k == 'pupil': R = rot(Y3, ps.get('X', 0)) @ rot(X3, -ps.get('Y', 0))
        if k == 'armL': R = rot(Y3, ps.get('k', 80)) @ rot(X3, -ps.get('l', 14))
        if k == 'armR': R = rot(Y3, -ps.get('k', 80)) @ rot(X3, -ps.get('r', ps.get('l', 14)))
        q = Mesh((m.V - o) @ R.T + o, m.N @ R.T, m.F, m.m); q = q if k == 'ball' else Mesh((q.V - c) @ L.T + c, q.N @ L.T, q.F, q.m); q = Mesh(q.V @ Y.T, q.N @ Y.T, q.F, q.m); q.k = k; q.C = m.C; out.append(q)
    return out
def picture(parts, col, H, W, zoom=1., at=.245, el=9., ss=2, colours=None):
    H, W = H * ss, W * ss; e = np.radians(el); f = A(0, np.sin(e), np.cos(e)); r = X3; u = np.cross(f, r); px = H / .62 * zoom; Z = np.full((H, W), -9.); Nb = np.zeros((H, W, 3)); Cb = np.zeros((H, W, 3)); Gb = np.zeros((H, W)); Kb = np.zeros((H, W), int)
    for m in parts:
        P = m.V - A(0, at, 0); x, y, z = P @ r * px + W / 2, H / 2 - P @ u * px, P @ f; g = np.cross(m.V[m.F[:, 1]] - m.V[m.F[:, 0]], m.V[m.F[:, 2]] - m.V[m.F[:, 0]]) @ f
        for i in np.nonzero(g > 0)[0]:
            F = m.F[i]; X, Y = x[F], y[F]; x0, x1, y0, y1 = max(int(X.min()), 0), min(int(X.max()) + 2, W), max(int(Y.min()), 0), min(int(Y.max()) + 2, H)
            if x0 >= x1 or y0 >= y1: continue
            gx, gy = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); D = (Y[1] - Y[2]) * (X[0] - X[2]) + (X[2] - X[1]) * (Y[0] - Y[2])
            if abs(D) < 1e-9: continue
            a = ((Y[1] - Y[2]) * (gx - X[2]) + (X[2] - X[1]) * (gy - Y[2])) / D; b = ((Y[2] - Y[0]) * (gx - X[2]) + (X[0] - X[2]) * (gy - Y[2])) / D; c = 1 - a - b; q = a * z[F[0]] + b * z[F[1]] + c * z[F[2]]; ok = (a >= -1e-6) & (b >= -1e-6) & (c >= -1e-6) & (q > Z[y0:y1, x0:x1])
            if not ok.any(): continue
            w = np.stack([a[ok], b[ok], c[ok]], 1); mt = m.m[i]; vc = m.C[F]; base = col if mt == 'tint' else (.3 + .7 * col) if mt == 'iris' else col if mt == 'heart' else np.ones(3); s = (slice(y0, y1), slice(x0, x1)); Z[s][ok] = q[ok]; Nb[s][ok] = w @ m.N[F]; Cb[s][ok] = base * (w @ vc); Kb[s][ok] = 1 + ['tint', 'iris', 'shell', 'dark', 'metal', 'glow', 'leaf', 'heart'].index(mt)
    n = unit(Nb); hit = Kb > 0; sun = unit(A(.45, .75, .62)); v = f; hv = unit(sun + v); nl = np.clip((n @ sun) * .85 + .15, 0, 1); amb = .5 + .5 * n[..., 1:2]; sky, gr = A(.44, .52, .80), A(.52, .42, .40); lit = Cb * (nl[..., None] * A(1, .95, .86) * .78 + gr + (sky - gr) * amb); fr = (1 - np.clip(n @ v, 0, 1)) ** 4; sp = np.clip(n @ hv, 0, 1)
    gl = np.isin(Kb, (1, 2, 3, 4, 5)); lit += (gl * (.55 * sp ** 90 + .16 * sp ** 14 + .22 * fr))[..., None] * A(1, 1, 1); r2 = 2 * (n @ v)[..., None] * n - v; me = Kb == 5; lit[me] = lit[me] * (.55 + .6 * np.clip(r2[me][:, 1:2] * .5 + .5, 0, 1)); gw = (Kb == 6) | (Kb == 8); lit[gw] = Cb[gw] * 1.15
    bg = A(.62, .60, .78) * np.linspace(1.12, .86, H)[:, None, None]; im = np.where(hit[..., None], lit, bg); im = im.reshape(H // ss, ss, W // ss, ss, 3).mean((1, 3)); im = np.clip(im, 0, 1); return np.where(im <= .0031308, im * 12.92, 1.055 * im ** (1 / 2.4) - .055)
def save(f, im): h, w, _ = im.shape; d = (np.clip(im, 0, 1) * 255 + .5).astype('u1'); raw = b''.join(b'\0' + d[y].tobytes() for y in range(h)); ch = lambda t, b: struct.pack('>I', len(b)) + t + b + struct.pack('>I', zlib.crc32(t + b)); open(f, 'wb').write(b'\x89PNG\r\n\x1a\n' + ch(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)) + ch(b'IDAT', zlib.compress(raw, 6)) + ch(b'IEND', b''))
def whole(p): m = join([Mesh(V, N, F, mt) for mt, V, N, C, F in p]); m.C = np.concatenate([C for _, _, _, C, _ in p]); return m
if __name__ == '__main__':
    out, H, rows, KEEP = sys.argv[1], int(sys.argv[2]), [[]], {}
    for s in sys.argv[3:]:
        if s == '/': rows.append([]); continue
        q = s.split(':') + [''] * 6; l = int(q[0]); P = KEEP[l] = KEEP.get(l) or {k: (whole(p), o) for k, (p, o) in G.everything(l).items()}; P = {k: v for k, v in P.items() if not k.startswith('top_') or k == 'top_' + q[4]}
        rows[-1].append(picture(posed(P, POSE[q[2] or 'rest'], float(q[3] or 0)), COL[q[1]], H, int(H * .84), float(q[5] or 1)))
    w = max(sum(i.shape[1] for i in r) for r in rows); save(out, np.concatenate([np.concatenate(r + [np.ones((H, w - sum(i.shape[1] for i in r), 3)) * .8], 1) for r in rows]))
