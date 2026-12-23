"""python notes.py <kit.json> <out.md>...   KIT.md = KIT-head.md + the table of all pieces (the head lies beside the first out file: X.md takes X-head.md)"""
import json, sys, os
J = json.load(open(sys.argv[1], encoding="utf8")); h = open(os.path.abspath(sys.argv[2])[:-3] + "-head.md", encoding="utf8").read(); R = ["## All pieces", "| piece | near | far | size x, y, z |", "|---|---|---|---|"]
for n, v in J.items():
    if n.endswith("-far"): continue
    f = J.get(n + "-far"); R.append(f'| {n} | {v["tris"]} | {f["tris"] if f else "-"} | {" x ".join(f"{b - a:.2f}" for a, b in zip(v["min"], v["max"]))} |')
for o in sys.argv[2:]: open(o, "w", encoding="utf8", newline="\n").write(h + "\n".join(R) + "\n")
