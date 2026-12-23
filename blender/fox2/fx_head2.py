"""Foxino's head, step 2 (blender -b): a new unwrap, the face gets the most room; light and shade in the corners (how much sky each point sees).
blender -b --factory-startup -P fx_head2.py -- head1.npz head2.npz"""
import bpy, bmesh, sys, numpy as np
from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index('--') + 1:]; Q = np.load(A[0]); V, F, kind = Q['V'], Q['F'], Q['kind']
me = bpy.data.meshes.new('h'); me.from_pydata([(-v[0], v[2], v[1]) if False else (v[0], -v[2], v[1]) for v in V.tolist()], [], F.tolist()); ob = bpy.data.objects.new('h', me); bpy.context.collection.objects.link(ob); bpy.context.view_layer.objects.active = ob; ob.select_set(True); me.uv_layers.new(name='u')
e = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); ar = np.linalg.norm(e, axis=1); fn = e / np.maximum(ar, 1e-12)[:, None]; mid = V[F].mean(1)
# what the front (and the back) sees straight on becomes one flat piece; only the rest is unwrapped in pieces
bv = BVHTree.FromPolygons(V.tolist(), F.tolist()); pts = lambda t: [mid[t]] + [V[F[t, k]] * .8 + mid[t] * .2 for k in range(3)]
def seen(s, lim): return np.array([fn[t, 2] * s > lim and all(bv.ray_cast((p + fn[t] * 2e-4).tolist(), (0, 0, s))[0] is None for p in pts(t)) for t in range(len(F))]) & (kind == 0)
fr, bk = seen(1, .30), seen(-1, .28)
def tidy(q, least=12):
    """small loose bits go to the rest"""
    ed = {}; g = np.arange(len(F))
    def r(i):
        while g[i] != i: g[i] = g[g[i]]; i = g[i]
        return i
    for t in np.nonzero(q)[0]:
        for k in range(3):
            e_ = tuple(sorted((F[t, k], F[t, (k + 1) % 3])))
            if e_ in ed: g[r(t)] = r(ed[e_])
            else: ed[e_] = t
    R = np.array([r(t) for t in range(len(F))]); c = np.bincount(R[q], minlength=len(F)); return q & (c[R] >= least), R
fr, Rf = tidy(fr); bk, Rb = tidy(bk); group = np.where(fr, 1, np.where(bk, 2, 0)); print('@@ front', fr.sum(), 'pieces', len(np.unique(Rf[fr])), 'back', bk.sum(), 'pieces', len(np.unique(Rb[bk])), 'rest', (group == 0).sum())
bpy.ops.object.mode_set(mode='EDIT'); bm = bmesh.from_edit_mesh(me); bm.faces.ensure_lookup_table(); bm.select_mode = {'FACE'}
for t, f_ in enumerate(bm.faces): f_.select = bool(group[t] == 0)
bmesh.update_edit_mesh(me); bpy.ops.uv.smart_project(angle_limit=np.radians(70), island_margin=.002, area_weight=.5, correct_aspect=False, scale_to_bounds=False)
bpy.ops.object.mode_set(mode='OBJECT'); uv = np.empty(len(me.loops) * 2); me.uv_layers['u'].uv.foreach_get('vector', uv); uv = uv.reshape(-1, 3, 2)
uv[fr] = V[F[fr]][:, :, :2] + Rf[fr][:, None, None] * 3.; uv[bk] = V[F[bk]][:, :, :2] * [-1, 1] + Rb[bk][:, None, None] * 3. + 90000
# islands: triangles that share an edge with the same uv
key = {}; g = np.arange(len(F))
def r(i):
    while g[i] != i: g[i] = g[g[i]]; i = g[i]
    return i
for t in range(len(F)):
    for k in range(3):
        a, b = F[t, k], F[t, (k + 1) % 3]; ua, ub = np.round(uv[t, k], 4), np.round(uv[t, (k + 1) % 3], 4); q = (a, b, *ua, *ub) if a < b else (b, a, *ub, *ua)
        if q in key: g[r(t)] = r(key[q])
        else: key[q] = t
isl = np.array([r(t) for t in range(len(F))]); ids = np.unique(isl); uva = abs(np.cross(uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0])); proj = lambda q: (ar[q] * abs(fn[q, 2])).sum(); rows = []
for i in ids:
    q = isl == i; k0 = group[np.nonzero(q)[0][0]]; dens = 1. if k0 else np.sqrt(ar[q].sum() / max(uva[q].sum(), 1e-12)); n = (fn[q] * ar[q, None]).sum(0) / ar[q].sum(); c = (mid[q] * ar[q, None]).sum(0) / ar[q].sum()
    front = n[2] > .45 and -.06 < c[1] < .15 and abs(c[0]) < .13 and c[2] > .02; back = n[2] < -.2; hair = c[1] > .15 and abs(c[0]) < .1 and c[2] > .02; want = 2.0 if front else .62 if back else .85 if hair else 1.
    if kind[q].mean() > .5: want = .45
    if k0: want = (1.75 if c[1] < .15 else 1.2) if k0 == 1 else .70
    elif want > .72: want = .72 if not front else 1.2
    o = uv[q].reshape(-1, 2).mean(0); uv[q] = o + (uv[q] - o) * dens * want; rows.append((q.sum(), round(want, 2), n.round(2).tolist(), c.round(3).tolist()))
rows.sort(key=lambda x: -x[0]); print('@@ islands', len(ids), rows[:10]); me.uv_layers['u'].uv.foreach_set('vector', uv.reshape(-1))
np.savez(A[1], V=V, F=F, old=Q['old'], kind=kind, uv=uv, raw=uv, isl=isl)          # packed by fx_pack.py
