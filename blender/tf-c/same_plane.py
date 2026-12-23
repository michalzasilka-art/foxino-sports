"""python same_plane.py <kit.glb, full> [names]   triangles of one piece that lie in the same plane, look the same way and overlap"""
import sys; A = sys.argv[1:]; sys.argv = [sys.argv[0], A[0]]
import io, os, contextlib, numpy as np
with contextlib.redirect_stdout(io.StringIO()):
    try: import check_fit as C
    except KeyError: sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "planet2")); import check_hc as C      # the file of planet 2
def clip(P, Q):
    for i in range(3):
        a, b = Q[i], Q[(i + 1) % 3]; n = np.array([a[1] - b[1], b[0] - a[0]]); d = [(p - a) @ n for p in P]; R = []
        for k in range(len(P)):
            p, q, u, v = P[k], P[(k + 1) % len(P)], d[k], d[(k + 1) % len(P)]
            if u >= 0: R.append(p)
            if (u > 0) != (v > 0) and u != v: R.append(p + (q - p) * u / (u - v))
        P = R
        if len(P) < 3: return 0.0
    P = np.array(P); x, y = P.T; return abs(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1))) / 2
tot = 0
for t in (A[1:] or C.top):
    L = [(m, nm, P[I[k]]) for m, P, N, I, nm in C.prims(t) for k in range(len(I))]; T = np.array([x[2] for x in L]); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None]; d = (n * T[:, 0]).sum(1); lo, hi = T.min(1), T.max(1)
    for i in range(len(L)):
        J = np.where((n @ n[i] > 0.9998) & (abs(T @ n[i] - d[i]).max(1) < 0.0012) & (lo < hi[i] - 1e-4).all(1) * True | False)[0] if False else np.where((n @ n[i] > 0.9998) & (abs(T @ n[i] - d[i]).max(1) < 0.0012))[0]
        for j in J:
            if j <= i: continue
            u = np.cross(n[i], [1, 0, 0] if abs(n[i][0]) < 0.9 else [0, 1, 0]); u /= np.linalg.norm(u); v = np.cross(n[i], u); f = lambda X: [np.array([p @ u, p @ v]) for p in X]; a = clip(f(T[i]), f(T[j]))
            if a > 2e-5: tot += 1; print("SAME PLANE", t, L[i][:2], L[j][:2], "area", round(a, 5), "at", np.round(T[i].mean(0), 3), np.round(T[j].mean(0), 3))
print("SAME PLANE total", tot)
