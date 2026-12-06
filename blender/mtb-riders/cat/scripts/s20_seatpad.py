# s20_seatpad.py: the "seat pad". Linear blend skinning folds the crotch / inner-thigh skin down when the thighs swing
# forward to sit, so the shorts dip into the saddle top. This moves those rest vertices (rest space, so the skinned
# result lands where we want it) just enough that, in every frame of every clip with the solver's current pose, no
# shorts vertex over the saddle is deeper than pad_sink below its top. Smoothed over the mesh, only Hips / UpLeg skin
# below the hips; normals recomputed there. Writes a new cat_mesh json (positions + normals changed only).
#   blender -b --factory-startup -P s20_seatpad.py -- <hare_dec.glb> <hare_points.json> <cat_rig.json> <cat_mesh.json> <params.json> <out_mesh.json>
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
argv = sys.argv[sys.argv.index('--') + 1:]; OUTM = argv[5]
sys.argv = sys.argv[:sys.argv.index('--') + 1] + argv[:5] + ['_unused.json']
import numpy as np
import s09_anim as S
from surf import xf
from mathutils import Vector
PAR = S.PAR; BODY = S.BODY; MT = S.MT; BIKE = S.BIKE; order = S.order
S.init_neutral()
SINK = PAR.get('pad_sink', 0.005); STEP = int(PAR.get('pad_step', 2))
hy = S.CW0['Hips'].translation.y
region = np.where((BODY.cls == 'seat') & (BODY.p[:, 1] < hy + 0.02) & (BODY.p[:, 1] > hy - 0.20))[0]
delta = np.zeros((len(BODY.p), 3))
# position groups (UV-seam split copies move together) and neighbours
key = {tuple(np.round(BODY.p[i, :3], 5)): None for i in range(len(BODY.p))}
pk = [tuple(np.round(BODY.p[i, :3], 5)) for i in range(len(BODY.p))]
gid = {}; G = np.array([gid.setdefault(k, len(gid)) for k in pk]); NG = len(gid)
nb = [set() for _ in range(NG)]
for a, b, c in BODY.tris:
    for x, y in ((a, b), (b, c), (c, a)): nb[G[x]].add(G[y]); nb[G[y]].add(G[x])
inreg = np.zeros(NG, bool); inreg[G[region]] = True
frames = []
for a in S.H.g.j['animations']:
    clip = a['name']; n = int(round(S.H.dur[clip] * 30)) + 1
    frames += [(clip, k / 30.0) for k in range(0, n, STEP)]
FW = {}
for it in range(int(PAR.get('pad_iter', 3))):
    BODY.p[:, :3] += delta   # try the current pad
    best = {}                # group -> (need, delta_rest)
    for clip, t in frames:
        keys, res, Pz = S.solve(clip, t, None)
        if not res.get('seated'): continue   # the pad fixes the seated crotch fold; other frames are posed (solver)
        Wj = {j: Pz.W(j) for j in order}
        WC = S.C.worlds(clip, t); Bn, Bi, s_ = BIKE.frame_of(WC)
        V = BODY.skin(Wj); Vb = xf(Bi, V)
        x0, x1, z0, z1, top = MT.sbox
        Vf, Tf, tree, _ = BIKE.part(WC, 'frame', Bi)
        for i in region:
            x, y, z = Vb[i]
            if not (x0 < x < x1 and z0 < z < z1 and y < top + 0.03): continue
            h = tree.ray_cast(Vector((x, top + 0.05, z)), Vector((0, -1, 0)), 0.12)
            if h[0] is None: continue
            d = y - h[0].y
            if d < -0.05: continue
            need = -SINK - d
            if need <= 0: continue
            # rest-space move that lifts this vertex by `need` along the bike's up in this pose
            A = np.zeros((3, 3))
            for c in range(4):
                w = BODY.w[i, c]
                if w > 0: A += w * (np.array(Bi) @ np.array(Wj[order[BODY.j[i, c]]]) @ BODY.ibm[order[BODY.j[i, c]]])[:3, :3]
            dr = np.linalg.solve(A, np.array([0.0, need, 0.0]))
            g_ = G[i]
            if need > best.get(g_, (0,))[0]: best[g_] = (need, dr)
            if need > FW.get((clip, it), (0,))[0]: FW[(clip, it)] = (round(need, 4), round(t * 30), res.get('seated'), BODY.dom[i], round(float(x), 3), round(float(z), 3))
    BODY.p[:, :3] -= delta
    for k_, v_ in sorted(FW.items()):
        if k_[1] == it: print('PADF', k_, v_)
    if not best: print('PAD it', it, 'nothing to do'); break
    add = np.zeros((NG, 3))
    for g_, (need, dr) in best.items(): add[g_] = dr * PAR.get('pad_gain', 1.15)
    # smooth (keeps the peak by taking the max magnitude of smoothed and raw), region only, fade at its edge
    for _ in range(int(PAR.get('pad_smooth', 3))):
        sm = add.copy()
        for g_ in np.where(inreg)[0]:
            ns = [q for q in nb[g_] if inreg[q]]
            if ns: sm[g_] = 0.5 * add[g_] + 0.5 * np.mean(add[ns], axis=0)
        mag = np.linalg.norm(add, axis=1) >= np.linalg.norm(sm, axis=1)
        add = np.where(mag[:, None], add, sm)
    gd = np.zeros((NG, 3))
    for i in range(len(BODY.p)): gd[G[i]] = delta[i]
    gd += add
    delta = gd[G]
    print('PAD it', it, 'groups', len(best), 'max need %.4f' % max(v[0] for v in best.values()), 'max move %.4f' % np.linalg.norm(delta, axis=1).max())
# write: positions + recomputed normals of the moved groups (area weighted, merged over seam copies)
M = json.load(open(argv[3]))
P2 = BODY.p[:, :3] + delta
moved = np.where(np.linalg.norm(delta, axis=1) > 1e-6)[0]
fn = np.zeros((NG, 3))
for a, b, c in BODY.tris:
    n_ = np.cross(P2[b] - P2[a], P2[c] - P2[a]); fn[G[a]] += n_; fn[G[b]] += n_; fn[G[c]] += n_
touch = set(G[moved]);
for g_ in list(touch): touch |= nb[g_]
for i in range(len(P2)):
    M['pos'][i] = [float(v) for v in P2[i]]
    if G[i] in touch:
        n_ = fn[G[i]]; M['nor'][i] = [float(v) for v in n_ / (np.linalg.norm(n_) or 1)]
json.dump(M, open(OUTM, 'w'))
print('PAD_DONE moved verts', len(moved), 'max move %.4f' % np.linalg.norm(delta, axis=1).max())
