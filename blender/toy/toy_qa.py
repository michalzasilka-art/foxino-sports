"""blender-asset-qa on every piece and every LOD of a kit, each on its own, standing on a ground plate (so plants that only
touch the ground are not called floating).   blender -b --factory-startup -P toy_qa.py -- <kit.glb> [<name part>]"""
import os
import sys

import bpy

sys.path.insert(0, os.path.expanduser("~/.claude/skills/blender-asset-qa/scripts"))
import qa_check

a = sys.argv[sys.argv.index("--") + 1:]
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
bpy.ops.import_scene.gltf(filepath=a[0])
bpy.context.view_layer.update()
names = sorted(o.name for o in bpy.data.objects if o.type == 'MESH' and (len(a) < 2 or a[1] in o.name))
me = bpy.data.meshes.new("Plate")
me.from_pydata([(-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)], [], [(0, 3, 2, 1)])    # (looks down: never fights with a sole)
me.materials.append(bpy.data.materials.new("Plate"))
pl = bpy.data.objects.new("QA_Plate", me)
bpy.context.scene.collection.objects.link(pl)
bpy.context.view_layer.update()
bad = 0
for n in names:
    r = qa_check.run(objects=[n, "QA_Plate"], profile="game", tol=0.006)
    # accepted: no UV map (the kit has vertex colours only, no pictures)
    e = [x for x in r["errors"] if "no UV map" not in str(x) and not (isinstance(x, str) and "QA_Plate" in x and n not in x)]
    # accepted: the tiers of the forest wall's pines. They are front halves only; each hangs in front of the open top of the one below, 0.3 m apart, and hides the gap
    if "forest_wall" in n:
        e = [x for x in e if "floating" not in str(x)]
    w = [str(x)[:150] for x in r["warnings"] if "QA_Plate" not in str(x)]
    bad += bool(e)
    print("QA", "PASS" if not e else "FAIL", n, "tris", len(bpy.data.objects[n].data.polygons), "errors", str(e)[:700], "warnings", w)
print("QA total", len(names), "failed", bad)
