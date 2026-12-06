# mouth.py: add MouthClosed / MouthSmile shape keys to the skier's Body mesh (rest space)
# blender -b in.blend -P mouth.py -- cls.json out.blend
#  MouthClosed: the lower jaw (lower lip, chin, the mouth floor + tongue) swings up about a hinge behind the mouth,
#               then the lower rim is zipped onto the upper lip line (arc-length matched, corner to centre) and the
#               correction is spread smoothly to the neighbours; the two little teeth fold up behind the upper lip.
#  MouthSmile:  on top of MouthClosed: mouth corners lift and tuck back, cheeks round up a little.
import bpy, bmesh, json, sys, math, os
import numpy as np
a = sys.argv[sys.argv.index('--') + 1:]
cls = json.load(open(a[0])); out = a[1]
E = lambda k, d: float(os.environ.get(k, d))
ob = bpy.data.objects['Body']; me = ob.data
assert max(abs(ob.matrix_world[i][j] - (1.0 if i == j else 0.0)) for i in range(4) for j in range(4)) < 1e-5
bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
P = np.array([v.co[:] for v in me.vertices])
inside = set(cls['inside'])

# ---- mouth parts ---------------------------------------------------------------------------------------------
def comps(faces):
    comp = {}; c = 0
    for f0 in faces:
        if f0 in comp: continue
        st = [f0]; comp[f0] = c
        while st:
            f = bm.faces[st.pop()]
            for e in f.edges:
                for g in e.link_faces:
                    if g.index in faces and g.index not in comp: comp[g.index] = c; st.append(g.index)
        c += 1
    return comp
comp = comps(inside)
cv = {}
for f, c in comp.items():
    for v in bm.faces[f].verts: cv.setdefault(c, set()).add(v.index)
be = [e for e in bm.edges if len(e.link_faces) == 2 and ((e.link_faces[0].index in inside) != (e.link_faces[1].index in inside))]
adj = {}
for e in be:
    i, j = e.verts[0].index, e.verts[1].index; adj.setdefault(i, []).append(j); adj.setdefault(j, []).append(i)
cav = max(cv, key=lambda c: len(cv[c]))                  # the cavity; small loose shells that never touch the lip rim are teeth
if os.environ.get('M_CAVMERGE') == '1':                  # a cavity split in pieces: every piece that touches the rim is cavity
    cavity = set().union(*[cv[c] for c in cv if c == cav or (cv[c] & set(adj))])
    teeth = [cv[c] for c in cv if c != cav and not (cv[c] & set(adj))]
else:
    teeth = [cv[c] for c in cv if c != cav]
    cavity = cv[cav]
print('PARTS cavity', len(cavity), 'teeth', [len(t) for t in teeth])
kd = lambda q: int(np.argmin(((P - np.array(q)) ** 2).sum(1)))
ends = [v for v in adj if len(adj[v]) == 1]
if ends:
    # skier: the attached rim is one open path (the upper lip's centre is a loose skin edge): end -> corner L -> lower lip -> corner R -> end
    path = [ends[0], adj[ends[0]][0]]
    while len(adj[path[-1]]) == 2: path.append([n for n in adj[path[-1]] if n != path[-2]][0])
    iL = min(range(len(path)), key=lambda i: P[path[i], 0]); iR = max(range(len(path)), key=lambda i: P[path[i], 0])
    if iL > iR: path = path[::-1]; iL, iR = len(path) - 1 - iL, len(path) - 1 - iR
    cL, cR = path[iL], path[iR]
    lowL = path[iL:iR + 1]
    upL = path[:iL + 1][::-1]; upR = path[iR:][::-1]          # corner L -> end ; end -> corner R
    cen = kd(tuple(float(x) for x in os.environ.get('M_CEN', '0,-0.086,0.686').split(',')))
    upper = upL + [cen] + upR                             # corner L -> centre -> corner R
    lower = lowL
else:
    # a closed rim (snowrider): split at the corners; the higher chain is the upper lip
    cL = min(adj, key=lambda v: P[v, 0]); cR = max(adj, key=lambda v: P[v, 0])
    chains = []
    for first in adj[cL]:
        ch = [cL, first]
        while ch[-1] != cR: ch.append([n for n in adj[ch[-1]] if n != ch[-2]][0])
        chains.append(ch)
    chains.sort(key=lambda ch: -P[ch[1:-1], 2].mean())
    upper, lower = chains
assert lower[-1] == cR, (lower, cR)
print('MOUTH corners', cL, cR, 'upper', upper, 'lower', lower, 'teeth', [len(t) for t in teeth])
def arc(ch):
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P[ch], axis=0), axis=1))]); return s / s[-1]
def at(ch, t):
    s = arc(ch); return np.array([np.interp(t, s, P[ch, k]) for k in range(3)])
# lower lip vertex at arc fraction t (corner L 0 -> corner R 1) lands on the upper lip at the same fraction
def ztop(x):                                                # height of the upper lip line at x
    xs = P[upper, 0]; o = np.argsort(xs); return np.interp(x, xs[o], P[upper, 2][o])

# ---- MouthClosed ---------------------------------------------------------------------------------------------
HY, HZ = E('HY', '-0.002'), E('HZ', '0.693')                 # hinge (behind the mouth, at the corners' height)
ANG = math.radians(E('ANG', '-24'))
def rot(p, a):
    y, z = p[..., 1] - HY, p[..., 2] - HZ; c, s = math.cos(a), math.sin(a)
    q = p.copy(); q[..., 1] = HY + y * c - z * s; q[..., 2] = HZ + y * s + z * c; return q
def ss(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)
x, y, z = P[:, 0], P[:, 1], P[:, 2]
zt = ztop(x)
front = (y < 0.02) & (np.abs(x) < E('FX', '0.09')) & (z > E('FZ0', '0.58')) & (z < E('FZ1', '0.72'))
# head skin only (Head + Neck weight), never the hoodie collar
gi = {g.index: g.name for g in ob.vertex_groups}
WV = [{gi[g.group]: g.weight for g in v.groups} for v in me.vertices]
headw = np.array([wv.get('mixamorig:Head', 0) + wv.get('mixamorig:Neck', 0) for wv in WV])
front &= headw > 0.95
w = ss(0.0, E('WTOP', '0.005'), zt - z)                       # 0 at the upper lip line, 1 a few mm below
w *= 1 - ss(E('LAT0', '0.03'), E('LAT1', '0.068'), np.abs(x))   # fade out toward the corners / cheeks
w *= ss(E('CH0', '0.600'), E('CH1', '0.635'), z)             # fade out down the chin
w *= 1 - ss(-0.03, 0.005, y)                                 # front of the head only
w[~front] = 0
cvx = np.array(sorted(cavity))
w[cvx] = ss(0.0, 0.004, zt[cvx] - z[cvx])                    # the cavity: floor moves with the jaw, roof stays
for t in teeth: w[list(t)] = 0
# the upper lip's loose lower edge juts forward like a shelf and catches the sky light (a pale band when closed):
# closing tucks it back a little, fading out up the lip and toward the corners
tup = arc(upper); ku = np.clip(np.minimum(tup, 1 - tup) * 6, 0, 1)
dU = np.linalg.norm(P[:, None, :] - P[upper][None, :, :], axis=2); iu = dU.argmin(1); du = dU.min(1)
upside = (w == 0) & front & ~np.isin(np.arange(len(P)), cvx) & ~np.isin(np.arange(len(P)), [u for t_ in teeth for u in t_])
Ud = (np.exp(-(du / E('UR', '0.0045')) ** 2) * ku[iu] * upside)[:, None] * np.array([0, E('UB', '0.0025'), E('UZ', '0.0004')])
PU = P + Ud
for it_ in range(int(E('M_USMOOTH', '0'))):     # a zig-zag upper rim (thick lip edge): zip onto a smoothed line
    q_ = PU[upper].copy(); q_[1:-1] = (PU[upper][:-2] + 2 * PU[upper][1:-1] + PU[upper][2:]) / 4
    PU[upper] = q_
Q = P + w[:, None] * (rot(P, ANG) - P)
# zip the lower rim onto the upper lip
tl = arc(lower); tu = arc(upper)
# snap: the lower vertex nearest (in arc fraction) to each upper-lip vertex lands exactly on it, so the two lips share
# every kink of the upper lip line and no chord of the lower lip passes beside it
for i, t in enumerate(tu[1:-1], 1):
    k = int(np.argmin(np.abs(tl[1:-1] - t))) + 1
    lo_, hi_ = tl[k - 1], tl[k + 1]
    if lo_ < t < hi_: tl[k] = t
print('SNAP', [round(float(x), 3) for x in tl])
_tl = tl; BEH, DN = E('BEH', '-0.0008'), E('DN', '-0.001')
res = {}
for v, t in zip(lower, _tl):
    if v in (cL, cR): continue
    T = np.array([np.interp(t, tup, PU[upper, k_]) for k_ in range(3)]); k = min(1.0, min(t, 1 - t) * E('KF', '15'))
    T = T + np.array([0, BEH * k, -DN * k]); k6 = min(1.0, min(t, 1 - t) * 6)
    res[v] = T - Q[v]
rv = np.array(list(res)); rr = np.array([res[v] for v in rv])
SIG = E('SIG', '0.006'); FALL = E('FALL', '0.012')
mov = np.where((w > 0) | np.isin(np.arange(len(P)), cvx))[0]
if os.environ.get('M_PINUP') == '1': mov = np.array([v for v in mov if v not in set(upper)])   # the upper lip never takes the zip correction
d = np.linalg.norm(P[mov][:, None, :] - P[rv][None, :, :], axis=2)
K = np.exp(-(d / SIG) ** 2) + 1e-12
corr = (K @ rr) / K.sum(1, keepdims=True)
fall = np.exp(-(d.min(1) / FALL) ** 2)
fall *= np.where(np.isin(mov, cvx), 1.0, np.clip(w[mov] * 4, 0, 1))
Q[mov] += corr * fall[:, None]
for v in res: Q[v] = Q[v] * 0 + (P[v] + w[v] * (rot(P[v:v+1], ANG)[0] - P[v]) + res[v])
# the mouth floor (and tongue) folds flat straight back behind the seam, so no inside shows between the lips
lowset = set(lower)
rimset = lowset | set(upper)
floor = [v for v in cvx if v not in rimset]
allteeth = list(teeth); lowteeth = set()
if os.environ.get('M_LOWTEETH') == '1':
    # teeth that sit on the lower jaw fold away into the cavity with the floor (they would stay low inside the closed jaw)
    mid = (P[upper, 2].mean() + P[lower, 2].mean()) / 2
    low_t = [t for t in teeth if P[list(t), 2].mean() < mid]; teeth = [t for t in teeth if t not in low_t]
    floor += [v for t in low_t for v in t]
    lowteeth = set(v for t in low_t for v in t)
    print('LOWTEETH', len(low_t), 'shells,', sum(len(t) for t in low_t), 'verts fold with the floor')
lx = Q[lower, 0]; o = np.argsort(lx)
ux = P[upper, 0]; uo = np.argsort(ux); upy = lambda xx: np.interp(xx, ux[uo], PU[upper, 1][uo]) if True else 0
seam = lambda xx, k: np.interp(xx, lx[o], Q[lower, k][o])
for v in floor:
    dr = np.linalg.norm(P[list(rimset)] - P[v], axis=1).min()
    yb = max(seam(P[v, 0], 1), upy(P[v, 0]))
    Q[v] = (P[v, 0], yb + E('FB0', '0.0015') + E('FBK', '0.4') * dr + (E('LT_BACK', '0.006') if v in lowteeth else 0.0), seam(P[v, 0], 2) - E('FDN', '0.0015') + E('FZK', '0.15') * (P[v, 2] - zt[v]))   # a shrunken cavity, not a flat sheet: no overlaps
print('FLOOR folded', len(floor))
if os.environ.get('M_ROOFUP') == '1':
    # a thick upper lip: the ring of inside vertices right behind it folds up and back, so the lip's red underside
    # turns away and hides behind the lip (otherwise it shows from below between the lips)
    upS = set(upper); ring = set()
    for e in bm.edges:
        a_, b_ = e.verts[0].index, e.verts[1].index
        if a_ in upS and b_ in set(floor): ring.add(b_)
        if b_ in upS and a_ in set(floor): ring.add(a_)
    for v in ring:
        u = min(upper, key=lambda q: np.linalg.norm(P[q] - P[v]))
        Q[v] = PU[u] + np.array([0, E('RU_B', '0.004'), E('RU_Z', '0.004')])
    print('ROOFUP ring', len(ring))
json.dump({'floor': [int(v) for v in floor], 'lower': [int(v) for v in lower], 'upper': [int(v) for v in upper], 'teeth': [int(v) for t in allteeth for v in t], 'cavity': [int(v) for v in cvx]}, open(os.path.join(os.path.dirname(a[0]), 'roles.json'), 'w'))
# teeth fold up behind the upper lip
for t in teeth:
    t = list(t); top = P[t, 2].max()
    Q[t, 2] = top - 0.0008 + (P[t, 2] - top) * 0.06
    Q[t, 1] = P[t, 1] + E('TB', '0.003')
Q[upside] += Ud[upside]
Q[[cL, cR]] = P[[cL, cR]]          # the mouth corners never move
closed = Q.copy()

# ---- MouthSmile (delta on top of MouthClosed) ----------------------------------------------------------------
SM = closed.copy()
# the smile's reach fades out smoothly (no hard edge on the cheeks, and nothing reaches the eyes)
fsm = (headw > 0.95) * (1 - ss(E('SMZ0', '0.700'), E('SMZ1', '0.722'), z)) * (1 - ss(E('SMX0', '0.075'), E('SMX1', '0.10'), np.abs(x))) * (1 - ss(-0.03, 0.005, y))
for c in (cL, cR):
    pc = closed[c]; dd = np.linalg.norm(closed - pc, axis=1)
    f = np.exp(-(dd / E('SR', '0.026')) ** 2) * fsm
    sx = np.sign(pc[0])
    SM += f[:, None] * np.array([sx * E('SOX', '0.0015'), E('SOY', '0.004'), E('SUP', '0.022')])
    # cheek round-up: above-outside of the corner, push forward a touch and up
    ck = pc + np.array([sx * 0.012, -0.004, 0.012]); dd = np.linalg.norm(closed - ck, axis=1)
    f = np.exp(-(dd / 0.016) ** 2) * fsm
    SM += f[:, None] * np.array([0, -E('CKF', '0.0018'), E('CKU', '0.004')])
# the middle of the line dips a little, so the smile reads as one curve (upper and lower lip move together)
mc = closed[upper[len(upper) // 2]]; dd = np.linalg.norm(closed - mc, axis=1)
SM += (np.exp(-(dd / E('SMC_R', '0.022')) ** 2) * fsm)[:, None] * np.array([0, 0, -E('SMC_DN', '0.002')])
# the folded inside and the teeth ride with the seam (so they stay tucked behind the lips)
D = SM - closed; lo_ = np.array(lower); lxo = np.argsort(closed[lo_, 0])
for v in list(floor) + [u for t in teeth for u in t]:
    SM[v] = closed[v] + np.array([np.interp(closed[v, 0], closed[lo_, 0][lxo], D[lo_, k][lxo]) for k in range(3)])
smile = P + (SM - closed)
if os.environ.get('M_COPLANAR') == '1':
    # folded inside faces must not rest within asset-qa's 1 mm z-fight band of each other (closed and smile): nudge the floor deeper
    from mathutils.bvhtree import BVHTree as _B2
    from mathutils import Vector as _V
    insf = [tuple(me.polygons[f].vertices) for f in inside]; flset = set(floor); nb_ = 0
    for it_ in range(24):
        bad = {}
        for arr in [closed, SM] + [P + t_ * (closed - P) for t_ in (0.55, 0.65, 0.75, 0.85, 0.95)]:
            V_ = [_V(q) for q in arr]; bv_ = _B2.FromPolygons(V_, insf, epsilon=0.0)
            Nn = []
            for t3 in insf:
                nn_ = (V_[t3[1]] - V_[t3[0]]).cross(V_[t3[2]] - V_[t3[0]]); Nn.append(nn_.normalized() if nn_.length > 1e-12 else nn_)
            for ti, t3 in enumerate(insf):
                if Nn[ti].length < 0.5: continue
                cen = (V_[t3[0]] + V_[t3[1]] + V_[t3[2]]) / 3
                for pp in (cen, cen.lerp(V_[t3[0]], .6), cen.lerp(V_[t3[1]], .6), cen.lerp(V_[t3[2]], .6)):
                    for _, _, tj, _ in bv_.find_nearest_range(pp, 0.0012):
                        if tj is None or tj == ti or set(insf[tj]) & set(t3) or Nn[tj].dot(Nn[ti]) < 0.995: continue
                        deeper = t3 if (sum(V_[i].y for i in t3) > sum(V_[i].y for i in insf[tj])) else insf[tj]
                        other = insf[tj] if deeper is t3 else t3
                        nrm = Nn[ti]; ca = sum((V_[i] for i in deeper), _V()) / 3; cb = sum((V_[i] for i in other), _V()) / 3
                        sgn = 1.0 if (ca - cb).dot(nrm) >= 0 else -1.0       # move the deeper face away from the other, along the normal
                        for i in set(deeper) & flset: bad[i] = np.array(nrm[:]) * sgn
        if not bad: break
        for v, dv in bad.items(): closed[v] += dv * 0.0015; SM[v] += dv * 0.0015; nb_ += 1
    smile = P + (SM - closed)
    print('COPLANAR mouth rounds', it_, 'nudged', nb_)

# ---- skin weights: what meets at the closed seam must deform alike in every pose --------------------------
# the lower lip, the folded inside and the teeth take the upper lip's weights; the jaw skin blends back to its own
# weights down the chin (the lower lip came up from the chin, which carries more Neck).
UW = {}
for v in upper:
    for k, x in WV[v].items(): UW[k] = UW.get(k, 0) + x / len(upper)
dl = np.linalg.norm(P[:, None, :] - P[lower][None, :, :], axis=2).min(1)
moved = np.linalg.norm(closed - P, axis=1) > 1e-6
inner = set(lower) | set(cvx.tolist()) | {u for t in allteeth for u in t}
nw = 0
for v in np.where(moved | np.isin(np.arange(len(P)), list(inner)))[0]:
    s_ = 1.0 if v in inner else float(1 - ss(0.0, E('WFALL', '0.025'), dl[v]))
    if s_ <= 0: continue
    keys = set(WV[v]) | set(UW)
    new = {k: (1 - s_) * WV[v].get(k, 0) + s_ * UW.get(k, 0) for k in keys}
    tot = sum(new.values())
    for k, x in new.items():
        g = ob.vertex_groups[k]
        if x / tot > 1e-4: g.add([int(v)], x / tot, 'REPLACE')
        else: g.remove([int(v)])
    nw += 1
print('WEIGHTS unified', nw, 'upper-lip weights', {k.replace('mixamorig:', ''): round(x, 3) for k, x in UW.items()})
# ---- write the keys -------------------------------------------------------------------------------------------
if not me.shape_keys: ob.shape_key_add(name='Basis', from_mix=False)
for nm, arr in (('MouthClosed', closed), ('MouthSmile', smile)):
    kb = me.shape_keys.key_blocks.get(nm) or ob.shape_key_add(name=nm, from_mix=False)
    kb.data.foreach_set('co', arr.astype(np.float32).ravel()); kb.value = 0.0
    kb.slider_min, kb.slider_max = 0.0, 1.0
moved = np.linalg.norm(closed - P, axis=1)
print('CLOSED moved verts', int((moved > 1e-5).sum()), 'max', round(float(moved.max()), 4), 'SMILE moved', int((np.linalg.norm(SM - closed, axis=1) > 1e-5).sum()))
from mathutils import Vector
# ---- the closed mouth reads as one clean line ------------------------------------------------------------------
# 1. the upper lip's lower edge carries a soft brown inner-lip shade in the texture; closed, it read as a smudge.
#    Its dark texels (only on the faces along the upper lip edge, never the mouth inside) are repainted to the skin cream.
img = [i for i in bpy.data.images if 'BaseColor' in i.name][0]; TW, TH = img.size; TX = np.array(img.pixels[:], np.float32).reshape(TH, TW, 4)
uvl = me.uv_layers.active.data
upset = set(upper)
lipf = [p.index for p in me.polygons if p.index not in inside and set(p.vertices) & upset and not (set(p.vertices) & (set(lower) - {cL, cR}))]
lipf += [p.index for p in me.polygons if p.index not in inside and p.index not in lipf and abs(p.center.x) < 0.05 and E('LB_Y0', '-0.104') < p.center.y < E('LB_Y1', '-0.055')
         and E('LB_Z0', '0.682') < p.center.z < E('LB_Z1', '0.7005') and max(me.vertices[v].co.z for v in p.vertices) < E('LB_ZMAX', '0.7035')]
def texels(f, tol=0.12):
    uv = np.array([uvl[l].uv[:] for l in me.polygons[f].loop_indices]) * [TW, TH]
    a_, b_, c_ = uv; x0, y0 = np.floor(uv.min(0)).astype(int) - 1; x1, y1 = np.ceil(uv.max(0)).astype(int) + 1
    v0, v1 = b_ - a_, c_ - a_; dd = v0[0] * v1[1] - v1[0] * v0[1]
    if abs(dd) < 1e-9: return []
    out = []
    for yy in range(max(0, y0), min(TH, y1 + 1)):
        for xx in range(max(0, x0), min(TW, x1 + 1)):
            v2 = np.array([xx + 0.5, yy + 0.5]) - a_
            u_ = (v2[0] * v1[1] - v1[0] * v2[1]) / dd; w_ = (v0[0] * v2[1] - v2[0] * v0[1]) / dd
            if u_ >= -tol and w_ >= -tol and u_ + w_ <= 1 + tol: out.append((yy, xx))
    return out
tex = {f: texels(f) for f in lipf}
allc = np.array([TX[yy, xx, :3] for f in lipf for yy, xx in tex[f]])
skin = np.median(allc[allc.mean(1) > 0.7], 0)
nrep = 0
for f in lipf:
    for yy, xx in tex[f]:
        c = TX[yy, xx, :3]; lum = c.mean()
        if lum < skin.mean() - 0.06:
            a_ = float(np.clip((skin.mean() - 0.06 - lum) / 0.12, 0, 1))
            TX[yy, xx, :3] = c * (1 - a_) + skin * a_; nrep += 1
if os.environ.get('M_NOREPAINT') != '1': img.pixels[:] = TX.ravel(); img.pack()
else: nrep = 0; TX = np.array(img.pixels[:], np.float32).reshape(TH, TW, 4)
print('REPAINT lip-edge faces', len(lipf), 'texels', nrep, 'skin', np.round(skin, 3))
# 2. a thin dark mouth line along the closed seam (tapered, soft corners), tucked inside the lower lip when open:
#    it rides with the lower lip and only surfaces at the very end of MouthClosed; it follows the smile.
def find_patch(mask_fn, win=8):
    g = TX[:TH // win * win, :TW // win * win, :3].reshape(TH // win, win, TW // win, win, 3)
    mu = g.mean((1, 3)); sd = g.std((1, 3)).max(-1)
    ok = np.array([[mask_fn(mu[i, j]) for j in range(mu.shape[1])] for i in range(mu.shape[0])]) & (sd < 0.02)
    ii, jj = np.where(ok); k = int(np.argmin(mu[ii, jj].max(-1)))
    return ((jj[k] + 0.5) * win / TW, (ii[k] + 0.5) * win / TH, mu[ii[k], jj[k]])
dark = find_patch(lambda c: c.max() < 0.17)
Ffaces = [tuple(p.vertices) for p in me.polygons]
from mathutils.bvhtree import BVHTree as _BVH
cb = _BVH.FromPolygons([Vector(q) for q in closed], Ffaces)
NS = int(E('ML_N', '40')); tl_ = np.linspace(0, 1, NS)
lw = arc(lower)
def lerp_ch(arr, t):                                   # values along the lower lip by arc fraction
    return np.array([np.interp(t, lw, arr[:, k]) for k in range(arr.shape[1])])
Cs = lerp_ch(closed[lower], tl_[:, None]).T if False else np.array([lerp_ch(closed[lower], t) for t in tl_])
Bs = np.array([lerp_ch(P[lower], t) for t in tl_])
if os.environ.get('ML_FROMUP') == '1':                 # open: tucked inside the upper lip's own edge (next to where the line ends up)
    tu_ = arc(upper); Bs = np.array([[np.interp(t, tu_, P[upper, k]) for k in range(3)] for t in tl_])
Sd = np.array([lerp_ch((SM - closed)[lower], t) for t in tl_])
HW, HWE, OFF = E('ML_HW', '0.0013'), E('ML_HWE', '0.0005'), E('ML_OFF', '0.0020')
strip = []
for i, t in enumerate(tl_):
    taper = math.sin(math.pi * t) ** 0.6
    hw = HWE + (HW - HWE) * taper
    for sgn in (1, -1):
        q = Cs[i] + np.array([0, 0, sgn * hw - E('ML_DN', '0.0007')])
        loc, nn, fi, d_ = cb.ray_cast(Vector((q[0], q[1] - 0.05, q[2])), Vector((0, 1, 0)), 0.1)
        if os.environ.get('ML_FWD') == '1':           # one depth for both edges: the front-most surface at the seam centre, straight forward
            qc_ = Cs[i] + np.array([0, 0, -E('ML_DN', '0.0007')]); lc_ = cb.ray_cast(Vector((qc_[0], qc_[1] - 0.05, qc_[2])), Vector((0, 1, 0)), 0.1)[0]
            yc_ = min(lc_.y if lc_ else q[1], loc.y if loc else q[1]) if sgn < 0 else (lc_.y if lc_ else q[1])
            sp = np.array([q[0], yc_ - OFF, q[2]])
        else: sp = (np.array(loc[:]) if loc else q) + np.array(nn[:] if loc else (0, -1, 0)) * OFF
        # open: the same point carried back by the lower lip's own motion, sunk 2 mm into the lip
        # open: a hairline (0.05 mm) tucked 1 mm into the lower lip at its rim; it widens only as the mouth closes
        inw = np.array([0, 1.0, -0.35]); inw /= np.linalg.norm(inw)
        if os.environ.get('ML_FROMUP') == '1': inw = np.array([0, 1.0, 0.6]) / np.linalg.norm([0, 1.0, 0.6])
        bo = Bs[i] + inw * (E('ML_IN', '0.0012') + (E('ML_TILT', '0.0035') if sgn > 0 else 0.0)) + np.array([0, 0, sgn * 0.000025])   # tilted: it cuts through the lip skin at an angle while it surfaces, never parallel
        strip.append((bo, sp, Sd[i]))
if os.environ.get('ML_FWD') == '1':                    # an even line: front-most depth over neighbours, eased, never behind the skin
    for e_ in (0, 1):
        ys_ = np.array([strip[2 * i + e_][1][1] for i in range(NS)]); W_ = int(E('ML_WIN', '3'))
        m_ = np.array([ys_[max(0, i - W_):i + W_ + 1].min() for i in range(NS)])
        for _ in range(3): m_[1:-1] = np.minimum(m_[1:-1], (m_[:-2] + 2 * m_[1:-1] + m_[2:]) / 4 + 0.0003)
        for i in range(NS):
            bo_, sp_, sd_ = strip[2 * i + e_]; d_ = m_[i] - sp_[1]
            strip[2 * i + e_] = (bo_, sp_ + np.array([0, d_, 0]), sd_)   # only the closed position moves; the open hairline stays tucked in the lip
bm = bmesh.new(); bm.from_mesh(me)
sl = {kb.name: bm.verts.layers.shape[kb.name] for kb in me.shape_keys.key_blocks}
dl = bm.verts.layers.deform.active; uvL = bm.loops.layers.uv.active
grp = {g.name: g.index for g in ob.vertex_groups}
nvs = []
for bo, sp, sd in strip:
    bv = bm.verts.new(Vector(bo))
    for nm, lay in sl.items():
        bv[lay] = Vector(sp) if nm == 'MouthClosed' else (Vector(bo + sd) if nm == 'MouthSmile' else Vector(bo))
    for k, w_ in UW.items(): bv[dl][grp[k]] = w_
    nvs.append(bv)
bm.verts.ensure_lookup_table()
for i in range(NS - 1):
    a0, a1, b0, b1 = nvs[2 * i], nvs[2 * i + 1], nvs[2 * i + 2], nvs[2 * i + 3]
    for tri in ((a0, a1, b1), (a0, b1, b0)):
        fc = bm.faces.new(tri); fc.smooth = True
        for lp in fc.loops: lp[uvL].uv = (dark[0] + (0.0008 if lp.vert in (a0, b0) else -0.0008), dark[1] + (0.0008 if lp.vert in (a0, a1) else -0.0008))
bm.normal_update(); bm.to_mesh(me); bm.free(); me.update()
print('MOUTHLINE verts', 2 * NS, 'tris', 2 * (NS - 1), 'uv', np.round(dark[2], 3))
bpy.ops.wm.save_as_mainfile(filepath=out)
