# surf.py: contact numbers on the SKINNED MESH SURFACE (not the joints) for the MTB ride files, shared by fit.py and surf_qa.py.
# Everything is in ride_root space (metres of the file); bike-part geometry is kept in its own node's local space and a body point
# is taken into that space with the node's world matrix, so a depth in local units x the bike scale is a depth in metres.
#   seat   : the body (Hips / thigh / Spine skin) over the saddle footprint, height above the saddle's top surface straight under it
#            (ray down the bike's up axis): min > 0 is the gap, -min is the sink (counted down to 6 cm under the top surface).
#   clash  : body vertices inside a bike part (nearest-surface normal, confirmed by ray parity), per part, minus the expected wraps:
#            bars in a hand / wrist (grip), pedals under a foot (sole, scored on its own), saddle in hips / thighs (seat).
#   palm   : centre of the hand skin (every vertex whose main bone is the hand or a finger) to the grip axis (the bar-end line,
#            principal axis of the bar vertices within 4 cm of the grip centre); also how far along the axis from the grip centre.
#   sole   : foot / toe skin over the pedal's top face (pedal-local), lowest point above (+) / below (-) the pedal top plane.
#   head   : head / neck / chest skin to the bars: least distance, negative = inside.
import math
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

P = 'mixamorig:'
PARTS = ('frame', 'fork_bars', 'wheel_front', 'wheel_rear', 'crank', 'pedal_L', 'pedal_R')
AXIS = np.array([0, 0.941, 0.337]) / np.linalg.norm([0, 0.941, 0.337])   # steering axis, fork_bars-local
SEAT_AX = np.array([0, 0.912, 0.41]) / np.linalg.norm([0, 0.912, 0.41])   # seat tube axis (up and back), bike-local


def saddle_sel(V):
    """frame vertices (bike-local = frame-local) that make the saddle and the top of the seat post: everything over the seat tube
    above y 0.10 (the seat tube's top ring is at y 0.07-0.095, the saddle at 0.132-0.161)"""
    return (V[:, 1] > 0.10) & (np.abs(V[:, 0]) < 0.07) & (V[:, 2] > 0.06) & (V[:, 2] < 0.26)


def np4(m):
    return np.array([list(r) for r in m], dtype=np.float64)


def mat_cm(a):   # 16 column-major -> numpy 4x4
    return np.array(a, dtype=np.float64).reshape(4, 4).T


def trs_np(n):
    from rd_lib import trs_matrix
    return np4(trs_matrix(n.get('translation', [0, 0, 0]), n.get('rotation', [0, 0, 0, 1]), n.get('scale', [1, 1, 1])))


def tf(M, pts):
    return pts @ M[:3, :3].T + M[:3, 3]


class BikeGeo:
    """bike parts of a decoded ride file, each in its own node's local space; bar_drop lowers the bars as build_glb.mjs does."""

    def __init__(self, g, pts, bar_drop=0.0, saddle_drop=0.0, geo_done=False):
        # geo_done: the file's own bars / saddle already sit lower (a built rider file): only the measured points move
        self.g = g; J = g.j['nodes']
        self.local = {}; self.tris = {}; self.bvh = {}; self.lo = {}; self.hi = {}
        for name in PARTS:
            i = g.node(name); n = J[i]
            mn = [i] if n.get('mesh') is not None else [c for c in n.get('children', []) if J[c].get('mesh') is not None and g.names[c] not in PARTS]
            V = []; T = []
            for c in mn:
                M = np.eye(4) if c == i else trs_np(J[c])
                for pr in g.j['meshes'][J[c]['mesh']]['primitives']:
                    pos = tf(M, g.acc(pr['attributes']['POSITION']))
                    idx = g.acc(pr['indices'])[:, 0].astype(np.int64).reshape(-1, 3) if 'indices' in pr else np.arange(len(pos)).reshape(-1, 3)
                    T.append(idx + sum(len(v) for v in V)); V.append(pos)
            V = np.concatenate(V); T = np.concatenate(T)
            if name == 'fork_bars' and bar_drop and not geo_done:
                h = V @ AXIS; V[h > 0.15] -= AXIS * bar_drop
            if name == 'frame' and saddle_drop and not geo_done:       # the frame node has no TRS: frame-local = bike-local
                V[saddle_sel(V)] -= SEAT_AX * saddle_drop
            self.local[name] = V; self.tris[name] = T
            self.bvh[name] = BVHTree.FromPolygons([Vector(v) for v in V], [tuple(int(x) for x in t) for t in T])
            self.lo[name] = V.min(0); self.hi[name] = V.max(0)
        # rest matrices (bike-local <- node-local) of the parts
        self.rest = {}
        for name in PARTS:
            M = np.eye(4); i = g.node(name)
            while g.names[i] != 'mtb_bike':
                M = trs_np(J[i]) @ M; i = g.parent[i]
            self.rest[name] = M
        Pp = pts['points']
        # saddle: frame triangles in the saddle box, in bike-local (frame node's rest applied)
        s = np.array(Pp['saddleTop']) - SEAT_AX * saddle_drop; self.s_top = s
        fv = tf(self.rest['frame'], self.local['frame']); ft = self.tris['frame']
        inb = (np.abs(fv[:, 0] - s[0]) < 0.07) & (np.abs(fv[:, 2] - s[2]) < 0.14) & (fv[:, 1] > s[1] - 0.06)
        st = ft[inb[ft].all(1)]
        self.saddle_bvh = BVHTree.FromPolygons([Vector(v) for v in fv], [tuple(int(x) for x in t) for t in st])
        sv = fv[np.unique(st)]
        self.saddle_lo = sv.min(0); self.saddle_hi = sv.max(0)
        # grips: centre (hare's measured point, lowered with the bars) and axis, fork_bars-local
        fbi = np.linalg.inv(self.rest['fork_bars']); self.grip = {}
        for k in ('L', 'R'):
            c = tf(fbi, np.array(Pp['grip' + k])[None])[0]
            if bar_drop: c = c - AXIS * bar_drop
            V = self.local['fork_bars']; near = V[np.linalg.norm(V - c, axis=1) < 0.04]
            ax = np.linalg.svd(near - near.mean(0))[2][0]
            if ax[0] * c[0] < 0: ax = -ax          # pointing outward
            self.grip[k] = (c, ax / np.linalg.norm(ax))
        # pedal top face, pedal-local
        self.pedal = {}
        for k in ('pedal_L', 'pedal_R'):
            q = Pp[k]; c = np.array([q['meshCentre'][0], q['top'], q['meshCentre'][2]])
            cl = tf(np.linalg.inv(self.rest[k]), c[None])[0]
            self.pedal[k] = (cl, np.array(q['size']) * 0.5)

    # ---------------- per frame
    def inside(self, part, p):
        """ray parity in 3 directions (part-local point)"""
        odd = 0; tree = self.bvh[part]
        for d in ((0.0013, 0.0007, 1), (0.001, 0.002, -1), (1, 0.002, 0.001)):
            d = Vector(d).normalized(); o2 = Vector(p); hits = 0
            for _ in range(24):
                h = tree.ray_cast(o2, d, 3.0)
                if h[0] is None: break
                hits += 1; o2 = h[0] + d * 1e-5
            odd += hits % 2
        return odd >= 2


class Body:
    """a skinned body: rest vertices, 4 joints / weights, inverse bind matrices, main bone per vertex, regions."""

    def __init__(self, V, Jn, Wt, tris, joints, ibm):
        self.Vh = np.c_[V, np.ones(len(V))]; self.Jn = Jn.astype(np.int64); self.Wt = Wt / Wt.sum(1, keepdims=True)
        self.tris = tris; self.joints = joints; self.ibm = ibm
        top = [joints[j].replace(P, '') for j in self.Jn[np.arange(len(V)), np.argmax(self.Wt, 1)]]
        self.top = np.array(top)
        def has(*keys): return np.array([any(t.startswith(k) for k in keys) for t in top])
        self.r_hand = {s: has(s + 'Hand') for s in ('Left', 'Right')}           # Hand + HandThumb / Index / ... fingers
        self.r_foot = {s: has(s + 'Foot', s + 'ToeBase', s + 'Toe_End') for s in ('Left', 'Right')}
        self.r_seat = has('Hips', 'LeftUpLeg', 'RightUpLeg', 'Spine')
        self.r_head = has('Head', 'Neck', 'Spine1', 'Spine2', 'HeadTop')
        self.r_wrist = has('LeftHand', 'RightHand', 'LeftForeArm', 'RightForeArm')
        self.r_legs = has('LeftUpLeg', 'RightUpLeg', 'LeftLeg', 'RightLeg', 'LeftFoot', 'RightFoot', 'LeftToe', 'RightToe', 'Hips')

    @staticmethod
    def from_gltf(g):
        ni = [i for i, n in enumerate(g.j['nodes']) if n.get('skin') is not None][0]
        n = g.j['nodes'][ni]; pr = g.j['meshes'][n['mesh']]['primitives'][0]; a = pr['attributes']
        sk = g.j['skins'][n['skin']]; joints = [g.names[j] for j in sk['joints']]
        ibm = np.array([mat_cm(r) for r in g.acc(sk['inverseBindMatrices'])])
        V = g.acc(a['POSITION']); Jn = g.acc(a['JOINTS_0']); Wt = g.acc(a['WEIGHTS_0'])
        tris = g.acc(pr['indices'])[:, 0].astype(np.int64).reshape(-1, 3)
        return Body(V, Jn, Wt, tris, joints, ibm)

    @staticmethod
    def from_data(d, rig):
        import json, os
        meta = json.load(open(os.path.join(d, 'mesh.json')))
        nv = meta['verts']
        V = np.fromfile(os.path.join(d, 'mesh_pos.bin'), '<f4').reshape(nv, 3).astype(np.float64)
        Jn = np.fromfile(os.path.join(d, 'mesh_jnt.bin'), '<u2').reshape(nv, 4)
        Wt = np.fromfile(os.path.join(d, 'mesh_wgt.bin'), '<f4').reshape(nv, 4).astype(np.float64)
        tris = np.fromfile(os.path.join(d, 'mesh_idx.bin'), '<u4').astype(np.int64).reshape(-1, 3)
        joints = rig['order']; ibm = np.array([mat_cm(rig['joints'][n]['ibm']) for n in joints])
        return Body(V, Jn, Wt, tris, joints, ibm)

    def skin(self, JW, mask=None):
        """JW: {joint name: 4x4 (mathutils or numpy) world}. -> world vertices (all, or the masked ones)"""
        SK = np.array([(JW[n] if isinstance(JW[n], np.ndarray) else np4(JW[n])) @ self.ibm[k] for k, n in enumerate(self.joints)])
        Vh, Jn, Wt = (self.Vh, self.Jn, self.Wt) if mask is None else (self.Vh[mask], self.Jn[mask], self.Wt[mask])
        out = np.zeros((len(Vh), 3))
        for i in range(4):
            out += Wt[:, i:i + 1] * np.einsum('nij,nj->ni', SK[Jn[:, i]][:, :3, :], Vh)
        return out


def seat_metric(B, G, Wv, bikeW, S):
    """Wv: world verts of the seat region. -> (min clearance m, n verts over the saddle). A vertex under the saddle's top surface counts
    only when it is inside the saddle (the first face straight under it is the saddle's underside, facing down); one that has gone
    under the saddle (a thigh under the nose, the inside of a leg in a sideways trick) is the frame clash's business, not the seat's."""
    L = tf(np.linalg.inv(bikeW), Wv)                       # bike-local (scaled units)
    lo, hi = G.saddle_lo, G.saddle_hi
    m = (L[:, 0] > lo[0]) & (L[:, 0] < hi[0]) & (L[:, 2] > lo[2]) & (L[:, 2] < hi[2]) & (L[:, 1] > lo[1] - 0.02)
    best = None; n = 0; down = Vector((0, -1, 0))
    for p in L[m]:
        h = G.saddle_bvh.ray_cast(Vector((p[0], hi[1] + 0.3, p[2])), down, 1.0)
        if h[0] is None: continue
        c = p[1] - h[0].y
        if c < 0:
            h2 = G.saddle_bvh.ray_cast(Vector(p), down, 0.2)
            if h2[0] is None or h2[1].y >= 0: continue      # not inside the saddle
        n += 1; best = c if best is None else min(best, c)
    return (None if best is None else best * S), n


def part_depth(G, part, Wv, partW, S, conf=True):
    """deepest body vertex inside a bike part (m, 0 if none) and the index (into Wv) of it"""
    L = tf(np.linalg.inv(partW), Wv)
    m = np.all((L > G.lo[part] - 0.01) & (L < G.hi[part] + 0.01), axis=1)
    best = 0.0; bi = -1; tree = G.bvh[part]
    for i in np.where(m)[0]:
        loc, nor, idx, dist = tree.find_nearest(Vector(L[i]), 0.1)
        if loc is None or dist <= 0.0015 or (Vector(L[i]) - loc).dot(nor) >= 0: continue
        if dist * S <= best: continue
        if conf and not G.inside(part, L[i]): continue
        best = dist * S; bi = i
    return best, bi


def palm_metric(G, Wv, forkW, k):
    """hand-skin centre to grip k's axis: (distance m, along-axis offset m)"""
    c = Wv.mean(0)
    gc, ax = G.grip[k]
    gw = tf(forkW, gc[None])[0]; aw = forkW[:3, :3] @ ax; S = np.linalg.norm(aw); aw = aw / S
    d = c - gw; along = d @ aw
    return float(np.linalg.norm(d - aw * along)), float(along)


def sole_metric(G, Wv, pedW, k, S):
    """lowest foot point over the pedal top (pedal-local footprint): (height m above the top plane, n verts) or (None, 0)"""
    L = tf(np.linalg.inv(pedW), Wv); c, hs = G.pedal[k]
    m = (np.abs(L[:, 0] - c[0]) < hs[0]) & (np.abs(L[:, 2] - c[2]) < hs[2])
    if not m.any(): return None, 0
    return float((L[m, 1] - c[1]).min() * S), int(m.sum())


def head_metric(G, Wv, forkW, S):
    L = tf(np.linalg.inv(forkW), Wv)
    m = np.all((L > G.lo['fork_bars'] - 0.06) & (L < G.hi['fork_bars'] + 0.06), axis=1)
    best = 0.1; tree = G.bvh['fork_bars']
    for p in L[m]:
        loc, nor, idx, dist = tree.find_nearest(Vector(p), 0.1)
        if loc is None: continue
        sgn = 1 if (Vector(p) - loc).dot(nor) >= 0 or dist <= 0.0015 else -1
        if sgn < 0 and -dist * S < best and not G.inside('fork_bars', p): sgn = 1
        best = min(best, sgn * dist * S)
    return best


def body_tree(B, Wv):
    """BVH of the whole skinned body (Wv: every world vertex); the triangle order is B.tris'"""
    if not hasattr(B, '_polys'): B._polys = [tuple(int(x) for x in t) for t in B.tris]
    return BVHTree.FromPolygons(Wv.tolist(), B._polys)


def _parity(tree, p):
    odd = 0
    for d in ((0.0013, 0.0007, 1), (0.001, 0.002, -1), (1, 0.002, 0.001)):
        d = Vector(d).normalized(); o2 = Vector(p); hits = 0
        for _ in range(24):
            h = tree.ray_cast(o2, d, 3.0)
            if h[0] is None: break
            hits += 1; o2 = h[0] + d * 1e-5
        odd += hits % 2
    return odd >= 2


def bike_in_body(B, tree, Pw, mask, lo=None, hi=None):
    """deepest of the world points Pw inside the (closed, whole) body whose nearest skin belongs to the region mask (as qa_ride.py:
    nearest-face normal, then ray parity): (m, index)"""
    best = 0.0; bi = -1
    for i, p in enumerate(Pw):
        if lo is not None and (np.any(p < lo) or np.any(p > hi)): continue
        loc, nor, idx, dist = tree.find_nearest(Vector(p), 0.08)
        if loc is None or dist <= 0.002 or dist <= best or (Vector(p) - loc).dot(nor) >= 0: continue
        if not mask[B.tris[idx][0]]: continue
        if not _parity(tree, p): continue
        best = dist; bi = i
    return best, bi
