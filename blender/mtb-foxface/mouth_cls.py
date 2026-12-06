# mouth_cls.py: find the mouth interior by flood fill of non-skin faces from raycast seeds; writes json + class render
import bpy, numpy as np, json, sys, os, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index('--')+1:]
b = bpy.data.objects['Body']; me = b.data
img = [i for i in bpy.data.images if 'BaseColor' in i.name][0]; W, H = img.size; px = np.array(img.pixels[:], np.float32).reshape(H, W, 4)[:, :, :3]
uvl = me.uv_layers.active.data
def fcol(p):
    uv = [uvl[li].uv.copy() for li in p.loop_indices]; cs = []
    for i in range(6):
        for j in range(6 - i):
            k = 5 - i - j; w = (i/5, j/5, k/5); u = uv[0]*w[0] + uv[1]*w[1] + uv[2]*w[2]
            cs.append(px[min(H-1, int(u.y*H)), min(W-1, int(u.x*W))])
    return np.median(np.array(cs), 0)
bvh = BVHTree.FromPolygons([v.co for v in me.vertices], [p.vertices for p in me.polygons])
def hit(x, z):
    loc, n, i, d = bvh.ray_cast(Vector((x, -1, z)), Vector((0, 1, 0))); return i, loc
SP = [tuple(map(float, q.split(','))) for q in os.environ.get('MC_SKIN', '0,0.635;0.06,0.70;-0.06,0.70').split(';')]   # skin sample points (x,z), per model
skin = [fcol(me.polygons[hit(x, z)[0]]) for x, z in SP]
print('SKIN', np.round(skin, 3)); skin = np.mean(skin, 0)
FC = {p.index: fcol(p) for p in me.polygons if abs(p.center.x) < 0.07 and p.center.y < 0.0 and float(os.environ.get('MC_Z0', '0.62')) < p.center.z < float(os.environ.get('MC_Z1', '0.71'))}
isskin = lambda i: np.abs(FC[i] - skin).max() < float(os.environ.get('TOL', '0.14'))
seeds = set()
for x in np.linspace(-0.03, 0.03, 7):
    for z in np.linspace(float(os.environ.get('MC_S0', '0.656')), float(os.environ.get('MC_S1', '0.676')), 5):
        i, loc = hit(x, z)
        if i in FC and not isskin(i): seeds.add(i)
print('SEEDS', len(seeds))
bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bm.verts.ensure_lookup_table()
inside = set(seeds); st = list(seeds)
while st:
    f = bm.faces[st.pop()]
    for e in f.edges:
        for g in e.link_faces:
            if g.index not in inside and g.index in FC and not isskin(g.index):
                inside.add(g.index); st.append(g.index)
if os.environ.get('MC_TEETH') == '1':
    # loose little shells (teeth) inside the mouth box that the flood cannot reach: whole mesh islands near the opening
    iv0 = np.array([bm.verts[v.index].co[:] for i in inside for v in bm.faces[i].verts]); lo_, hi_ = iv0.min(0) - 0.004, iv0.max(0) + 0.004
    seen = set(); added = 0
    for f0 in range(len(bm.faces)):
        if f0 in inside or f0 in seen: continue
        isl = {f0}; st2 = [f0]
        while st2:
            f = bm.faces[st2.pop()]
            for e in f.edges:
                for g in e.link_faces:
                    if g.index not in isl: isl.add(g.index); st2.append(g.index)
            if len(isl) > 150: break
        seen |= isl
        if len(isl) > 150: continue
        pts_ = np.array([v.co[:] for i in isl for v in bm.faces[i].verts])
        if (pts_.min(0) >= lo_).all() and (pts_.max(0) <= hi_).all(): inside |= isl; added += len(isl)
    print('TEETH islands added faces', added)
if os.environ.get('MC_FILL') == '1':
    # skin-toned patches walled in by the mouth inside (the MTB rider's lower teeth row): small enclosed islands of non-inside faces
    bord = set(g.index for i in inside for e in bm.faces[i].edges for g in e.link_faces if g.index not in inside)
    seen = set(); filled = 0
    for f0 in bord:
        if f0 in seen: continue
        isl = {f0}; st2 = [f0]; big = False
        while st2 and not big:
            f = bm.faces[st2.pop()]
            for e in f.edges:
                for g in e.link_faces:
                    if g.index not in inside and g.index not in isl: isl.add(g.index); st2.append(g.index)
            big = len(isl) > int(os.environ.get('MC_FILLMAX', '60'))
        seen |= isl
        if not big: inside |= isl; filled += len(isl)
    print('FILL enclosed faces', filled)
iv = set(v.index for i in inside for v in bm.faces[i].verts)
rim = set(v for v in iv if any(f.index not in inside for f in bm.verts[v].link_faces))
print('INSIDE faces', len(inside), 'verts', len(iv), 'rim', len(rim))
xs = [bm.verts[v].co for v in iv]
print('BBOX', [round(min(c[k] for c in xs), 4) for k in range(3)], [round(max(c[k] for c in xs), 4) for k in range(3)])
json.dump({'inside': sorted(inside), 'rim': sorted(rim), 'iv': sorted(iv), 'skin': skin.tolist()}, open(a[0], 'w'))
# class render material: inside faces red emission
if len(a) > 1:
    m2 = bpy.data.materials.new('R'); m2.use_nodes = True; nt = m2.node_tree; nt.nodes.clear(); e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (1, 0, 1, 1); o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], o.inputs[0])
    me.materials.append(m2); k = len(me.materials) - 1
    for i in inside: me.polygons[i].material_index = k
    bpy.ops.wm.save_as_mainfile(filepath=a[1])
