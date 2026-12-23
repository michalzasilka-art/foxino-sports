"""Rob -> GLB + JSON.
   blender -b --factory-startup -P rob_build.py -- <out.glb> [goal|tennis|none = which clips] [names of single clips ...]"""
import json
import math
import os
import sys

import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rob_geo
import rob_model
from rob_model import AT, BONES, RK_AT, RK_R, build

NAMES = list(BONES)
IDX = {b: i for i, b in enumerate(NAMES)}


def group(b):
    s = b[-1] if b[-1] in "LR" and b not in ("Root",) else ""
    return ("arm" if any(b.startswith(q) for q in ("Shoulder", "Arm", "Fore", "Wrist", "Hand", "Fingers", "Tips", "Thumb")) else "leg" if s else "core") + s


def ao(V, F, A, N):
    """0..1 how closed in each corner is (rays to 9 cm, inside the same limb only)"""
    dirs = []
    for i in range(28):                                           # (even points on a half ball, more of them near the middle)
        z = math.sqrt((i + .5) / 28)
        r, a = math.sqrt(1 - z * z), i * 2.399963
        dirs.append((r * math.cos(a), r * math.sin(a), z))
    trees, out = {}, {}
    gs = [group(a["bone"]) for a in A]
    for g in set(gs):
        trees[g] = BVHTree.FromPolygons([Vector(v) for v in V], [tuple(int(i) for i in f) for f, q in zip(F, gs) if q == g])
    for t, f in enumerate(F):
        for c in range(3):
            k = (f[c], A[t]["grp"])
            if k in out:
                continue
            n = N[k] / max(1e-9, np.linalg.norm(N[k]))
            u = np.cross(n, (0, 1, 0) if abs(n[1]) < .9 else (1, 0, 0))
            u /= np.linalg.norm(u)
            w = np.cross(n, u)
            p = Vector(V[f[c]] + n * .0025)
            hit = 0.0
            for x, y, z in dirs:
                d = trees[gs[t]].ray_cast(p, Vector(u * x + w * y + n * z), .09)
                if d[0] is not None:
                    hit += 1 - .7 * d[3] / .09
            out[k] = min(1.0, max(0.0, hit / len(dirs) - .10) * 1.25)
    return out


def write(path, clips=None, hands="gloves", racket=False):
    B = rob_geo.GLB()
    kids = {b: [] for b in NAMES}
    for b, (p, _) in BONES.items():
        i = B.node(name=b, translation=[float(x) for x in (AT[b] - AT[p] if p else AT[b])])
        assert i == IDX[b]
        if p:
            kids[p].append(i)
    info = dict(triangles={}, parts={})
    top = [IDX["Root"]]
    ibm = np.tile(np.eye(4, dtype=np.float32), (len(NAMES), 1, 1))
    for b in NAMES:
        ibm[IDX[b], 3, :3] = -AT[b]                               # (glTF: columns first)
    skin = dict(joints=list(range(len(NAMES))), skeleton=IDX["Root"], inverseBindMatrices=B.acc(ibm.reshape(-1, 16), "MAT4"))
    B.j["skins"].append(skin)
    for lod in (0, 1, 2):
        P = build(lod, hands)
        n = 0
        for name, G in P.items():
            nm = name + (f"_LOD{lod}" if lod else "")
            O = G.bake(None if name.startswith("Face") or name in ("Screen", "Hatch") else ao)
            tr = sum(len(o["I"]) for o in O.values())
            if not name.startswith("Face"):
                n += tr
            info["parts"][nm] = tr
            if name == "Body":
                m = B.mesh(nm, O, IDX)
                top.append(B.node(name=nm, mesh=m, skin=0))
            else:
                b = {a["bone"] for a in G.A}
                assert len(b) == 1
                b = b.pop()
                for o in O.values():
                    o["P"] = (o["P"] - AT[b]).astype(np.float32)
                kids[b].append(B.node(name=nm, mesh=B.mesh(nm, O, uv=name == "Screen")))
        info["triangles"][f"LOD{lod}"] = n
    if hands != "gloves":
        import rob_pose
        sub = []
        if racket:                                                # (only for my own pictures)
            O = rob_model.stand_in_racket().bake(None)
            for o in O.values():
                o["P"] = ((o["P"] - AT["HandR"] - RK_AT) @ RK_R).astype(np.float32)
                o["N"] = (o["N"] @ RK_R).astype(np.float32)
            sub.append(B.node(name="Racket", mesh=B.mesh("Racket", O)))
        r = dict(name="RacketR", translation=[float(x) for x in RK_AT], rotation=[float(x) for x in rob_pose.quat(RK_R)])
        kids["HandR"].append(B.node(**r, **(dict(children=sub) if sub else {})))
    for b in NAMES:
        if kids[b]:
            B.j["nodes"][IDX[b]]["children"] = kids[b]
    r = B.node(name="Rob", children=top)
    B.j["scenes"][0]["nodes"] = [r]
    if clips:
        import rob_pose
        info["clips"] = rob_pose.write_clips(B, clips, IDX)
        rest = rob_pose.rest_pose(clips)                          # (without any clip he stands as in the first frame of the first clip)
        for b, (q, t) in rest.items():
            B.j["nodes"][IDX[b]]["rotation"] = [float(x) for x in q]
            B.j["nodes"][IDX[b]]["translation"] = [float(x) for x in t]
    B.save(path)
    info["bytes"] = os.path.getsize(path)
    return info


def facts(info):
    """what the games need to know (rob.json)"""
    return dict(
        what="Rob the Robot. y up, he looks to +z, L = his left = +x. Root stays at 0, 0, 0 between his feet in every clip: the game moves him.",
        size=dict(head_top=1.70, heart_top=1.95, shoulders=.95, reach_standing=2.03, forearm_shoots_out=.20),
        triangles=info["triangles"], parts=info["parts"], bones=NAMES,
        nodes=dict(body="Body, Body_LOD1, Body_LOD2 (one skin)", screen="Screen(_LOD1, _LOD2): own UV 0..1, x to HIS right = to the right in the picture, y down", hatch="Hatch(_LOD1, _LOD2): the glowing window", heart="Heart(_LOD1, _LOD2)",
                   faces=[n for n in info["parts"] if n.startswith("Face_")]),
        hand=dict(palm=[0, -.125, .055], ball=[0, -.125, .255], how="points in the HandL / HandR joint: the middle of the palm, and the middle of a ball (r 0.20) that lies in it. Both hands on the ball = the middle between the two"),
        glow=dict(hatch="#FF9A24", heart="#FF2F48", screen="#0D1130", eyes="#C9F3FF"),
        swap=dict(coral=[["#3FC7E4", "#FF6B57"], ["#2FAFD6", "#EE5548"], ["#2788CC", "#D8405A"], ["#3B3398", "#3B3398"], ["#343762", "#343762"], ["#B9C0DC", "#B9C0DC"], ["#FF8A1F", "#2FB8E8"], ["#F4701C", "#1F9AD6"], ["#FFD08A", "#D8F4FF"], ["#D2502C", "#2184C8"], ["#A03050", "#1F5FA8"]]),
        clips=info.get("clips", {}))


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]
    which = a[1] if len(a) > 1 else "none"
    clips = None
    if which != "none":
        import rob_clips
        clips = rob_clips.make(which, a[2:])
    T = which == "tennis"
    info = write(a[0], clips, "robot" if T else "gloves", bool(os.environ.get("ROB_RACKET")))
    with open(os.path.splitext(a[0])[0] + ".json", "w", encoding="utf8", newline="\n") as f:
        json.dump(facts(info), f, indent=1)
    print("ROB", json.dumps({k: v for k, v in info.items() if k != "clips"}))
