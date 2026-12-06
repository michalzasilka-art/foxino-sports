# s03b_quadriflow.py: the retopo step. Run it INSIDE a live Blender window (Text Editor / MCP execute): QuadriFlow runs as
# a UI job and does nothing in -b. Input: cat_lo_3000.blend (voxel remesh of the tail-bent Tripo mesh, object cat_vox);
# output: cat_lo_qf.blend (object cat_lo, 2956 quads = 5912 triangles). QuadriFlow refuses the raw voxel mesh
# ("needs manifold / consistent normals") until it is cleaned and decimated to ~20k faces first.
import bpy, bmesh
T = r"C:/Users/micha/Pictures/Claude Folder/Blender Lanes/work/a-tmp"
with bpy.data.libraries.load(T + "/cat_lo_3000.blend") as (src, dst):
    dst.objects = [n for n in src.objects if n == 'cat_vox']
o = dst.objects[0]; bpy.context.scene.collection.objects.link(o); o.name = 'cat_clean'
bm = bmesh.new(); bm.from_mesh(o.data)
seen = set(); isl = []
for v in bm.verts:                      # keep the largest connected piece only
    if v in seen: continue
    st = [v]; seen.add(v); comp = [v]
    while st:
        a = st.pop()
        for e in a.link_edges:
            b = e.other_vert(a)
            if b not in seen: seen.add(b); st.append(b); comp.append(b)
    isl.append(comp)
isl.sort(key=len, reverse=True)
for comp in isl[1:]: bmesh.ops.delete(bm, geom=comp, context='VERTS')
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
bm.to_mesh(o.data); bm.free(); o.data.update()
for ob in bpy.context.scene.objects: ob.select_set(False)
bpy.context.view_layer.objects.active = o; o.select_set(True)
md = o.modifiers.new('d', 'DECIMATE'); md.ratio = 20000 / len(o.data.polygons)
bpy.ops.object.modifier_apply(modifier='d')
bpy.ops.object.quadriflow_remesh(target_faces=3200, seed=0)   # -> 2956 quads
for p in o.data.polygons: p.use_smooth = True
lo = o.copy(); lo.data = o.data.copy(); lo.name = 'cat_lo'; lo.data.name = 'cat_lo'
bpy.data.libraries.write(T + "/cat_lo_qf.blend", {lo}, fake_user=True)
