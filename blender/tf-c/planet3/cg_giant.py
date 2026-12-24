"""ONE GIANT PARCEL, 30 m, as big as a small planet. It opens along its tape: giant > giant-lid-1/-2 (long lids, left and right of the tape), giant-lid-3/-4 (short ones below them), giant-light (what shines out)"""
from cg_lib import *
RM, HM, HOLE, DEEP, LT = 3.2, 15.0, 11.4, 5.0, 0.45     # how round the edges are, half its size, half the opening, how deep one can look into it, how thick a lid is

def cube(q=1):
    """middle in 0. The top (y = +15) has the opening"""
    g = [HM - RM + RM * math.tan(rad(a)) for a in ((0, 15, 30, 45) if q else (0, 45))]; X = sorted({-x for x in g} | set(g) | {-2.4, 2.4} | {-HOLE, HOLE}); X = [x for i, x in enumerate(X) if i == 0 or x - X[i - 1] > 1e-6]; s = Part(35); n = len(X); out = []
    for ax in range(3):
        for sg in (-1, 1):
            I = {}
            for i, u in enumerate(X):
                for j, v in enumerate(X): p = np.zeros(3); p[ax], p[(ax + 1) % 3], p[(ax + 2) % 3] = sg * HM, u, v; c = np.clip(p, -(HM - RM), HM - RM); d = p - c; I[i, j] = int(s.add([c + RM * d / np.linalg.norm(d)])[0])
            for i in range(n - 1):
                for j in range(n - 1):
                    if ax == 1 and sg == 1 and abs(X[i] + X[i + 1]) / 2 < HOLE and abs(X[j] + X[j + 1]) / 2 < HOLE: continue
                    f = [I[i, j], I[i + 1, j], I[i + 1, j + 1], I[i, j + 1]]; m = np.mean([s.V[k] for k in f], 0); s.face(f, "lemon" if ax != 0 and abs(m[0]) < 2.4 else "ground")
    out.append(s.outward()); h = HOLE; Q = [(-h, -h), (h, -h), (h, h), (-h, h)]
    w = Part(10); A = w.add([(x, HM, z) for x, z in Q]); B = w.add([(x, HM - DEEP, z) for x, z in Q], 0.8); w.strip(A, B, "inside"); w.F = [(I, m, t) if np.dot(newell(np.array([w.V[i] for i in I])), -np.mean([w.V[i] for i in I], 0) * [1, 0, 1]) > 0 else (I[::-1], m, t) for I, m, t in w.F]; out.append(w)
    for sg in (-1, 1):                                  # the arrow that says up, on the two sides without tape
        out.append(look(quad([(sg * (HM + 0.03), y * 13 - 1, x * 13) for x, y in SIGN["arrow"]], "core"), (sg, 0, 0)))
    return out
def lid(w, l, y, tape=0.0):
    """hinge at x = 0, goes to +x (w long), l wide along z. y = its upper side"""
    c = 0.10; s = Part(20); P = [(0, -l / 2), (w, -l / 2 + c), (w, l / 2 - c), (0, l / 2)]; a = s.add(flat(P, y)); b = s.add(flat(P, y - LT), 0.85); s.strip(a, b, "card"); s.F = []; I = [s.add([p, q, q - [0, LT, 0], p - [0, LT, 0]]) for p, q in ((s.V[a[k]], s.V[a[(k + 1) % 4]]) for k in range(4))]; out = [up(quad(flat(P, y), "ground")), look(quad(flat(P, y - LT), "card2"), (0, -1, 0))]
    m = np.array([w / 2, y - LT / 2, 0])
    for J in I: f = quad([s.V[j] for j in J], "core"); out.append(look(f, np.mean(f.V, 0) - m))
    if tape: out.append(lay(w - tape, w - 0.02, -l / 2 + 0.1, l / 2 - 0.1, y + 0.03, "lemon"))
    return out
def giant(q=1):
    pre = "giant" if q else "giant-far"; h = HOLE; K = [Node(f"{pre}-lid-1", lid(h - 0.02, 2 * h - 0.04, 0.0, 2.36), (h, HM, 0)), Node(f"{pre}-lid-2", lid(h - 0.02, 2 * h - 0.04, 0.0, 2.36), (-h, HM, 0)), Node(f"{pre}-lid-3", lid(7.0, 2 * h - 0.3, 0.0), (0, HM - LT - 0.03, h)), Node(f"{pre}-lid-4", lid(7.0, 2 * h - 0.3, 0.0), (0, HM - LT - 0.03, -h))]
    turn = {0: rot("y", 180), 1: np.eye(3), 2: rot("y", 90), 3: rot("y", -90)}                    # every lid is turned already: only rotation about its own hinge is left to the game
    for i, k in enumerate(K): k.parts = [p.tf(turn[i]) for p in k.parts]
    light = [lay(-h, h, -h, h, HM - DEEP + 0.05, "way")]
    return Node(pre, cube(q), O, K + [Node(f"{pre}-light", light)])

