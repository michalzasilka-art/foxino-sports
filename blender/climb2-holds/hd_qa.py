"""QA + review shots for climb2-holds: blender -b <climb2-holds.blend> -P hd_qa.py -- --out <dir> [--shots] [--modes material]
Every mesh is checked on its own (blender-asset-qa, game profile)."""
import bpy, sys, os, json
sys.path.insert(0, os.path.expanduser(r"~/.claude/skills/blender-asset-qa/scripts"))
import qa_check, review_shots
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def arg(k, d=None):
    return argv[argv.index(k) + 1] if k in argv else d
OUT = arg("--out"); os.makedirs(OUT, exist_ok=True)
res = {}
for o in [o for o in bpy.data.objects if o.type == "MESH"]:
    res[o.name] = qa_check.run(objects=[o.name], profile="game", eps=float(arg("--eps", "0.0005")))
    if "--shots" in argv:
        for mode in (arg("--modes") or "material").split(","):
            review_shots.run(objects=[o.name], out=os.path.join(OUT, f"{o.name}-{mode}.png"), mode=mode, res=420)
print("@@JSON@@" + json.dumps(res, default=str))
