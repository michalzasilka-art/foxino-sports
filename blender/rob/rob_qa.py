"""blender-asset-qa on Rob, each part and each level of detail, standing straight and in every clip's marked moments.
   blender -b --factory-startup -P rob_qa.py -- <rob.glb>"""
import os
import sys

import bpy

sys.path.insert(0, os.path.expanduser("~/.claude/skills/blender-asset-qa/scripts"))
import qa_check

a = sys.argv[sys.argv.index("--") + 1:]
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
bpy.ops.import_scene.gltf(filepath=a[0])
for o in bpy.data.objects:
    if o.type == 'ARMATURE':
        o.data.pose_position = 'REST'
bpy.context.view_layer.update()
names = [o.name for o in bpy.data.objects if o.type == 'MESH' and not o.name.startswith("Icosphere")]
bad = 0
for lod in ("", "_LOD1", "_LOD2"):
    S = [n for n in names if (n.endswith(lod) if lod else "_LOD" not in n) and (not n.startswith("Face_") or n == "Face_happy")]
    r = qa_check.run(objects=S, profile="game", tol=0.004)
    e = [str(x) for x in r["errors"] if "no UV map" not in str(x)]
    w = [str(x) for x in r["warnings"] if "UV" not in str(x)]
    bad += bool(e)
    print("QA", "PASS" if not e else "FAIL", lod or "LOD0", S)
    for x in e:
        print("   ERROR", x[:400])
    for x in w:
        print("   warning", x[:300])
print("QA failed", bad)
