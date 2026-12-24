"""python same_plane.py <kit.glb, full> [names]   triangles of one piece that lie in the same plane, look the same way and overlap (they would flicker)"""
import sys, io, os, contextlib, numpy as np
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
def overlaps(T, near=0.0012):
    """T = triangles (n, 3, 3) -> [(i, j, area)]"""
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n = n / np.linalg.norm(n, axis=1)[:, None]; d = (n * T[:, 0]).sum(1); out = []
    for i in range(len(T)):
        for j in np.where((n @ n[i] > 0.9998) & (abs(T @ n[i] - d[i]).max(1) < near))[0]:
            if j <= i: continue
            u = np.cross(n[i], [1, 0, 0] if abs(n[i][0]) < 0.9 else [0, 1, 0]); u /= np.linalg.norm(u); v = np.cross(n[i], u); f = lambda X: [np.array([p @ u, p @ v]) for p in X]; a = clip(f(T[i]), f(T[j]))
            if a > 2e-5: out.append((i, int(j), a))
    return out
if __name__ == "__main__":
    A = sys.argv[1:]; sys.argv = [sys.argv[0], A[0]]; H = os.path.dirname(os.path.abspath(__file__)); C = None; tot = 0
    for folder, name in ((H, "check_fit"), (os.path.join(H, "planet2"), "check_hc"), (os.path.join(H, "planet3"), "check_cg")):              # every kit has its own check file: the one that knows the pieces reads them
        sys.path.insert(0, folder)
        with contextlib.redirect_stdout(io.StringIO()):
            try: C = __import__(name); break
            except KeyError: pass
    for t in (A[1:] or C.top):
        L = [(m, nm, P[I[k]]) for m, P, N, I, nm in C.prims(t) for k in range(len(I))]; T = np.array([x[2] for x in L])
        for i, j, a in overlaps(T): tot += 1; print("SAME PLANE", t, L[i][:2], L[j][:2], "area", round(a, 5), "at", np.round(T[i].mean(0), 3), np.round(T[j].mean(0), 3))
    print("SAME PLANE total", tot)
