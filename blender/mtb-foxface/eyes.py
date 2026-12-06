# eyes.py: upper eyelids + EyesClosed / EyeClosedL / EyeClosedR shape keys on the skier's Body (rest space)
# blender -b in.blend -P eyes.py -- out.blend report.json
#
# Each painted eye (a big bulged almond on the one Tripo mesh) gets an upper lid: a small grid in Body itself, the fur
# purple with a dark lash band at its edge (same material and texture), skinned like the surface under it.
#  open (0)   : the lid lies folded over the painted dark top outline (it reads as that outline)
#  0.15 (rest): the lash reaches the top of the iris
#  closed (1) : the lid covers the whole eye and lands on the fur just below it; a soft closed-eye line
# Shape keys move vertices in straight lines, and these eyes are deep domes, so a lid sliding over a dome would cut into
# it half way. The same key therefore presses the eyeball back (along the eye's own normal, so the painted eye does not
# move in a front view) just ahead of the lid, by exactly what a time-stepped coverage solve says is needed.
import bpy, bmesh, json, sys, math, os
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index('--') + 1:]
out_blend, rep_path = a[0], a[1]
E = lambda k, d: float(os.environ.get(k, d))
ob = bpy.data.objects['Body']; me = ob.data
NV0 = len(me.vertices)
P = np.array([v.co[:] for v in me.vertices])
img = [i for i in bpy.data.images if 'BaseColor' in i.name][0]; TW, TH = img.size; px = np.array(img.pixels[:], np.float32).reshape(TH, TW, 4)[:, :, :3]
uvl = me.uv_layers.active.data
bvh = BVHTree.FromPolygons([v.co for v in me.vertices], [p.vertices for p in me.polygons])
gi = {g.index: g.name for g in ob.vertex_groups}
WV = [{gi[g.group]: g.weight for g in v.groups} for v in me.vertices]
headw = np.array([w.get('mixamorig:Head', 0) + w.get('mixamorig:Neck', 0) for w in WV])

# ---- dense texture samples around the eyes ---------------------------------------------------------------------
N = 10; pts, cols, uvs = [], [], []
for p in me.polygons:
    c = p.center
    if not (0.66 < c.z < 0.86 and c.y < 0.04 and abs(c.x) < 0.14): continue
    vs = [me.vertices[i].co for i in p.vertices]; uv = [uvl[l].uv.copy() for l in p.loop_indices]
    for i in range(N + 1):
        for j in range(N + 1 - i):
            w = (i / N, j / N, (N - i - j) / N)
            q = vs[0] * w[0] + vs[1] * w[1] + vs[2] * w[2]; u = uv[0] * w[0] + uv[1] * w[1] + uv[2] * w[2]
            pts.append(q[:]); uvs.append((u.x, u.y)); cols.append(px[min(TH - 1, int(u.y * TH)), min(TW - 1, int(u.x * TW))])
pts = np.array(pts); cols = np.array(cols); uvs = np.array(uvs)
r_, g_, b_ = cols[:, 0], cols[:, 1], cols[:, 2]
white = (cols.min(1) > 0.82) & (cols.max(1) - cols.min(1) < 0.12); green = (g_ > r_ + 0.15) & (g_ > b_ + 0.05); dark = cols.max(1) < 0.25
purple = (b_ > 0.45) & (r_ > 0.3) & (g_ < 0.42) & (b_ > g_ + 0.2)

def find_patch(mask_fn, near_uv, rad=0.03, win=10):
    """a uniform win x win texel patch (in the 2048 texture) whose colour passes mask_fn, nearest to near_uv"""
    best = None
    cx, cy = int(near_uv[0] * TW), int(near_uv[1] * TH); R = int(rad * TW)
    for y in range(max(0, cy - R), min(TH - win, cy + R), 2):
        for x in range(max(0, cx - R), min(TW - win, cx + R), 2):
            blk = px[y:y + win, x:x + win].reshape(-1, 3)
            if blk.std(0).max() < 0.02 and mask_fn(blk.mean(0)):
                d = (x - cx) ** 2 + (y - cy) ** 2
                if best is None or d < best[0]: best = (d, (x + win / 2) / TW, (y + win / 2) / TH, blk.mean(0))
    return best

rep = {}
lid_v = []      # (side, basis co, closed co, weights dict, uv, smile delta)  per new vertex (index order = creation order)
lid_f = []      # faces as tuples of local lid vertex indices
press = {}      # existing vertex -> displacement vector at EyesClosed = 1 (and its side)
for side, sx in (('L', 1), ('R', -1)):
    S = np.sign(pts[:, 0]) == sx
    gc = pts[S & green].mean(0)
    near = S & (np.linalg.norm(pts - gc, axis=1) < 0.045)
    eyep = near & (white | green)
    Q = pts[eyep]; keep = np.ones(len(Q), bool)
    for it in range(4):
        A = np.c_[2 * Q[keep], np.ones(keep.sum())]; bb = (Q[keep] ** 2).sum(1); sol = np.linalg.lstsq(A, bb, rcond=None)[0]; sc = sol[:3]; Rs = float(np.sqrt(sol[3] + sc @ sc))
        res = np.abs(np.linalg.norm(Q - sc, axis=1) - Rs); keep = res <= np.percentile(res[keep], 90)
    ec = Q[keep].mean(0); n = ec - sc; n /= np.linalg.norm(n)
    up = np.array([0, 0, 1.0]); up -= n * (up @ n); up /= np.linalg.norm(up); rt = np.cross(up, n)
    # eye-plane raster of the front-most sample colour class: 0.5 mm pixels over +-55 mm
    PXS, HALF = 0.0005, 0.055; G = int(2 * HALF / PXS)
    d = pts - ec; X = d @ rt; Y = d @ up; Z = d @ n
    cls = np.zeros((G, G), np.int8); zb = np.full((G, G), -1e9)
    sel = S & (np.linalg.norm(d, axis=1) < 0.07)
    code = np.where(white | green, 1, np.where(dark, 2, np.where(purple, 3, 4)))
    ix = ((X + HALF) / PXS).astype(int); iy = ((Y + HALF) / PXS).astype(int)
    for k in np.where(sel & (ix >= 1) & (ix < G - 1) & (iy >= 1) & (iy < G - 1))[0]:
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                yy, xx = iy[k] + dy, ix[k] + dx
                if Z[k] > zb[yy, xx]: zb[yy, xx] = Z[k]; cls[yy, xx] = code[k]
    # connected eye mask (white/iris/pupil, holes filled) from the iris centre
    gx, gy = int(((gc - ec) @ rt + HALF) / PXS), int(((gc - ec) @ up + HALF) / PXS)
    ok = (cls == 1) | (cls == 2)
    oy, ox = np.where(ok); kk = int(np.argmin((oy - gy) ** 2 + (ox - gx) ** 2)); gy, gx = int(oy[kk]), int(ox[kk])   # nearest eye pixel to the iris centre
    mask = np.zeros((G, G), bool); st = [(gy, gx)]
    while st:
        yy, xx = st.pop()
        if mask[yy, xx] or not ok[yy, xx]: continue
        mask[yy, xx] = True
        for ny, nx in ((yy + 1, xx), (yy - 1, xx), (yy, xx + 1), (yy, xx - 1)):
            if 0 <= ny < G and 0 <= nx < G and not mask[ny, nx]: st.append((ny, nx))
    # per column: the white/iris top & bottom (dark pixels inside the eye count, the dark top outline band does not)
    ys = np.arange(G) * PXS - HALF + PXS / 2; xs = ys.copy()
    # the eye's white + iris from all strict samples near the eye (the raster loses the part that wraps round the head)
    ES = S & (white | green) & (np.abs(Y) < 0.036) & (np.linalg.norm(d, axis=1) < 0.07) & (Z > -0.02)
    EX, EY = X[ES], Y[ES]
    x_lo, x_hi = float(np.percentile(EX, 0.3)), float(np.percentile(EX, 99.7))
    def ext(xm, rad=0.002):
        b = np.abs(EX - xm) <= rad
        if b.sum() < 4: return None
        return float(np.percentile(EY[b], 99.5)), float(np.percentile(EY[b], 0.5))
    iris_top = float(Y[near & green].max()) if (near & green).any() else 0.02
    # height map of the surface along n (raycast), in eye-plane coords
    def h_at(xx, yy):
        o = Vector((ec + rt * xx + up * yy + n * 0.06).tolist()); loc, nn, fi, dd = bvh.ray_cast(o, Vector((-n).tolist()), 0.15)
        return (np.array(loc[:]) - ec) @ n if loc else None
    # lid grid
    J, R = int(E('LJ', '12')), int(E('LR', '6'))
    outer_pos = rt[0] * sx > 0                          # which end of the eye-plane x axis is the outer (back) corner
    MXI, MXO = E('MXI', '0.007'), E('MXO', '0.012')
    xsJ = np.linspace(x_lo - (MXO if not outer_pos else MXI), x_hi + (MXO if outer_pos else MXI), J)
    sp = xsJ[1] - xsJ[0]; top, bot = [], []
    for k, xx in enumerate(xsJ):
        t_ = ext(xx, sp / 2 + 0.001)                       # envelope over the whole neighbourhood of the column
        top.append(t_[0] if t_ else None); bot.append(t_[1] if t_ else None)
    for k in range(J):                                     # columns past the eye's ends: a short stub at the nearest real column's middle
        if top[k] is None:
            nb = min((j for j in range(J) if top[j] is not None and j != k and not isinstance(top[j], tuple)), key=lambda j: abs(j - k))
            m_ = (top[nb] + bot[nb]) / 2; top[k], bot[k] = (m_ + 0.0012,), (m_ - 0.0012,)
    top = [t[0] if isinstance(t, tuple) else t for t in top]; bot = [b[0] if isinstance(b, tuple) else b for b in bot]
    top = np.array(top); bot = np.array(bot)
    sm = lambda a_: np.convolve(np.r_[a_[0], a_, a_[-1]], [0.25, 0.5, 0.25], 'valid')
    top = np.maximum(top, sm(top)); bot = np.minimum(bot, sm(bot))          # smooth, but never uncover
    TOPM, OPEN_IN, CLOSE_OUT = E('TOPM', '0.0036'), E('OPEN_IN', '0.0003'), E('CLOSE_OUT', '0.008')
    Ytop = top + TOPM                                   # the lid's fixed upper edge, in the fur above the painted outline
    Yo = top - OPEN_IN                                  # open lash: on the white's top edge
    Yc = bot - CLOSE_OUT                                # closed lash: on the fur below the eye
    for k in range(J):                                   # no tabs: a column's closed edge stays within 3 mm of its neighbours'
        nb = [Yc[j] for j in (k - 1, k + 1) if 0 <= j < J]
        Yc[k] = max(Yc[k], min(nb) - 0.003)
    # every column closes fully (these eyes have blunt ends, with the iris reaching the nasal end)
    # rest check: where is the lash at 0.15 over the iris
    # closed lid surface: the dome flattened toward the outline ring (a soft closed eye), fur unchanged
    ring = [(xx, yy) for xx, yy in zip(np.r_[xsJ, xsJ], np.r_[top, bot])]
    rh = np.array([[xx, yy, h_at(xx, yy) or 0.0] for xx, yy in ring])
    Ar = np.c_[rh[:, 0], rh[:, 1], np.ones(len(rh))]; pl = np.linalg.lstsq(Ar, rh[:, 2], rcond=None)[0]
    KC = E('KC', '0.45')
    def inside_eye(xx, yy):
        i = int((xx + HALF) / PXS); j = int((yy + HALF) / PXS)
        return 0 <= i < G and 0 <= j < G and mask[j, i]
    def hclosed(xx, yy):
        h = h_at(xx, yy); base = pl[0] * xx + pl[1] * yy + pl[2]
        if h is None: return base
        return base + KC * (h - base) if (h > base and inside_eye(xx, yy)) else h
    DO, DC = E('DO', '0.0013'), E('DC', '0.0013')
    # open lash hover: the lash stands out to the height the dome reaches just below it, so its straight path clears
    # most of the dome (a short upper-lid shelf in side view; nothing changes in a front view)
    LW, LK = E('LIFTW', '0.010'), E('LIFTK', '1.0')
    lift = []
    for k, xx in enumerate(xsJ):
        h0 = h_at(xx, Yo[k]) or 0.0
        hs = [h_at(xx, Yo[k] - s_) for s_ in np.linspace(0, LW, 6)]
        lift.append(max(0.0, max([x for x in hs if x is not None] + [h0]) - h0) * LK)
    lift = np.array(lift)
    def surf(xx, yy):
        o = Vector((ec + rt * xx + up * yy + n * 0.06).tolist()); loc, nn, fi, dd = bvh.ray_cast(o, Vector((-n).tolist()), 0.15)
        if loc is None:
            loc, nn, fi, dd = bvh.find_nearest(Vector((ec + rt * xx + up * yy).tolist()))
        nn = np.array(nn[:]); nn = nn if nn @ n > -0.2 else -nn
        return np.array(loc[:]), nn / np.linalg.norm(nn)
    toplane = lambda q: np.array([(q - ec) @ rt, (q - ec) @ up, (q - ec) @ n])
    grid_o = np.zeros((R, J, 3)); grid_c = np.zeros((R, J, 3))
    FR = [float(x) for x in os.environ.get('FR', '0,0.32,0.58,0.78,0.92,1').split(',')]; assert len(FR) == R
    for r in range(R):
        f = FR[r]
        for k, xx in enumerate(xsJ):
            yo = Ytop[k] - f * (Ytop[k] - Yo[k]); yc = Ytop[k] - f * (Ytop[k] - Yc[k])
            edge = (r == 0) or (k == 0) or (k == J - 1)        # the lid's fixed top row and its two ends are tucked into the skin: no slit to see under
            dO = E('DBURY', '-0.002') if edge else DO; dC = E('DBURY', '-0.002') if edge else DC
            if r == R - 1 and os.environ.get('LASH_BURY') == '1': dC = E('DBURY', '-0.002')     # shut: the lash edge tucks into the fur below (no gap to see under)
            po = surf(xx, yo); qo = po[0] + po[1] * dO + n * (lift[k] * f)
            pc = surf(xx, yc)
            hb = pl[0] * xx + pl[1] * yc + pl[2]; hh = (pc[0] - ec) @ n
            if f > 0 and inside_eye(xx, yc) and hh > hb: qc = ec + rt * xx + up * yc + n * (hb + KC * (hh - hb) + dC)   # the flattened dome
            else: qc = pc[0] + pc[1] * (dC if f > 0 else dO)                                                           # fur / the eye's wrap: along the skin normal
            grid_o[r, k] = toplane(qo); grid_c[r, k] = toplane(qc)
    # ---- coverage solve: press every surface vertex under the lid path just enough ------------------------------
    M_ = E('PM', '0.0012'); EDGE = E('EDGE', '0.002')
    ts = np.linspace(E('TMIN', '0.04'), 1.0, 97)          # below TMIN the parked lid's own clearance (DO) does the job
    Vd = P - ec; VX = Vd @ rt; VY = Vd @ up; VZ = Vd @ n
    cand = np.where((np.abs(np.linalg.norm(Vd, axis=1)) < 0.07) & (VX > xsJ[0] - 0.001) & (VX < xsJ[-1] + 0.001) & (VY < Ytop.max() + 0.002) & (VY > Yc.min() - EDGE - 0.002) & (headw > 0.95) & (VZ > -0.03))[0]
    D = np.zeros(len(P))
    def lid_depth(t, xx, yy, edge=EDGE):
        g = grid_o + t * (grid_c - grid_o)
        k = np.searchsorted(g[0, :, 0], xx) - 1
        if k < 0 or k >= J - 1: return None
        w = (xx - g[0, k, 0]) / (g[0, k + 1, 0] - g[0, k, 0])
        col = g[:, k] * (1 - w) + g[:, k + 1] * w            # R x 3 along the column, y decreasing with r
        if yy > col[0, 1] or yy < col[-1, 1] - edge: return None
        if yy < col[-1, 1]: return col[-1, 2]
        for r in range(R - 1):
            if col[r + 1, 1] <= yy <= col[r, 1]:
                u = (col[r, 1] - yy) / max(col[r, 1] - col[r + 1, 1], 1e-9); return col[r, 2] * (1 - u) + col[r + 1, 2] * u
        return None
    for v in cand:
        need = 0.0; why = None
        for t in ts:
            L = lid_depth(t, VX[v], VY[v])
            if L is None: continue
            q = (VZ[v] - (L - M_)) / t
            if q > need: need = q; why = (round(float(t), 2), round(float(L * 1000), 2))
        D[v] = min(need, E('DCAP', '0.012'))
        if need > 0.02: print('  PRESS', side, v, 'x,y,z mm', round(VX[v] * 1000, 1), round(VY[v] * 1000, 1), round(VZ[v] * 1000, 1), 'need mm', round(need * 1000, 1), 'at t, lid mm', why)
    # ---- refine: anything of the head that pokes through the lid (or stands in front of the lash edge) at any t ----
    to_w0 = lambda q: ec + rt * q[0] + up * q[1] + n * q[2]
    nf = [p for p in me.polygons if np.linalg.norm(np.array(p.center[:]) - ec) < 0.075]
    nfv = [tuple(p.vertices) for p in nf]
    tg = sorted(set(np.round(np.r_[np.linspace(0.02, 1.0, 50), 0.15], 3)))
    stats = []
    for it in range(int(E('REFINE', '10'))):
        nviol = 0; worst = 0.0; lifted = 0
        for t in tg:
            Bp = P - np.outer(D, n) * t
            bv_ = BVHTree.FromPolygons([Vector(q) for q in Bp], nfv)
            g = grid_o + t * (grid_c - grid_o)
            samp = []
            KE = os.environ.get('REFINE_EDGES') == '1'
            for r in range(1, R - 1):                                  # the buried top row / end columns are tucked in on purpose
                for k in range(0 if KE else 1, J - 1 if KE else J - 2):
                    for (wr, wk) in ((0, 0), (1, 0), (0, 1), (1, 1), (0.5, 0.5), (1, 0.5)):
                        if KE and ((k == 0 and wk < 0.5) or (k == J - 2 and wk > 0.5)): continue      # the half next to a buried end column
                        q = g[r, k] * (1 - wr) * (1 - wk) + g[r + 1, k] * wr * (1 - wk) + g[r, k + 1] * (1 - wr) * wk + g[r + 1, k + 1] * wr * wk
                        samp.append((q, (r, k, wr, wk)))
            for k in range(1, J - 2):                                    # just below the lash: the skin must not stand in front of the edge
                for wk in (0, 0.5, 1):
                    q = g[R - 1, k] * (1 - wk) + g[R - 1, k + 1] * wk; q = q.copy(); q[1] -= EDGE * 0.75
                    samp.append((q, (R - 1, k, 1, wk)))
            for q, (r, k, wr, wk) in samp:
                o = to_w0(q)
                loc, nn, fi, dist = bv_.ray_cast(Vector(o.tolist()), Vector(n.tolist()), 0.02)
                if fi is None: continue
                need = dist + M_; nviol += 1; worst = max(worst, dist)
                if t < 0.1:                                             # early: lift the parked lid instead of denting the fur
                    for (rr, kk, ww) in ((r, k, (1 - wr) * (1 - wk)), (r + 1, k, wr * (1 - wk)), (r, k + 1, (1 - wr) * wk), (r + 1, k + 1, wr * wk)):
                        if ww > 0.05 and rr < R: grid_o[min(rr, R - 1), kk, 2] += need * 0.6; lifted += 1
                else:
                    for v in nfv[fi]:
                        if headw[v] > 0.95: D[v] = min(D[v] + need / t * 0.6, E('DCAP', '0.012'))
        stats.append((it, nviol, round(worst * 1000, 2), lifted))
        if nviol == 0: break
    print('REFINE', side, stats)
    # pressed skin must not come to rest (near-)coplanar with other skin behind it (asset-qa's 1 mm z-fight band)
    def coplanar_pairs(Bp):
        V_ = [Vector(q) for q in Bp]; bv2 = BVHTree.FromPolygons(V_, nfv, epsilon=0.0); out_ = set()
        Nn = []
        for t3 in nfv:
            a_, b_, c_ = (V_[i] for i in t3); nn_ = (b_ - a_).cross(c_ - a_); Nn.append(nn_.normalized() if nn_.length > 1e-12 else nn_)
        for ti, t3 in enumerate(nfv):
            if not any(D[v] > 0 for v in t3) or Nn[ti].length < 0.5: continue
            a_, b_, c_ = (V_[i] for i in t3); cen = (a_ + b_ + c_) / 3
            for pp in (cen, cen.lerp(a_, .6), cen.lerp(b_, .6), cen.lerp(c_, .6)):
                for _, _, tj, _ in bv2.find_nearest_range(pp, 0.0012):
                    if tj is None or tj == ti or set(nfv[tj]) & set(t3) or Nn[tj].dot(Nn[ti]) < 0.995: continue
                    out_.add(ti)
        return out_
    for it in range(6):
        bad = set()
        for t in (0.25, 0.5, 0.75, 1.0): bad |= coplanar_pairs(P - np.outer(D, n) * t)
        if not bad: break
        for ti in bad:
            for v in nfv[ti]:
                if D[v] > 0: D[v] = min(D[v] + 0.0015, E('DCAP', '0.012') + 0.004)
    print('COPLANAR', side, 'rounds', it, 'left', len(bad))
    # the lid itself must not rest within asset-qa's z-fight band of the skin at any value: nudge those lid vertices
    nudged = 0
    for it2 in range(8):
        hits = set()
        for t in (0.0, 0.15, 0.25, 0.5, 0.75, 1.0):
            Bp = P - np.outer(D, n) * t; V_ = [Vector(q) for q in Bp]; bv2 = BVHTree.FromPolygons(V_, nfv, epsilon=0.0)
            g = grid_o + t * (grid_c - grid_o); W_ = lambda r, k: Vector(to_w0(g[r, k]).tolist())
            for r in range(R - 1):
                for k in range(J - 1):
                    for tri in (((r, k), (r + 1, k), (r + 1, k + 1)), ((r, k), (r + 1, k + 1), (r, k + 1))):
                        a_, b_, c_ = (W_(*q) for q in tri); nn_ = (b_ - a_).cross(c_ - a_)
                        if nn_.length < 1e-12: continue
                        nn_.normalize(); cen = (a_ + b_ + c_) / 3
                        for pp in (cen, cen.lerp(a_, .6), cen.lerp(b_, .6), cen.lerp(c_, .6)):
                            for loc, nn2, fi, dd_ in bv2.find_nearest_range(pp, 0.0012):
                                if fi is None: continue
                                A_, B_, C_ = (V_[i] for i in nfv[fi]); n2 = (B_ - A_).cross(C_ - A_)
                                if n2.length > 1e-12 and abs(n2.normalized().dot(nn_)) > 0.995: hits |= set(tri)
        if not hits: break
        for (r, k) in hits:
            buried = (r == 0) or (k == 0) or (k == J - 1) or (r == R - 1 and os.environ.get('LASH_BURY') == '1')
            dz = -0.001 if buried else 0.001
            grid_o[r, k, 2] += dz; grid_c[r, k, 2] += dz; nudged += 1
    print('LIDBAND', side, 'rounds', it2, 'nudged', nudged)
    rep_refine = stats
    pv = [int(v) for v in range(len(P)) if D[v] > 1e-5]
    for v in pv: press.setdefault(v, {})[side] = -n * D[v]        # a vertex both eyes press keeps both (winks need their own)
    # ---- lid vertices ----------------------------------------------------------------------------------------
    furc = np.median(cols[S & purple & (np.linalg.norm(d, axis=1) < 0.06)], 0)          # the fur colour round this eye
    fur = None
    for tol in (0.03, 0.045, 0.06, 0.08):
        fur = find_patch(lambda c: np.abs(c - furc).max() < tol, uvs[S & purple & (Y > Yo.max())].mean(0), rad=0.12)
        if fur: break
    lash = find_patch(lambda c: c.max() < 0.16, uvs[S & dark & near].mean(0), rad=0.06)
    to_w = lambda q: ec + rt * q[0] + up * q[1] + n * q[2]
    base = len(lid_v)
    for r in range(R):
        for k in range(J):
            bo = to_w(grid_o[r, k]); bc = to_w(grid_c[r, k])
            # weights: copy the nearest surface vertex's weights (the lid deforms exactly like the skin under it)
            nv = int(np.argmin(np.linalg.norm(P[:NV0] - bo, axis=1)))
            lid_v.append((side, bo, bc, WV[nv], (k, r), nv))
    for r in range(R - 1):
        for k in range(J - 1):
            a0 = base + r * J + k; a1 = a0 + 1; b0 = a0 + J; b1 = b0 + 1
            pt = lash if r == R - 2 else fur                 # last face row = the dark lash band
            lid_f.append(((a0, b0, b1), pt)); lid_f.append(((a0, b1, a1), pt))
    # report
    kI = int(np.argmin(np.abs(xsJ - float(((gc - ec) @ rt)))))
    rest_lash = Yo[kI] + 0.15 * (Yc[kI] - Yo[kI])
    rep[side] = {'eye_center': ec.round(4).tolist(), 'normal': n.round(3).tolist(), 'sphere_R': round(Rs, 4), 'eye_x': [round(x_lo, 4), round(x_hi, 4)],
                 'top_at_iris': round(float(top[kI]), 4), 'bottom_at_iris': round(float(bot[kI]), 4), 'iris_top': round(iris_top, 4), 'lash_at_0.15_over_iris': round(float(rest_lash), 4),
                 'pressed_verts': len(pv), 'refine': rep_refine, 'lash_lift_mm': np.round(lift * 1000, 1).tolist(), 'max_press_mm': round(float(D.max() * 1000), 2), 'fur_uv': fur and [round(fur[1], 4), round(fur[2], 4), np.round(fur[3], 2).tolist()], 'lash_uv': lash and [round(lash[1], 4), round(lash[2], 4), np.round(lash[3], 2).tolist()],
                 'grid': [J, R], 'frame': {'c': ec.tolist(), 'n': n.tolist(), 'up': up.tolist(), 'rt': rt.tolist()}, 'grid_o': grid_o.tolist(), 'grid_c': grid_c.tolist()}
    print('EYE', side, {k: v for k, v in rep[side].items() if k not in ('frame', 'grid_o', 'grid_c')})

# ---- build: new lid geometry in Body + the keys ------------------------------------------------------------------
kbs = me.shape_keys.key_blocks
for nm in ('EyesClosed', 'EyeClosedL', 'EyeClosedR'):
    if nm not in kbs: ob.shape_key_add(name=nm, from_mix=False)
Smile = np.array([d.co[:] for d in kbs['MouthSmile'].data]) - P
bm = bmesh.new(); bm.from_mesh(me)
sl = {kb.name: bm.verts.layers.shape[kb.name] for kb in kbs}
dl = bm.verts.layers.deform.active
uvL = bm.loops.layers.uv.active
bm.verts.ensure_lookup_table()
# pressed eye vertices
for v, ps in press.items():
    bv = bm.verts[v]
    for side, dv in ps.items(): bv[sl['EyeClosedL' if side == 'L' else 'EyeClosedR']] = Vector(P[v]) + Vector(dv)
    big = max(ps.values(), key=lambda q: np.linalg.norm(q))         # both lids: the deeper press
    bv[sl['EyesClosed']] = Vector(P[v]) + Vector(big)
new = []
for side, bo, bc, wd, uv, nv in lid_v:
    bv = bm.verts.new(Vector(bo))
    for nm, lay in sl.items():
        if nm == 'MouthSmile': bv[lay] = Vector(bo + Smile[nv])
        elif nm == 'EyesClosed' or nm == ('EyeClosedL' if side == 'L' else 'EyeClosedR'): bv[lay] = Vector(bc)
        else: bv[lay] = Vector(bo)
    new.append((bv, wd, uv))
bm.verts.ensure_lookup_table()
grp = {g.name: g.index for g in ob.vertex_groups}
for bv, wd, uv in new:
    for gname, w in wd.items(): bv[dl][grp[gname]] = w
mat_i = 0
for f, pt in lid_f:
    vs = [new[i][0] for i in f]
    try: face = bm.faces.new(vs)
    except ValueError: continue
    face.material_index = mat_i; face.smooth = True
    for lp, i in zip(face.loops, f):
        k, r = new[i][2]; lp[uvL].uv = (pt[1] + (k / (J - 1) - 0.5) * 0.002, pt[2] + (r / (R - 1) - 0.5) * 0.002)
bm.normal_update()
bm.to_mesh(me); bm.free(); me.update()
for nm in ('EyesClosed', 'EyeClosedL', 'EyeClosedR'):
    kb = me.shape_keys.key_blocks[nm]; kb.value = 0.0; kb.slider_min, kb.slider_max = 0.0, 1.0
print('LIDS', len(lid_v), 'verts', len(lid_f), 'tris; Body now', len(me.vertices), 'verts', len(me.polygons), 'tris; pressed', len(press))
rep['lid_first_vertex'] = NV0; rep['lid_verts'] = len(lid_v); rep['lid_tris'] = len(lid_f); rep['pressed'] = len(press)
json.dump(rep, open(rep_path, 'w'), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=out_blend)
