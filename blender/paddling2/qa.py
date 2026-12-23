"""QA of the paddling models (Blender D): blender-asset-qa on every root node of a GLB (each asset on its own, points welded first).
blender -b --factory-startup -P qa.py -- <file.glb> [boats]     boats: also the numbers of PLAN-FOR-D.md (waterline, seats, head and tail limits, free view on Foxino)"""
import json
import os
import sys
import bpy
import bmesh
import numpy as np
sys.dont_write_bytecode = True
sys.path[:0] = [os.path.join(os.path.expanduser("~"), ".claude", "skills", "blender-asset-qa", "scripts"), os.path.dirname(os.path.abspath(__file__))]
import qa_check  # noqa: E402

A = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=A[0])
bad = 0


def tree(o):
    return [o] + [q for c in o.children for q in tree(c)]


for r in sorted((o for o in bpy.context.scene.objects if o.parent is None), key=lambda o: o.name):
    ms = [o for o in tree(r) if o.type == "MESH"]
    if not ms:
        continue
    for o in ms:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-5)
        bm.to_mesh(o.data)
        bm.free()
    q = qa_check.run(objects=[o.name for o in ms], profile="game", eps=0.001, tol=0.07 if r.name.endswith("_far") else 0.012, uv=False)      # (far boats: the scales are colour cells 5 cm in front of a plain side, seen from 22 m on)
    bad += len(q.get("errors", []))
    print("QA", r.name, sum(len(o.data.polygons) for o in ms), "tris", "PASS" if not q.get("errors") else "FAIL", flush=True)
    for e in q.get("errors", []):
        print("   ERR", str(e)[:420])
    for e in q.get("warnings", [])[:6]:
        print("   warn", str(e)[:200])
if "boats" in A:
    from hull import water
    for r in sorted((o for o in bpy.context.scene.objects if o.parent is None and not o.name.endswith("_far")), key=lambda o: o.name):
        t, P = r.name.split("_")[1], {}
        for o in tree(r):
            if o.type == "MESH":
                v = np.array([(o.matrix_world @ v.co)[:] for v in o.data.vertices])
                P[o.name.split("_")[0]] = np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1)                    # game axes
        H, J, L, B = P["Head"], P["Jaw"], P["Tail"], P["Boat"]
        k = (np.abs(B[:, 1]) < 0.3) & (np.abs(B[:, 2]) < 4.75)
        w = np.abs(B[k, 0]) - water(B[k, 2])
        s = (L[:, 2] + 6.6) / (6.6 - 2.75)
        line = 2.75 + (0.5 - 2.75) * s                                                                # the free view on Foxino
        print("  ", t, "head: front %.2f top %.2f wide %.2f | tail: top %.2f back %.2f, under the free line by %.2f | widest over the waterline %.3f | drum top %.2f" % (max(H[:, 2].max(), J[:, 2].max()), H[:, 1].max(), H[:, 0].max() * 2, L[:, 1].max(), L[:, 2].min(), (line - L[:, 1]).min(), w.max(), P["Drum"][:, 1].max()))
print("QA RESULT", os.path.basename(A[0]), "errors", bad)
