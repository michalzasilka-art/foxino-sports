# cl_view.py - the game's view of the climber: from behind and a little below; colour and black silhouette
import bpy, math, os
import numpy as np
from mathutils import Vector


class View:
    def __init__(self, rig, wall_y, holds, w=300, h=360, dist=7.0, low=0.75, side=0.55, tall=1.5, gear=False, ice=False):
        sc = self.sc = bpy.context.scene
        self.rig, self.w, self.h = rig, w, h
        for o in bpy.data.objects:
            pn = o.parent.name if o.parent else ""
            if o.name.startswith(("IceAxe", "Crampon", "Icosphere")) or pn.startswith(("IceAxe", "Crampon")):
                o.hide_render = not gear
                if o.name.startswith("IceAxe"):
                    o.delta_scale = (1.2, 1.3, 1.7)       # (as thick as the game draws them)
        self.props = []
        bpy.ops.mesh.primitive_grid_add(x_subdivisions=2, y_subdivisions=2, size=1, location=(0, wall_y - 0.002, 0.8), rotation=(math.pi / 2, 0, 0))
        wl = bpy.context.object
        wl.scale = (4, 6, 1)
        wl.data.materials.append(self.mat("Ice", (0.50, 0.72, 0.86)) if ice else self.mat("Wall", (0.62, 0.65, 0.66)))
        self.props.append(wl)
        for i in range(-8, 14):                       # rows on the wall, so the rise shows
            bpy.ops.mesh.primitive_cube_add(size=1, location=(0, wall_y - 0.001, i * 0.21575))
            b = bpy.context.object
            b.scale = (4, 0.004, 0.006)
            b.data.materials.append(self.mat("Row", (0.47, 0.5, 0.52)))
            self.props.append(b)
        for x, y, z in holds:
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.045, location=(x, wall_y + 0.012, z))
            b = bpy.context.object
            b.scale = (1.3, 0.8, 0.75)
            b.data.materials.append(self.mat("Hold", (0.75, 0.42, 0.08)))
            self.props.append(b)
        sun = self.sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN"))
        sun.data.energy = 2.6
        sun.rotation_euler = (math.radians(48), math.radians(-18), 0)
        sc.collection.objects.link(sun)
        sc.world = bpy.data.worlds.new("W")
        self.bg = next(n for n in sc.world.node_tree.nodes if n.type == "BACKGROUND") if sc.world.node_tree else None
        if self.bg is None:
            sc.world.use_nodes = True
            self.bg = next(n for n in sc.world.node_tree.nodes if n.type == "BACKGROUND")
        self.bg.inputs[0].default_value = (0.75, 0.8, 0.86, 1)
        self.bg.inputs[1].default_value = 0.8
        cam = self.cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
        sc.collection.objects.link(cam)
        sc.camera = cam
        self.dist, self.low, self.side = dist, low, side
        cam.data.sensor_fit = "VERTICAL"
        cam.data.angle = 2 * math.atan(tall / 2 / dist)
        sc.render.engine = "BLENDER_EEVEE"
        try:
            sc.eevee.taa_render_samples = 12
        except AttributeError:
            pass
        sc.render.resolution_x, sc.render.resolution_y = w, h
        sc.view_settings.view_transform = "Standard"
        self.black = bpy.data.materials.get("Black") or bpy.data.materials.new("Black")
        nt = self.black.node_tree
        nt.nodes.clear()
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs[0].default_value = (0.01, 0.01, 0.02, 1)
        nt.links.new(em.outputs[0], nt.nodes.new("ShaderNodeOutputMaterial").inputs[0])
        self.mats = getattr(rig, 'mats', None) or list(rig.body.data.materials)
        rig.mats = self.mats

    def mat(self, name, col):
        m = bpy.data.materials.get(name)
        if not m:
            m = bpy.data.materials.new(name)
            b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
            b.inputs["Base Color"].default_value = (*col, 1)
            b.inputs["Roughness"].default_value = 0.95
        return m

    def shot(self, tmp, up=0.0, aside=0.0, at=(0, 0, 0.5), eye=None, sil=False, size=None):
        """up: the wall scrolls down by this much (the root's rise) - the rig itself stays at the root"""
        for o in self.props:
            o.hide_render = sil
            o.delta_location.z = -up
            o.delta_location.x = -aside
        A = Vector(at)
        self.cam.location = Vector(eye) if eye else A + Vector((-self.side, self.dist, -self.low))
        self.cam.rotation_euler = (A - self.cam.location).to_track_quat("-Z", "Y").to_euler()
        self.bg.inputs[0].default_value = (1, 1, 1, 1) if sil else (0.75, 0.8, 0.86, 1)
        self.bg.inputs[1].default_value = 1.0 if sil else 0.8
        for i in range(len(self.mats)):
            self.rig.body.data.materials[i] = self.black if sil else self.mats[i]
        for o in bpy.data.objects:
            if o.type == "MESH" and o != self.rig.body and o not in self.props and not o.name.startswith("Icosphere"):
                if "mats" not in o:
                    o["mats"] = [m.name for m in o.data.materials]
                for i, m in enumerate(o["mats"]):
                    o.data.materials[i] = self.black if sil else bpy.data.materials[m]   # (jacket, axes, crampons)
        r = self.sc.render
        w, h = size or (self.w, self.h)
        r.resolution_x, r.resolution_y = w, h
        fp = tmp + "_shot%d.png" % os.getpid()
        r.filepath = fp
        bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(fp)
        a = np.empty(w * h * 4, dtype=np.float32)
        im.pixels.foreach_get(a)
        bpy.data.images.remove(im)
        os.remove(fp)
        return a.reshape(h, w, 4)


def sheet(rows, path, gap=6):
    """rows of equal-height images, first row on top"""
    out = []
    for row in rows:
        h = row[0].shape[0]
        parts = []
        for k, p in enumerate(row):
            if k:
                parts.append(np.ones((h, gap, 4), dtype=np.float32) * np.array([0.2, 0.2, 0.25, 1], dtype=np.float32))
            parts.append(p)
        out.append(np.concatenate(parts, axis=1))
    W = max(r.shape[1] for r in out)
    full = []
    for r in out[::-1]:
        if r.shape[1] < W:
            r = np.concatenate([r, np.ones((r.shape[0], W - r.shape[1], 4), dtype=np.float32)], axis=1)
        full += [r, np.ones((gap, W, 4), dtype=np.float32) * np.array([0.2, 0.2, 0.25, 1], dtype=np.float32)]
    f = np.concatenate(full[:-1], axis=0)
    im = bpy.data.images.new("sheet", f.shape[1], f.shape[0])
    im.pixels.foreach_set(f.astype(np.float32).ravel())
    im.filepath_raw, im.file_format = path, "PNG"
    im.save()
