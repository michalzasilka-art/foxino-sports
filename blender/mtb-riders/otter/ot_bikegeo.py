# ot_bikegeo.py - the contact surfaces of the MTB bike, from its meshes (Blender 5.2, headless):
#   blender -b --factory-startup -P ot_bikegeo.py -- <decoded hare-ride.glb> <bike_geo.json>
# All in each part node's own local space, Blender axes (x, y, z) = glTF node-local (x, -z, y); the bike's nodes face +y.
#  saddle : height field of the saddle top (rays down on the frame mesh, hits above z 0.125 in y -0.24..-0.06) and its
#           underside (first hit going up from z 0.125): a slab, so body verts under the saddle are not "in" it.
#  pedals : top plane z and the platform footprint (x, y ranges).
#  frame_mesh, fork_bars_mesh : those parts' vertices and faces (the legs' / feet's and hands' clearance in ot_anim.py).
#  grips  : the hexagonal grip tubes on fork_bars: inner and outer ring centres (the axis), circumradius, apothem, the
#           angle of the first ring vertex about the axis.
import bpy, sys, os, json, math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'mtb-ready'))
import rd_qa
a = sys.argv[sys.argv.index('--') + 1:]
sc = bpy.context.scene
for o in list(sc.objects): bpy.data.objects.remove(o)
bpy.ops.import_scene.gltf(filepath=a[0])
sc.frame_set(0); bpy.context.view_layer.update()
part = {o.parent.name: o for o in rd_qa.bike_meshes(sc)}
def local_verts(pn):
    o = part[pn]; M = sc.objects[pn].matrix_world.inverted() @ o.matrix_world
    return np.array([(M @ v.co)[:] for v in o.data.vertices]), [tuple(p.vertices) for p in o.data.polygons]
out = {}
FV, FP = local_verts('frame')
bvh = BVHTree.FromPolygons([Vector(v) for v in FV], FP)
gx = np.arange(-0.05, 0.0501, 0.002); gy = np.arange(-0.24, -0.0599, 0.002)
H = np.full((len(gx), len(gy)), np.nan); Bt = H.copy()
for i, x in enumerate(gx):
    for j, y in enumerate(gy):
        hit = bvh.ray_cast(Vector((x, y, 0.3)), Vector((0, 0, -1)), 0.5)
        if hit[0] is not None and hit[0].z > 0.125:
            H[i, j] = hit[0].z
            lo = bvh.ray_cast(Vector((x, y, 0.125)), Vector((0, 0, 1)), 0.2)
            Bt[i, j] = lo[0].z if lo[0] is not None and lo[0].z < hit[0].z - 1e-4 else hit[0].z - 0.004
out['saddle'] = {'x0': float(gx[0]), 'y0': float(gy[0]), 'step': 0.002, 'nx': len(gx), 'ny': len(gy),
                 'top': [[None if np.isnan(v) else round(float(v), 5) for v in r] for r in H],
                 'bot': [[None if np.isnan(v) else round(float(v), 5) for v in r] for r in Bt]}
print('BG saddle cells', int((~np.isnan(H)).sum()), 'top', round(float(np.nanmax(H)), 4))
for pn in ('pedal_L', 'pedal_R'):
    V, _ = local_verts(pn)
    out[pn] = {'top': float(V[:, 2].max()), 'x': [float(V[:, 0].min()), float(V[:, 0].max())], 'y': [float(V[:, 1].min()), float(V[:, 1].max())]}
    print('BG', pn, out[pn])
BV, BP = local_verts('fork_bars')
for sgn, nm in ((-1, 'grip_L'), (1, 'grip_R')):
    S = BV[(BV[:, 2] > 0.225) & (BV[:, 0] * sgn > 0.12) & (BV[:, 0] * sgn < 0.22)]
    S = np.unique(np.round(S, 5), axis=0)
    outer = S[S[:, 0] * sgn > 0.205]
    inner = S[(S[:, 0] * sgn > 0.144) & (S[:, 0] * sgn < 0.148)]
    co, ci = outer.mean(0), inner.mean(0)
    ax = (co - ci) / np.linalg.norm(co - ci)
    rad = lambda R, c: np.linalg.norm((R - c) - np.outer((R - c) @ ax, ax), axis=1)
    r = float(np.concatenate([rad(outer, co), rad(inner, ci)]).mean())
    # ring orientation: angle of an outer ring vertex in the (e1, e2) frame about the axis
    e1 = np.cross(ax, [0, 0, 1.0]); e1 /= np.linalg.norm(e1); e2 = np.cross(ax, e1)
    d0 = outer[0] - co; ang0 = math.atan2(d0 @ e2, d0 @ e1)
    out[nm] = {'inner': ci.tolist(), 'outer': co.tolist(), 'r': r, 'apothem': r * math.cos(math.pi / 6), 'ang0': ang0, 'e1': e1.tolist(), 'e2': e2.tolist(),
               'n_outer': len(outer), 'n_inner': len(inner)}
    print('BG', nm, {k: (np.round(v, 4).tolist() if isinstance(v, list) else (round(v, 4) if isinstance(v, float) else v)) for k, v in out[nm].items()})
# the frame mesh itself (saddle, tubes, rear triangle), for the legs' clearance in ot_anim.py
out['frame_mesh'] = {'v': np.round(FV, 5).tolist(), 'f': FP}
out['fork_bars_mesh'] = {'v': np.round(BV, 5).tolist(), 'f': BP}      # the hands' clearance off the grips
print('BG frame mesh', len(FV), 'verts', len(FP), 'faces')
json.dump(out, open(a[1], 'w'))
print('BG_DONE')
