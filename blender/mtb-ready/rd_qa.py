# rd_qa.py: contact + intersection probes for an MTB rider scene (lane C).
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

P = 'mixamorig:'


def body_obj(sc):
    return [o for o in sc.objects if o.type == 'MESH' and any(m.type == 'ARMATURE' for m in o.modifiers)][0]


def bike_meshes(sc):
    return [o for o in sc.objects if o.type == 'MESH' and not any(m.type == 'ARMATURE' for m in o.modifiers) and o.name != 'Icosphere'
            and o.visible_get()]


def world_mesh(o, dg):
    e = o.evaluated_get(dg); me = e.to_mesh()
    mw = o.matrix_world
    vs = [mw @ v.co for v in me.vertices]
    polys = [tuple(p.vertices) for p in me.polygons]
    e.to_mesh_clear()
    return vs, polys


class Probe:
    """Contact probe. Build it with the scene at `stand` t=0. Each contact point is the centroid of the bike-mesh
    vertices near the stand palm (bars, 3 cm) or the stand ball of the foot (pedal or, for rob, pegs, 4 cm), stored in
    the local space of the node that carries that mesh, so it follows steering, crank and pedal rotations."""

    def __init__(self, sc):
        self.sc = sc
        self.arm = sc.objects['Armature']
        dg = bpy.context.evaluated_depsgraph_get()
        self.pts = {}
        for side, ped in (('Left', 'pedal_L'), ('Right', 'pedal_R')):
            palm, ball = self._palm_ball(side)
            node = sc.objects['fork_bars']
            self.pts['hand' + side[0]] = (node, self._near(node, palm, 0.03, dg))
            node = sc.objects['pegs'] if 'pegs' in sc.objects else sc.objects[ped]   # rob rests his feet on pegs
            self.pts['foot' + side[0]] = (node, self._near(node, ball, 0.04, dg))

    def _palm_ball(self, side):
        pb = self.arm.pose.bones; mw = self.arm.matrix_world
        palm = mw @ ((pb[P + side + 'Hand'].head + pb[P + side + 'HandMiddle1'].head) * 0.5)
        ball = mw @ pb[P + side + 'ToeBase'].head
        return palm, ball

    def _near(self, node, p, r, dg):
        mesh = [o for o in node.children if o.type == 'MESH'][0]
        vs, _ = world_mesh(mesh, dg)
        near = [v for v in vs if (v - p).length < r]
        if not near:
            near = sorted(vs, key=lambda v: (v - p).length)[:12]
        c = sum(near, Vector()) / len(near)
        return node.matrix_world.inverted() @ c

    def contacts(self):
        """mid-palm to its grip point and ball of the foot to its pedal / peg point, metres (world)."""
        out = {}
        for side in ('Left', 'Right'):
            palm, ball = self._palm_ball(side)
            for key, p in (('hand' + side[0], palm), ('foot' + side[0], ball)):
                node, loc = self.pts[key]
                out[key] = (p - node.matrix_world @ loc).length
        return out

    def intersections(self, depth_tol=0.004):
        """bike vertices inside the body (by nearest-surface normal), and their max depth, per bike mesh."""
        dg = bpy.context.evaluated_depsgraph_get()
        bvs, bps = world_mesh(body_obj(self.sc), dg)
        tree = BVHTree.FromPolygons(bvs, bps)
        res = {}
        for o in bike_meshes(self.sc):
            vs, _ = world_mesh(o, dg)
            n = 0; dmax = 0.0
            for v in vs:
                loc, nor, idx, dist = tree.find_nearest(v, 0.06)
                if loc is None:
                    continue
                if (v - loc).dot(nor) < 0:
                    # confirm with a ray parity test (up direction)
                    hits = 0; o2 = v.copy(); d = Vector((0.0013, 0.0007, 1.0)).normalized()
                    for _ in range(8):
                        h = tree.ray_cast(o2, d, 2.0)
                        if h[0] is None:
                            break
                        hits += 1; o2 = h[0] + d * 1e-5
                    if hits % 2 == 1 and dist > depth_tol:
                        n += 1; dmax = max(dmax, dist)
            par = o.parent.name if o.parent else ''
            res[par or o.name] = (n, round(dmax, 4))
        return res
