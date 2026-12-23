"""Pictures of hv_scene.py's numbers without a render (numpy only, no place in the heavy queue): blue hour, warm lamps, haze, powder.
Grown from Blender B's ex_look.py; new: lamps that light what is round them, sky light per point, soft powder, beams, the Alps.
  python hv_look.py scene.npz fox.npz out.png [W H ss]"""
import json
import os
import sys
import time

import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ex_look import h2, lin, png, raster, srgb, unit
from hv_foxsheet import fox

c_ = lambda h: lin(h2(h)).astype('f4')
SKY = [(-1.0, '3E4C96'), (.00, 'FFB98A'), (.035, 'F79C8E'), (.085, 'B787B4'), (.16, '6470C2'), (.26, '3A54AA'), (.45, '213C88'), (1.0, '101E56')]
SK_Y, SK_C = np.array([s[0] for s in SKY]), np.stack([c_(s[1]) for s in SKY])
AMB_UP, AMB_SIDE, AMB_DN = c_('7FA2F2') * .62, c_('5C6CCB') * .42, c_('42428C') * .30
KEY, KEYD = c_('B0CAFF') * .40, unit(np.array([-.52, -.42, .74]))
GLOW, GLOWD = c_('FF9A86') * .50, unit(np.array([.48, .84, .20]))
HAZE = c_('4C62B8')
MIST = c_('8C9FE2')                                                # the evening mist in the valley: the quiet pale layer behind him
GAZ = np.radians(16)                                               # where the sky is still warm (to the right of straight ahead)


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


def alps(cz):
    """big wedge-shaped peaks: pyramids of steep planes with gullies, dark rock breaking through the snow, the last glow on the sides that look to the west"""
    out = []
    rows = ((((-19, 560, 15.5, 1.25, 1), (-7.5, 640, 11.0, 1.35, 2), (3.5, 620, 13.2, 1.3, 3), (14.5, 560, 16.0, 1.2, 4), (26, 580, 13.5, 1.3, 5), (-30, 600, 13, 1.3, 6)), .16, (330, 720, 260)),
            (((-23, 400, 7.4, 1.05, 7), (-12, 430, 5.4, 1.1, 8), (0, 440, 5.0, 1.0, 9), (9, 420, 6.2, 1.05, 10), (21, 400, 8.6, 1.1, 11)), .34, (270, 470, 130)))
    for peaks, hz, (d0, d1, nd) in rows:
        A, D = np.meshgrid(np.radians(np.linspace(-26, 26, 640)), np.linspace(d0, d1, nd), indexing='ij')
        x, y = D * np.sin(A), D * np.cos(A)
        z, rk = np.full(x.shape, -60.), np.zeros(x.shape)
        wx, wy = 9 * vnoise(x / 42, y / 42, 5) + 3.5 * vnoise(x / 15, y / 15, 6), 9 * vnoise(x / 42, y / 42, 15) + 3.5 * vnoise(x / 15, y / 15, 16)
        for a, d, el, sl, sd in peaks:
            g = np.random.default_rng(sd)
            px, py = d * np.sin(np.radians(a)), d * np.cos(np.radians(a))
            H = cz + d * np.tan(np.radians(el))
            dx, dy = x - px + wx, y - py + wy
            n = 5
            h = np.full(x.shape, 1e9)
            t0 = g.uniform(0, 6.28)
            th = np.arctan2(dy, dx)
            r = np.hypot(dx, dy)
            for i in range(n):
                t = t0 + (i + g.uniform(-.25, .25)) * 2 * np.pi / n
                h = np.minimum(h, -(dx * np.cos(t) + dy * np.sin(t)) * sl * g.uniform(.8, 1.25))
            gul = np.abs(((th * 13 / (2 * np.pi) + .7 * vnoise(r / 40, th * 2, sd)) % 1) * 2 - 1)      # gullies running down
            h = h - r * .16 * gul + 2.0 * vnoise(x / 11, y / 11, 30 + sd) * np.minimum(1, r / 25)
            up = H + h > z
            z = np.where(up, H + h, z)
            rk = np.where(up, gul + .5 * vnoise(th * 9, r / 26, 40 + sd), rk)
        P = np.stack([x, y, z], -1)
        n = unit(np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1)))
        n *= np.sign(n[..., 2:3])
        el = (z - cz) / np.hypot(x, y)
        rock = np.clip((.66 + .16 * (rk - .5) - n[..., 2]) / .035, 0, 1)[..., None]
        k = np.clip(n @ unit(np.array([-.62, -.30, .55])), 0, 1)[..., None]
        w = (np.clip(n @ unit(np.array([.80, -.20, .30])), 0, 1) ** 1.2 * np.clip((el - .055) / .10, 0, 1))[..., None]
        L = c_('6F8FE4') * (.26 + .52 * k) + c_('FF8A72') * 1.25 * w
        col = L * (c_('F6F6FF') * (1 - rock) + c_('4C4E78') * rock)
        f = np.clip(hz + .55 * np.exp(-np.maximum(el, 0) / .040), 0, .95)[..., None]
        col = col * (1 - f) + c_('5A6CC0') * f
        W, H_ = x.shape
        k = np.arange(W * H_).reshape(W, H_)
        a, b, c, d = k[:-1, :-1].ravel(), k[1:, :-1].ravel(), k[1:, 1:].ravel(), k[:-1, 1:].ravel()
        F = np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)])
        q = z.reshape(-1)[F].max(1) > -30
        out.append(dict(V=P.reshape(-1, 3), N=n.reshape(-1, 3), F=F[q], C=col.reshape(-1, 3), kind=2, cast=0, two=1))
    return out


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


def render(items, lights, sprites, eye, look, fov, W, H, ss=2, roll=0.0, focus=(0, 10, 5), reach=26, haze=(26, 270), exposure=1.0, stats=None, ortho=None, bg=None, grade=1.0, fogon=True, jit=(0, 0)):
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
    M = 2600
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
    amb = amb * (.60 + .40 * np.clip((P[:, 2] + 3) / 11, 0, 1) + .40 * np.clip((P[:, 1] - 30) / 40, 0, 1)).clip(0, 1)[:, None]      # the street is a dark shaft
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
        low = np.exp(-np.maximum(P[:, 2] + 6, 0) / 9) * np.clip((iz - 30) / 80, 0, 1) * .72
        d = np.clip(d + low, 0, .92) * np.where(gl, .30, 1) * np.where(sk, 0, 1)
        c = c * (1 - d[:, None]) + (HAZE * .62 + (MIST - HAZE * .62) * np.clip((iz - 40) / 90, 0, 1)[:, None]) * d[:, None]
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
    if sprites:
        soft(pic, Zd, sprites, lights, p, f, R, Up, s / ss, W0, H0, ortho, fogon, haze)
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


_PUFF = {}


def puff(s):
    """a ragged cloud of powder, 96 x 96: how thick, and how it catches the light from above"""
    if s not in _PUFF:
        g = np.linspace(-1, 1, 96)
        x, y = np.meshgrid(g, g)
        n = .55 * vnoise(x * 2.2 + 9 * s, y * 2.2, 11 + s) + .3 * vnoise(x * 4.6, y * 4.6 + 5 * s, 23 + s) + .18 * vnoise(x * 9.5 + s, y * 9.5, 31 + s)
        r = np.hypot(x, y)
        a = np.clip((1.0 - r) * 1.35 + n * .42 - .10, 0, 1) * np.clip((1 - r) / .22, 0, 1)
        h = np.clip(.62 - .38 * y + .35 * n, 0, 1.2)                    # (row 0 = up on the picture)
        _PUFF[s] = (a ** 1.1).astype('f4'), h.astype('f4')
    return _PUFF[s]


def soft(pic, Z, sprites, lights, p, f, R, Up, s, W, H, ortho, fogon, haze):
    LP = np.array([l[0] for l in lights]) if lights else np.zeros((0, 3))
    LC, LW, LR = np.array([l[1] for l in lights]), np.array([l[2] if l[4] > 0 else 0 for l in lights]), np.array([l[4] for l in lights])
    LNn = np.array([l[3] for l in lights])
    pr = lambda q: ((q - p) @ f, W / 2 + (q - p) @ R / (max((q - p) @ f, .05) if not ortho else 1) * s, H / 2 - (q - p) @ Up / (max((q - p) @ f, .05) if not ortho else 1) * s)

    def glowat(q):
        dv = LP - q
        d2 = (dv ** 2).sum(1)
        w = LW / (d2 + 1.6) * np.clip(1 - d2 / LR ** 2, 0, 1) ** 2
        has = np.abs(LNn).sum(1) > 0
        w = w * np.where(has, np.clip(-((dv / np.sqrt(d2 + 1e-6)[:, None]) * LNn).sum(1) + .35, 0, 1), 1)
        return (w[:, None] * LC).sum(0)
    amb = (AMB_UP + AMB_SIDE) * .52
    for sp in sorted(sprites, key=lambda q: -((np.array(q["p"]) - p) @ f)):
        q0 = np.array(sp["p"], float)
        z, x, y = pr(q0)
        if z < .35:
            continue
        k = s / (z if not ortho else 1)
        c = np.array(sp["c"], 'f4')
        if sp["k"] == "glow":
            r = sp["r"] * k
            x0, x1, y0, y1 = max(0, int(x - r)), min(W, int(x + r) + 1), max(0, int(y - r)), min(H, int(y + r) + 1)
            if x1 <= x0 or y1 <= y0:
                continue
            d = np.hypot(np.arange(x0, x1) + .5 - x, (np.arange(y0, y1) + .5 - y)[:, None]) / r
            a = np.clip(1 - d, 0, 1) ** 2.6 * sp["a"] * (Z[y0:y1, x0:x1] > z - .5)
            pic[y0:y1, x0:x1] += a[..., None] * c * .8
        elif sp["k"] in ("beam", "streak"):
            z1, xb, yb = pr(np.array(sp["q"], float))
            if z1 < .35:
                continue
            r0, r1 = sp["r"] * k, sp.get("r1", sp["r"]) * s / (z1 if not ortho else 1)
            if sp["k"] == "streak":
                r0, r1 = max(r0, .7), max(r1, .5)
            m = max(r0, r1) + 1
            x0, x1, y0, y1 = max(0, int(min(x, xb) - m)), min(W, int(max(x, xb) + m) + 1), max(0, int(min(y, yb) - m)), min(H, int(max(y, yb) + m) + 1)
            if x1 <= x0 or y1 <= y0:
                continue
            gx, gy = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5)
            dx, dy = xb - x, yb - y
            L2 = dx * dx + dy * dy + 1e-6
            t = np.clip(((gx - x) * dx + (gy - y) * dy) / L2, 0, 1)
            d = np.hypot(gx - x - dx * t, gy - y - dy * t) / (r0 + (r1 - r0) * t)
            zt = 1 / ((1 - t) / z + t / z1) if not ortho else z + (z1 - z) * t
            if sp["k"] == "beam":
                a = np.exp(-(d * 1.7) ** 2) * (1 - t) ** 1.5 * np.clip(t * 14, 0, 1) * sp["a"] * np.clip((Z[y0:y1, x0:x1] - zt) / 1.2 + .3, 0, 1)
                pic[y0:y1, x0:x1] += a[..., None] * c
            else:
                a = np.clip(1.4 - d, 0, 1) * np.sin(np.pi * np.clip(t * .9 + .1, 0, 1)) * sp["a"] * (Z[y0:y1, x0:x1] > zt)
                L = np.minimum(amb * 1.6 + glowat(q0) * .9, 1.6) if sp.get("lit", 1) else 1
                pic[y0:y1, x0:x1] = pic[y0:y1, x0:x1] * (1 - a[..., None]) + a[..., None] * c * L
        else:
            r = sp["r"] * k
            st = sp.get("st", 1.0)
            x0, x1, y0, y1 = max(0, int(x - r * st)), min(W, int(x + r * st) + 1), max(0, int(y - r)), min(H, int(y + r) + 1)
            if x1 <= x0 or y1 <= y0 or r < .5:
                continue
            A, Hh = puff(sp["s"])
            u, v = np.meshgrid((np.arange(x0, x1) + .5 - x) / (r * st), (np.arange(y0, y1) + .5 - y) / r)
            ca, sa = np.cos(sp["rot"]), np.sin(sp["rot"])
            iu, iv = ((u * ca - v * sa) * .5 + .5) * 95, ((u * sa + v * ca) * .5 + .5) * 95
            ok = (iu >= 0) & (iu < 95) & (iv >= 0) & (iv < 95)
            iu, iv = np.clip(iu, 0, 94.99), np.clip(iv, 0, 94.99)
            i, j = iu.astype(int), iv.astype(int)
            fu, fv = iu - i, iv - j
            smp = lambda T: (T[j, i] * (1 - fu) + T[j, i + 1] * fu) * (1 - fv) + (T[j + 1, i] * (1 - fu) + T[j + 1, i + 1] * fu) * fv
            a = smp(A) * ok * sp["a"] * np.clip((Z[y0:y1, x0:x1] - z) / (sp["r"] * .7) + .35, 0, 1)
            if not ortho:
                a = a * np.clip((z - .6) / 1.2, 0, 1)
            h = np.clip(.60 - .42 * v, .1, 1.05) * .55 + smp(Hh) * .45
            g = glowat(q0)
            g = 1.3 * (1 - np.exp(-g / 1.3))
            L = (amb * (.55 + .75 * h[..., None]) + g * (.45 + .6 * h[..., None])) * sp.get('g', 1)
            if fogon:
                d = 1 - np.exp(-max(z - haze[0], 0) / haze[1])
                L = L * (1 - d) + HAZE * .62 * d
            pic[y0:y1, x0:x1] = pic[y0:y1, x0:x1] * (1 - a[..., None]) + a[..., None] * c * L


if __name__ == "__main__":
    t0 = time.time()
    A = sys.argv[1:]
    B_, A = A, [a for a in A if a[:2] != '--']
    W, H, ss = (int(v) for v in A[3:6]) if len(A) > 5 else (390, 844, 1)
    its, m = load(A[0])
    d = np.load(A[1])
    at = (0, 2.2, 13.33)
    fx = fox(d, 'grab_tail:0.7', 142, 18, -24, 1.50, at)
    fx.update(kind=0, hero=1, cast=1)
    if 'tree' in A[0]:
        fx['V'] = fx['V'] * 0 - 500
    eye = (0.0, at[1] - 4.5, at[2] + 1.25)
    st = {}
    pit = np.radians(-19.5)
    lk, fov, roll = (eye[0], eye[1] + np.cos(pit), eye[2] + np.sin(pit)), 65, -11
    if len(A) > 6:                                                 # another camera: x,y,z x,y,z fov
        eye, lk, fov, roll = tuple(map(float, A[6].split(','))), tuple(map(float, A[7].split(','))), float(A[8]), 0
    AA = [(0, 0)] if '--smooth' not in B_ else [(-.375, -.125), (.125, -.375), (.375, .125), (-.125, .375)]          # four pictures, each a part of a pixel aside: smooth edges without the memory of a big picture
    mt = alps(eye[2])
    pic = sum(render(its + [fx] + mt, m["lights"], m["sprites"], eye, lk, fov, W, H, ss, roll=roll, stats=st, jit=j) / len(AA) for j in AA)
    png(A[2], pic)
    print("LOOK", A[2], pic.shape, st, "%.1fs" % (time.time() - t0))
