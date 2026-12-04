"""FoxSports winter podium, SOLO model (one gold block, no coin, no number).

Headless:  blender -b --factory-startup -P podium_solo_build.py -- <out.blend> <out.glb> <tmp_dir>
Builds a clean scene with the shared podium_style.py (same materials, plate, body, lights and snow as the
duo), saves the .blend (orphans purged) and exports a plain GLB.

Contract (BRIEF-podium-winter.md): 1.0 wide x 1.05 high x 0.9 deep, front +Z (Blender -Y), origin at the
ground centre; "Stand_1" empty at the top centre of the plate; "Face_1" quad + material "Face_1" with
0-1 UVs seen from the front; all bulbs in one mesh "glow". Without a coin, Face_1 runs from just
under the middle bulb down to the top of the base snow drift.
"""
import json
import os
import sys

import bmesh
import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import podium_style as PS  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT_BLEND, OUT_GLB, TMP = args[0], args[1], args[2]

# ---------------------------------------------------------------- solo-only sizes (metres)
WIDTH, HEIGHT = 1.00, 1.05
FACE_BULB_GAP = 0.035      # gap between the middle bulb and the top of Face_1
FACE_DRIFT_GAP = 0.015     # Face_1 bottom stays this far above the drift top at the front panel

# ---------------------------------------------------------------- clean scene
for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob)
for coll in (bpy.data.meshes, bpy.data.materials, bpy.data.cameras, bpy.data.lights, bpy.data.curves):
    for d in list(coll):
        if d.users == 0:
            coll.remove(d)
sc = bpy.context.scene
sc.unit_settings.system = "METRIC"
sc.unit_settings.scale_length = 1.0

M = PS.materials()
img = PS.placeholder_image(path=os.path.join(TMP, "face_placeholder.jpg"))

root = PS.link(bpy.data.objects.new("Podium_Solo", None))
root.empty_display_type = "PLAIN_AXES"

px0, px1 = -WIDTH / 2, WIDTH / 2
bx0, bx1 = px0 + PS.BODY_INSET, px1 - PS.BODY_INSET
pb = HEIGHT - PS.PLATE_T
top = pb + PS.BODY_SINK

PS.body("Block_1", bx0, bx1, top, M["navy"], parent=root)
PS.plate("Plate_1", px0, px1, HEIGHT, M["gold"], parent=root)
pnx0, pnx1, pnz0, pnz1, py = PS.body_panel(bx0, bx1, top)

wire_bm, glow_bm, mid_bottom = PS.light_string(bx0 + PS.WIRE_END_IN, bx1 - PS.WIRE_END_IN, pb, py)

# snow (both plate ends; drift on the front and both open sides)
snow_parts = [PS.snow_mesh("snowtop1", PS.plate_snow_blobs(px0, px1, HEIGHT, ("L", "R"), seed=7), target_tris=1300),
              PS.snow_mesh("snowbase1", PS.base_drift_blobs(bx0, bx1, ("F", "L", "R"), seed=13),
                           target_tris=1100, z_cut=0.0)]
snow_bm = bmesh.new()
for sbm in snow_parts:
    PS.append_bm(snow_bm, sbm)

# drift top in front of the panel (inside the Face_1 x range) -> Face_1 bottom above it
fx0, fx1 = bx0 + PS.BODY_R + PS.FACE_SIDE, bx1 - PS.BODY_R - PS.FACE_SIDE
drift_top = max((v.co.z for v in snow_bm.verts
                 if fx0 <= v.co.x <= fx1 and v.co.y < py and v.co.z < 0.4), default=0.0)
fz0 = max(PS.FACE_BOTTOM, drift_top + FACE_DRIFT_GAP)
fz1 = mid_bottom - FACE_BULB_GAP

fmat = PS.face_material("Face_1", img)
PS.face_quad("Face_1", fx0, fx1, fz0, fz1, py - PS.FACE_GAP, fmat, parent=root)

st = PS.link(bpy.data.objects.new("Stand_1", None), parent=root)
st.empty_display_type = "ARROWS"
st.empty_display_size = 0.15
st.location = ((px0 + px1) / 2, 0.0, HEIGHT)

wire = PS.mesh_object("Wire", wire_bm, [M["gold"]], smooth_angle=50, parent=root)
PS.box_uv(wire.data, scale=8.0)
glow = PS.mesh_object("glow", glow_bm, [M["glow"]], smooth_angle=80, parent=root)
PS.box_uv(glow.data, scale=8.0)
snow = PS.mesh_object("Snow", snow_bm, [M["snow"]], parent=root)
PS.box_uv(snow.data, scale=2.0)

PS.smart_uv([o for o in root.children if o.type == "MESH" and not o.name.startswith("Face_")])

# unused shared materials (silver, coin fields) must not stay in the file
for key in ("silver", "silver_deep", "gold_deep"):
    if M[key].users == 0:
        bpy.data.materials.remove(M[key])

# ---------------------------------------------------------------- save + export
bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND, compress=True)
bpy.ops.export_scene.gltf(filepath=OUT_GLB, export_format="GLB", export_apply=True, export_yup=True,
                          export_cameras=False, export_lights=False, export_extras=False,
                          export_texcoords=True, export_normals=True, export_tangents=False)
dg = bpy.context.evaluated_depsgraph_get()
tris = {}
for ob in bpy.data.objects:
    if ob.type == "MESH":
        me = ob.evaluated_get(dg).to_mesh()
        tris[ob.name] = sum(len(p.vertices) - 2 for p in me.polygons)
        ob.evaluated_get(dg).to_mesh_clear()
info = {"plate_x": [px0, px1], "body_x": [bx0, bx1], "height": HEIGHT, "mid_bulb_bottom": mid_bottom,
        "drift_top_front": drift_top, "face": [fx0, fx1, fz0, fz1], "face_y": py - PS.FACE_GAP}
print("@@BUILD@@" + json.dumps({"tris": tris, "total": sum(tris.values()), "info": info}))
