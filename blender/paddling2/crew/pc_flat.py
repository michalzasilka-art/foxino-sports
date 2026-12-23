"""which parts lie flat on each other (z-fighting, the same rule as blender-asset-qa: 1 mm, 2.6 degrees): python pc_flat.py [names]"""
import sys; sys.dont_write_bytecode = True
from pc_crew import *


def pairs(parts, eps=.0011):
    T = np.concatenate([p.v[p.f] for p in parts]); own = [p.name for p in parts for _ in p.f]; n = unit(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])); out = {}; m = T.mean(1); S = np.concatenate([m[:, None], m[:, None] * .4 + T * .6], 1); e = [np.cross(n, T[:, (k + 1) % 3] - T[:, k]) for k in range(3)]
    for i in range(len(T)):
        near = np.where((n @ n[i] > .999) & ~(np.linalg.norm(T[:, :, None] - T[i][None, None], axis=-1) < 1e-6).any((1, 2)))[0]
        for q in S[i]:
            h = ((q - T[near, 0]) * n[near]).sum(1); ins = np.all([((q - T[near, k]) * e[k][near]).sum(1) >= 0 for k in range(3)], axis=0)
            for j in near[ins & (np.abs(h) < eps)]: out[(min(i, j), max(i, j))] = (own[i], own[j], q.round(3).tolist())
    return list(out.values())


if __name__ == '__main__':
    for nm in sys.argv[1:] or list(MAKE): print(nm, *pairs(MAKE[nm]()[0]) or ['nothing'], sep='\n   ', flush=True)
