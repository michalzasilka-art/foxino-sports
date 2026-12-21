# cl_sheet.py - checkpoint pictures from the GLB data on the shipped rig, seen as the game sees him (behind, a little below)
#   blender -b --factory-startup -P cl_sheet.py -- <verify.glb> <out_dir> <tag> [sheet,loop] [clips of the sheet] [clips of the video]
# <tag>-sheet.png: per clip colour + black silhouette + the real size (90 px); <tag>-loop.mp4: the clips one after the other at 60 fps
import sys, os, json, math, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from mathutils import Vector
import cl_view, cl_moves as M
A = sys.argv[sys.argv.index("--") + 1:]
SRC, OUT, TAG = A[:3]
FPS = 60
sc = bpy.context.scene
sc.render.fps = FPS
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
bpy.ops.import_scene.gltf(filepath=SRC)


class R:
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    body = max((o for o in bpy.data.objects if o.type == "MESH" and any(m.type == "ARMATURE" for m in o.modifiers)), key=lambda o: len(o.data.vertices))


ACT = {n: next(a for a in bpy.data.actions if a.name.startswith(n)) for n in M.CLIPS if any(a.name.startswith(n) for a in bpy.data.actions)}
GZ = M.HZ + 0.052
CLIMBS = ("climb_move", "ice_move")
ASIDE = 0.72 / 1.69                     # a leap to the side, in the video


def cam_up(n, t):
    """how the game's camera follows: evenly up over a move, with the flight in a leap"""
    d = M.CLIPS[n][0]
    if n.startswith(CLIMBS):
        return M.STEP * t / d
    if "_drop" in n:
        x = min(max((t - 0.36) / 0.5, 0), 1)
        return M.STEP * (1 - x * x * (3 - 2 * x))
    if n.startswith("climb_leap"):
        x = min(max((t - 0.16) / 0.5, 0), 1)
        return M.STEP * x * x * (3 - 2 * x)
    return 0.0


def side_of(n):
    return 1 if n.endswith("L") else -1


def holds_for(seq):
    """the holds a run of clips needs, seen from the first root place: [(x, z)]"""
    x, z, out = 0.0, 0.0, []
    n = seq[0]
    s = side_of(n)
    if "_drop" in n:
        z = 2 * M.STEP
        out += [(-s * M.HX, 0.0), (s * M.HX, -M.STEP), (s * M.HX, M.STEP)]
    if n.startswith(CLIMBS):
        out += [(-s * M.HX, 0.0), (s * M.HX, -M.STEP)]
    for n in seq:
        s = side_of(n)
        if n.startswith(CLIMBS):
            z += M.STEP
            out.append((x + s * M.HX, z))
        elif "_drop" in n:
            z -= M.STEP
        elif n.startswith("climb_leap"):
            out.append((x + s * M.HX, z))
            z += M.STEP
            x += ASIDE * AS * s
            out += [(x + q * M.LX, z) for q in (1, -1)]
        else:
            out += [(x + s * M.HX, z), (x - s * M.HX, z - M.STEP)]
    return [(a, 0, GZ + b) for a, b in out]


def play(n, t):
    ad = R.arm.animation_data
    if ad.action != ACT[n]:
        ad.action = ACT[n]
        if ad.action_slot is None:
            ad.action_slot = ACT[n].slots[0]
    f = t * FPS
    sc.frame_set(int(f + 1e-6), subframe=max(0.0, f - int(f + 1e-6)))
    return M.CLIPS[n][2](t)[1]


def row(n, ts, sil=False, size=None):
    out = []
    for t in ts:
        rise = play(n, t)
        out.append(v.shot(OUT + "/", up=rise, at=(0, 0, 0.50 + cam_up(n, t) - rise), sil=sil, size=size))
    return out


def pad(im, h, w):
    o = np.ones((h, w, 4), dtype=np.float32)
    a, b = (h - im.shape[0]) // 2, (w - im.shape[1]) // 2
    o[a:a + im.shape[0], b:b + im.shape[1]] = im
    return o


MT = [M.unwarp(i / 60) for i in (0, 5, 9, 14, 17, 20, 22, 25, 27, 31, 37)] + [1.0]
DT = [0, .10, .24, .36, .43, .53, .63, .73, .80, .89, 1.02, 1.3]              # the wrong answer
TS = {"climb_move": MT, "climb_hang": [0, .2, .4, .6, .8, 1.0, 1.2, 1.4, 1.6, 1.8, 2.0, 2.2], "climb_leap": [0, .1, .2, .28, .34, .4, .47, .54, .6, .7, .82, 1.0],
      "ice_move": [0, .12, .24, .38, .46, .52, .57, .62, .68, .74, .88, 1.0], "ice_hang": [0, .2, .4, .6, .8, 1.0, 1.2, 1.4, 1.6, 1.8, 2.0, 2.2],
      "climb_shake": [0, .15, .3, .4, .5, .6, .7, .8, .9, 1.05, 1.25, 1.6], "climb_drop": DT, "ice_drop": DT, "climb_slip": [0, .07, .13, .19, .25, .34, .44, .54, .64, .76, .95, 1.3]}
WHAT = A[3] if len(A) > 3 else "sheet,loop"
SHEET = A[4].split(",") if len(A) > 4 else ["climb_move_L", "climb_move_R", "climb_hang_L"]
SEQ = A[5].split(",") if len(A) > 5 else ["climb_move_L", "climb_move_R", "climb_move_L", "climb_move_R", "climb_move_L", "climb_hang_L"]
AS = 0.0
gear = any(n.startswith("ice") for n in SHEET)


def view(seq, **kw):
    global v
    if "v" in globals():
        for o in v.props + [v.cam, v.sun]:
            bpy.data.objects.remove(o)
    ice = all(n.startswith("ice") for n in seq)
    v = cl_view.View(R, M.WALL_ICE if ice else M.WALL, [] if ice else holds_for(seq), gear=gear, ice=ice, **kw)


if "sheet" in WHAT:
    rows = []
    for n in SHEET:
        tall = 1.75 if n.startswith("climb_leap") else 1.5
        w, h = 230, int(300 * tall / 1.5)
        view([n], w=w, h=h, tall=tall)
        ts = TS[n[:-2]]
        rows += [row(n, ts), row(n, ts, True)]
        k = 90 / 300 * 1.5
        rows.append([pad(i, int(h * 0.48), w) for i in row(n, ts, False, (int(w * k / 2) * 2, int(h * k / 2) * 2))])
    cl_view.sheet(rows, "%s/%s-sheet.png" % (OUT, TAG))
    print("@@SHEET")
if "loop" in WHAT:
    d = OUT + "/_frames_%d" % os.getpid()
    os.makedirs(d)
    k, files = 0, []
    AS = 1.0
    view(SEQ, tall=1.75)
    X = Z = 0.0
    for n in SEQ:
        dur = M.CLIPS[n][0]
        for i in range(int(round(dur * FPS))):
            t = min(i / FPS, dur)
            rise = play(n, t)
            ax = X + (ASIDE * AS * side_of(n) * rise / M.STEP if n.startswith("climb_leap") else 0.0)
            kw = dict(up=Z + rise, aside=ax, at=(0, 0, 0.50 + cam_up(n, t) - rise))
            a = v.shot(d + "/", size=(420, 560), **kw)
            b = v.shot(d + "/", sil=True, size=(420, 560), **kw)
            c = pad(v.shot(d + "/", size=(104, 134), **kw), 560, 160)
            f = np.concatenate([a, b, c], axis=1)
            im = bpy.data.images.new("f", f.shape[1], f.shape[0])
            im.pixels.foreach_set(f.ravel())
            im.filepath_raw, im.file_format = "%s/%04d.png" % (d, k), "PNG"
            im.save()
            bpy.data.images.remove(im)
            files.append("%04d.png" % k)
            k += 1
        if n.startswith(CLIMBS + ("climb_leap",)):
            Z += M.STEP
        if n.startswith("climb_leap"):
            X += ASIDE * AS * side_of(n)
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
