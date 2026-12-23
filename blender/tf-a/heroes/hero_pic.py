"""quick numpy pictures of the fine heroes at rest (no Blender, no browser):  python hero_pic.py <out.png> <height> <V|P>[:turned by[:face[:distance[:high[:zoom[:height of the middle]]]]]] ...    '/' = a new row"""
import sys; import heroes as H, hero_glb as G; from hero_lib import *; sys.path.insert(0, os.path.join(H.HERE, "..")); from bip_pic import save
lin = lambda h: np.array([(c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in (((h >> s) & 255) / 255 for s in (16, 8, 0))]); KEEP = {}
def picture(parts, hero, Hh, Ww, yaw, el, zoom, at, ss=2):
    Y, E = rot(Y3, yaw), np.radians(el); f = A(0, S(E), C(E)); u = np.cross(f, X3); H_, W = Hh * ss, Ww * ss; px = H_ / 2.02 * zoom; Z = np.full((H_, W), -9.); Im = np.zeros((H_, W, 3)); sun = unit(A(.45, .75, .62)); hv = unit(sun + f)
    for mat, V, N, col in parts:
        lit = mat in ("line", "jet", "eyes"); base = lin({"line": H_COL[hero][0], "paint": H_COL[hero][1]}.get(mat, G.COLOR[mat])); P = V @ Y.T - A(0, at, 0); N = N @ Y.T; x, y, z = P @ X3 * px + W / 2, H_ / 2 - P @ u * px, P @ f; T = np.arange(len(V)).reshape(-1, 3); g = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]) @ f
        for i in T[g > 0]:
            X, Q = x[i], y[i]; x0, x1, y0, y1 = max(int(X.min()), 0), min(int(X.max()) + 2, W), max(int(Q.min()), 0), min(int(Q.max()) + 2, H_)
            if x0 >= x1 or y0 >= y1: continue
            gx, gy = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); D = (Q[1] - Q[2]) * (X[0] - X[2]) + (X[2] - X[1]) * (Q[0] - Q[2])
            if abs(D) < 1e-9: continue
            a = ((Q[1] - Q[2]) * (gx - X[2]) + (X[2] - X[1]) * (gy - Q[2])) / D; b = ((Q[2] - Q[0]) * (gx - X[2]) + (X[0] - X[2]) * (gy - Q[2])) / D; c = 1 - a - b; d = a * z[i[0]] + b * z[i[1]] + c * z[i[2]]; ok = (a >= -1e-6) & (b >= -1e-6) & (c >= -1e-6) & (d > Z[y0:y1, x0:x1])
            if not ok.any(): continue
            w = np.stack([a[ok], b[ok], c[ok]], 1); n = unit(w @ N[i]); k = base * (w @ col[i])
            if lit: q = k * 1.2
            else: am = .5 + .5 * n[:, 1:2]; q = k * (np.clip(n @ sun * .85 + .15, 0, 1)[:, None] * A(1, .95, .86) * .78 + A(.52, .42, .40) * (1 - am) + A(.44, .52, .80) * am); sp = np.clip(n @ hv, 0, 1); q = q + (.45 * sp ** 80 + .12 * sp ** 12 + .2 * (1 - np.clip(n @ f, 0, 1)) ** 4)[:, None]
            s = (slice(y0, y1), slice(x0, x1)); Z[s][ok] = d[ok]; Im[s][ok] = q
    bg = A(.55, .40, .36) * np.linspace(1.12, .86, H_)[:, None, None]; im = np.where((Z > -8)[..., None], Im, bg).reshape(Hh, ss, Ww, ss, 3).mean((1, 3)); im = np.clip(im, 0, 1); return np.where(im <= .0031308, im * 12.92, 1.055 * im ** (1 / 2.4) - .055)
H_COL = {"V": (0xff2e22, 0xf0382c), "P": (0x1f5cff, 0x2a62f0), "G": (0x18c95a, 0x22b455)}
if __name__ == "__main__":
    out, h, rows = sys.argv[1], int(sys.argv[2]), [[]]
    for s in sys.argv[3:]:
        if s == "/": rows.append([]); continue
        q = s.split(":") + [""] * 7; l = int(q[3] or 0); KEEP[l] = KEEP.get(l) or G.finished(l); E = KEEP.get("f") or KEEP.setdefault("f", G.finished_faces()); own = ("Fins", "FinsLines") if q[0] in "VG" else ("Halo", "HaloLines"); L = [p for n, P in KEEP[l].items() if n in ("Body", "Lines", "Jets") + own for p in P] + [E[q[2] or "calm"]]
        rows[-1].append(picture([(m, V[F.reshape(-1)], N[F.reshape(-1)], c[F.reshape(-1)]) for m, V, N, c, F, _ in L], q[0], h, int(h * .60), float(q[1] or 0), float(q[4] or 8), float(q[5] or 1), float(q[6] or .93)))
    w = max(sum(i.shape[1] for i in r) for r in rows); save(out, np.concatenate([np.concatenate(r + [np.ones((h, w - sum(i.shape[1] for i in r), 3)) * .8], 1) for r in rows]))
