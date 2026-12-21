# cl_sheet.py - checkpoint pictures from the GLB data on the shipped rig, seen as the game sees him (behind, a little below)
#   blender -b --factory-startup -P cl_sheet.py -- <verify.glb> <out_dir> <tag>
# <tag>-sheet.png: climb_L / climb_R / hang_L, colour + black silhouette + the real size (90 px); <tag>-loop.mp4: L R L hang_L at 60 fps
import sys, os, json, math, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from mathutils import Vector
import cl_view, cl_moves as M
A = sys.argv[sys.argv.index("--") + 1:]
SRC, OUT, TAG = A[:3]
FPS, PLAY = 60, 1 / 0.75
sc = bpy.context.scene
sc.render.fps = FPS
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
bpy.ops.import_scene.gltf(filepath=SRC)


class R:
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    body = max((o for o in bpy.data.objects if o.type == "MESH" and any(m.type == "ARMATURE" for m in o.modifiers)), key=lambda o: len(o.data.vertices))


ACT = {n: next(a for a in bpy.data.actions if a.name.startswith(n)) for n in M.CLIPS if any(a.name.startswith(n) for a in bpy.data.actions)}
HX, GZ = M.HX, M.HZ + 0.052
holds = [(s * HX, 0, GZ + M.STEP * k) for k in range(-7, 9) for s in ((1,) if k % 2 == 0 else (-1,))]
v = cl_view.View(R, M.WALL, holds, w=230, h=300, tall=1.5)


def play(n, t):
    ad = R.arm.animation_data
    if ad.action != ACT[n]:
        ad.action = ACT[n]
        if ad.action_slot is None:
            ad.action_slot = ACT[n].slots[0]
    f = t * FPS
    sc.frame_set(int(f + 1e-6), subframe=max(0.0, f - int(f + 1e-6)))
    return M.CLIPS[n][2](t)[1]


def row(n, ts, base, sil=False, size=None):
    out = []
    for t in ts:
        rise = play(n, t)
        cam = M.STEP * t / M.CLIMB_T if ("move" in n) else 0.0
        out.append(v.shot(OUT + "/", up=rise + base * M.STEP, at=(0, 0, 0.50 + cam - rise), sil=sil, size=size))
    return out


def pad(im, h, w):
    o = np.ones((h, w, 4), dtype=np.float32)
    a, b = (h - im.shape[0]) // 2, (w - im.shape[1]) // 2
    o[a:a + im.shape[0], b:b + im.shape[1]] = im
    return o


MT = [i / 30 for i in (0, 3, 6, 9, 11, 13, 15, 17, 19, 21, 24, 30)]
TS = {"climb_move_L": MT, "climb_move_R": MT,
      "climb_hang_L": [0, .2, .4, .6, .8, 1.0, 1.2, 1.4, 1.6, 1.8, 2.0, 2.2]}
if len(A) < 4 or "sheet" in A[3]:
    rows = []
    for n, base in (("climb_move_L", -1), ("climb_move_R", 0), ("climb_hang_L", 0)):       # (base: which hold the hand hangs from at the start)
        rows += [row(n, TS[n], base), row(n, TS[n], base, True)]
        k = 90 / 300 * 1.5 / 1.0
        rows.append([pad(i, 144, 230) for i in row(n, TS[n], base, False, (int(230 * k / 2) * 2, int(300 * k / 2) * 2))])
    cl_view.sheet(rows, "%s/%s-sheet.png" % (OUT, TAG))
    print("@@SHEET")
if len(A) < 4 or "loop" in A[3]:
    d = OUT + "/_frames_%d" % os.getpid()
    os.makedirs(d)
    k, total, files = 0, 0.0, []
    seq = [("climb_move_L", -1), ("climb_move_R", 0), ("climb_move_L", 1), ("climb_move_R", 2), ("climb_move_L", 3), ("climb_hang_L", 4)]
    for n, base in seq:
        dur = M.CLIPS[n][0]
        sp = PLAY if "move" in n else 1.0               # (the game plays a move in 0.5 to 0.85 s)
        for i in range(int(round(dur / sp * FPS))):
            t = min(i / FPS * sp, dur)
            rise = play(n, t)
            cl = ("move" in n)
            root = base * M.STEP + rise if cl else base * M.STEP
            cam = (base + t / dur) * M.STEP if cl else base * M.STEP
            a = v.shot(d + "/", up=root, at=(0, 0, 0.50 + cam - root), size=(420, 560))
            b = v.shot(d + "/", up=root, at=(0, 0, 0.50 + cam - root), sil=True, size=(420, 560))
            c = pad(v.shot(d + "/", up=root, at=(0, 0, 0.50 + cam - root), size=(104, 134)), 560, 160)
            f = np.concatenate([a, b, c], axis=1)
            im = bpy.data.images.new("f", f.shape[1], f.shape[0])
            im.pixels.foreach_set(f.ravel())
            im.filepath_raw, im.file_format = "%s/%04d.png" % (d, k), "PNG"
            im.save()
            bpy.data.images.remove(im)
            files.append("%04d.png" % k)
            k += 1
    s2 = bpy.data.scenes.new("Edit")
    s2.render.fps = FPS
    s2.render.resolution_x, s2.render.resolution_y = 1000, 560
    s2.view_settings.view_transform = "Standard"
    se = s2.sequence_editor_create()
    st = se.strips.new_image("f", d + "/" + files[0], 1, 1)
    for f in files[1:]:
        st.elements.append(f)
    s2.frame_start, s2.frame_end = 1, len(files)
    try:
        s2.render.image_settings.media_type = "VIDEO"
    except AttributeError:
        pass
    s2.render.image_settings.file_format = "FFMPEG"
    s2.render.ffmpeg.format = "MPEG4"
    s2.render.ffmpeg.codec = "H264"
    s2.render.ffmpeg.constant_rate_factor = "HIGH"
    s2.render.filepath = "%s/%s-loop.mp4" % (OUT, TAG)
    bpy.ops.render.render(animation=True, scene="Edit")
    shutil.rmtree(d)
    print("@@LOOP", len(files))
