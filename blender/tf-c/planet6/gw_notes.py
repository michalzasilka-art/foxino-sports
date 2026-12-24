"""gw_notes.py <giant.json> <GIANT.md>: GIANT-head.md + the tables of all pieces, nodes and surfaces, made from the json (Blender C)"""
import json, os, sys
J = json.load(open(sys.argv[1], encoding="utf8")); out = [open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "GIANT-head.md"), encoding="utf8").read().rstrip(), ""]
n = lambda v: f"{round(v, 2) + 0:g}"; vec = lambda v: "(" + ", ".join(n(x) for x in v) + ")"
near = [k for k, p in J.items() if isinstance(p, dict) and "tris" in p and not k.endswith(("-far", "-low"))]
out += ["## All pieces", "Size = width x height x depth in metres. Tint: what `color` / `colour` dyes. Three numbers in \"far\" = far / Low far (only the giant).", "", "| piece | near | far | size | from y | tint | what it is |", "|---|---|---|---|---|---|---|"]
for k in near:
    p = J[k]; f = [f"{J[k + e]['tris']:,}" for e in ("-far", "-low") if k + e in J]; a, b = p["min"], p["max"]
    out.append(f"| `{k}` | {p['tris']:,} | {' / '.join(f) or 'same'} | {' x '.join(n(b[i] - a[i]) for i in range(3))} | {n(a[1])} | {', '.join(p.get('tint') or []) or 'own colours'} | {p.get('what', 'a third of the giant, only with giant.js')} |")
out += ["", "## Nodes that move", "\"Sits at\" = the place of the node in the metres of the whole piece while everything hangs straight. The nodes of the giant are moved by giant.js.", "", "| piece | node | sits at | how it moves |", "|---|---|---|---|"]
for k in near:
    p = J[k]
    for q, at in p.get("kids", {}).items():
        if k == "cord" and q != "cord-1" and q != "cord-2": continue
        out.append(f"| `{k}` | `{q}` | {vec(at)} | {p.get('moves', {}).get(q, 'giant.js' if k.startswith('giant') else 'makeCord' if k == 'cord' else 'stays (no shadow)' if 'bubble' in q else '')} |")
out += ["", "## Places for both hands", "", "| piece | hold |", "|---|---|"]
for k in near:
    if J[k].get("hold"): out.append(f"| `{k}` | {json.dumps(J[k]['hold'])} |")
out += ["", "## Where one can stand", "Of the pieces: metres in the piece, all corners are in the json (`walk`). Of the giant: where the middle is while he sleeps (`J.walk`, `G.ground(id)` gives it now).", "", "| surface | part | asleep: x, y, z | wide x deep | tilt |", "|---|---|---|---|---|"]
for w in J["walk"]:
    a = w["asleep"]; out.append(f"| `{w['id']}` | `{w['node']}` | {vec(a['at'])} | {n(a['w'])} x {n(a['d'])} | {n(a['tilt'])} |")
open(sys.argv[2], "w", encoding="utf8", newline="\n").write("\n".join(out) + "\n"); print("NOTES", len(near), "pieces")
