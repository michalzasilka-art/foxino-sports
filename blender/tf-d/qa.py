"""Checks of the models of tf-d: blender-asset-qa for every root node, then rays from all round: does any lens see the back of a face (a hole)?
blender -b --factory-startup -P qa.py -- <file.glb> [...]      van.glb is looked at three times: driving, flying, tail bent; planet 2 open and shut"""
import os, sys, bpy, bmesh
import numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
sys.dont_write_bytecode = True; sys.path[:0] = [os.path.join(os.path.expanduser("~"), ".claude", "skills", "blender-asset-qa", "scripts")]
import qa_check  # noqa: E402


def tree(o): return [o] + [q for c in o.children for q in tree(c)]


def holes(root, what, n=30000):
    bpy.context.view_layer.update(); vs, fs, nm = [], [], []; rs = np.random.RandomState(1)
    for o in tree(root):
        if o.type != "MESH": continue
        b = len(vs); vs += [o.matrix_world @ v.co for v in o.data.vertices]
        for p in o.data.polygons:
            if o.data.materials[p.material_index].name.startswith("F_Glass"): continue
            fs.append([b + i for i in p.vertices]); nm.append(o.name)
    B = BVHTree.FromPolygons(vs, fs); P = np.array(vs); c = V(P.mean(0)); R = np.linalg.norm(P - P.mean(0), axis=1).max(); hit = back = 0; W = {}
    for _ in range(n):
        d0 = rs.normal(size=3); d0[2] = abs(d0[2]) if rs.rand() < 0.8 else d0[2]; o_ = c + V(d0 / np.linalg.norm(d0) * R * 3); q = V(P[rs.randint(len(P))] + rs.normal(0, .05, 3)); d = (q - o_).normalized(); h, nn, i, _d = B.ray_cast(o_, d)
        while h is not None and nm[i] == "Ocean_sea" and nn.dot(d) > 0: h, nn, i, _d = B.ray_cast(h + d * 1e-4, d)       # the drop of planet 5 is meant to be looked into
        if h is None: continue
        hit += 1
        if nn.dot(d) > 0.02:                      # the back of a face: through it (it is not drawn); how far is the next front?
            p = h
            for _k in range(12):
                p2, n2, i2, _x = B.ray_cast(p + d * 1e-4, d)
                if p2 is None or n2.dot(d) < 0: break
                p = p2
            dist = 9 if p2 is None else (p2 - h).length
            if dist < 0.06: continue
            back += 1; k = (nm[i], tuple(np.round((h.x, h.z, -h.y), 1))); W[k] = W.get(k, 0) + 1
    print("HOLES", root.name, what, "hits", hit, "backs", back, sorted(W.items(), key=lambda q: -q[1])[:7], flush=True)


for f in sys.argv[sys.argv.index("--") + 1:]:
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f); bad = 0; roots = [o for o in bpy.context.scene.objects if o.parent is None]
    if "Grump" in bpy.data.objects:      # the clock robot: every distance on its own, the shown and the hidden parts apart, once more with open doors and closed fists
        import re; every = [o for o in bpy.data.objects if o.type == "MESH"]; part = lambda o: o if re.fullmatch(r"[A-Za-z]+[123]?_[012]", o.name) else o.parent; T = lambda n, ax, a: setattr(bpy.data.objects[n], "rotation_quaternion", bpy.data.objects[n].rotation_quaternion @ __import__("mathutils").Quaternion(ax, np.radians(a)))
        for o in every: bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-5); bm.to_mesh(o.data); bm.free()
        for k, s in (("L", 1), ("R", -1)): T("lidT" + k, (1, 0, 0), -20); T("lidB" + k, (1, 0, 0), 20)
        for q in "012":
            for what, test in (("him", lambda n: not re.match("smile|tongue|stars|swirl|Wheel", n)), ("smile", lambda n: n.startswith("smile")), ("tongue", lambda n: n.startswith("tongue")), ("stars", lambda n: n.startswith("stars")), ("swirl", lambda n: n.startswith("swirl")), ("Wheel1", lambda n: n.startswith("Wheel1")), ("Wheel2", lambda n: n.startswith("Wheel2")), ("Wheel3", lambda n: n.startswith("Wheel3"))):
                ms = [o for o in every if part(o).name.endswith("_" + q) and test(part(o).name)]
                if not ms: continue
                R = qa_check.run(objects=[o.name for o in ms], profile="game", eps=0.001, tol=0.07 if q != "0" else 0.02, uv=False); bad += len(R.get("errors", [])); print("QA", what, "distance", q, sum(len(o.data.polygons) for o in ms), "tris", "PASS" if not R.get("errors") else "FAIL", flush=True)
                for e in R.get("errors", []): print("   ERR", str(e)[:420])
                for e in R.get("warnings", [])[:6]: print("   warn", str(e)[:220])
        print("RESULT", os.path.basename(f), "errors", bad, flush=True); continue
    for r in sorted(roots, key=lambda o: o.name):
        ms = [o for o in tree(r) if o.type == "MESH"]
        for o in ms: bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-5); bm.to_mesh(o.data); bm.free()
        q = qa_check.run(objects=[o.name for o in ms], profile="game", eps=0.001, tol=0.35 if r.name == "Nest_far" else 0.06 if "far" in r.name else 0.02, uv=False); bad += len(q.get("errors", []))
        print("QA", r.name, sum(len(o.data.polygons) for o in ms), "tris", "PASS" if not q.get("errors") else "FAIL", flush=True)
        for e in q.get("errors", []): print("   ERR", str(e)[:520])
        for e in q.get("warnings", [])[:8]: print("   warn", str(e)[:240])
        holes(r, "as it is")
        pre = "far_" if r.name.startswith("far_") else ""; O = bpy.data.objects
        if r.name.endswith("van"):
            for s in ("FL", "FR", "BL", "BR"): o = O[pre + "fold_" + s]; o.rotation_mode = "XYZ"; o.rotation_euler = (0, (1.5708 if s[1] == "L" else -1.5708), 0)       # (Blender: z up, y back)
            holes(r, "flying")
            for k in (1, 2, 3): o = O[pre + "tail_%d" % k]; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = o.rotation_quaternion @ __import__("mathutils").Quaternion((0, 0, 1), 0.35)
            holes(r, "flying, tail bent")
        if r.name == "Hot":
            for k, a in (("Hot_fire", 0.6283), ("Hot_ice", -0.6283)): o = O[k]; o.rotation_mode = "XYZ"; o.rotation_euler = (0, 0, a)
            holes(r, "shut")
        if r.name == "Nest":
            for k in (1, 2): o = O["Nest_tail_%d" % k]; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = o.rotation_quaternion @ __import__("mathutils").Quaternion((0, 0, 1), 0.2)
            holes(r, "tail bent")
    print("RESULT", os.path.basename(f), "errors", bad)
