"""blender -b --factory-startup -P qa.py -- <kit.glb, full> <qa.json>     blender-asset-qa for every piece of the kit (its children with it)"""
import sys, json, os, re, bpy
sys.path.insert(0, os.path.expanduser(r"~\.claude\skills\blender-asset-qa\scripts")); import qa_check
src, out = sys.argv[sys.argv.index("--") + 1:][:2]; bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete()
bpy.ops.import_scene.gltf(filepath=src, merge_vertices=True); R = {}; sm = {}
for top in sorted((o for o in bpy.context.scene.objects if o.parent is None), key=lambda o: o.name):
    L = [o for o in [top, *top.children_recursive] if o.type == "MESH"]
    if not L: continue
    r = qa_check.run(objects=[o.name for o in L], profile="game", eps=0.0015, tol=0.02); R[top.name] = {k: r[k] for k in ("errors", "warnings")}
    for s in ("errors", "warnings"):
        for m in r[s]: k = (s, re.sub(r"'[^']*'|[\d.]+|\[[^\]]*\]", "#", str(m))[:90]); sm.setdefault(k, []).append((top.name, str(m)))
json.dump(R, open(out, "w"), indent=1)
for (s, k), L in sorted(sm.items(), key=lambda x: (x[0][0], -len(x[1]))): print("QA", s, len(L), "|", L[0][0], "|", L[0][1][:230])
print("QA pieces", len(R), "without errors", sum(not v["errors"] for v in R.values()))
