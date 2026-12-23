"""blender-asset-qa on each piece of a file, each level of detail by itself.   blender -b --factory-startup -P qa.py -- <file.glb>"""
import os
import sys

import bpy

sys.path.insert(0, os.path.expanduser("~/.claude/skills/blender-asset-qa/scripts"))
import qa_check

for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
bpy.ops.import_scene.gltf(filepath=sys.argv[sys.argv.index("--") + 1])
bpy.context.view_layer.update()
bad = 0
for lod in (False, True):
    for o in [o for o in bpy.data.objects if o.type == 'MESH' and ("_LOD1" in o.name) == lod]:
        r = qa_check.run(objects=[o.name], profile="game", tol=0.004)
        e = [str(x) for x in r["errors"] if "no UV map" not in str(x)]
        w = [str(x) for x in r["warnings"] if "UV" not in str(x)]
        bad += bool(e)
        print("QA", "PASS" if not e else "FAIL", o.name, len(o.data.polygons))
        for x in e:
            print("   ERROR", x[:330])
        for x in w:
            print("   warning", x[:230])
print("QA failed", bad)
