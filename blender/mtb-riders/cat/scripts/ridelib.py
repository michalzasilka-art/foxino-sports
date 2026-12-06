# ridelib.py: evaluate a decoded MTB ride GLB (hare-ride as the template) per clip / time in glTF scene space,
# with optional node TRS overrides (the cat's mtb_bike scale), and the bike contact points (measure.mjs, bike-local).
import json, math
import numpy as np
from mathutils import Matrix, Vector, Quaternion
from rd_lib import Gltf, trs_matrix, sample

P = 'mixamorig:'


class Ride:
    def __init__(self, glb, points_json):
        self.g = g = Gltf(glb)
        self.pts = json.load(open(points_json))['points']
        self.override = {}  # node name -> {'t':..,'r':..,'s':..} rest TRS override
        self.clips = {a['name']: g.clip(a['name']) for a in g.j['animations']}
        self.dur = {a['name']: max(float(g.acc(s['input'])[-1, 0]) for s in a['samplers']) for a in g.j['animations']}

    def local(self, i, clip, t, rot_over=None):
        g = self.g
        tr, ro, sc = g.rest(i)
        o = self.override.get(g.names[i])
        if o:
            tr = o.get('t', tr); ro = o.get('r', ro); sc = o.get('s', sc)
        c = self.clips[clip] if clip else None
        for p in ('translation', 'rotation', 'scale'):
            if c is not None and (i, p) in c:
                v = sample(*c[(i, p)], t, p)
                if p == 'translation': tr = v
                elif p == 'rotation': ro = v
                else: sc = v
        return trs_matrix(tr, ro, sc)

    def worlds(self, clip, t):
        g = self.g; W = {}
        def w(i):
            if i in W: return W[i]
            m = self.local(i, clip, t)
            if i in g.parent: m = w(g.parent[i]) @ m
            W[i] = m; return m
        for i in range(len(g.names)): w(i)
        return {g.names[i]: W[i] for i in W if g.names[i]}

    # contact points in the local space of the node that carries them, from the rest pose (scene, no clip)
    def attach(self):
        W = self.worlds(None, 0)
        B = W['mtb_bike']; out = {}
        def loc(node, pb): return W[node].inverted() @ (B @ Vector(pb))
        out['gripL'] = ('fork_bars', loc('fork_bars', self.pts['gripL']))
        out['gripR'] = ('fork_bars', loc('fork_bars', self.pts['gripR']))
        out['saddle'] = ('mtb_bike', Vector(self.pts['saddleTop']))
        for s, k in (('pedal_L', 'pedL'), ('pedal_R', 'pedR')):
            mc = self.pts[s]['meshCentre']; out[k] = (s, loc(s, [mc[0], self.pts[s]['top'], mc[2]]))
        self.att = out
        return out

    def point(self, W, key):
        node, p = self.att[key]
        return W[node] @ p


def sit_offset(g, hipsW):
    """the crotch bottom straight under the hips joint, as an offset in the Hips frame (from the body mesh at rest)."""
    j = g.j; m = j['meshes'][0]['primitives'][0]
    node = [n for n in j['nodes'] if n.get('mesh') == 0][0]
    q = g.acc(m['attributes']['POSITION'])
    T = np.array(node.get('translation', [0, 0, 0])); S = np.array(node.get('scale', [1, 1, 1]))
    p = T + S * q
    return sit_offset_pts(p, hipsW)


def sit_offset_pts(p, hipsW):
    h = np.array(hipsW.translation)
    m = (np.abs(p[:, 0] - h[0]) < 0.02) & (np.abs(p[:, 2] - h[2]) < 0.05) & (p[:, 1] < h[1]) & (p[:, 1] > h[1] - 0.15)
    ymin = p[m, 1].min()
    off = Vector((0, ymin - h[1], 0))
    return hipsW.to_quaternion().inverted() @ off, float(h[1] - ymin)


def sit_offset_w(p, jn, wt, hipsW, hips_joint=0, half=0.03):
    """lowest pelvis-skin point near the midline (vertices whose biggest weight is Hips), as an offset in the Hips frame."""
    h = np.array(hipsW.translation)
    dom = jn[np.arange(len(jn)), np.argmax(wt, axis=1)]
    m = (dom == hips_joint) & (np.abs(p[:, 0] - h[0]) < half) & (p[:, 1] < h[1])
    i = np.argmin(np.where(m, p[:, 1], 9))
    pt = Vector(p[i]); off = hipsW.inverted() @ pt
    return off, pt


def hare_mesh(g):
    j = g.j; m = j['meshes'][0]['primitives'][0]
    node = [n for n in j['nodes'] if n.get('mesh') == 0][0]
    q = g.acc(m['attributes']['POSITION'])
    T = np.array(node.get('translation', [0, 0, 0])); S = np.array(node.get('scale', [1, 1, 1]))
    return T + S * q, g.acc(m['attributes']['JOINTS_0']).astype(int), g.acc(m['attributes']['WEIGHTS_0'])
