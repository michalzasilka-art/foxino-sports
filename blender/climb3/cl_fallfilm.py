# cl_fallfilm.py - the big fall in one go, as the game plays it: the hold breaks, the drop, the slide down the rope (the wall runs past), the ledge, standing.
#   CLIMBER=rob blender -b --factory-startup -P cl_fallfilm.py -- <climber.glb> <out folder> <tag> climb|ice
# <tag>-fall.mp4, 60 fps: colour, silhouette, the real size
import os
import shutil
import sys
A = sys.argv[sys.argv.index("--") + 1:]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from mathutils import Vector
import cl_moves as M
import cl_rig
import cl_view

GLB, OUT, TAG, PRE = A[:4]
ice, FPS, STEP, H = PRE == "ice", 60, 0.21575, 560
R = cl_rig.Rig(GLB)
WALL = M.WALL_ICE if ice else M.WALL
v = cl_view.View(R, WALL, [], gear=ice, ice=ice, tall=1.75)
bpy.ops.mesh.primitive_cylinder_add(radius=.008, depth=1)
rope = bpy.context.object
rope.data.materials.append(v.mat("Rope", (.95, .7, .2)))
rope.rotation_mode = "QUATERNION"
bpy.ops.mesh.primitive_cube_add(size=1)
edge = bpy.context.object
edge.scale = (4, .148, .2)
edge.data.materials.append(v.mat("Up", (.5, .62, .4)))

# the frames: clip, time, how far the wall has run, the wall's depth, the camera's height
S, D = PRE + "_fall_start_L", PRE + "_drop_L"
sh = M.SHIFT[(PRE + "_fall", PRE + "_fall_land")]
F, n = [], 0
for i in range(int(.32 * FPS)):
    F.append([D, i / FPS, None, 0])
for i in range(int(M.CLIPS[S][0] * FPS)):
    F.append([S, i / FPS, None, 0])
up, N = -1.167 / 1.69, 2 * FPS
for i in range(N):
    t = i / FPS
    F.append([PRE + "_fall", t % 1.0, up, 0])
    up -= 3.6 * min(1, t / .4, .3 + (2 - t) / .35 * .7) / FPS
END = up
for i in range(int(.5 * FPS)):
    F.append([PRE + "_fall_land", i / FPS, up, 1])
for i in range(int(1.0 * FPS)):
    F.append(["ledge_stand", .75 + i / FPS * .8 if i > 6 else 0.0, up, 1])
d = "%s/_ff_%d" % (OUT, os.getpid())
os.makedirs(d)
DY = M.LEDGE["wall"] - WALL
for k, (c, t, run, land) in enumerate(F):
    p, rise = M.CLIPS[c][2](t)
    G, Hp, X, info = R.show(p, rise)
    h = Hp["Hips"]
    top = rise if run is None else run
    cz = .50 if not land else None
    if land:
        x = min(1, (k - next(i for i, f in enumerate(F) if f[3])) / 30)
        x = x * x * (3 - 2 * x)
        cz = (.50 - sh[2]) * (1 - x) + (M.LEDGE["top"] + .46) * x
    a, b = Vector((0, h.y - .047, h.z)), Vector((0, h.y - .078, h.z + 1.4))
    rope.location, rope.scale, rope.rotation_quaternion = (a + b) / 2, (1, 1, (b - a).length), (b - a).to_track_quat("Z", "Y")
    edge.location = (0, M.LEDGE["wall"] + .074 - (0 if land else DY), M.LEDGE["top"] - .1 + (0 if land else sh[2] - (top - END)))
    for o in v.props:
        o.delta_location.y = DY if land else 0
    kw = dict(up=(top + (sh[2] if land else 0)) % STEP, at=(0, 0, cz))
    rope.hide_render = edge.hide_render = False
    x1 = v.shot(d + "/", size=(420, H), **kw)
    x3 = v.shot(d + "/", size=(104, 134), **kw)
    rope.hide_render = edge.hide_render = True
    x2 = v.shot(d + "/", sil=True, size=(420, H), **kw)
    s = np.ones((H, 160, 4), np.float32)
    y0, z0 = (H - x3.shape[0]) // 2, (160 - x3.shape[1]) // 2
    s[y0:y0 + x3.shape[0], z0:z0 + x3.shape[1]] = x3
    f = np.concatenate([x1, x2, s], axis=1)
    im = bpy.data.images.new("f", f.shape[1], f.shape[0])
    im.pixels.foreach_set(f.ravel())
    im.filepath_raw, im.file_format = "%s/%04d.png" % (d, k), "PNG"
    im.save()
    bpy.data.images.remove(im)
s2 = bpy.data.scenes.new("Edit")
s2.render.fps = FPS
s2.render.resolution_x, s2.render.resolution_y = 1000, H
s2.view_settings.view_transform = "Standard"
st = s2.sequence_editor_create().strips.new_image("f", d + "/0000.png", 1, 1)
for k in range(1, len(F)):
    st.elements.append("%04d.png" % k)
s2.frame_start, s2.frame_end = 1, len(F)
try:
    s2.render.image_settings.media_type = "VIDEO"
except AttributeError:
    pass
s2.render.image_settings.file_format = "FFMPEG"
s2.render.ffmpeg.format, s2.render.ffmpeg.codec, s2.render.ffmpeg.constant_rate_factor = "MPEG4", "H264", "HIGH"
s2.render.filepath = "%s/%s-fall.mp4" % (OUT, TAG)
bpy.ops.render.render(animation=True, scene="Edit")
keep = [int(q) for q in np.linspace(0, len(F) - 1, 28)]
im = []
for q in keep:
    b = bpy.data.images.load("%s/%04d.png" % (d, q))
    a = np.empty(b.size[0] * b.size[1] * 4, np.float32)
    b.pixels.foreach_get(a)
    im.append(a.reshape(b.size[1], b.size[0], 4)[::2, 0:420:2])
cl_view.sheet([im[:14], im[14:]], "%s/%s-fall-strip.png" % (OUT, TAG))
shutil.rmtree(d)
print("@@FILM", len(F))
