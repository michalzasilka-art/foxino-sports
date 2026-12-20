# dt_anim_check.py - plays the darts clips on the SHIPPED rig (verify GLB = climb-<rig>.glb with the two
# clips in place of its own), as a glTF player would, and checks them:
#   1. bone positions match what dt_anim.py planned (the GLB data is right),
#   2. right hand + forearm never touch the head/helmet (real skinned mesh, every sample),
#   3. loop seams (blender-animation loop_check: pops and hitches),
#   4. renders a 6-frame dart_throw strip from behind-right (top) and from the side (bottom).
# blender -b --factory-startup -P dt_anim_check.py -- <verify.glb> <tag> <strip.png|-> <skills_dir>
import bpy, sys, json, math, os
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

A = sys.argv[sys.argv.index("--") + 1:]
SRC, TAG, STRIP, SKILLS = A[0], A[1], A[2], A[3]
sys.path.insert(0, os.path.join(SKILLS, "blender-animation", "scripts"))
import loop_check  # noqa: E402

P = "mixamorig:"
FPS = 60
sc = bpy.context.scene
sc.render.fps = FPS
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
bpy.ops.import_scene.gltf(filepath=SRC)
arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
ad = arm.animation_data
ACT = {n: next(a for a in bpy.data.actions if a.name.startswith(n)) for n in ("dart_throw", "dart_aim")}
EXP = json.load(open(SRC + ".expect.json"))
body = max((o for o in bpy.data.objects if o.type == "MESH" and any(m.type == "ARMATURE" for m in o.modifiers)),
           key=lambda o: len(o.data.vertices))
gn = [g.name[len(P):] if g.name.startswith(P) else g.name for g in body.vertex_groups]
dom = [gn[max(v.groups, key=lambda g: g.weight).group] if v.groups else None for v in body.data.vertices]
HEADS = {"Head", "HeadTop_End"}
hpolys = [list(p.vertices) for p in body.data.polygons if all(dom[i] in HEADS for i in p.vertices)]
hand = [i for i, d in enumerate(dom) if d and (d.startswith("RightHand") or d == "RightForeArm")]
hpoly_hand = [list(p.vertices) for p in body.data.polygons if all(dom[i] and (dom[i].startswith("RightHand") or dom[i] == "RightForeArm") for i in p.vertices)]
RT = Vector((-1, 0, 0))


def use(name):
    ad.action = ACT[name]
    if ad.action_slot is None and ACT[name].slots:
        ad.action_slot = ACT[name].slots[0]


def gap(dg):
    e = body.evaluated_get(dg)
    m = e.to_mesh()
    V = [e.matrix_world @ v.co for v in m.vertices]
    e.to_mesh_clear()
    hb = BVHTree.FromPolygons(V, hpolys)
    best = 9.0
    for i in hand:
        q = V[i]
        loc, nrm, _, d = hb.find_nearest(q)
        o, hits = q.copy(), 0
        for _ in range(24):
            l2, n2, _, _ = hb.ray_cast(o, RT)
            if l2 is None:
                break
            hits += 1
            o = l2 + RT * 1e-5
        best = min(best, -d if hits % 2 else d)
    touch = len(hb.overlap(BVHTree.FromPolygons(V, hpoly_hand)))
    return best, touch


report = {"tag": TAG}
for name, step in (("dart_throw", 1), ("dart_aim", 2)):
    use(name)
    exp = EXP[name]
    err, gmin, gat, touches = 0.0, 9.0, None, 0
    for k, ex in enumerate(exp):
        f = k * step
        sc.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        for n, v in ex.items():
            err = max(err, (arm.matrix_world @ arm.pose.bones[P + n].head - Vector(v)).length)
        g, t = gap(dg)
        touches += t
        if g < gmin:
            gmin, gat = g, round(f / FPS, 3)
    last = (len(exp) - 1) * step
    lc = loop_check.run(object=arm.name, action=ACT[name].name, frames=(0, last))
    report[name] = {"planned_vs_played_max_m": round(err, 6), "min_hand_head_gap_m": round(gmin, 4), "at_s": gat,
                    "tri_touches": touches, "loop": {k: lc[k] for k in lc if k in ("ok", "pop", "hitch", "worst_pop", "worst_hitch", "max_pop_deg", "max_pop_m", "max_hitch")} or lc}
print("@@CHECK", json.dumps(report))

# ---------------------------------------------------------------- strip render
if STRIP != "-":
    for o in bpy.data.objects:
        pn = o.parent.name if o.parent else ""
        if o.name.startswith(("IceAxe", "Crampon", "Icosphere")) or pn.startswith(("IceAxe", "Crampon")):
            o.hide_render = True
    bpy.ops.mesh.primitive_plane_add(size=8, location=(0, 0, 0))
    fl = bpy.context.object
    fm = bpy.data.materials.new("Floor")
    fm.diffuse_color = (0.78, 0.82, 0.86, 1)
    bs = fm.node_tree.nodes.get("Principled BSDF") or next(n for n in fm.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bs.inputs["Base Color"].default_value = (0.62, 0.68, 0.74, 1)
    bs.inputs["Roughness"].default_value = 0.9
    fl.data.materials.append(fm)
    sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN"))
    sun.data.energy = 3.2
    sun.rotation_euler = (math.radians(50), 0, math.radians(200))
    sc.collection.objects.link(sun)
    sc.world = bpy.data.worlds.new("W")
    sc.world.color = (0.62, 0.7, 0.8)
    sc.world.use_nodes = True
    bg = next(n for n in sc.world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value = (0.62, 0.7, 0.8, 1)
    bg.inputs[1].default_value = 0.9
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = 1.22
    sc.render.engine = "BLENDER_EEVEE"
    try:
        sc.eevee.taa_render_samples = 24
    except AttributeError:
        pass
    sc.render.resolution_x, sc.render.resolution_y = 360, 480
    sc.render.film_transparent = False
    sc.view_settings.view_transform = "Standard"
    C = Vector((0, -0.1, 0.5))
    VIEWS = [Vector((-0.72, 1.0, 0.42)), Vector((-1.0, -0.02, 0.1))]
    TIMES = [0.0, 0.28, 0.38, 0.45, 0.54, 0.65]
    use("dart_throw")
    tmp = os.path.dirname(STRIP) or "."
    panels = []
    for vi, v in enumerate(VIEWS):
        row = []
        cam.location = C + v.normalized() * 4.0
        cam.rotation_euler = (C - cam.location).to_track_quat("-Z", "Y").to_euler()
        for t in TIMES:
            sc.frame_set(int(round(t * FPS)))
            fp = os.path.join(tmp, "_p_%s_%d_%03d.png" % (TAG, vi, int(t * 100)))
            sc.render.filepath = fp
            bpy.ops.render.render(write_still=True)
            im = bpy.data.images.load(fp)
            a = np.empty(360 * 480 * 4, dtype=np.float32)
            im.pixels.foreach_get(a)
            row.append(a.reshape(480, 360, 4))
            bpy.data.images.remove(im)
            os.remove(fp)
        panels.append(row)
    gapc = np.ones((480, 6, 4), dtype=np.float32)
    rows = []
    for row in panels:
        parts = []
        for k, p in enumerate(row):
            parts.append(p)
            if k < len(row) - 1:
                parts.append(gapc)
        rows.append(np.concatenate(parts, axis=1))
    hg = np.ones((6, rows[0].shape[1], 4), dtype=np.float32)
    full = np.concatenate([rows[1], hg, rows[0]], axis=0)   # pixel rows run bottom-up: behind-right on top
    H, Wd = full.shape[:2]
    out = bpy.data.images.new("strip", Wd, H)
    out.pixels.foreach_set(full.ravel())
    out.filepath_raw = STRIP
    out.file_format = "PNG"
    out.save()
    print("@@STRIP", STRIP, Wd, H)
