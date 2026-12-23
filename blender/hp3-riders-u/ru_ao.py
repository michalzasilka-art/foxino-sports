"""blender -b -P ru_ao.py -- in.npz out.npz : how open every point is (0 .. 1), rays against all parts; faces nobody can ever see; hair faces whose back shows
in: V, N, F; rig (per face: the bone it hangs on alone, -1 = it bends), hair (per face)"""
import sys, numpy as np; from mathutils.bvhtree import BVHTree; from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]; Q = np.load(a[0]); V, N, F, rig, hair = Q['V'].astype(float), Q['N'].astype(float), Q['F'], Q['rig'], Q['hair']; R = .16
def tree(f): return BVHTree.FromPolygons([Vector(v) for v in V], [tuple(int(i) for i in t) for t in f])
def dirs(k): i = np.arange(k) + .5; z = np.sqrt(1 - i / k); ph = np.pi * (1 + 5 ** .5) * i; return np.stack([np.cos(ph) * np.sqrt(1 - z * z), np.sin(ph) * np.sqrt(1 - z * z), z], 1)
def turn(d, n): u = np.cross(n, [0, 1, 0] if abs(n[1]) < .9 else [1, 0, 0]); u /= np.linalg.norm(u); return d @ np.stack([u, np.cross(n, u), n])
A = V[F]; fn = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]); fn /= np.maximum(np.linalg.norm(fn, axis=1), 1e-12)[:, None]; mid = A.mean(1); hid = np.zeros(len(F), bool); d = dirs(110)
for b in np.unique(rig[rig >= 0]):          # parts on one bone never move against each other: what is shut in there stays shut in
    I = np.nonzero(rig == b)[0]; t = tree(F[I])
    for i in I:
        if np.linalg.norm(A[i] - np.roll(A[i], 1, 0), axis=1).max() > .035: continue          # big faces may be half covered
        D = turn(d, fn[i]); hid[i] = all(t.ray_cast(Vector(p + fn[i] * 2e-4), Vector(q))[0] is not None for p in [mid[i]] + [mid[i] * .25 + c * .75 for c in A[i]] for q in D)
back = np.zeros(len(F), bool); I = np.nonzero(rig == rig[hair][0])[0] if hair.any() else np.arange(3); t = tree(F[I])
for i in np.nonzero(hair & ~hid)[0]: D = turn(d, -fn[i]); D = D[D[:, 1] > -.3]; back[i] = sum(t.ray_cast(Vector(p - fn[i] * 2e-4), Vector(q))[0] is None for p in [mid[i]] + [mid[i] * .25 + c * .75 for c in A[i]] for q in D) > 3
d = dirs(40)
def open_(faces):
    t = tree(F[faces]); ao = np.ones(len(V)); seen = {}; used = np.zeros(len(V), bool); used[F[faces]] = True
    for j in np.nonzero(used)[0]:
        k = tuple(np.round(np.r_[V[j] * 2e4, N[j] * 20]).astype(int))
        if k not in seen: o = Vector(V[j] + N[j] * .0012); h = [t.ray_cast(o, Vector(q), R) for q in turn(d, N[j])]; seen[k] = np.mean([1. if q[0] is None else min(1., (q[3] / R) ** .7) for q in h])
        ao[j] = seen[k]
    return ao, used
ao, used = open_(~hid); ao2 = open_(~hid & (np.arange(len(F)) >= int(Q['nb'])))[0] if 'shiny' in Q else ao          # ao2: the body of a rival alone, without what it wears
np.savez(a[1], ao=ao, ao2=ao2, hid=hid, back=back); print('ao', len(V), ao[used].min().round(2), ao[used].mean().round(2), 'faces nobody sees', {int(b): int(hid[rig == b].sum()) for b in np.unique(rig[rig >= 0])}, 'hair with a back', int(back.sum()))
