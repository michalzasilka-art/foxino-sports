"""blender-asset-qa on every piece of the mountains, each version by itself.   blender -b --factory-startup -P qa.py -- <fjord-land.glb> [piece names]
Open edges are meant: hidden faces are taken away (land.py, cull) and the snow is a sheet. What counts here: faces that lie in one plane and flicker, wrong side out, degenerate, loose."""
import os
import re
import sys

import bpy

sys.path.insert(0, os.path.expanduser("~/.claude/skills/blender-asset-qa/scripts"))
import qa_check

F, *ONLY = sys.argv[sys.argv.index("--") + 1:]
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
bpy.ops.import_scene.gltf(filepath=F)
bpy.context.view_layer.update()
seen = {}
for o in sorted((o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith("Land_")), key=lambda o: o.name):
    if ONLY and not any(o.name.split("_")[1] == n for n in ONLY):
        continue
    r = qa_check.run(objects=[o.name], profile="game", tol=0.004)
    L = [str(x) for x in list(r["errors"]) + list(r["warnings"]) if not re.search("UV|open|boundary|non-manifold", str(x), re.I)]
    print("QA", "ok  " if not L else "LOOK", o.name, len(o.data.polygons), " | ".join(x[:210] for x in L))
