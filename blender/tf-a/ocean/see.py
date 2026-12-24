"""quick numpy pictures of the pieces (no Blender, no browser):  python see.py <out.png> <height> <name[:turned by[:high[:zoom[:node=what=value,...[:tint]]]]]> ...
'/' = a new row.   what = rx ry rz (degrees), x y z (metres more), s sy (size)"""
import sys, os, zlib, struct
import ocean_lib as R, kit_lib as L
from ocean_lib import *
import build_ocean


def tris_of(n, M=np.eye(3), t=np.zeros(3), pose={}):
    p = pose.get(n.name, {}); A = R.Y(p.get("ry", 0) + R.TURN.get(n.name, 0)) @ R.X(p.get("rx", 0)) @ R.Z(p.get("rz", 0)) * np.array([p.get("s", 1), p.get("s", 1) * p.get("sy", 1), p.get("s", 1)])
    T = M @ (np.array(n.at, float) + [p.get("x", 0), p.get("y", 0), p.get("z", 0)]) + t; M = M @ A; NM = np.linalg.inv(M).T
    out = [(m, a[:, :3] @ M.T + T, a[:, 3:6] @ NM.T, a[:, 6]) for m, a in n.soup()[0].items()]
    for k in n.kids: out += tris_of(k, M, T, pose)
    return out


TINT = None
def picture(parts, Hh, Ww, yaw, el, zoom, ss=2):
    P = np.concatenate([a[1] for a in parts]); lo, hi = P.min(0), P.max(0); c = (lo + hi) / 2; r = np.linalg.norm(hi - lo) / 2; H, W = Hh * ss, Ww * ss; y, e = rad(yaw), rad(el)
    f = np.array([math.sin(y) * math.cos(e), math.sin(e), math.cos(y) * math.cos(e)]); rt = np.cross([0, 1, 0], f); rt /= np.linalg.norm(rt); u = np.cross(f, rt); px = H / 2 / r * zoom
    Zb = np.full((H, W), -1e9); Im = np.zeros((H, W, 3)); sun = np.array([0.0, 0.75, 0.0]) + 0.62 * f + 0.45 * rt; sun /= np.linalg.norm(sun); hv = sun + f; hv /= np.linalg.norm(hv)
    for m, V, Nn, ao in parts:
        if m == "glass": continue
        col = np.array(L.LOOK[m][0] if m != "tint" or not TINT else R.lin(TINT)); q = V - c; X, Yy, Zz = q @ rt * px + W / 2, H / 2 - q @ u * px, q @ f; Nn = Nn / (np.linalg.norm(Nn, axis=1, keepdims=True) + 1e-9)
        for i in range(0, len(V), 3):
            if np.cross(V[i + 1] - V[i], V[i + 2] - V[i]) @ f <= 0: continue
            x, yy, z = X[i:i + 3], Yy[i:i + 3], Zz[i:i + 3]; x0, x1, y0, y1 = max(int(x.min()), 0), min(int(x.max()) + 2, W), max(int(yy.min()), 0), min(int(yy.max()) + 2, H); D = (yy[1] - yy[2]) * (x[0] - x[2]) + (x[2] - x[1]) * (yy[0] - yy[2])
            if x0 >= x1 or y0 >= y1 or abs(D) < 1e-9: continue
            gx, gy = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); a = ((yy[1] - yy[2]) * (gx - x[2]) + (x[2] - x[1]) * (gy - yy[2])) / D; b = ((yy[2] - yy[0]) * (gx - x[2]) + (x[0] - x[2]) * (gy - yy[2])) / D; k = 1 - a - b; d = a * z[0] + b * z[1] + k * z[2]
            ok = (a >= -1e-6) & (b >= -1e-6) & (k >= -1e-6) & (d > Zb[y0:y1, x0:x1])
            if not ok.any(): continue
            w = np.stack([a[ok], b[ok], k[ok]], 1); n = w @ Nn[i:i + 3]; n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9; A = (w @ ao[i:i + 3])[:, None]
            if m in L.LIT: q_ = np.repeat(col[None], len(w), 0) * 1.15
            else:
                nl = np.clip(n @ sun * .88 + .12, 0, 1)[:, None]; am = .5 + .5 * n[:, 1:2]; q_ = col * A * (nl * np.array([1, .95, .86]) * .85 + np.array([.44, .36, .38]) * (1 - am) + np.array([.40, .44, .70]) * am); sp = np.clip(n @ hv, 0, 1)[:, None]
                if not L.FILE[m].startswith("F_Matt"): q_ = q_ + .45 * sp ** 70 + .10 * sp ** 12 + .18 * (1 - np.clip(n @ f, 0, 1))[:, None] ** 4
            s = (slice(y0, y1), slice(x0, x1)); Zb[s][ok] = d[ok]; Im[s][ok] = q_
    bg = np.array([.30, .50, .86]) * np.linspace(1.15, .8, H)[:, None, None]; im = np.where((Zb > -1e8)[..., None], Im, bg).reshape(Hh, ss, Ww, ss, 3).mean((1, 3)); im = np.clip(im, 0, 1); return np.where(im <= .0031308, im * 12.92, 1.055 * im ** (1 / 2.4) - .055)


def save(f, im):
    h, w, _ = im.shape; d = (np.clip(im, 0, 1) * 255 + .5).astype('u1'); raw = b''.join(b'\0' + d[y].tobytes() for y in range(h)); ch = lambda t, b: struct.pack('>I', len(b)) + t + b + struct.pack('>I', zlib.crc32(t + b))
    open(f, 'wb').write(b'\x89PNG\r\n\x1a\n' + ch(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)) + ch(b'IDAT', zlib.compress(raw, 6)) + ch(b'IEND', b''))


out, h, rows = sys.argv[1], int(sys.argv[2]), [[]]; NN = {n.name: n for n in R.N}
for s in sys.argv[3:]:
    if s == "/": rows.append([]); continue
    q = s.split(":") + [""] * 6; pose = {}; TINT = int(q[5], 16) if q[5] else None
    for e in filter(None, q[4].split(",")): a, b, c = e.split("="); pose.setdefault(a, {})[b] = float(c)
    rows[-1].append(picture(tris_of(NN[q[0]], pose=pose), h, int(h * 1.12), float(q[1] or 200), float(q[2] or 14), float(q[3] or 1.1)))
if rows != [[]]: w = max(sum(i.shape[1] for i in r) for r in rows); save(out, np.concatenate([np.concatenate(r + [np.ones((h, w - sum(i.shape[1] for i in r), 3)) * .8], 1) for r in rows]))
