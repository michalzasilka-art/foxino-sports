"""Arena pieces for the game (Blender H, HALFPIPE EXTREME): frames, colours, a snow material with a picture, export.
Every piece is first built in the COURSE's own directions: (d, a, h) = metres to his right, metres ahead, metres up. S = the pipe's fall per metre.
to_blender turns that into the game's convention: he rides towards Blender -Y, his right is -X."""
import math
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy
import numpy as np

import ex_lib as X
import toy_lib as T
from ex_lib import V3, clamp, lerp, rod
from toy_lib import Geo, lathe, rbox, tube

NOTES = os.environ.get('HP3', 'C:/Users/micha/AppData/Local/Claude-Data/claude_pzs8sxrjxfjjc/side-session-notes/local_c583c902-f537-4298-a78b-1b7a9ac13ba8/halfpipe3')
sys.path.insert(0, NOTES)
from hp3_course import Course

CO = Course(NOTES + '/COURSE.json')
PI = CO.pipe
S = round((CO.y(PI['full']) - CO.y(PI['s1'] - 1)) / (PI['s1'] - 1 - PI['full']), 4)      # the pipe's fall, measured over the pipe itself: 0.30
DECK = 7.10                                                        # the deck over the middle line

T.RAMPS.update({
    'steel': ('#C6CEE2', '#8F99B8', '#5E6690', '#363A66'),
    'iron2': ('#8E98BC', '#5C658E', '#3D4270', '#24264E'),
    'pack': ('#EEF4FF', '#C6D5F4', '#8FA4DE', '#5666AE'),          # pressed snow
    'ink': ('#4A5AA8', '#2C3A80', '#1F2860', '#141A46'),           # the boards: deep blue
    'ink2': ('#6072C2', '#3B4C9C', '#293674', '#181F50'),
    'step': ('#6C78A6', '#48527E', '#30375E', '#1C2044'),
    'rail': ('#FFB39A', '#FF6A55', '#C93E5E', '#7D2A5B'),          # the coral edge
    'coatA': ('#5C78D0', '#3A54A8', '#2A3A80', '#1B2458'),
    'coatB': ('#9A78D0', '#6E4EA8', '#4C3580', '#2E2058'),
    'coatC': ('#58A2AC', '#357884', '#265766', '#173648'),
    'coatD': ('#FFAFA0', '#DE6A78', '#A0466E', '#5C2C5C'),
    'hatA': ('#FFA868', '#EE7A38', '#B34C44', '#74305A'),
    'hatB': ('#8FD0EE', '#4FA3D4', '#3A71AC', '#26457C'),
    'hatC': ('#FFF4DE', '#EAD9C4', '#B7A2B4', '#736490'),
    'hatD': ('#FFE08A', '#F2B63C', '#B97A44', '#734A50'),
    'mouth': ('#A8324E', '#8A2140', '#6A1734', '#4A1028'),
    'skin': ('#FFE0C0', '#E8B590', '#B9807C', '#7A5068'),
    'mitt': ('#FFF6E6', '#F0E2D2', '#BDAEC4', '#776C9C'),
})
T.LAB = {k: [T.oklab(T.s2l(T.hexrgb(h))) for h in v] for k, v in T.RAMPS.items()}
L = lambda h: np.array(T.s2l(T.hexrgb(h)))


def course(g, slope=0.0, at=(0, 0, 0)):
    """course directions -> Blender's; slope = verticals stay upright, everything else falls with the pipe"""
    for i, p in enumerate(g.V):
        n = g.N[i]
        g.V[i] = V3((-(p.x + at[0]), -(p.y + at[1]), p.z + at[2] - slope * p.y))
        g.N[i] = V3((-n.x, -(n.y + slope * n.z), n.z)).normalized()
    return g


def strip4(g, p, n, ramp, h, ao=.4, **kw):
    """a flat square from four points"""
    q = Geo()
    q.quad(*(q.v(v, m) for v, m in zip(p, n if hasattr(n[0], '__len__') else (n,) * 4)))
    g.add(q.look(ramp, h=h, ao=ao, **kw)) if not callable(h) else g.add(q.look(ramp, ao=ao, fn=h))
    return g


# ------------------------------------------------------------------ objects
COL = {}


def snow_material():
    m = bpy.data.materials.get('M_ToySnow')
    if m:
        return m
    m = bpy.data.materials.new('M_ToySnow')
    m.use_nodes = True
    m.use_backface_culling = True
    nt = m.node_tree
    b = nt.nodes.get('Principled BSDF')
    b.inputs['Roughness'].default_value = .9
    im = bpy.data.images.new('pipe_cut', 256, 256, alpha=False)
    im.colorspace_settings.name = 'sRGB'
    im.pixels.foreach_set(cut_picture().ravel().astype('f4'))
    im.filepath_raw = os.path.join(bpy.app.tempdir, 'pipe_cut.png')
    im.file_format = 'PNG'
    im.save()
    im.pack()
    t = nt.nodes.new('ShaderNodeTexImage')
    t.image = im
    nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
    return m


CUTS = 9                                                           # lines in 2.5 m of pipe: 25 to 31 cm apart, so they never flicker on a phone


# the picture, from its lower edge up: cut lines at full strength (0 .. .25), fading out (.. .5), plain (.. .5625), then the flat bottom of the pipe with tracks along the ride
V_CUT, V_NONE, V_BOT = .12, .53, (.578, .984)
BOTTOM = 10.0                                                      # metres of pipe in the bottom's part (the cut lines: 2.5)


def bottom_picture(w, h, flat=2.2):
    """old tracks of boards along the pipe's flat bottom, faint: long soft curves and a few from side to side. -> how much blue, how much light; both 0 .. 1"""
    x = (np.arange(w) + .5) / w * math.tau
    y = ((np.arange(h) + .5) / h * 2 - 1)[:, None] * flat
    dark, lite = np.zeros((h, w)), np.zeros((h, w))
    # (nearly straight: the lens is low and looks along them, so a wave of 20 cm in 10 m already looks like a crack)
    long_ = [(-1.38, .055, .4, .9), (-.52, .04, 2.6, .6), (.26, .06, 4.4, 1.0), (1.02, .045, 1.3, .7), (1.62, .03, 3.3, .5)]
    side = [(-1.75, .15, .10, .8), (1.70, -.30, .60, .7)]          # from one side towards the other: they fade in and out
    T_ = [(y0 + a * np.sin(x + p), k * (.72 + .28 * np.sin(x + 2.1 * p)), 1) for y0, a, p, k in long_]
    for y0, y1, at, k in side:
        u = (x / math.tau + at) % 1
        T_.append((y0 + (y1 - y0) * u, k * np.sin(math.pi * u) ** .7, 1 if y1 > y0 else -1))
    for c, k, d in T_:
        q = (y - c) * d
        dark = np.maximum(dark, k * (.34 * np.exp(-(q / .13) ** 4) + .66 * np.exp(-((q - .10) / .035) ** 2)))
        lite = np.maximum(lite, k * np.exp(-((q + .135) / .035) ** 2))
    edge = np.clip((flat - .08 - abs(y)) / .55, 0, 1)
    return dark * edge, lite * edge * (1 - dark)


def cut_picture(w=256, h=256, metres=2.5):
    """the marks of the pipe cutter on the walls: thin blue grooves with a bright edge, along = 2.5 m of pipe (the picture repeats). The flat bottom has none"""
    rnd = np.random.default_rng(5)
    gap = 1 + rnd.uniform(-.10, .10, CUTS)
    at = np.cumsum(gap) / gap.sum() * metres
    dep = rnd.uniform(.55, 1.0, CUTS)
    x = (np.arange(w) + .5) / w * metres
    row, lit = np.zeros(w), np.zeros(w)
    for c, k in zip(at, dep):
        q = (x - c + metres / 2) % metres - metres / 2
        row += k * np.exp(-(q / .021) ** 2)
        lit += k * np.exp(-((q - .055) / .026) ** 2)
    print('CUTS gaps cm', np.round(np.diff(np.concatenate([[at[-1] - metres], at])) * 100, 1))
    out = np.ones((h, w, 4))
    j0, j1 = round(V_BOT[0] * h), round(V_BOT[1] * h)
    bd, bl = bottom_picture(w, j1 - j0)
    for c in range(3):
        groove, s0, trk = (.70, .77, .95)[c], (.968, .974, .99)[c], (.76, .82, .97)[c]
        for j in range(h):
            v = (j + .5) / h
            k = 1.0 if v < .25 else max(0.0, 1 - (v - .25) / .25)
            s = s0 * k + 1 - k
            out[j, :, c] = np.clip(s * (1 - row * k) + groove * row * k + lit * k * .03, 0, 1)
        base = (.982, .986, .996)[c]
        out[j0:j1, :, c] = np.clip(base * (1 - .85 * bd) + trk * .85 * bd + .02 * bl, 0, 1)
        for a, b in ((round(.5 * h), j0), (j1, h)):                # plain snow between the parts
            out[a:b, :, c] = 1
    return out


def mesh(name, V, N, F, C, U=None, mats=('M_Toy',), fm=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(map(float, v)) for v in V], [], [tuple(map(int, f)) for f in F])
    for m in mats:
        me.materials.append(snow_material() if m == 'M_ToySnow' else T.material(m))
    me.polygons.foreach_set('material_index', list(fm) if fm is not None else [0] * len(F))
    me.polygons.foreach_set('use_smooth', [True] * len(F))
    at = me.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT')
    at.data.foreach_set('color', np.concatenate([np.clip(np.asarray(C, 'f4'), 0, 1), np.ones((len(C), 1), 'f4')], 1).ravel())
    me.color_attributes.active_color = at
    if U is not None:
        uv = me.uv_layers.new(name='UVMap')
        U = np.asarray(U, 'f4')
        uv.data.foreach_set('uv', U[np.array([i for f in F for i in f])].ravel())
    me.update()
    me.normals_split_custom_set_from_vertices([tuple(map(float, n)) for n in N])
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def tinted(g, C):
    """people of the painted crowd: each in the tint the game gives the same person from near (g.TT: point -> linear colour)"""
    for i, t in getattr(g, 'TT', {}).items():
        C[i] = np.array(C[i]) * t
    return C


def solid(name, g, reach=.6, ground=False):
    """a Geo -> an object, painted; only the points in use"""
    C = tinted(g, T.paint(g, ground=ground, reach=reach))
    used = sorted({i for f in g.F for i in f})
    new = {o: i for i, o in enumerate(used)}
    names = sorted(set(g.mat))
    return mesh(name, [g.V[i] for i in used], [g.N[i] for i in used], [tuple(new[i] for i in f) for f in g.F], [C[i] for i in used], mats=names, fm=[names.index(m) for m in g.mat])


def glow(g, col):
    """a lamp: one colour, never shaded; col = '#hex' or fn(point, normal) -> linear colour"""
    g.mat = ['M_ToyGlow'] * len(g.F)
    g.GLOW = True
    f = col if callable(col) else (lambda p, n, c=L(col): c)
    g.look('mitt', ao=0)
    g.paint_glow = [f(p, n) for p, n in zip(g.V, g.N)]
    return g


def pair(name, g, lamps=None, **kw):
    """steel and lamps in one object with two materials"""
    C = tinted(g, T.paint(g, ground=False, reach=kw.get('reach', .6))) if len(g.V) else []
    parts = [(g, C)] + ([(lamps, lamps.paint_glow)] if lamps else [])
    V, N, F, K, M = [], [], [], [], []
    names = sorted({m for q, _ in parts for m in q.mat})
    for q, c in parts:
        used = sorted({i for f in q.F for i in f})
        new = {o: i + len(V) for i, o in enumerate(used)}
        V += [q.V[i] for i in used]; N += [q.N[i] for i in used]; K += [c[i] for i in used]
        F += [tuple(new[i] for i in f) for f in q.F]; M += [names.index(m) for m in q.mat]
    return mesh(name, V, N, F, K, mats=names, fm=M)


def export(path, objs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_yup=True, export_extras=False, export_vertex_color='ACTIVE', export_normals=True, export_apply=False, export_animations=False, export_image_format='AUTO')
