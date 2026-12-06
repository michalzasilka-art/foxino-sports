# rshot.py: the rider on the bike, several clip@frame shots in one run
# blender -b anim.blend -P rshot.py -- out_prefix view(side|chase|front|q34) res keys "clip@f;clip@f;..."
# view chase = behind and above, about 4 m (the game's chase camera); side = from the rider's left
import bpy, sys, math, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cliputil import setclip
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]
pre, view, res = a[0], a[1], int(a[2])
keys = dict((kv.split('=')[0], float(kv.split('=')[1])) for kv in a[3].split(',') if '=' in kv)
shots = [s for s in a[4].split(';') if s]
sc = bpy.context.scene
b = bpy.data.objects['Body']
if b.data.shape_keys:
    for kb in b.data.shape_keys.key_blocks[1:]: kb.value = keys.get(kb.name, 0.0)
cam = bpy.data.cameras.new('rc'); co = bpy.data.objects.new('rc', cam); sc.collection.objects.link(co); sc.camera = co
T = Vector((0, 0.0, float(os.environ.get('TZ', '0.45'))))
V = {'side': (Vector((-3.2, 0.0, 0.55)), 110), 'chase': (Vector((0, 3.4, 2.1)), 75), 'front': (Vector((0, -3.2, 0.9)), 50), 'q34': (Vector((-2.3, -2.3, 1.0)), 50),
     'sidec': (Vector((-1.6, 0.05, 0.75)), 50)}
loc, lens = V[view]; cam.lens = lens; co.location = loc
co.rotation_euler = (T - loc).to_track_quat('-Z', 'Y').to_euler()
w = sc.world or bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes.get('Background'); bg.inputs[0].default_value = (0.62, 0.7, 0.8, 1); bg.inputs[1].default_value = 0.9
L = bpy.data.lights.new('key', 'SUN'); L.energy = 3.0; lo = bpy.data.objects.new('key', L); sc.collection.objects.link(lo)
lo.rotation_euler = (math.radians(45), 0, math.radians(-35))
# a ground disc so height reads
bpy.ops.mesh.primitive_circle_add(vertices=48, radius=2.5, fill_type='NGON', location=(0, 0, 0))
g = bpy.context.active_object; gm = bpy.data.materials.new('g'); gm.diffuse_color = (0.55, 0.6, 0.5, 1); g.data.materials.append(gm)
sc.render.engine = 'BLENDER_EEVEE' if 'BLENDER_EEVEE' in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE_NEXT'
sc.render.resolution_x = res; sc.render.resolution_y = int(res * float(os.environ.get('ASPECT', '1.0')))
sc.view_settings.view_transform = 'Standard'
for s in shots:
    clip, fr = s.split('@'); setclip(clip, fr)
    sc.render.filepath = f'{pre}_{clip}_{fr}.png'; bpy.ops.render.render(write_still=True); print('SHOT', sc.render.filepath)
