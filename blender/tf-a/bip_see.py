"""Pictures of the Bips (Blender, headless, Cycles):  blender -b --factory-startup -P bip_see.py -- <out.png> <view> <spec> [<spec> …]      spec = shape:lod:colour[:pose[:turned by[:top]]]   view = front|side|back|three|close   (each one 0.42 m beside the next)
pose: rest, happy, sad, sleep, angry, look, wave"""
import bpy, sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, bip as B, tops as T_; from bip_lib import *
from mathutils import Matrix, Vector
a = sys.argv[sys.argv.index('--') + 1:]; out, view, specs = a[0], a[1], a[2:]; S = bpy.context.scene; STEP = float(os.environ.get('STEP', .46))
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
lin = lambda h: tuple((c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))) + (1,)
COL = dict(red='E8432F', green='43B85C', yellow='F4B81E', blue='2F6FE4', coral='FF7A6B', berry='C92F7C', gold='E9A21A', mint='4CCBA0', orange='F0762B')
def mat(n, c, r, coat=0., metal=0., glow=0.):
    m = bpy.data.materials.new(n); b = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = lin(c); b.inputs['Roughness'].default_value = r; b.inputs['Metallic'].default_value = metal; b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .12
    if glow: b.inputs['Emission Color'].default_value = lin(c); b.inputs['Emission Strength'].default_value = glow
    return m
MT = dict(belly=mat('belly', 'F4EDE4', .32, .5), dark=mat('dark', '1B1A2A', .16, .8), metal=mat('metal', 'C9CEDA', .30, 0, .9), glow=mat('glow', 'FFE9B8', .5, 0, 0, .9), leaf=mat('leaf', '4CB84A', .35, .4))
def lid(col):          # the lids are painted a little darker in the model
    q = bpy.data.materials.get(col.name + ' lid')
    if not q: q = col.copy(); q.name = col.name + ' lid'; b = next(x for x in q.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); c = b.inputs['Base Color'].default_value; b.inputs['Base Color'].default_value = (c[0] * .72, c[1] * .72, c[2] * .72, 1)
    return q
Q = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))          # +Y up -> +Z up
def obj(name, m, M, col):
    me = bpy.data.meshes.new(name); me.from_pydata(m.V.tolist(), [], m.F.tolist()); me.normals_split_custom_set_from_vertices(m.N.tolist()); ns = sorted(set(m.m)); [me.materials.append((lid(col) if 'lid' in name else col) if n == 'tint' else MT[n]) for n in ns]; me.polygons.foreach_set('material_index', [ns.index(x) for x in m.m]); o = bpy.data.objects.new(name, me); S.collection.objects.link(o); o.matrix_world = Q @ M; return o
def R(axis, deg): return Matrix.Rotation(math.radians(deg), 4, Vector([float(x) for x in axis]))
POSE = dict(rest={}, happy=dict(T=.02, U=.24, l=150, lean=(-6, 0), Y=6), sad=dict(T=.42, l=6, lean=(14, 0), Y=-16), sleep=dict(T=1, l=6, lean=(12, 7)), cross=dict(T=.40, U=.22, l=40, k=30, lean=(8, 0)), look=dict(T=0, l=20, lean=(-8, -4), Y=16, X=16), wave=dict(T=.04, U=.10, l=150, r=12, lean=(-2, -9)))
for i, sp in enumerate(specs):
    sp = sp.split(':'); w, l, c = sp[0], int(sp[1]), sp[2]; ps = POSE[sp[3] if len(sp) > 3 else 'rest']; P = B.build(w, l); P.update({'top': (lambda m, o: (m.move(t=o), o))(*T_.build(w, sp[5], l))} if len(sp) > 5 and sp[5] else {}); col = bpy.data.materials.get('shell ' + c) or mat('shell ' + c, COL[c], .26, .7); x = (i - (len(specs) - 1) / 2) * STEP
    piv = A(0, .085, 0); lx, lz = ps.get('lean', (0, 0)); T0 = Matrix.Translation((x, 0, 0)); BM = T0 @ Matrix.Translation(Vector(piv)) @ R(X3, lx) @ R(Z3, lz) @ Matrix.Translation(-Vector(piv))
    YAW = float(sp[4]) if len(sp) > 4 and sp[4] else dict(side=90, row=-26).get(view, 0); BM = T0 @ R(Y3, YAW) @ T0.inverted() @ BM
    for k, m in P.items():
        if k[0] == '_': continue
        m, p = m; p = Vector(p); M = BM
        if k == 'ball': M = T0 @ R(Y3, YAW)
        C = lambda q: BM @ Matrix.Translation(p) @ q @ Matrix.Translation(-p)          # the same turns as in tinyteam2/bips.js: T, U = lids 0 open .. 1 closed, X, Y = where he looks, l, r = arm lifted, k, q = which way
        if k == 'lidT': M = C(R(X3, math.degrees(-1 + 2.52 * ps.get('T', .08))))
        if k == 'lidB': M = C(R(X3, math.degrees(1.1 - 2.2 * ps.get('U', 0))))
        if k == 'pupil': M = C(R(Y3, ps.get('X', 0)) @ R(X3, -ps.get('Y', 0)))
        if k == 'armL': M = C(R(Y3, ps.get('k', 80)) @ R(X3, -ps.get('l', 14)))
        if k == 'armR': M = C(R(Y3, -ps.get('k', 80)) @ R(X3, -ps.get('r', ps.get('l', 14))))
        obj(f'{i} {k}', m, M, col)
g = bpy.data.meshes.new('g'); g.from_pydata([(-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)], [], [(0, 1, 2, 3)]); g.materials.append(mat('ground', os.environ.get('GROUND', 'CFC6DC'), .85)); S.collection.objects.link(bpy.data.objects.new('g', g))
def lamp(p, e, size, c=(1, 1, 1)): L = bpy.data.lights.new('l', 'AREA'); L.energy, L.size, L.color = e, size, c; o = bpy.data.objects.new('l', L); o.location = p; o.rotation_euler = (Vector((0, 0, .2)) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); S.collection.objects.link(o)
lamp((1.6, -2.2, 2.6), 95, 1.1, (1, .95, .87)); lamp((-2.6, -1.4, 1.5), 28, 2.0, (.80, .88, 1)); lamp((-.8, 2.6, 2.0), 60, 1.2, (.9, .92, 1))
wd = bpy.data.worlds.new('w'); S.world = wd; bg = next(n for n in wd.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.55, .62, .85, 1); bg.inputs[1].default_value = .55
n = len(specs); az, el, dist = dict(front=(0, 9, 1), side=(0, 7, 1), back=(180, 14, 1), three=(32, 14, 1), row=(0, 10, 1), close=(20, 6, .55))[view]; cam = bpy.data.cameras.new('c'); cam.lens = 85; co = bpy.data.objects.new('c', cam); W_ = max(.56, n * STEP + .06); W, H = int(os.environ.get('W', 420)) * n, int(os.environ.get('H', 520)); dist = max(W_, .56 * W / H) * 85 / 36 * dist * (1 if view != 'side' or n == 1 else 1); D = Vector((math.sin(math.radians(az)) * math.cos(math.radians(el)), -math.cos(math.radians(az)) * math.cos(math.radians(el)), math.sin(math.radians(el)))); at = Vector((0, 0, .235 if view != 'close' else .33)); co.location = at + D * dist; co.rotation_euler = (-D).to_track_quat('-Z', 'Y').to_euler(); S.collection.objects.link(co); S.camera = co
S.render.engine = 'CYCLES'; S.cycles.samples = int(os.environ.get('SPP', 40)); S.cycles.use_denoising = True; S.cycles.device = 'CPU'; S.render.resolution_x, S.render.resolution_y = W, H; S.view_settings.view_transform = 'Khronos PBR Neutral'; S.render.filepath = out; S.render.image_settings.file_format = 'PNG';
if not os.environ.get('NORENDER'): bpy.ops.render.render(write_still=True); print('SAVED', out)
