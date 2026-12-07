# rlib.py: shared pieces for Rico (raccoon) pass 3: hare's clips sampled per frame, the bike (with the lowered saddle / bars),
# the raccoon's FK + linear blend skinning in Armature space, and the surface measures (from panda/surf.py, same definitions).
import sys, json, math, os
import numpy as np
WT = r'C:/Users/micha/Pictures/Claude Folder/Blender Lanes/work/b-wt3/blender'
sys.path.insert(0, WT + '/mtb-ready')
from rd_lib import Gltf, world, trs_matrix
from mathutils import Matrix, Vector, Quaternion
from mathutils.bvhtree import BVHTree

P = 'mixamorig:'
PARTS = ('frame', 'fork_bars', 'wheel_front', 'wheel_rear', 'crank', 'pedal_L', 'pedal_R')
def unit(*v): v = np.array(v, float); return v / np.linalg.norm(v)
STEER = unit(0, 0.941, 0.337)        # steering axis, fork_bars-local (up)
SEAT_AX = unit(0, 0.912, 0.41)       # seat tube axis, bike-local (up and back)
BB = np.array([0, -0.11765884, 0.06753438])
ANIM = ['Hips', 'LeftUpLeg', 'LeftLeg', 'LeftFoot', 'RightUpLeg', 'RightLeg', 'RightFoot', 'Spine', 'Spine1', 'Spine2',
        'LeftArm', 'LeftForeArm', 'LeftHand', 'Neck', 'Head', 'RightArm', 'RightForeArm', 'RightHand']
GROUPS = {'arms': ['LeftArm', 'LeftForeArm', 'LeftHand', 'RightArm', 'RightForeArm', 'RightHand'],
          'legs': ['LeftUpLeg', 'LeftLeg', 'LeftFoot', 'RightUpLeg', 'RightLeg', 'RightFoot'],
          'spine': ['Spine', 'Spine1', 'Spine2', 'Neck', 'Head']}
LOOP = {'stand', 'pedal', 'tuck', 'pump', 'air', 'idle_start', 'ready'}
STANDING = {'ready', 'pump', 'tuck'}


def np4(m): return np.array([list(r) for r in m], dtype=np.float64)
def tf(M, pts): return pts @ M[:3, :3].T + M[:3, 3]
def trs_np(n): return np4(trs_matrix(n.get('translation', [0, 0, 0]), n.get('rotation', [0, 0, 0, 1]), n.get('scale', [1, 1, 1])))
def qnp(q): return np.array([q.w, q.x, q.y, q.z])


def saddle_masks(V):
    """frame vertices (bike-local) of the saddle wedge and of the seat post's top ring"""
    d = V - BB; along = d @ SEAT_AX; perp = np.linalg.norm(d - np.outer(along, SEAT_AX), axis=1)
    box = (np.abs(V[:, 0]) < 0.045) & (V[:, 1] > 0.125) & (V[:, 2] > 0.07) & (V[:, 2] < 0.23)
    ring = box & (np.abs(perp - 0.012) < 0.0015) & (np.abs(along - 0.271) < 0.004)
    return box & ~ring, ring


def bars_mask(V):
    return V @ STEER > 0.15


class BikeGeo:
    """bike parts in their own node's local space (hare's bike; saddle / bars moved as the ride file will have them)"""

    def __init__(self, g, pts, saddle_drop=0.0, saddle_fwd=0.0, bar_drop=0.0, geo_done=False):
        self.g = g; J = g.j['nodes']; self.local = {}; self.tris = {}; self.bvh = {}; self.lo = {}; self.hi = {}
        self.saddle_drop, self.saddle_fwd, self.bar_drop = saddle_drop, saddle_fwd, bar_drop
        for name in PARTS:
            i = g.node(name); n = J[i]
            mn = [i] if n.get('mesh') is not None else [c for c in n.get('children', []) if J[c].get('mesh') is not None and g.names[c] not in PARTS]
            V = []; T = []
            for c in mn:
                M = np.eye(4) if c == i else trs_np(J[c])
                for pr in g.j['meshes'][J[c]['mesh']]['primitives']:
                    pos = tf(M, g.acc(pr['attributes']['POSITION']))
                    idx = g.acc(pr['indices'])[:, 0].astype(np.int64).reshape(-1, 3)
                    T.append(idx + sum(len(v) for v in V)); V.append(pos)
            V = np.concatenate(V); T = np.concatenate(T)
            if name == 'frame': self.sm, self.rm = saddle_masks(V) if not geo_done else saddle_masks(V + SEAT_AX * saddle_drop + np.array([0, 0, saddle_fwd]) * 0)
            if not geo_done:
                if name == 'frame' and (saddle_drop or saddle_fwd):
                    sm, rm = self.sm, self.rm
                    V[sm | rm] -= SEAT_AX * saddle_drop
                    V[sm] += np.array([0, 0, -saddle_fwd])
                if name == 'fork_bars' and bar_drop:
                    V[bars_mask(V)] -= STEER * bar_drop
            self.local[name] = V; self.tris[name] = T
            self.bvh[name] = BVHTree.FromPolygons([Vector(v) for v in V], [tuple(int(x) for x in t) for t in T])
            self.lo[name] = V.min(0); self.hi[name] = V.max(0)
        self.rest = {}
        for name in PARTS:
            M = np.eye(4); i = g.node(name)
            while g.names[i] != 'mtb_bike':
                M = trs_np(J[i]) @ M; i = g.parent[i]
            self.rest[name] = M
        Pp = pts['points']
        s = np.array(Pp['saddleTop']) - SEAT_AX * saddle_drop + np.array([0, 0, -saddle_fwd]); self.s_top = s
        fv = tf(self.rest['frame'], self.local['frame']); ft = self.tris['frame']
        st = ft[self.sm[ft].all(1)]
        self.saddle_bvh = BVHTree.FromPolygons([Vector(v) for v in fv], [tuple(int(x) for x in t) for t in st])
        sv = fv[np.unique(st)]; self.saddle_lo = sv.min(0); self.saddle_hi = sv.max(0)
        self.saddle_tris = st
        fbi = np.linalg.inv(self.rest['fork_bars']); self.grip = {}
        for k in ('L', 'R'):
            c = tf(fbi, np.array(Pp['grip' + k])[None])[0]
            if bar_drop: c = c - STEER * bar_drop
            V = self.local['fork_bars']; near = V[np.linalg.norm(V - c, axis=1) < 0.04]
            ax = np.linalg.svd(near - near.mean(0))[2][0]
            if ax[0] * c[0] < 0: ax = -ax
            ax = ax / np.linalg.norm(ax)
            # rubber: bar vertices within 4.5 cm of the centre along the axis, radius = their median distance to the axis
            d = V - c; al = d @ ax; rr = np.linalg.norm(d - np.outer(al, ax), axis=1)
            m = (np.abs(al) < 0.045) & (rr < 0.03)
            self.grip[k] = (c, ax, float(np.median(rr[m])), float(al[m].min()), float(al[m].max()))
        self.pedal = {}
        for k in ('pedal_L', 'pedal_R'):
            q = Pp[k]; c = np.array([q['meshCentre'][0], q['top'], q['meshCentre'][2]])
            cl = tf(np.linalg.inv(self.rest[k]), c[None])[0]
            self.pedal[k] = (cl, np.array(q['size']) * 0.5)

    def inside(self, part, p):
        return parity(self.bvh[part], p)


def parity(tree, p):
    odd = 0
    for d in ((0.0013, 0.0007, 1), (0.001, 0.002, -1), (1, 0.002, 0.001)):
        d = Vector(d).normalized(); o2 = Vector(p); hits = 0
        for _ in range(24):
            h = tree.ray_cast(o2, d, 3.0)
            if h[0] is None: break
            hits += 1; o2 = h[0] + d * 1e-5
        odd += hits % 2
    return odd >= 2


class Frames:
    """hare-ride's clip sampled at its keys (30/s): every node's matrix in a chosen space"""

    def __init__(self, g, clip_name, space='armature'):
        self.g = g; self.name = clip_name; c = g.clip(clip_name); self.c = c
        self.times = [float(x) for x in max((v[0] for v in c.values()), key=len)]
        self.space = space

    def mats(self, t, names):
        g = self.g; cache = {}
        Ai = world(g, self.c, g.node('Armature'), t, cache).inverted() if self.space == 'armature' else Matrix.Identity(4)
        return {n: np4(Ai @ world(g, self.c, g.node(n), t, cache)) for n in names}


class Rider:
    """the raccoon: rig.json + mesh.json (Armature space), FK from world rotations, LBS skinning"""

    def __init__(self, rig_path, mesh_path):
        R = json.load(open(rig_path)); M = json.load(open(mesh_path))
        self.R = R; self.order = R['order']; self.par = R['parent']
        self.joints = [n[10:] for n in R['joints']]
        self.lt = {n: Vector(R['lt'][n]) for n in self.order}
        self.Br = {n: Quaternion(R['q'][n]) for n in self.order}
        self.rest_lr = {n: (self.Br[n] if self.par[n] is None else self.Br[self.par[n]].inverted() @ self.Br[n]) for n in self.order}
        self.p0 = {n: Vector(R['p'][n]) for n in self.order}
        self.V = np.array(M['pos']); self.N = np.array(M['nor']); self.UV = np.array(M['uv'])
        self.Jn = np.array(M['joints']); self.Wt = np.array(M['weights']); self.tris = np.array(M['idx'])
        self.Vh = np.c_[self.V, np.ones(len(self.V))]
        self.inv0 = np.array([np.linalg.inv(self.mat(self.Br[n], self.p0[n])) for n in self.joints])
        top = np.array([self.joints[self.Jn[i, np.argmax(self.Wt[i])]] for i in range(len(self.V))]); self.top = top
        has = lambda *k: np.array([any(t.startswith(x) for x in k) for t in top])
        self.r_hand = {s: has(s + 'Hand') for s in ('Left', 'Right')}
        self.r_foot = {s: has(s + 'Foot', s + 'ToeBase', s + 'Toe_End') for s in ('Left', 'Right')}
        self.r_seat = has('Hips', 'LeftUpLeg', 'RightUpLeg', 'Spine')
        self.r_head = has('Head', 'Neck', 'Spine1', 'Spine2', 'HeadTop')
        self.r_leg = {s: has(s + 'UpLeg', s + 'Leg', s + 'Foot', s + 'Toe') for s in ('Left', 'Right')}
        self.r_arm = {s: has(s + 'Arm', s + 'ForeArm', s + 'Hand') for s in ('Left', 'Right')}
        self.anim = set(ANIM)

    @staticmethod
    def mat(q, p):
        M = np.eye(4); M[:3, :3] = np.array(q.to_matrix()); M[:3, 3] = list(p); return M

    def own(self, W):
        for n in self.order:
            if n not in self.anim and self.par[n] is not None:
                W[n] = W[self.par[n]] @ self.rest_lr[n]

    def fk(self, W, ph):
        p = {}
        for n in self.order:
            p[n] = ph.copy() if self.par[n] is None else p[self.par[n]] + W[self.par[n]] @ self.lt[n]
        return p

    def skin(self, W, p, mask=None):
        SK = np.array([self.mat(W[n], p[n]) @ self.inv0[k] for k, n in enumerate(self.joints)])
        Vh, Jn, Wt = (self.Vh, self.Jn, self.Wt) if mask is None else (self.Vh[mask], self.Jn[mask], self.Wt[mask])
        out = np.zeros((len(Vh), 3))
        for i in range(4):
            out += Wt[:, i:i + 1] * np.einsum('nij,nj->ni', SK[Jn[:, i]][:, :3, :], Vh)
        return out

    def local_pts(self, mask, bone):
        """rest vertices of a region in a bone's own frame (rigid parts: hand skin, foot skin)"""
        Mi = np.linalg.inv(self.mat(self.Br[bone], self.p0[bone]))
        return tf(Mi, self.V[mask])


# ------------------------------------------------------------------ surface measures (definitions as panda/surf.py)
def seat_metric(G, Wv, bikeW, S):
    L = tf(np.linalg.inv(bikeW), Wv); lo, hi = G.saddle_lo, G.saddle_hi
    m = (L[:, 0] > lo[0]) & (L[:, 0] < hi[0]) & (L[:, 2] > lo[2]) & (L[:, 2] < hi[2]) & (L[:, 1] > lo[1] - 0.02)
    best = None; n = 0; down = Vector((0, -1, 0))
    for p in L[m]:
        h = G.saddle_bvh.ray_cast(Vector((p[0], hi[1] + 0.3, p[2])), down, 1.0)
        if h[0] is None: continue
        c = p[1] - h[0].y
        if c < 0:
            h2 = G.saddle_bvh.ray_cast(Vector(p), down, 0.2)
            if h2[0] is None or h2[1].y >= 0: continue
        n += 1; best = c if best is None else min(best, c)
    return (None if best is None else best * S), n


def part_depths(G, part, Wv, partW, S, conf=True, eps=0.0015):
    """depth (m) of every body vertex inside a bike part (0 outside), nearest-surface sign confirmed by ray parity"""
    L = tf(np.linalg.inv(partW), Wv)
    m = np.all((L > G.lo[part] - 0.01) & (L < G.hi[part] + 0.01), axis=1)
    out = np.zeros(len(Wv)); tree = G.bvh[part]
    for i in np.where(m)[0]:
        loc, nor, idx, dist = tree.find_nearest(Vector(L[i]), 0.1)
        if loc is None or dist <= eps or (Vector(L[i]) - loc).dot(nor) >= 0: continue
        if conf and not G.inside(part, L[i]): continue
        out[i] = dist * S
    return out


def grip_metric(G, Wv, forkW, k, S):
    """hand skin vs grip k: (centre-to-axis m, along m, deepest skin into the rubber m, closest skin to the rubber surface m)"""
    gc, ax, r, a0, a1 = G.grip[k]
    L = tf(np.linalg.inv(forkW), Wv)
    c = L.mean(0); d = c - gc; al = d @ ax
    cen = float(np.linalg.norm(d - ax * al)) * S
    dv = L - gc; av = dv @ ax; rv = np.linalg.norm(dv - np.outer(av, ax), axis=1)
    on = (av > a0) & (av < a1)
    pen = float(max(0.0, (r - rv[on]).max())) * S if on.any() else 0.0
    gap = float((rv[on] - r).min()) * S if on.any() else 9.0
    return cen, float(al) * S, pen, gap


def sole_metric(G, Wv, pedW, k, S):
    L = tf(np.linalg.inv(pedW), Wv); c, hs = G.pedal[k]
    m = (np.abs(L[:, 0] - c[0]) < hs[0]) & (np.abs(L[:, 2] - c[2]) < hs[2])
    if not m.any(): return None, 0
    return float((L[m, 1] - c[1]).min() * S), int(m.sum())


def body_tree(tris, Wv):
    return BVHTree.FromPolygons([Vector(v) for v in Wv], [tuple(int(x) for x in t) for t in tris])


def bike_in_body(tree, tris, Pw, mask=None, lo=None, hi=None):
    """deepest of the points Pw inside the closed body (nearest-face normal, ray parity): (m, index, face)"""
    best = 0.0; bi = -1; bf = -1
    for i, p in enumerate(Pw):
        if lo is not None and (np.any(p < lo) or np.any(p > hi)): continue
        loc, nor, idx, dist = tree.find_nearest(Vector(p), 0.08)
        if loc is None or dist <= 0.0015 or dist <= best or (Vector(p) - loc).dot(nor) >= 0: continue
        if mask is not None and not mask[tris[idx][0]]: continue
        if not parity(tree, p): continue
        best = dist; bi = i; bf = idx
    return best, bi, bf
