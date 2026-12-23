"""the new rivals in their clips: python rv_clips.py <work> <out.png> rob|bear|hare clip[:seconds] ...   one row per clip: today's figure, the new one from the front, from behind, from the side"""
import sys; from ru_clips import *; import rv_build as VB, rv_body as RB
def pose(r, T, S): inv = np.linalg.inv(G.world(r, r.T0, r.R0)); M = G.world(r, T, S) @ inv; return lambda V, N, W: (lambda A: (np.einsum('vab,vb->va', A[:, :3, :3], V) + A[:, :3, 3], RB.unit(np.einsum('vab,vb->va', A[:, :3, :3], N))))(np.einsum('vj,jab->vab', W, M))
def figure(D, who, r, T, S, tex): return VB.items(D, who, tex, pose(r, T, S))
if __name__ == '__main__':
    D, out, who = sys.argv[1:4]; r = R.Rider(f'{D}/{who}-full.glb'); tex = RB.dump(f'{D}/riv/{who}-mtb')['tex']; rows = []
    for q in sys.argv[4:]:
        c, _, t = q.partition(':'); t = float(t) if t else r.dur(c) * .5; T, S = r.sample(c, t); b, h = at(r, T, S); m = (b + h) / 2 + [0, .16, 0]; it, o = figure(D, who, r, T, S, tex), old(r, T, S); rows.append([shot(o, m, 25, .15, 1.05), shot(it, m, 25, .15, 1.05), shot(o, m, 205, .25, 1.05), shot(it, m, 205, .25, 1.05), shot(it, m, 295, .12, 1.0)])
    K.sheet(out, rows)
