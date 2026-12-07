# p3m.py: the pass-3 "body in bike" measure (BRIEF-P3), shared by qa_p3.py (the check) and fit.py (the fit), so the fit aims at
# exactly the number the check reports. Bike parts in their own node's local space (surf.BikeGeo), the body as skinned world vertices.
#   body -> part : body vertices inside a part (nearest-face normal, confirmed by ray parity), depth = distance to that face (m).
#   part -> body : part vertices inside the closed body (the same test on the body's BVH).
# Not counted (the brief's list):
#   grip  a hand / wrist (main bone Hand, a finger, ForeArm) and the bar end (bar vertices within 6-7 cm of the grip centre) while that
#         hand holds that grip;
#   sole  a foot / toe and its own pedal up to 3 mm;
#   seat  on a seated frame, hips / thigh / Spine skin and the saddle's TOP surface (a face, or a vertex, whose normal is more up than
#         sideways: bike-local y > 0.7) up to 8 mm.
# Everything else counts with its full depth (the saddle's sides and nose in the thighs, the top tube in the crotch, a shin on the
# down tube, a foot on the crank arm or the other pedal, the head in the bars ...).
import numpy as np
from mathutils import Vector
import surf
from surf import tf

UP_TOP = 0.7


def vnormals(V, T):
    fn = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    N = np.zeros_like(V)
    for k in range(3): np.add.at(N, T[:, k], fn)
    return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)


class Extra:
    """per bike: vertex normals, the bar-end vertices of each grip, the saddle's top vertices; per body: bone masks."""

    def __init__(self, G, B):
        self.VN = {p: vnormals(G.local[p], G.tris[p]) for p in surf.PARTS}
        fl = G.local['fork_bars']
        self.grip_v = {k: np.linalg.norm(fl - G.grip[k][0], axis=1) < 0.06 for k in 'LR'}
        fv = G.local['frame']
        self.sad_v = (fv[:, 0] > G.saddle_lo[0] - 0.005) & (fv[:, 0] < G.saddle_hi[0] + 0.005) & (fv[:, 2] > G.saddle_lo[2] - 0.005) & \
                     (fv[:, 2] < G.saddle_hi[2] + 0.005) & (fv[:, 1] > G.saddle_lo[1] - 0.005)
        self.sad_top_v = self.sad_v & (self.VN['frame'][:, 1] > UP_TOP)
        self.handarm = {s: B.r_hand[s] | np.array([t == s + 'ForeArm' for t in B.top]) for s in ('Left', 'Right')}
        self.side = np.array([('Left' if t.startswith('Left') else ('Right' if t.startswith('Right') else '')) for t in B.top])


def side_of(bone):
    return 'Left' if bone.startswith('Left') else ('Right' if bone.startswith('Right') else None)


def bib(B, G, X, Wv, PW, S, seated, hold, pedal_of, tree=None, parts=surf.PARTS, mask=None):
    """-> {'v': deepest counted depth (m), 'part', 'bone', 'dir' ('body_in' / 'bike_in'), 'at', 'parts': {part: (mm, bone, dir)}}
    hold: {'Left': (holding?, grip key 'L'/'R'), 'Right': ...}; pedal_of: {'Left': 'pedal_L', ...}; mask: body vertices to look at
    (None = all; the part -> body direction always uses the whole closed body)"""
    best = {'v': 0.0, 'parts': {}, 'seat_sink': 0.0}

    def put(kind, part, d, bone, where):
        if d > best['v']: best.update(v=d, part=part, bone=bone, dir=kind, at=where)
        e = best['parts'].get(part)
        if e is None or d * 1000 > e[0]: best['parts'][part] = (round(d * 1000, 1), bone, kind)

    def cur(part):
        e = best['parts'].get(part); return 0.0 if e is None else e[0] / 1000

    # --- body -> part
    for part in parts:
        Mi = np.linalg.inv(PW[part]); L = tf(Mi, Wv)
        m = np.all((L > G.lo[part] - 0.01) & (L < G.hi[part] + 0.01), axis=1)
        if mask is not None: m &= mask
        tr = G.bvh[part]
        for i in np.where(m)[0]:
            p = Vector(L[i])
            loc, nor, idx, dist = tr.find_nearest(p, 0.1)
            if loc is None or dist <= 0.0015 or (p - loc).dot(nor) >= 0: continue
            d = dist * S
            if part == 'frame' and seated and B.r_seat[i] and nor.y > UP_TOP and \
                    np.all(L[i] > G.saddle_lo - 0.01) and np.all(L[i] < G.saddle_hi + 0.01):     # shorts into the saddle top
                if d > best['seat_sink'] and G.inside(part, L[i]): best['seat_sink'] = d
                if d <= 0.008: continue
            if d <= cur(part): continue
            bone = B.top[i]; side = side_of(bone)
            if part == 'fork_bars' and side and X.handarm[side][i] and hold[side][0] and \
                    min(np.linalg.norm(L[i] - G.grip[k][0]) for k in 'LR') < 0.07:
                continue
            if part.startswith('pedal') and side and B.r_foot[side][i] and pedal_of[side] == part and d <= 0.003:
                continue
            if not G.inside(part, L[i]): continue
            put('body_in', part, d, bone, [round(x, 3) for x in L[i]])
    # --- part -> body
    if tree is None: tree = surf.body_tree(B, Wv)
    lo = Wv.min(0) - 0.01; hi = Wv.max(0) + 0.01
    for part in parts:
        Pw = tf(PW[part], G.local[part])
        m = np.all((Pw > lo) & (Pw < hi), axis=1)
        for i in np.where(m)[0]:
            p = Vector(Pw[i])
            loc, nor, idx, dist = tree.find_nearest(p, 0.08)
            if loc is None or dist <= 0.002 or (p - loc).dot(nor) >= 0: continue
            vi = B.tris[idx][0]
            if mask is not None and not mask[vi]: continue
            bone = B.top[vi]; side = side_of(bone)
            if part == 'frame' and seated and X.sad_top_v[i] and bone in ('Hips', 'LeftUpLeg', 'RightUpLeg', 'Spine'):
                if dist > best['seat_sink'] and surf._parity(tree, Pw[i]): best['seat_sink'] = dist
                if dist <= 0.008: continue
            if dist <= cur(part): continue
            if part == 'fork_bars' and side and hold[side][0] and X.grip_v[hold[side][1]][i] and \
                    (bone.startswith(side + 'Hand') or bone.startswith(side + 'ForeArm')):
                continue
            if part.startswith('pedal') and side and pedal_of[side] == part and ('Foot' in bone or 'Toe' in bone) and dist <= 0.003:
                continue
            if not surf._parity(tree, Pw[i]): continue
            put('bike_in', part, dist, bone, [round(x, 3) for x in G.local[part][i]])
    return best
