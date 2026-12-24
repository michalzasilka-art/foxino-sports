"""python check_gw.py   are the surfaces to walk on really there? Every surface of the table is tried with 25 rays from above in the sleeping pose: how far lies the skin from the simple shape, is there room for a head (1.75 m) over it, is it flat, wide and level enough"""
from build_gw import *
def cast(T, P, d):
    a, b, c = T[:, 0], T[:, 1], T[:, 2]; e1, e2 = b - a, c - a; h = np.cross(d, e2); det = (e1 * h).sum(1); ok = np.abs(det) > 1e-9; f = np.where(ok, 1 / np.where(ok, det, 1), 0); s = P - a; u = f * (s * h).sum(1); q = np.cross(s, e1); v = f * (q @ d); t = f * (e2 * q).sum(1); m = ok & (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6) & (t > 1e-6); return t[m].min() if m.any() else 1e9
if __name__ == "__main__":
    bad = 0; W_ = table()
    for form, word in ((0, "near"), (1, "far"), (2, "low")):
        T = soup("sleep", form); print(word, len(T), "triangles"); worst = 0
        for w in W_:
            M, o, n = placed("sleep")[w["node"]]
            P = np.array(w["corners"]) @ M.T + o; dn = []; up_ = []; a = w["asleep"]
            for i in np.linspace(0.06, 0.94, 5):
                for j in np.linspace(0.06, 0.94, 5): p = (P[0] * (1 - i) + P[1] * i) * (1 - j) + (P[3] * (1 - i) + P[2] * i) * j; dn.append(cast(T, p + [0, 0.7, 0], np.array([0, -1.0, 0])) - 0.7); up_.append(cast(T, p + [0, 0.25, 0], np.array([0, 1.0, 0])) + 0.25)
            dn = np.array(dn); up_ = np.array(up_); lim = (0.14, 0.31, 1.0)[form] if form < 2 or not w["id"].startswith("lace") else 9; say = []
            if np.abs(dn).max() > lim: say.append(f"skin {dn.min():+.2f} .. {dn.max():+.2f} m from the shape")
            if form == 0 and (up_ < 1.75).sum() > 2: say.append(f"no room for a head at {(up_ < 1.75).sum()} of 25 places (lowest {up_.min():.2f} m)")
            if form == 0 and min(a["w"], a["d"]) < 1.2: say.append(f"narrow: {a['w']} x {a['d']}")
            if form == 0 and a["tilt"] > 8: say.append(f"slope {a['tilt']}")
            if say: bad += 1; print("  ", w["id"], "; ".join(say))
    k_ = 0
    for n in N:                                                                                                  # the pieces: is the flat place where the table says it is
        far = n.name.endswith("-far"); I_ = T_.INFO.get(n.name[:-4] if far else n.name, {})
        if n in GI: continue
        for w in I_.get("walk", []):
            k_ += 1; node = next(q for q in n.all() if q.name == (n.name + w["node"][len(n.name) - 4:] if far else w["node"])); S_ = [np.array([np.array(p.V)[[I[0], I[j], I[j + 1]]] for I, _, _ in p.F for j in range(1, len(I) - 1)]) for p in node.parts]; S_ = np.concatenate(S_)
            if "corners" in w: C_ = np.array(w["corners"]); P = [(C_[0] * (1 - i) + C_[1] * i) * (1 - j) + (C_[3] * (1 - i) + C_[2] * i) * j for i in np.linspace(0.04, 0.96, 4) for j in np.linspace(0.04, 0.96, 4)]
            else: P = [np.array(w["at"]) + [r * w["round"] * math.cos(a), 0, r * w["round"] * math.sin(a)] for r in (0.35, 0.65, 0.97) for a in np.arange(0.2, 6.2, 0.7)]
            d = np.array([cast(S_, p + [0, 0.3, 0], np.array([0, -1.0, 0])) - 0.3 for p in P]); lim = 0.13 if not far else 0.25
            if n.name.startswith("cord-ball"): d = d[len(d) // 3:]
            if np.abs(d).max() > lim: bad += 1; print("  ", n.name, w["node"], f"skin {d.min():+.2f} .. {d.max():+.2f} m from the shape")
    from same_plane import overlaps
    fl = 0
    for n in N:                                                                                                  # two skins in one plane would flicker; triangles without a size
        for q in n.all():
            S_ = [(k, p.F[f][1], np.array([p.V[I[c]] for c in t])) for k, p in enumerate(q.parts) for f, (I, _, _) in enumerate(p.F) for t in (tris(np.array([p.V[i] for i in I]), list(range(len(I)))) if len(I) > 3 else [(0, 1, 2)])]
            if not S_: continue
            X = np.array([s[2] for s in S_]); A_ = np.linalg.norm(np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]), axis=1) / 2
            if (A_ < 1e-6).any(): fl += int((A_ < 1e-6).sum()); print("  ", q.name, "triangles without a size", int((A_ < 1e-6).sum()), {S_[i][1] for i in np.where(A_ < 1e-6)[0]})
            X = X[A_ >= 1e-6]; S_ = [s for s, a in zip(S_, A_) if a >= 1e-6]; O_ = [o for o in overlaps(X, 0.004) if S_[o[0]][:2] != S_[o[1]][:2]]
            if O_: fl += len(O_); i, j, a = max(O_, key=lambda o: o[2]); print("  ", q.name, len(O_), "pairs in one plane, the biggest", round(a, 3), "m2:", S_[i][:2], S_[j][:2], np.round(X[i].mean(0), 1).tolist())
    bad += fl
    print("surfaces", len(W_), "on him,", k_, "on pieces, remarks", bad)
