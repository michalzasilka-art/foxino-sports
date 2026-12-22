"""The narrow walls of the ravine: rock close beside the run, in steps, with snow on every ledge and ice in the cracks. Every block is asked against the keep-outs of COURSE.json (C.blocked): where he flies it stands back or stays low."""
import json
import math
import os
import numpy as np
from forest import plant
from rv_lib import C, M, Straight, wedge, stone, noise, unit, lerp, sheet, ICE_T, ICE_M, ICE_B, parts, bent, tris, points, save, asked

CHUNKS = [("wall_1", 314.0, 360.4), ("wall_2", 378.8, 439.4), ("wall_3", 457.2, 503.0), ("wall_4", 568.0, 606.0)]
LOWER = [(462, 489, 1, 2.6), (566, 607, 1, 1.2), (470, 489, -1, 4.0)]                    # (from s, to s, side + = right, not higher): the look back and the avalanche need the room


VILLAGE = 594.5


def seep(rs, b, sg, zc, w, top, low, fine):
    """water that ran down the rock and froze: ribs of ice that lie on the face of the block b (sg: +1 the face looks towards +x) and hang down with ragged ends"""
    from gorges import WHITE
    F = [(n, d) for n, d in zip(np.asarray(b.N, float), np.asarray(b.D, float)) if n[0] * sg > 0.12]

    def front(y, z):
        return min(((d - n[1] * y - n[2] * z) / n[0]) * sg for n, d in F) * sg
    cols, a = [], zc - w / 2
    while a < zc + w / 2 - 0.25:
        q = rs.uniform(0.38, 0.85)
        cols.append((a, q, rs.uniform(0.0, 0.42)))
        a += q * 0.95
    V = (0.0, 0.10, 0.36, 0.68, 0.93, 1.0) if fine else (0.0, 0.5, 1.0)
    U = [p for i, (a, q, e) in enumerate(cols) for p in (((a, 0, i), (a + 0.3 * q, 0.9, i), (a + 0.7 * q, 0.9, i)) if fine else ((a, 0, i), (a + 0.5 * q, 1, i)))] + [(cols[-1][0] + cols[-1][1], 0, len(cols) - 1)]
    P, K = np.empty((len(V), len(U), 3)), np.empty((len(V), len(U), 3))
    for i, v in enumerate(V):
        for j, (z, k, c) in enumerate(U):
            e = cols[c][2] if k else max(cols[c][2], cols[max(c - 1, 0)][2]) + 0.05
            y = low + (top - low) * (e + (1 - e) * v)
            o = 0.03 + k * cols[c][1] * (0.10 + 0.50 * math.sin(min(1.0, v * 1.6 + 0.12) * math.pi * 0.62) * (1 - 0.55 * v))
            zz = z + ((cols[c][0] + cols[c][1] / 2) - z) * (0.75 if v == 0 else 0)
            P[i, j] = (front(y, zz) + sg * o, y, zz)
            K[i, j] = lerp(lerp(ICE_M[None], ICE_T, [0.25 + 0.75 * v]), WHITE, [0.45 * v])[0] if k else lerp(ICE_B[None], ICE_M, [0.35 + 0.4 * v])[0]
    return sheet(P, K, (sg, 0.15, 0))


def top_of(s, d, r, want):
    """the highest a block may be here (over the line), or None"""
    lim = min([want] + [h for a, b, sd, h in LOWER if a < s < b and sd * d > 0])
    for t in (lim, 8.0, 6.5, 5.2, 4.0, 3.0, 2.2, 1.6, 1.3, 0.9):
        if t <= lim and not C.blocked(s, d, r * 1.16 + 0.25, t + (0.62 if t > 1.4 else 0.35), 0):        # (its snow and its corners count too)
            return t
    return None


def make(out):
    free, nodes, chunks = [], [], []
    for ci, (name, s0, s1) in enumerate(CHUNKS):
        S = Straight(s=(s0 + s1) / 2)
        g, rs, B, ice = S.ground(s0 - S.s - 3, s1 - S.s + 3, 30), np.random.RandomState(70 + ci), [], []
        for sd in (-1, 1):                                                            # - left, + right (as d)
            for row, step, e0, e1, r0, r1, h0, h1 in ((0, 3.6, 0.65, 1.2, 0.8, 1.6, 1.4, 3.4), (1, 4.1, 1.3, 2.7, 1.6, 2.6, 6.0, 11.0), (2, 6.4, 5.5, 9.5, 2.6, 3.9, 11.0, 17.5)):
                s = s0 + rs.uniform(1.5, 3)
                while s < s1 - 1:
                    r, e, want = rs.uniform(r0, r1), rs.uniform(e0, e1), rs.uniform(h0, h1)
                    best = None
                    for k in range(12):                                               # step back until it may be high enough
                        d = sd * (C.half_all(s) + e + r + 0.55 * k)
                        t = top_of(s, d, r, want)
                        if t is not None and (best is None or t > best[1] + 0.8):
                            best = (d, t)
                        if t is not None and t >= want * 0.92:
                            break
                    if best and not (row and best[1] < (4.4 if row == 1 else 6.0)):
                        d, t = best
                        gy = C.ground(s, d) - C.y(s)
                        if t > gy + 0.35:
                            z = s - S.s
                            q = dict(slope=(2, 9), snow=1.1, edge=0.20, small=row == 0)
                            lean = (rs.uniform(-0.05, 0.02) * -sd * (row > 0), rs.uniform(-0.04, 0.04))
                            pointed = "point" if rs.uniform() < (0.3 if row else 0.2) else "step"
                            B.append(wedge(rs, -d, z, r, min(gy, C.ground(s, d - sd * r) - C.y(s)) - 2.2, t, pointed, 5, lean=lean, **q))
                            if row and t - gy > 2.6 and rs.uniform() < (0.55 if row == 1 else 0.25):
                                ice.append((B[-1], sd, z, r, t, C.ground(s, d - sd * r) - C.y(s)))
                            if row == 1 and t > 5:                                     # its broken neighbour, a step lower
                                B.append(wedge(rs, -d + sd * r * rs.uniform(-0.1, 0.35), z + rs.choice((-1, 1)) * r * rs.uniform(0.75, 1.0), r * rs.uniform(0.55, 0.75), gy - 4, t * rs.uniform(0.50, 0.78), "step", 5, **{**q, "small": False}))
                            free.append((round(s, 1), round(d, 1), round(r * 1.1, 1)))
                    s += step * rs.uniform(0.75, 1.25)
        far_end = lambda b: S.s + max(p[2] for _, Q in stone.solid(b.planes) for p in Q)       # the village begins at s 594: its houses and walls stand there
        B, ice = [b for b in B if far_end(b) < VILLAGE], [i for i in ice if far_end(i[0]) < VILLAGE]
        free[:] = [f for f in free if f[0] + f[2] / 1.1 < VILLAGE]
        chunks.append((S.s, B))
        zm = lambda b: float(np.mean([p[2] for _, Q in stone.solid(b.planes) for p in Q]))
        halves = [("a", [b for b in B if zm(b) < 0]), ("b", [b for b in B if zm(b) >= 0])]    # two halves, so only the near one is drawn in full
        mine = []
        for h, H in halves:
            rest = [b.at for b in B if b not in H]
            for e, fine in (("", True), ("_LOD1", False)):
                L = stone.build([b for b in H if fine or not b.small], g, 0.6, 70 + ci, fine=fine, snow_h=0.55, warm=0.40, solids=rest)
                r2 = np.random.RandomState(170 + ci + (h == "b") * 7)
                for b, sd, z, r, t, gy in ice:
                    if b not in H:
                        continue
                    top = [p for _, Q in stone.solid(b.planes) for p in Q]
                    hh = max(p[1] for p in top if p[0] * sd > np.mean([q[0] * sd for q in top]))
                    w = r * r2.uniform(0.9, 1.4)
                    N, F_ = np.asarray(b.N, float), np.asarray(b.D, float)
                    k = min((i for i in range(len(N)) if N[i][0] * sd > 0.12), key=lambda i: (F_[i] - N[i][1] * (hh - 2) - N[i][2] * z) / N[i][0] * sd)
                    if abs(N[k][2] / N[k][0]) > 0.75:                                  # (only on a face that looks at the run)
                        continue
                    L.append(("M_ToyShiny", seep(r2, b, sd, z + r2.uniform(-0.2, 0.2) * r, w, hh - 0.25, max(gy + 0.2, hh - r2.uniform(3.0, 6.0)), fine)))
                mine.append(dict(name=name + h + e, mesh=bent(S, parts(*L))))
                print(mine[-1]["name"], "blocks", len(H), [(a, len(m[3])) for a, m in mine[-1]["mesh"]], tris(mine[-1]["mesh"]), flush=True)
        save(out, name.replace("wall_", "walls-"), mine)
        nodes += mine
        asked(S, np.concatenate([points(n["mesh"]) for n in mine if "LOD1" not in n["name"]]), s0 - 6, s1 + 6)
    json.dump(dict(note="places of the rocks of the ravine: [s, d, radius]; no tree or loose rock of the code may stand there. trees: [s, d, foot over the line, scale, turn]", free=free, trees=plant(chunks)), open(os.path.join(out, "ravine.json"), "w"), separators=(",", ":"))
    print("rocks", len(free))
