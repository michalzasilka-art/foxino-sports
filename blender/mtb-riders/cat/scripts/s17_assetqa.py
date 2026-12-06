# s17_assetqa.py: blender-asset-qa gate on the POSED rider + bike (stand@0, ready@30, pedal@12 = mid of the 0.8 s loop); from mtb-ready/rd_assetqa.py
#   blender -b --factory-startup -P rd_assetqa.py -- <decoded_final.glb> <rider> <out_dir> <skills_dir>
# For stand@0 (baseline), ready@0 and ready@30 (lowest absorb): bakes every visible mesh, posed, into a static
# world-space copy (scale 1, so the quantized node scale is applied), saves a .blend and runs qa_check (profile game).
import bpy, sys, os, json
sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..', '..', '..', 'mtb-ready'))
import rd_pose

glb, rider, outd, skills = sys.argv[sys.argv.index('--') + 1:][:4]
sys.path.insert(0, os.path.join(skills, 'blender-asset-qa', 'scripts'))
import qa_check

os.makedirs(outd, exist_ok=True)
sc = bpy.context.scene
for o in list(sc.objects):
    bpy.data.objects.remove(o)
sc.render.fps = 30
bpy.ops.import_scene.gltf(filepath=glb)
src = [o for o in sc.objects if o.type == 'MESH' and not o.name.startswith('Icosphere')]
results = {}
for clip, frame in (('stand', 0), ('ready', 30), ('pedal', 12)):
    rd_pose.set_action(sc, clip); sc.frame_set(frame)
    dg = bpy.context.evaluated_depsgraph_get()
    coll = bpy.data.collections.new(f'QA_{clip}_{frame}'); sc.collection.children.link(coll)
    names = []
    for o in src:
        part = (o.parent.name if o.parent else o.name)
        if any(m.type == 'ARMATURE' for m in o.modifiers):
            part = 'Body'
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
        me.transform(o.matrix_world)
        nm = f'{rider}_{part}_{clip}{frame}'
        ob = bpy.data.objects.new(nm, me); coll.objects.link(ob); names.append(nm)
    bpy.context.view_layer.update()
    r = qa_check.run(objects=names, profile='game')
    tris = {n: sum(len(p.vertices) - 2 for p in bpy.data.objects[n].data.polygons) for n in names}
    results[f'{clip}@{frame}'] = {'pass': r.get('pass'), 'errors': r.get('errors'), 'warnings': r.get('warnings'), 'tris': tris}
    print('ASSETQA', rider, clip, frame, 'pass', r.get('pass'), 'errors', len(r.get('errors') or []), 'warnings', len(r.get('warnings') or []))
    coll.hide_viewport = True; coll.hide_render = True
json.dump(results, open(os.path.join(outd, f'{rider}-assetqa.json'), 'w'), indent=1, default=str)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(outd, f'{rider}-assetqa.blend'), compress=True)
