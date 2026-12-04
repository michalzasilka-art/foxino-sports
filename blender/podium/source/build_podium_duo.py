"""FoxSports winter podium, DUO model (2nd place left, 1st place right).

Headless:  blender -b --factory-startup -P build_podium_duo.py -- <out.blend> <out.glb> <tmp_dir>
Builds a clean scene with podium_style.py, saves the .blend (orphans purged) and exports a plain GLB.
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

# ---------------------------------------------------------------- layout
#   place: (width, height, plate material, coin material)
BLOCKS = {2: (0.95, 0.80, M["silver"], M["silver_deep"]), 1: (1.00, 1.05, M["gold"], M["gold_deep"])}
total = BLOCKS[2][0] + BLOCKS[1][0]
xl = -total / 2
seam = xl + BLOCKS[2][0]            # x where the two blocks touch
plates = {2: (xl, seam), 1: (seam, total / 2)}
bodies = {2: (xl + PS.BODY_INSET, seam - PS.SEAM_GAP / 2),
          1: (seam + PS.SEAM_GAP / 2, total / 2 - PS.BODY_INSET)}

root = PS.link(bpy.data.objects.new("Podium_Duo", None))
root.empty_display_type = "PLAIN_AXES"

wire_bm, glow_bm = bmesh.new(), bmesh.new()
snow_parts = []
info = {}
for place in (2, 1):
    w, h, metal, field = BLOCKS[place]
    px0, px1 = plates[place]
    bx0, bx1 = bodies[place]
    pb = h - PS.PLATE_T
    top = pb + PS.BODY_SINK
    PS.body(f"Block_{place}", bx0, bx1, top, M["navy"], parent=root)
    PS.plate(f"Plate_{place}", px0, px1, h, metal, parent=root)
    pnx0, pnx1, pnz0, pnz1, py = PS.body_panel(bx0, bx1, top)
    cx = (bx0 + bx1) / 2
    wb, bb, mid_bottom = PS.light_string(bx0 + PS.WIRE_END_IN, bx1 - PS.WIRE_END_IN, pb, py)
    PS.append_bm(wire_bm, wb)
    PS.append_bm(glow_bm, bb)
    r = PS.COIN_R[place]
    zc = mid_bottom - PS.COIN_GAP - r
    med, r, ext = PS.medal(f"Medal_{place}", place, cx, zc, py, metal, field_mat=field, parent=root)
    fz1 = zc - r - PS.FACE_TOP_GAP
    fx0, fx1 = bx0 + PS.BODY_R + PS.FACE_SIDE, bx1 - PS.BODY_R - PS.FACE_SIDE
    fmat = PS.face_material(f"Face_{place}", img)
    PS.face_quad(f"Face_{place}", fx0, fx1, PS.FACE_BOTTOM, fz1, py - PS.FACE_GAP, fmat, parent=root)
    st = PS.link(bpy.data.objects.new(f"Stand_{place}", None), parent=root)
    st.empty_display_type = "ARROWS"
    st.empty_display_size = 0.15
    st.location = ((px0 + px1) / 2, 0.0, h)
    # snow
    ends = ("L", "R")
    snow_parts.append(PS.snow_mesh(f"snowtop{place}", PS.plate_snow_blobs(px0, px1, h, ends, seed=place * 7),
                                   target_tris=1300))
    sides = ("F", "L") if place == 2 else ("F", "R")
    snow_parts.append(PS.snow_mesh(f"snowbase{place}", PS.base_drift_blobs(bx0, bx1, sides, seed=place * 13),
                                   target_tris=900, z_cut=0.0))
    info[place] = {"plate_x": [px0, px1], "body_x": [bx0, bx1], "height": h, "coin_z": zc, "coin_r": r,
                   "face": [fx0, fx1, PS.FACE_BOTTOM, fz1], "digit_ext": list(ext)}

wire = PS.mesh_object("Wire", wire_bm, [M["gold"]], smooth_angle=50, parent=root)
PS.box_uv(wire.data, scale=8.0)
glow = PS.mesh_object("glow", glow_bm, [M["glow"]], smooth_angle=80, parent=root)
PS.box_uv(glow.data, scale=8.0)
snow_bm = bmesh.new()
for sbm in snow_parts:
    PS.append_bm(snow_bm, sbm)
snow = PS.mesh_object("Snow", snow_bm, [M["snow"]], parent=root)
PS.box_uv(snow.data, scale=2.0)

PS.smart_uv([o for o in root.children if o.type == "MESH" and not o.name.startswith("Face_")])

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
print("@@BUILD@@" + json.dumps({"tris": tris, "total": sum(tris.values()), "info": info}))
