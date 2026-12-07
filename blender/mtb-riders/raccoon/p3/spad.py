# spad.py -- <params.json> <in mesh.json> <out mesh.json> : the grip slot pad (rest mesh positions + normals only)
# The paws are closed mittens. A paw holding its grip gets a channel round the bar (bar radius + margin, the bar's own
# radius profile along the paw: rubber, tube, collar), and the channel runs on as a slot out through the fingertip
# side facing down on the grip (the paw's thinnest side). Letting go, the paw first lifts (v) until the bar is out of the slot
# (fit3: free_slide), so no paw skin crosses the bar; grabbing is the same backwards. Done in the Hand frame: the paw
# on the grip keeps one turn in the fork frame (HREF), its centroid on the grip axis.
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
a = sys.argv[sys.argv.index('--') + 1:]
PARJ, MIN, MOUT = a[0], a[1], a[2]
P0 = json.load(open(PARJ)); P0['mesh'] = os.path.basename(MIN); json.dump(P0, open(PARJ + '.sp.json', 'w'))
sys.argv = [sys.argv[0], '--', PARJ + '.sp.json', '_sp_unused.json']
import fit3 as F3
from rlib import *
RD = F3.RD; G = F3.G; S = F3.S
MARG = P0.get('grip_margin', 0.003); SL = P0.get('slot_len', 0.07)
M = json.load(open(MIN)); V = np.array(M['pos']); N = np.array(M['nor'])
pk = [tuple(np.round(V[i], 5)) for i in range(len(V))]
gid = {}; GI = np.array([gid.setdefault(k, len(gid)) for k in pk]); NG = len(gid)
out = V.copy(); info = {}
for s in F3.SIDES:
    k = F3.GK[s]; gc, gax, r_, a0, a1 = G.grip[k]
    bone = s + 'Hand'; Mb = RD.mat(RD.Br[bone], RD.p0[bone]); Mi = np.linalg.inv(Mb)
    msk = RD.r_hand[s]; idx = np.where(msk)[0]
    X = tf(Mi, V[idx])                                       # paw skin in the Hand frame (metres)
    C = np.array(F3.HC[s])                                   # skin centroid = on the grip axis
    A = np.array(F3.HREF[s].inverted() @ Vector(gax.tolist())); A /= np.linalg.norm(A)
    vv = -np.array(F3.SLOT[s])                               # the paw lets go along vv; the slot opens the other way (down)
    nn = np.cross(A, vv)
    rel = X - C; al = rel @ A; sv = rel @ vv; tv = rel @ nn
    e1 = np.cross(gax, [0, 1, 0]); e1 /= np.linalg.norm(e1); e2 = np.cross(gax, e1)
    def barR(alm):   # bar radius (m) at along alm (m) from the paw centre: farthest radial hit of 12 rays from the axis
        q = gc + gax * (alm / S); best = 0.0
        if not G.inside('fork_bars', q): return 0.0
        for kk in range(12):
            th = kk * math.pi / 6; d = e1 * math.cos(th) + e2 * math.sin(th)
            h = G.bvh['fork_bars'].ray_cast(Vector(q.tolist()), Vector(d.tolist()), 0.06)
            if h[0] is not None: best = max(best, h[3])
        return best * S
    prof = {}
    moved = 0; mx = 0.0
    for j, vi in enumerate(idx):
        key = round(al[j], 3)
        if key not in prof: prof[key] = max(barR(key - 0.002), barR(key), barR(key + 0.002))
        Rb = prof[key]
        if Rb <= 0: continue
        R = Rb + MARG; rr = math.hypot(sv[j], tv[j])
        x = rel[j].copy()
        if sv[j] >= 0:                       # upper side of the axis: round channel
            if rr >= R: continue
            u = np.array([sv[j], tv[j]]) / max(rr, 1e-6); s2, t2 = u * R
        else:                                # lower side: the slot (straight, width 2R, out through the skin)
            if abs(tv[j]) >= R or -sv[j] > SL: continue
            s2 = sv[j]; t2 = R if tv[j] >= 0 else -R
        x = al[j] * A + s2 * vv + t2 * nn
        d = x - rel[j]; mx = max(mx, np.linalg.norm(d)); moved += 1
        out[vi] = tf(Mb, (C + x)[None])[0]
    Dn = max([(-sv[j]) + prof.get(round(al[j], 3), 0) + MARG for j in range(len(idx)) if prof.get(round(al[j], 3), 0) > 0] or [0])
    info[s] = {'slide_need': round(Dn, 4), 'moved': moved, 'max': round(mx, 4), 'v_hand': np.round(vv, 3).tolist(), 'axis_hand': np.round(A, 3).tolist(),
               'paw_s_min': round(float(sv.min()), 4), 'paw_al': [round(float(al.min()), 4), round(float(al.max()), 4)],
               'prof': {k_: round(v_, 4) for k_, v_ in sorted(prof.items()) if v_ > 0}}
    print('SPAD', s, json.dumps(info[s])[:900], flush=True)
# weld: copies of one position move together (UV seams), normals rebuilt where moved
for i in range(len(V)):
    pass
gpos = {}
for i in range(len(V)):
    if np.linalg.norm(out[i] - V[i]) > 1e-9: gpos[GI[i]] = out[i]
for i in range(len(V)):
    if GI[i] in gpos: out[i] = gpos[GI[i]]
nb = [set() for _ in range(NG)]
for x, y, z in RD.tris:
    for u_, v_ in ((x, y), (y, z), (z, x)): nb[GI[u_]].add(GI[v_]); nb[GI[v_]].add(GI[u_])
fn = np.zeros((NG, 3))
for x, y, z in RD.tris:
    n_ = np.cross(out[y] - out[x], out[z] - out[x]); fn[GI[x]] += n_; fn[GI[y]] += n_; fn[GI[z]] += n_
touch = set(gpos)
for g_ in list(touch): touch |= nb[g_]
for i in range(len(V)):
    M['pos'][i] = [float(v) for v in out[i]]
    if GI[i] in touch: n_ = fn[GI[i]]; M['nor'][i] = [float(v) for v in n_ / (np.linalg.norm(n_) or 1)]
json.dump(M, open(MOUT, 'w'))
print('SPAD_DONE', len(gpos), 'groups moved')
