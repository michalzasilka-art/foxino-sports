"""blender -b --factory-startup -P qa.py -- <folder of plain *.glb> [names]      the asset gate for these pieces: the skill's qa_check.py on every GLB, and a check of my own (do faces and normals agree, empty or huge faces, NaN)"""
import glob
import json
import os
import runpy
import sys
import io
import contextlib
import bpy
import numpy as np
D, *NAMES = sys.argv[sys.argv.index("--") + 1:]
S = os.path.expanduser("~/.claude/skills/blender-asset-qa/scripts")
sys.path.insert(0, S)
for f in sorted(glob.glob(os.path.join(D, "*.glb"))):
    n = os.path.splitext(os.path.basename(f))[0]
    if NAMES and n not in NAMES:
        continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=f)
    bad = {}
    for o in [o for o in bpy.data.objects if o.type == "MESH"]:
        me = o.data
        me.calc_loop_triangles()
        P = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", P)
        P = P.reshape(-1, 3)
        T = np.array([t.vertices for t in me.loop_triangles])
        N = np.array([t.split_normals for t in me.loop_triangles]).mean(1)
        c = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
        a = np.linalg.norm(c, axis=1) / 2
        wrong = int(((c * N).sum(1) < 0)[a > 1e-4].sum())
        if wrong or (a < 1e-7).any() or not np.isfinite(P).all():
            bad[o.name] = dict(faces_against_normals=wrong, empty=int((a < 1e-7).sum()), nan=int((~np.isfinite(P)).sum()))
    obs = [o.name for o in bpy.data.objects if o.type == "MESH" and "_LOD1" not in o.name]
    sys.argv = ["blender", "--", "--no-uv", "--eps", "0.003", "--objects", *obs]
    out = io.StringIO()
    try:
        with contextlib.redirect_stdout(out):
            runpy.run_path(os.path.join(S, "qa_check.py"), run_name="__main__")
    except SystemExit:
        pass
    except Exception as e:
        out.write(repr(e))
    t = out.getvalue()
    i = t.find("{")
    try:
        J = json.JSONDecoder().raw_decode(t[i:])[0]
        cut = lambda v: json.dumps(v)[:int(os.environ.get("LONG", 260))]
        print("QA", n, "own:", bad or "ok", "| errors", len(J["errors"]), cut(J["errors"]) if J["errors"] else "", "| z-fights", cut(J["zfighting"]), "| back to back", cut(J["back_to_back"]), flush=True)
    except Exception as e:
        print("QA", n, "own:", bad or "ok", "| skill:", t[:600], flush=True)
