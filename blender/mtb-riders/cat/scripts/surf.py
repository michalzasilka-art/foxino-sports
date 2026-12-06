# surf.py: rider-on-bike contact measures on the SKINNED MESH SURFACE (linear blend skinning, as three.js draws it).
# Used by the solver (s09_anim.py) and by the report (s19_surface.py), for the cat and for hare the same way.
# Everything is measured in the bike's metric frame: mtb_bike's world matrix without its scale (glTF axes: +Y up,
# -Z forward, -X = rider's left), in metres.
#   seat   : the shorts (Hips / UpLeg skin) over the saddle top: min(height above the saddle top) -> + gap, - sink
#   hand   : palm centre (centroid of the hand + finger skin) to the grip axis (PCA line of the grip rubber)
#   foot   : the shoe (Foot / ToeBase skin) over the pedal top: min(height above the pedal top) -> + gap, - sink
#   inside : bike vertices inside the body and body vertices inside the bike (ray parity), deepest per part pair
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

P = 'mixamorig:'
PARTS = ('frame', 'fork_bars', 'wheel_front', 'wheel_rear', 'crank', 'pedal_L', 'pedal_R')


def part_meshes(g):
    """bike part -> (verts in the part node's local space (np Nx3), tris (Mx3))."""
    out = {}
    for p in PARTS:
        pi = g.node(p)
        for i, n in enumerate(g.j['nodes']):
            if n.get('mesh') is None: continue
            if not (i == pi or g.parent.get(i) == pi): continue
            pr = g.j['meshes'][n['mesh']]['primitives'][0]
            q = g.acc(pr['attributes']['POSITION'])
            v = q if i == pi else np.array(n.get('translation', [0, 0, 0])) + np.array(n.get('scale', [1, 1, 1])) * q
            out[p] = (np.asarray(v, dtype=float), g.acc(pr['indices']).astype(int).reshape(-1, 3))
    return out


def mnp(M): return np.array(M, dtype=float)


def xf(M, V): return V @ M[:3, :3].T + M[:3, 3]


def odd_inside(tree, p, dirs=((0.0013, 1.0, 0.0007), (0.001, -1.0, 0.002), (1.0, 0.002, 0.001))):
    odd = 0
    for d in dirs:
        d = Vector(d).normalized(); o = Vector(p); n = 0
        for _ in range(24):
            h = tree.ray_cast(o, d, 3.0)
            if h[0] is None: break
            n += 1; o = h[0] + d * 1e-5
        odd += n % 2
    return odd >= 2


class Body:
    """skinned body: rest positions (scene space), 4 joints / weights per vertex, triangles, joint order, world rest."""
    def __init__(self, pos, joints, weights, idx, order, world_rest=None, ibm=None):
        self.p = np.c_[np.asarray(pos, float), np.ones(len(pos))]; self.j = np.asarray(joints, int); self.w = np.asarray(weights, float)
        self.w = self.w / np.maximum(self.w.sum(axis=1, keepdims=True), 1e-9)
        self.tris = [tuple(t) for t in np.asarray(idx, int).reshape(-1, 3)]; self.order = order
        self.ibm = ibm if ibm is not None else {k: mnp(Matrix(world_rest[k]).inverted()) for k in order}
        dom = self.j[np.arange(len(self.j)), np.argmax(self.w, axis=1)]
        nm = [order[d] for d in dom]
        self.cls = np.array(['hand' if 'Hand' in n else 'foot' if ('Foot' in n or 'Toe' in n) else 'seat' if n in ('Hips', 'LeftUpLeg', 'RightUpLeg') else 'other' for n in nm])
        self.side = np.array(['L' if n.startswith('Left') else 'R' if n.startswith('Right') else '' for n in nm])
        self.dom = np.array(nm)

    def skin(self, Wj):
        """Wj: joint name -> world 4x4 (mathutils or np). Returns world verts Nx3."""
        acc = np.zeros((len(self.p), 3))
        for c in range(4):
            jj = self.j[:, c]; ww = self.w[:, c]
            for jid in np.unique(jj[ww > 0]):
                m = (jj == jid) & (ww > 0); k = self.order[jid]
                M = mnp(Wj[k]) @ self.ibm[k]
                acc[m] += ww[m, None] * (self.p[m] @ M.T)[:, :3]
        return acc


class Bike:
    def __init__(self, g, pts):
        self.parts = part_meshes(g); self.pts = pts; self._bvh = {}
        fv = self.parts['frame'][0]
        self.crank_z = pts['crankAxle'][2]

    def frame_of(self, W):
        B = W['mtb_bike']; s = B.to_scale().x
        Bn = Matrix.Translation(B.translation) @ B.to_quaternion().to_matrix().to_4x4()
        return Bn, mnp(Bn.inverted()), s

    def part(self, W, p, Bi):
        """part verts / tris / bvh in the bike metric frame (cached while the part's pose relative to the bike is unchanged)."""
        M = Bi @ mnp(W[p]); key = (p, tuple(np.round(M, 6).ravel()))
        if key not in self._bvh:
            if len(self._bvh) > 64: self._bvh.clear()
            v, t = self.parts[p]; V = xf(M, v)
            self._bvh[key] = (V, t, BVHTree.FromPolygons([Vector(x) for x in V], [tuple(x) for x in t]), M)
        return self._bvh[key]


class Meter:
    def __init__(self, body, bike, grips_world_rest=None):
        self.b = body; self.k = bike

    def setup_frame(self, W):
        """per bike scale: saddle box, grip axes, pedal boxes (bike metric frame / part local)."""
        Bn, Bi, s = self.k.frame_of(W)
        V, T, tree, _ = self.k.part(W, 'frame', Bi)
        cz = self.k.crank_z * s
        behind = V[:, 2] > cz - 0.02 * s; top = V[behind, 1].max(); sad = V[behind & (V[:, 1] > top - 0.06 * s)]
        self.sbox = (sad[:, 0].min(), sad[:, 0].max(), sad[:, 2].min(), sad[:, 2].max(), top)
        # grip axes: fork_bars verts within 3.5 cm (unscaled) of each grip point -> PCA line
        Vf, _, _, Mf = self.k.part(W, 'fork_bars', Bi)
        self.grip = {}
        for side, key in (('L', 'gripL'), ('R', 'gripR')):
            gp = np.array(self.k.pts[key]) * s * np.array([1, 1, 1])
            gp = xf(Bi @ mnp(W['mtb_bike']), np.array([self.k.pts[key]]))[0]
            nb = Vf[np.linalg.norm(Vf - gp, axis=1) < 0.035 * s]
            c = nb.mean(axis=0); u, sv, vt = np.linalg.svd(nb - c); ax = vt[0] / np.linalg.norm(vt[0])
            r = np.median(np.linalg.norm(np.cross(nb - c, ax), axis=1))
            self.grip[side] = (c, ax, r, gp)
        self.s = s

    def measure(self, Vw, W, want=('seat', 'hand', 'foot', 'inside'), tree_body=None):
        Bn, Bi, s = self.k.frame_of(W)
        V = xf(Bi, Vw); out = {}
        b = self.b
        if 'seat' in want:
            V_, T_, tree, _ = self.k.part(W, 'frame', Bi)
            x0, x1, z0, z1, top = self.sbox
            m = (b.cls == 'seat') & (V[:, 0] > x0) & (V[:, 0] < x1) & (V[:, 2] > z0) & (V[:, 2] < z1) & (V[:, 1] < top + 0.06)
            best = None; bi = -1
            for i in np.where(m)[0]:
                h = tree.ray_cast(Vector((V[i, 0], top + 0.05, V[i, 2])), Vector((0, -1, 0)), 0.12)
                if h[0] is None: continue
                d = V[i, 1] - h[0].y
                if d < -0.03: continue   # below the saddle's top skin: beside it (counted by 'inside')
                if best is None or d < best: best, bi = d, i
            out['seat'] = best; out['seat_v'] = int(bi)
        if 'hand' in want:
            for side in 'LR':
                m = (b.cls == 'hand') & (b.side == side)
                pc = V[m].mean(axis=0); c, ax, r, gp = self.grip[side]
                d = pc - c; perp = d - ax * d.dot(ax)
                out['hand' + side] = float(np.linalg.norm(perp)); out['hand_along' + side] = float(d.dot(ax))
                out['palm' + side] = pc; out['grip_r'] = r
        if 'foot' in want:
            for side, p in (('L', 'pedal_L'), ('R', 'pedal_R')):
                Vp, Tp, tp, Mp = self.k.part(W, p, Bi)
                lv = self.k.parts[p][0]
                Mi = np.linalg.inv(Mp); Lf = xf(Mi, V)          # body in the pedal's local frame (bike-scaled units)
                x0, x1 = lv[:, 0].min(), lv[:, 0].max(); z0, z1 = lv[:, 2].min(), lv[:, 2].max(); ptop = lv[:, 1].max()
                m = (b.cls == 'foot') & (b.side == side) & (Lf[:, 0] > x0) & (Lf[:, 0] < x1) & (Lf[:, 2] > z0) & (Lf[:, 2] < z1) & (Lf[:, 1] > lv[:, 1].min() - 0.02)
                out['foot' + side] = float((Lf[m, 1].min() - ptop) * s) if m.any() else None
        if 'inside' in want:
            tb = tree_body or BVHTree.FromPolygons([Vector(x) for x in V], b.tris)
            ins = {}
            for p in PARTS:
                Vp, Tp, tp, Mp = self.k.part(W, p, Bi)
                lo = V.min(axis=0) - 0.01; hi = V.max(axis=0) + 0.01
                # bike vertices inside the body
                cand = np.where(np.all((Vp > lo) & (Vp < hi), axis=1))[0]
                for i in cand:
                    loc, nor, fi, dist = tb.find_nearest(Vector(Vp[i]), 0.08)
                    if loc is None or dist <= 0.002 or (Vector(Vp[i]) - loc).dot(nor) >= 0: continue
                    if not odd_inside(tb, Vp[i]): continue
                    bp = b.dom[b.tris[fi][0]]; k = (p, 'bike_in_body', bp)
                    ins[k] = max(ins.get(k, 0), dist)
                # body vertices inside the bike part
                plo = Vp.min(axis=0) - 0.005; phi = Vp.max(axis=0) + 0.005
                cand = np.where(np.all((V > plo) & (V < phi), axis=1))[0]
                for i in cand:
                    loc, nor, fi, dist = tp.find_nearest(Vector(V[i]), 0.08)
                    if loc is None or dist <= 0.002 or (Vector(V[i]) - loc).dot(nor) >= 0: continue
                    if not odd_inside(tp, V[i]): continue
                    k = (p, 'body_in_bike', b.dom[i])
                    ins[k] = max(ins.get(k, 0), dist)
            out['inside'] = ins
        return out

    def deepest(self, Vw, W, parts=('frame',), skip=('Hand', 'Foot', 'Toe'), thr=0.004, only=None):
        """deepest body / bike overlap of the given parts, body bones in skip ignored: (depth, body move that clears it
        (bike metric frame, unit), body bone, part, part origin) or None. A bike vertex inside the body moves the body by p - nearest;
        a body vertex inside the bike by nearest - v."""
        Bn, Bi, s = self.k.frame_of(W); V = xf(Bi, Vw); b = self.b
        tb = BVHTree.FromPolygons([Vector(x) for x in V], b.tris); best = None
        okv = np.array([(not any(k in n for k in skip)) if only is None else any(n.startswith(k) for k in only) for n in b.dom])
        for p in parts:
            Vp, Tp, tp, Mp = self.k.part(W, p, Bi)
            lo = V[okv].min(axis=0) - 0.01; hi = V[okv].max(axis=0) + 0.01
            for i in np.where(np.all((Vp > lo) & (Vp < hi), axis=1))[0]:
                loc, nor, fi, dist = tb.find_nearest(Vector(Vp[i]), 0.08)
                if loc is None or dist <= thr or (best and dist <= best[0]) or (Vector(Vp[i]) - loc).dot(nor) >= 0: continue
                bp = b.dom[b.tris[fi][0]]
                if (any(k in bp for k in skip) if only is None else not any(bp.startswith(k) for k in only)) or not odd_inside(tb, Vp[i]): continue
                best = (dist, np.array(Vp[i] - loc) / dist, str(bp), p, Mp[:3, 3].copy())
            plo = Vp.min(axis=0) - 0.005; phi = Vp.max(axis=0) + 0.005
            for i in np.where(okv & np.all((V > plo) & (V < phi), axis=1))[0]:
                loc, nor, fi, dist = tp.find_nearest(Vector(V[i]), 0.08)
                if loc is None or dist <= thr or (best and dist <= best[0]) or (Vector(V[i]) - loc).dot(nor) >= 0: continue
                if not odd_inside(tp, V[i]): continue
                best = (dist, np.array(loc - Vector(V[i])) / dist, str(b.dom[i]), p, Mp[:3, 3].copy())
        return best


LIMIT = {'wrap': None, 'grip': 0.005, 'sole': 0.005, 'saddle': 0.010, 'other': 0.010}


def classify(k):
    """which limit applies to an inside pair: the grip inside the fist = wrap (expected, no limit); hand skin inside the
    grip rubber 5 mm; sole / pedal 5 mm; shorts / thighs and the frame (saddle, top tube) 10 mm (the seat sink itself, 8 mm, is the
    'seat' measure); anything else 10 mm."""
    p, how, bp = k
    if p == 'fork_bars' and 'Hand' in bp: return 'wrap' if how == 'bike_in_body' else 'grip'
    if p.startswith('pedal') and ('Foot' in bp or 'Toe' in bp): return 'sole'
    if p == 'frame' and bp in ('Hips', 'LeftUpLeg', 'RightUpLeg'): return 'saddle'
    return 'other'
