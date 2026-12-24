"""cg_notes.py <parcels.json> <PARCELS.md>: PARCELS-head.md + the table of all pieces, made from the json (Blender C)"""
import json, os, sys
J = json.load(open(sys.argv[1], encoding="utf8")); H = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "PARCELS-head.md"), encoding="utf8").read()
n = lambda v: f"{round(v, 2):g}"; vec = lambda v: "(" + ", ".join(n(x) for x in v) + ")"
near = [k for k in J if not k.endswith("-far")]; out = [H.rstrip(), "", "## All pieces", "Size = width x height x depth in metres; \"bottom\" only where it is not on the ground. Tint: what `color` or the ground colour dyes.", "", "| piece | near | far | size | bottom | tint |", "|---|---|---|---|---|---|"]
for k in near:
    p = J[k]; f = J.get(k + "-far"); a, b = p["min"], p["max"]
    out.append(f"| `{k}` | {p['tris']:,} | {format(f['tris'], ',') if f else 'same'} | {' x '.join(n(b[i] - a[i]) for i in range(3))} | {n(a[1]) if abs(a[1]) > .02 else ''} | {', '.join(p.get('tint') or []) or 'own colours'} |")
out += ["", "## Nodes that move", "Angles in radians. \"Sits at\" = the axis, in the piece's own metres.", "", "| piece | node | sits at | moves | from | to |", "|---|---|---|---|---|---|"]
def seat(p, node):   # kids hold the place in the piece or in their parent: as in the file
    return vec(p["kids"][node]) if node in p.get("kids", {}) else ""
for k in near:
    p = J[k]; done = set()
    for node, how, ax, a, b in p.get("moves", []): done.add(node); out.append(f"| `{k}` | `{node}` | {seat(p, node)} | {how}.{ax} | {n(a)} | {n(b)} |")
    for node in p.get("kids", {}):
        if node not in done: out.append(f"| `{k}` | `{node}` | {seat(p, node)} | {'rotation.x (lid)' if node.endswith('-upper') else 'rotation.y, .x (looks)' if '-eye-' in node else 'visible' if '-tape-' in node else 'picture sign' if node.endswith('-face') else ''} | | |")
out += ["", "## Grips for both hands", "Four places of the rubber: left and right hand at the front (-z), then at the back (+z). Tray = where the origin of the tray of touch.glb sits in the parcel.", "", "| piece | grips (x, y, z) | tray front | tray back | lift |", "|---|---|---|---|---|"]
for k in near:
    p = J[k]
    if "grips" in p: out.append(f"| `{k}` | {' '.join(vec(g) for g in p['grips'])} | {vec(p['tray']['front'])} | {vec(p['tray']['back'])} | {n(p['lift'])} |")
out += ["", "## Places for words", "", "| piece | places |", "|---|---|"]
for k in near:
    if J[k].get("spots"): out.append(f"| `{k}` | {' · '.join(f'{w} {vec(v)}' for w, v in J[k]['spots'].items())} |")
open(sys.argv[2], "w", encoding="utf8", newline="\n").write("\n".join(out) + "\n"); print("NOTES", len(near), "pieces ->", sys.argv[2].replace("\\", "/").split("/")[-1])
