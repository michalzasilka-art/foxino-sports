"""Checks on the finished pieces: blender-asset-qa on every piece and light version; rays from all sides at the things that stand free; then the whole river with the new pieces in their places,
looked at from everywhere the lens can be: every ray that meets a new piece must meet its front side (three.js draws no backs).
    blender -b --factory-startup --threads 4 -P aq_qa.py -- <aqua3-full.glb> <aqua3.json> <aqua-map3.glb> [part of a name]"""
import json, math, os, random, sys
import bpy
from mathutils import Matrix, Vector as V
from mathutils.bvhtree import BVHTree

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.expanduser("~/.claude/skills/blender-asset-qa/scripts"))
import qa_check  # noqa: E402
from course import Course  # noqa: E402

a = sys.argv[sys.argv.index("--") + 1:]
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
bpy.ops.import_scene.gltf(filepath=a[0])
bpy.context.view_layer.update()
J, K = json.load(open(a[1])), Course()
names = sorted(o.name for o in bpy.data.objects if o.type == 'MESH' and (len(a) < 4 or a[3] in o.name))
FREE = ('Arch', 'Cross', 'Rail', 'Flag')
bad, geo = 0, {}


def mesh(n):
    if n not in geo:
        o = bpy.data.objects[n]
        geo[n] = ([o.matrix_world @ v.co for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons], [o.data.materials[p.material_index].name.startswith('M_ToyCloth') for p in o.data.polygons])   # (cloth: the game draws both sides)
    return geo[n]


for n in names:
    r = qa_check.run(objects=[n], profile="game", tol=0.004)
    e = [str(x)[:260] for x in r["errors"] if "no UV map" not in str(x)]
    w = [str(x)[:170] for x in r["warnings"]]
    P, F, cloth = mesh(n)
    back = seen = 0
    if n.startswith(FREE):
        t, rnd = BVHTree.FromPolygons(P, F), random.Random(1)
        lo, hi = (V([f(p[i] for p in P) for i in range(3)]) for f in (min, max))
        c, R = (lo + hi) / 2, (hi - lo).length / 2
        for i in range(40000):
            d = V((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized()
            u = d.orthogonal().normalized()
            s = c + d * R * 2 + (u * rnd.uniform(-1, 1) + d.cross(u) * rnd.uniform(-1, 1)) * R
            h = t.ray_cast(s, -d)
            if h[0] is None or s.z < 0.1 or h[0].z < 0.1:           # (from under the ground one would see the open foot)
                continue
            seen += 1
            back += h[1].dot(d) < -1e-4 and not cloth[h[2]]
    ok = not e and back <= seen * (0.012 if "LOD" in n else 0.004)
    bad += not ok
    print("QA", "ok  " if ok else "FAIL", n, len(F), "backs", back, "/", seen, "E", e, "W", w)
if len(a) < 4:
    for o in list(bpy.data.objects):
        o.name = 'new:' + o.name
    bpy.ops.import_scene.gltf(filepath=a[2])
    MV, MF, MW = [], [], []
    for o in bpy.data.objects:
        if o.type == 'MESH' and not o.name.startswith(('new:', 'Lagoon', 'Waterfalls')):
            b = len(MV)
            MV += [o.matrix_world @ v.co for v in o.data.vertices]
            MF += [tuple(b + i for i in p.vertices) for p in o.data.polygons]
            MW += ['map'] * len(o.data.polygons)
    road, GAP = [K.route2(u, 0) for u in range(568)], [(55.15, 75.65), (175.45, 194.05), (336.75, 356.05), (454.38, 477.98)]
    for lod in (0, 1, 2):
        PV, PF, who = list(MV), list(MF), list(MW)
        for n, P in J['pieces'].items():
            v, f, c2 = mesh(next(n + s for s in [f'_LOD{k}' if k else '' for k in range(lod, -1, -1)] if n + s in geo))
            for q in P['places']:
                x, z = K.route2(q['u'], -q.get('r', 0))
                m = Matrix.Translation((x, -z, q.get('y', 0))) @ Matrix.Rotation(math.pi / 2 - K.angle(K.old(q['u'])[0]) + q.get('turn', 0), 4, 'Z') @ Matrix.Scale(q.get('k', 1), 4)
                b = len(PV)
                PV += [m @ p for p in v]
                PF += [tuple(i + b for i in t) for t in f]
                who += ['cloth' if x else n for x in c2]
        t, rnd = BVHTree.FromPolygons(PV, PF), random.Random(3)
        back, hits, at, by = 0, 0, {}, {}
        for i in range(260000):
            u = rnd.choice((rnd.uniform(40, 86), rnd.uniform(84, 130), rnd.uniform(325, 362), rnd.uniform(470, 603), rnd.uniform(160, 200), rnd.uniform(440, 485)))
            r, y = rnd.uniform(-5, 5), rnd.uniform(0.6, 9.5)
            x, z = K.route2(u % 567.72, -r)
            e, d = V((x, -z, y)), V((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(-0.15, 0.6))).normalized()
            h = t.ray_cast(e, d)
            if h[0] is None or who[h[2]] == 'map':
                continue
            if h[0].z < -0.02:                                     # under the river's water, which hides it, but not where the line goes down between two falls
                w = e + d * (e.z / -d.z)
                g = [(abs((V((x2, -z2, 0)) - w).length), u2) for u2 in range(568) for x2, z2 in [road[u2]]]
                r2, u2 = min(g)
                if r2 > 10.2 or not any(a2 + 1 < u2 < b2 - 1 for a2, b2 in GAP):
                    continue
            hits += 1
            if h[1].dot(d) > 1e-4 and who[h[2]] != 'cloth':
                q = t.ray_cast(e, -d)                              # (the eye itself stood inside a thing?)
                if q[0] is not None and q[1].dot(d) < 0 and who[q[2]] == who[h[2]]:
                    continue
                k = (who[h[2]], round(u), round(r), round(y), tuple(round(c, 1) for c in h[0]))
                back += 1
                by[k[0]] = by.get(k[0], 0) + 1
                at.setdefault(k[0], []).append(k[1:])
        bad += back > hits * 0.003
        print("RIVER version", lod, "triangles", len(PF) - len(MF), "rays on new things", hits, "backs", back, by, {k: v[:4] for k, v in at.items()})
print("QA total", len(names), "failed", bad)
