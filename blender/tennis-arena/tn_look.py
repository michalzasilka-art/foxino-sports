"""Pictures of the tennis pieces without a render (numpy only, no place in the queue): low winter sun, blue sky, violet shade. Grown from my village pictures (hv_look.py).
  python tn_look.py scene.npz out.png W H "ex,ey,ez lx,ly,lz fov" ...      several views side by side; env COLS, SS, FOX=fox.npz, EXPO"""
import json
import os
import sys
import time

import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tn_raster import h2, lin, png, raster, srgb, unit

c_ = lambda h: lin(h2(h)).astype('f4')
SKY = [(-1.0, 'B9C8F0'), (.00, 'FFE9CF'), (.05, 'E9E6F2'), (.13, 'B4D8FA'), (.30, '6DB4F6'), (.60, '3B86E6'), (1.0, '2A62CC')]
SK_Y, SK_C = np.array([s[0] for s in SKY]), np.stack([c_(s[1]) for s in SKY])
AMB_UP, AMB_SIDE, AMB_DN = c_('A9C4FF') * .62, c_('A79BEE') * .52, c_('7C66C8') * .42
KEY, KEYD = c_('FFE2B4') * 1.18, unit(np.array([-.78, .38, .50]))
GLOW, GLOWD = c_('FFB98A') * .10, unit(np.array([.48, .84, .20]))
HAZE = c_('BFD6F8')
MIST = c_('D6E2FA')
GAZ = np.radians(-55)


def sky(ray):
    up = ray[..., 2]
    az = np.arctan2(ray[..., 0], ray[..., 1]) - GAZ
    k = np.exp(-(az / .55) ** 2)
    c = np.stack([np.interp(up, SK_Y, SK_C[:, i]) for i in range(3)], -1)
    cold = np.stack([np.interp(up + .09, SK_Y, SK_C[:, i]) for i in range(3)], -1)
    return (cold + (c - cold) * k[..., None]).astype('f4')


def vnoise(x, y, seed):
    i, j = np.floor(x).astype(np.int64), np.floor(y).astype(np.int64)
    fx, fy = x - i, y - j
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)

    def h(a, b):
        n = (a * 374761393 + b * 668265263 + seed * 144269) & 0xffffffff
        n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
        return ((n ^ (n >> 16)) & 0xffff) / 32767.5 - 1
    return (h(i, j) * (1 - fx) + h(i + 1, j) * fx) * (1 - fy) + (h(i, j + 1) * (1 - fx) + h(i + 1, j + 1) * fx) * fy


def load(path):
    d = np.load(path, allow_pickle=False)
    m = json.loads(str(d["meta"]))
    its = [dict(V=d["V%d" % i], N=d["N%d" % i], F=d["F%d" % i], C=d["C%d" % i], O=d["O%d" % i], kind=1 if q["kind"] == "glow" else 0, spec=q["spec"], cast=q["cast"], two=q["two"], name=q["name"], thin=int(q["name"] in ("broken", "lipslab"))) for i, q in enumerate(m["items"])]
    return its, m


def merge(items):
    out = {k: [] for k in "VNFCOUtkscwhn"}
    pics, k = [], 0
    for it in items:
        n, m = len(it["V"]), len(it["F"])
        out["V"].append(np.asarray(it["V"], 'f8')), out["N"].append(np.asarray(it["N"], 'f8'))
        out["F"].append(np.asarray(it["F"], int).reshape(-1, 3) + k)
        out["C"].append(np.asarray(it.get("C", np.ones((n, 3)) * .8), 'f8')), out["O"].append(np.asarray(it.get("O", np.ones(n)), 'f8'))
        out["U"].append(np.asarray(it.get("U", np.zeros((n, 2))), 'f8'))
        out["t"].append(np.full(m, len(pics) if "U" in it else -1))
        if "U" in it:
            pics.append(it["T"])
        for key, name, dflt in (("k", "kind", 0), ("s", "spec", 0.0), ("c", "cast", 1), ("w", "two", 0), ("h", "hero", 0), ("n", "thin", 0)):
            out[key].append(np.full(m, it.get(name, dflt), 'f4'))
        k += n
    return {q: np.concatenate(v) for q, v in out.items()}, pics


def render(items, lights, sprites, eye, look, fov, W, H, ss=2, roll=0.0, focus=(0, 10, 5), reach=34, haze=(45, 420), exposure=1.0, stats=None, ortho=None, bg=None, grade=1.0, fogon=True, jit=(0, 0)):
    W0, H0 = W, H
    W, H = W * ss, H * ss
    p = np.array(eye, float)
    f = unit(np.array(look, float) - p)
    R = unit(np.cross(f, [0, 0, 1.]))
    Up = np.cross(R, f)
    a = np.radians(roll)
    R, Up = R * np.cos(a) + Up * np.sin(a), Up * np.cos(a) - R * np.sin(a)
    G, pics = merge(items)
    V, N, F, C, O, U = (G[q] for q in "VNFCOU")
    fl = {q: G[q] for q in "tkscwhn"}
    s = H / 2 / np.tan(np.radians(fov / 2)) if not ortho else H / ortho
    z = (V - p) @ f
    near = .15
    if not ortho:                                                  # cut what reaches behind the lens
        S = z[F] > near
        cut = np.nonzero(S.any(1) & ~S.all(1))[0]
        nv, nf, src, k = [], [], [], len(V)
        for t in cut:
            ids, o = list(F[t]), []
            for i, j in zip(ids, ids[1:] + ids[:1]):
                if z[i] > near:
                    o.append(i)
                if (z[i] > near) != (z[j] > near):
                    nv.append((i, j, (near - z[i]) / (z[j] - z[i])))
                    o.append(k)
                    k += 1
            for i in range(1, len(o) - 1):
                nf.append((o[0], o[i], o[i + 1])), src.append(t)
        good = S.all(1)
        if nv:
            i, j, q = np.array([v[0] for v in nv]), np.array([v[1] for v in nv]), np.array([v[2] for v in nv])[:, None]
            V, N, C, U = (np.concatenate([Q, Q[i] * (1 - q) + Q[j] * q]) for Q in (V, N, C, U))
            O = np.concatenate([O, O[i] * (1 - q[:, 0]) + O[j] * q[:, 0]])
            F = np.concatenate([F, np.array(nf)])
            fl = {a_: np.concatenate([b_, b_[src]]) for a_, b_ in fl.items()}
            good = np.concatenate([good, np.ones(len(nf), bool)])
    else:
        good = np.ones(len(F), bool)
    # what the cool key light sees
    sx = unit(np.cross(KEYD, [0, 0, 1.]))
    sy = np.cross(sx, KEYD)
    M = 3200
    k = M / 2 / reach
    fc = np.array(focus, float)
    q = V - fc
    SZ, *_ = raster(M / 2 + q @ sx * k, M / 2 + q @ sy * k, q @ KEYD, F, M, M, (fl["c"] > 0) & (fl["k"] == 0) & good)
    q = V - p
    z = q @ f
    zz = np.where(z > .05, z, .05) if not ortho else np.ones(len(z))
    X, Y = W / 2 + q @ R / zz * s + jit[0], H / 2 - q @ Up / zz * s + jit[1]
    fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    front = (((p - V[F[:, 0]]) * fn).sum(1) > 0) if not ortho else (fn @ -f > 0)
    if stats is not None:
        a_, b_ = X[F], Y[F]
        stats["tris"] = int((good & (a_.max(1) > 0) & (a_.min(1) < W) & (b_.max(1) > 0) & (b_.min(1) < H) & (fl["k"] != 2)).sum())
    D, I, A, B = raster(X, Y, 1 / zz if not ortho else 1000 - z, F, W, H, good & (front | (fl["w"] > 0)))
    del X, Y, q
    gy, gx = np.mgrid[0:H, 0:W].astype('f4')
    gx, gy = gx - jit[0], gy - jit[1]
    ray = (f + ((gx + .5 - W / 2) / s)[..., None] * R + ((H / 2 - gy - .5) / s)[..., None] * Up).astype('f4') if not ortho else np.broadcast_to(f.astype('f4'), (H, W, 3)).copy()
    ray /= np.linalg.norm(ray, axis=-1, keepdims=True)
    del gy, gx
    pic = sky(ray) if bg is None else np.broadcast_to(np.asarray(bg, 'f4'), (H, W, 3)).copy()
    on = I >= 0
    t = I[on]
    iz = 1 / D[on] if not ortho else 1000 - D[on]
    w0, w1 = (A[on] * iz / zz[F[t, 0]], B[on] * iz / zz[F[t, 1]]) if not ortho else (A[on], B[on])
    W3 = np.stack([w0, w1, 1 - w0 - w1], 1).astype('f4')
    del A, B, D
    at = lambda Q: np.einsum('ij,ijk->ik', W3, Q[F[t]].astype('f4'))
    P, Nn, col, E = at(V), unit(at(N)), at(C), -ray[on]
    occ = (W3 * O[F[t]]).sum(1).astype('f4')
    kind, spec, hero = fl["k"][t], fl["s"][t], fl["h"][t]
    for i, Tx in enumerate(pics):
        m = fl["t"][t] == i
        if m.any():
            uv = at(U)[m]
            col[m] = lin(Tx[(uv[:, 1] % 1 * Tx.shape[0]).astype(int) % Tx.shape[0], (uv[:, 0] % 1 * Tx.shape[1]).astype(int) % Tx.shape[1], :3] / 255.)
    flip = (fl["w"][t] > 0) & ((Nn * E).sum(1) < -.15)
    Nn[flip] *= -1
    # shade
    g = P + Nn * .05 + KEYD * .03 - fc
    lit = np.zeros(len(P), 'f4')
    r = np.random.default_rng(3).random((2, len(P)), 'f4')
    for j in range(6):
        a_ = (j + r[0]) / 6 * np.pi * 2
        o = np.sqrt((j * .618 + r[1]) % 1) * .22 * k
        ix, iy = (M / 2 + g @ sx * k + np.cos(a_) * o).astype(int), (M / 2 + g @ sy * k + np.sin(a_) * o).astype(int)
        ins = (ix >= 0) & (iy >= 0) & (ix < M) & (iy < M)
        lit += np.where(ins, SZ[np.clip(iy, 0, M - 1), np.clip(ix, 0, M - 1)] < g @ KEYD, True) / 6
    u = Nn[:, 2:3]
    amb = np.where(u > 0, AMB_SIDE + (AMB_UP - AMB_SIDE) * u, AMB_SIDE + (AMB_DN - AMB_SIDE) * -u)
    oc = np.where(hero > 0, 1, occ)[:, None]
    L = amb * (.16 + .84 * oc) + KEY * (np.clip(Nn @ KEYD * .85 + .15, 0, 1) * lit)[:, None] + GLOW * (np.clip(Nn @ GLOWD, 0, 1) * np.where(hero > 0, 1, occ ** 1.5))[:, None]
    L = L + (fl["n"][t] * .26)[:, None] * np.array([.8, .92, 1.15], "f4")          # small pieces of snow let the light through
    S_ = np.zeros_like(L)
    # lamps: only where they reach on the picture
    iy, ix = np.nonzero(on)
    idx = np.full((H, W), -1, 'i4')
    idx[on] = np.arange(len(P))
    LG = np.zeros_like(L)
    for lp, lc, pw, ln, LR in lights:
        still, LR = LR < 0, abs(LR)
        lp, lc, ln = np.array(lp, 'f4'), np.array(lc, 'f4'), np.array(ln, 'f4')
        zc = (lp - p) @ f
        if not ortho:
            if zc < -LR:
                continue
            if zc > LR * 1.2:
                cx, cy, rr = W / 2 + (lp - p) @ R / zc * s, H / 2 - (lp - p) @ Up / zc * s, LR / (zc - LR) * s
            else:
                cx, cy, rr = W / 2, H / 2, W + H
        else:
            cx, cy, rr = W / 2 + (lp - p) @ R * s, H / 2 - (lp - p) @ Up * s, LR * s
        x0, x1, y0, y1 = (int(np.clip(v, 0, m)) for v, m in ((cx - rr, W), (cx + rr, W), (cy - rr, H), (cy + rr, H)))
        if x1 <= x0 or y1 <= y0:
            continue
        q = idx[y0:y1, x0:x1].ravel()
        q = q[q >= 0]
        dv = lp - P[q]
        d2 = (dv * dv).sum(1)
        m = (d2 < LR * LR) & (kind[q] == 0) & ((hero[q] == 0) | (not still))
        q, dv, d2 = q[m], dv[m], d2[m]
        if not len(q):
            continue
        dl = np.sqrt(d2) + 1e-4
        ld = dv / dl[:, None]
        nl = np.clip((Nn[q] * ld).sum(1) * .88 + .12, 0, 1)
        fall = pw / (d2 + .9) * (1 - (dl / LR) ** 2) ** 2
        if np.any(ln):
            fall = fall * np.clip(-(ld @ ln) * .85 + .30, 0, 1)
        LG[q] += (fall * nl)[:, None] * lc
        sp = spec[q] > 0
        if sp.any():
            h = unit(ld[sp] + E[q][sp])
            S_[q[sp]] += (fall[sp] * np.clip((Nn[q][sp] * h).sum(1), 0, 1) ** 40 * spec[q][sp] * 1.6)[:, None] * lc
    LG = 1.55 * (1 - np.exp(-LG / 1.55))
    fr = (1 - np.clip((Nn * E).sum(1), 0, 1))[:, None] ** 3
    L = L + LG
    c = col * L + S_ + fr * spec[:, None] * sky(unit(2 * (Nn * E).sum(1)[:, None] * Nn - E)) * .5 * (.3 + .7 * oc)
    hm = hero > 0
    if hm.any():                                                   # him: the rim the kit gives its riders, warm from the lamps on one side, cold from the sky on the other
        rr = np.clip(1 - (Nn[hm] * E[hm]).sum(1), 0, 1) ** 2.6
        sd = np.clip(Nn[hm] @ R * .5 + .5, 0, 1)[:, None]
        c[hm] = col[hm] * (L[hm] * 1.02 + .06) + rr[:, None] * (.55 + 1.3 * np.minimum(col[hm].max(1), .7))[:, None] * (c_('FFC98C') * sd * .85 + c_('A8C4FF') * (1 - sd) * .75 * (.4 + .6 * np.clip(Nn[hm, 2:3] + .4, 0, 1)))
    gl = kind == 1
    c[gl] = col[gl] * 1.15
    sk = kind == 2
    c[sk] = col[sk]
    if fogon:
        d = 1 - np.exp(-np.maximum(iz - haze[0], 0) / haze[1])
        low = 0
        d = np.clip(d + low, 0, .92) * np.where(gl, .30, 1) * np.where(sk, 0, 1)
        c = c * (1 - d[:, None]) + HAZE * d[:, None]
    pic[on] = c
    Zd = np.full((H, W), 1e6, 'f4')
    Zd[on] = iz
    # what shines has a halo
    Lh = np.zeros((H, W, 3), 'f4')
    Lh[on] = np.where(gl[:, None], col[gl].mean(0) * .3 + col * .7, np.maximum(c - .95, 0) * .5) if gl.any() else 0
    small = lambda Q, n: Q[:Q.shape[0] // n * n, :Q.shape[1] // n * n].reshape(Q.shape[0] // n, n, Q.shape[1] // n, n, -1).mean((1, 3))
    pic, Zd, Lh = small(pic, ss), Zd[ss // 2::ss, ss // 2::ss][:H0, :W0], small(Lh, ss)
    n = max(1, H0 // 420)
    b = small(Lh, n)
    for sg, kk in ((1.6, .42), (5, .32), (16, .20)):
        x = np.arange(-int(3 * sg), int(3 * sg) + 1)
        kr = np.exp(-(x / sg) ** 2 / 2)
        kr /= kr.sum()
        b2 = b
        for ax in (0, 1):
            pad = [(len(x) // 2,) * 2 if q == ax else (0, 0) for q in range(3)]
            bb = np.pad(b2, pad)
            b2 = sum(w * np.take(bb, np.arange(b2.shape[ax]) + i, ax) for i, w in enumerate(kr))
        up = np.repeat(np.repeat(b2, n, 0), n, 1)
        up = blur3(up, n | 1)
        pic[:up.shape[0], :up.shape[1]] += up * kk * np.array([1, .80, .55])
    pic = np.maximum(pic * exposure, 0)
    pic = np.where(pic < .62, pic, .62 + .38 * (1 - np.exp(-(pic - .62) / .38)))
    out = srgb(np.clip(pic, 0, 1))
    if grade:
        y = out @ [.299, .587, .114]
        out = np.clip(.43 + (out - .43) * (1 + .13 * grade), 0, 1)
        y = out @ [.299, .587, .114]
        out = np.clip(y[..., None] + (out - y[..., None]) * (1 + .16 * grade), 0, 1)
    return out


def blur3(a, n):
    k = max(1, n)                                                  # (odd)
    for ax in (0, 1):
        c = np.cumsum(np.pad(a, [(k // 2 + 1, k // 2) if q == ax else (0, 0) for q in range(3)], mode='edge'), ax, dtype='f8')
        a = ((np.take(c, np.arange(k, c.shape[ax]), ax) - np.take(c, np.arange(0, c.shape[ax] - k), ax)) / k).astype('f4')
    return a


def scene(path):
    d = np.load(path, allow_pickle=False)
    m = json.loads(str(d["meta"]))
    its = []
    for i, q in enumerate(m["items"]):
        it = dict(V=d["V%d" % i], N=d["N%d" % i], F=d["F%d" % i], C=d["C%d" % i], O=np.ones(len(d["V%d" % i]), 'f4'), kind=1 if q["kind"] == "glow" else 0, spec=q["spec"], cast=q["cast"], two=q["two"], hero=q.get("hero", 0))
        if q.get("pic"):
            it.update(U=d["U%d" % i], T=d["T%d" % i])
        its.append(it)
    return its, m


if __name__ == "__main__":
    a = sys.argv[1:]
    its, m = scene(a[0])
    W, H, ss = int(a[2]), int(a[3]), int(os.environ.get("SS", 1))
    AA = [(-.375, -.125), (.125, -.375), (.375, .125), (-.125, .375)] if os.environ.get("AA", "1") == "1" else [(0, 0)]
    pics = []
    for v in a[4:]:
        e, l, fv = v.split()[:3]
        e, l = [tuple(map(float, q.split(','))) for q in (e, l)]
        st = {}
        k = dict(focus=tuple(map(float, os.environ["FOCUS"].split(','))) if "FOCUS" in os.environ else (l[0], l[1], 3), reach=float(os.environ.get("REACH", 34)), stats=st, exposure=float(os.environ.get("EXPO", 1.0)))
        if fv[0] == 'o':
            k["ortho"] = float(fv[1:])
        pics.append(sum(render(its, [], [], e, l, float(fv.lstrip('o')) if fv[0] != 'o' else 40, W, H, ss, jit=j, bg=c_(os.environ["BG"]) if "BG" in os.environ else None, **k) / len(AA) for j in AA))
        print("LOOK", v, st)
    n = int(os.environ.get('COLS', len(pics)))
    rows = [np.concatenate(pics[i:i + n] + [np.zeros_like(pics[0])] * (n - len(pics[i:i + n])), 1) for i in range(0, len(pics), n)]
    png(a[1], np.concatenate(rows, 0))
