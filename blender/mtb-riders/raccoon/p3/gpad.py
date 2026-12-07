# gpad.py -- <params.json> <in mesh.json> <out mesh.json> [kind=grip|seat]
# "Pads" on the rest mesh (positions + normals only; UVs, weights, picture unchanged):
#  grip: the paws are closed mittens, so a paw centred on its grip has skin inside the rubber. Hand skin moves (inverse LBS of the
#        posed frames, so the skinned result lands where wanted) radially out of the rubber cylinder (+ margin) in every frame where
#        the hand holds the grip: a channel through the fist. Largest need per vertex over the frames, smoothed over the paw.
#  seat: the LBS crotch fold dips the shorts into the saddle top when the thighs swing up; shorts skin over the saddle moves up
#        (bike up) until no seated frame sinks deeper than pad_sink.
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
a = sys.argv[sys.argv.index('--') + 1:]
PARJ, MIN, MOUT = a[0], a[1], a[2]; KIND = a[3] if len(a) > 3 else 'grip'
P0 = json.load(open(PARJ)); P0['mesh'] = os.path.basename(MIN); json.dump(P0, open(PARJ + '.gp.json', 'w'))
sys.argv = [sys.argv[0], '--', PARJ + '.gp.json', '_gp_unused.json']
import fit3 as F3
from rlib import *
PR = F3.PR; RD = F3.RD; G = F3.G; S = F3.S
CLIPS = P0.get('pad_clips', ['stand', 'pedal', 'ready', 'pump', 'tuck', 'land', 'takeoff', 'air', 'wobble', 'trick_tabletop', 'trick_360', 'trick_backflip'])
MARG = P0.get('grip_margin', 0.003); SINK = P0.get('pad_sink', 0.003)
V = RD.V.copy()
pk = [tuple(np.round(V[i], 5)) for i in range(len(V))]
gid = {}; GI = np.array([gid.setdefault(k, len(gid)) for k in pk]); NG = len(gid)
nb = [set() for _ in range(NG)]
for x, y, z in RD.tris:
    for u, v in ((x, y), (y, z), (z, x)): nb[GI[u]].add(GI[v]); nb[GI[v]].add(GI[u])
if KIND == 'grip':
    REG = {s: np.where(RD.r_hand[s])[0] for s in F3.SIDES}
elif KIND == 'side':
    REG = {'side': np.where(RD.r_seat | RD.r_leg['Left'] | RD.r_leg['Right'])[0]}
    SMARG = P0.get('side_margin', 0.002)
else:
    hy = RD.p0['Hips'].y
    REG = {'seat': np.where(RD.r_seat & (RD.V[:, 1] < hy + 0.02))[0]}
inreg = np.zeros(NG, bool)
for v in REG.values(): inreg[GI[v]] = True
delta = np.zeros_like(V)
_BR = {}
def barR(k, al):
    # local bar radius at 'along' al (fork-local units) on grip k: nearest bar surface from the axis point (tube / rubber / collar)
    key = (k, round(al, 3))
    if key not in _BR:
        gc, ax, r_, a0, a1 = G.grip[k]; q = gc + ax * round(al, 3)
        loc, nor, idx, dist = G.bvh['fork_bars'].find_nearest(Vector(q.tolist()), 0.05)
        _BR[key] = dist if (loc is not None and G.inside('fork_bars', q)) else 0.0
    return _BR[key]


def skin_mats(W, p):
    return np.array([RD.mat(W[n], p[n]) @ RD.inv0[k] for k, n in enumerate(RD.joints)])


for it in range(int(P0.get('pad_iter', 4))):
    RD.V = V + delta; RD.Vh = np.c_[RD.V, np.ones(len(RD.V))]
    F3.HC = {s: Vector(RD.local_pts(RD.r_hand[s], s + 'Hand').mean(0).tolist()) for s in F3.SIDES}
    best = {}; worst = 0.0; wf = None
    for clip in CLIPS:
        Fr, lp, frs, W_ = F3.init_states(clip)
        for i, fr in enumerate(frs):
            w = {k: W_[k][i] for k in W_}
            if KIND == 'grip' and not any(w['hand' + s] >= 0.999 for s in F3.SIDES): continue
            if KIND in ('seat', 'side') and w['seat'] < 0.999: continue
            st = F3.new_state(fr, w); F3.solve_frame(fr, st, PR.get('iters', 3))
            W, p, ph, info = F3.pose(fr, st)
            SK = skin_mats(W, p)
            Wv = RD.skin(W, p)
            def A_of(vi):
                A = np.zeros((3, 3))
                for c in range(4):
                    if RD.Wt[vi, c] > 0: A += RD.Wt[vi, c] * SK[RD.Jn[vi, c]][:3, :3]
                return A
            if KIND == 'grip':
                for s in F3.SIDES:
                    if w['hand' + s] < 0.999: continue
                    k = F3.GK[s]; fb = fr.m['fork_bars']; gc, gax, r_, a0, a1 = G.grip[k]
                    c = tf(fb, gc[None])[0]; ax = fb[:3, :3] @ gax; ax /= np.linalg.norm(ax)
                    A0 = P0.get('pad_a0', -0.08) * S; A1 = P0.get('pad_a1', 0.05) * S
                    for vi in REG[s]:
                        d = Wv[vi] - c; al = d @ ax
                        if al < A0 or al > A1: continue
                        R = barR(k, al / S) * S
                        pp = d - al * ax; rr = np.linalg.norm(pp); need = R + MARG - rr
                        if need <= 0: continue
                        if need > worst: worst, wf = need, (clip, i, s)
                        u = pp / max(rr, 1e-5)
                        dr = np.linalg.solve(A_of(vi), u * need)
                        if need > best.get(GI[vi], (0,))[0]: best[GI[vi]] = (need, dr)
            elif KIND == 'side':
                # saddle sides / nose in the thighs while seated: thigh / shorts skin out of the saddle, along its surface normal
                Bm = fr.Bm; Bi = np.linalg.inv(Bm); L = tf(Bi, Wv); lo, hi = G.saddle_lo, G.saddle_hi
                Rb = Bm[:3, :3] / S
                for vi in REG['side']:
                    q = L[vi]
                    if np.any(q < lo - 0.02) or np.any(q > hi + 0.02): continue
                    loc, nor, idx, dist = G.saddle_bvh.find_nearest(Vector(q.tolist()), 0.03)
                    if loc is None or nor.y > 0.6: continue
                    inside = (Vector(q.tolist()) - loc).dot(nor) < 0
                    dd = (-dist if inside else dist) * S
                    need = SMARG - dd
                    if need <= 0: continue
                    if need > worst: worst, wf = need, (clip, i)
                    nw = Rb @ np.array(nor)
                    dr = np.linalg.solve(A_of(vi), nw * need)
                    if need > best.get(GI[vi], (0,))[0]: best[GI[vi]] = (need, dr)
            else:
                Bm = fr.Bm; Bi = np.linalg.inv(Bm); upw = fr.up
                L = tf(Bi, Wv); lo, hi = G.saddle_lo, G.saddle_hi
                for vi in REG['seat']:
                    x, y, z = L[vi]
                    if not (lo[0] < x < hi[0] and lo[2] < z < hi[2] and y < hi[1] + 0.03): continue
                    h = G.saddle_bvh.ray_cast(Vector((x, hi[1] + 0.3, z)), Vector((0, -1, 0)), 1.0)
                    if h[0] is None: continue
                    d = (y - h[0].y) * S
                    if d < -0.04: continue
                    need = -SINK - d
                    if need <= 0: continue
                    if need > worst: worst, wf = need, (clip, i)
                    dr = np.linalg.solve(A_of(vi), np.array(upw) * need)
                    if need > best.get(GI[vi], (0,))[0]: best[GI[vi]] = (need, dr)
    print('PAD', KIND, 'it', it, 'verts', len(best), 'worst need %.4f' % worst, wf, flush=True)
    if not best or worst < 0.0006: break
    add = np.zeros((NG, 3))
    for g_, (need, dr) in best.items(): add[g_] = dr * P0.get('pad_gain', 1.15)
    for _ in range(2):
        sm = add.copy()
        for g_ in np.where(inreg)[0]:
            ns = [q for q in nb[g_] if inreg[q]]
            if ns: sm[g_] = 0.5 * add[g_] + 0.5 * np.mean(add[ns], axis=0)
        keep = np.linalg.norm(add, axis=1) >= np.linalg.norm(sm, axis=1)
        add = np.where(keep[:, None], add, sm)
    gd = np.zeros((NG, 3))
    for i in range(len(V)): gd[GI[i]] = delta[i]
    gd += add
    cap = P0.get('pad_cap')
    if cap:   # no skin moves more than pad_cap from the rest mesh (a soft flattening, not a dent)
        nn = np.linalg.norm(gd, axis=1); f = nn > cap; gd[f] *= (cap / nn[f])[:, None]
    delta = gd[GI]
    print('PAD', KIND, 'max move %.4f' % np.linalg.norm(delta, axis=1).max(), flush=True)
M = json.load(open(MIN))
P2 = V + delta
moved = np.where(np.linalg.norm(delta, axis=1) > 1e-7)[0]
fn = np.zeros((NG, 3))
for x, y, z in RD.tris:
    n_ = np.cross(P2[y] - P2[x], P2[z] - P2[x]); fn[GI[x]] += n_; fn[GI[y]] += n_; fn[GI[z]] += n_
touch = set(GI[moved])
for g_ in list(touch): touch |= nb[g_]
for i in range(len(P2)):
    M['pos'][i] = [float(v) for v in P2[i]]
    if GI[i] in touch:
        n_ = fn[GI[i]]; M['nor'][i] = [float(v) for v in n_ / (np.linalg.norm(n_) or 1)]
json.dump(M, open(MOUT, 'w'))
print('PAD_DONE', KIND, 'moved', len(moved), 'max %.4f' % np.linalg.norm(delta, axis=1).max())
