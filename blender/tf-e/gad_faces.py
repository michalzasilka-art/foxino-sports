"""python gad_faces.py : faces that look the wrong way, tiny faces, edges used twice in one direction, over all gadgets (no Blender needed)"""
import numpy as np, gad_build as g
def walk(t):
    m = t.get('mesh'); bad = 0
    for mat, V, N, T in m.parts() if m is not None else ():
        f = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); a = np.linalg.norm(f, axis=1); d = (f / np.maximum(a, 1e-12)[:, None] * U3(N[T].sum(1))).sum(1); e = {}
        for tr in np.round(V[T], 5): 
            for i in range(3): k = (*tr[i], *tr[(i + 1) % 3]); e[k] = e.get(k, 0) + 1
        two = sum(v > 1 for v in e.values())
        if (d < .1).any() or (a < 1e-9).any() or two: bad += 1; print(t['name'], mat, 'wrong way', int((d < .1).sum()), 'tiny', int((a < 1e-9).sum()), 'edge twice', two, 'of', len(T))
    return bad + sum(walk(k) for k in t.get('kids', []))
U3 = lambda v: v / np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-9)
if __name__ == '__main__': print('bad pieces', sum(walk(t) for t in g.tree()))
