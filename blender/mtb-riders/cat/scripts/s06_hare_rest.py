import sys, os, json
sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..', '..', '..', 'mtb-ready'))
from rd_lib import Gltf, world
g = Gltf(r"C:/Users/micha/Pictures/Claude Folder/Blender Lanes/work/a-tmp/hare_dec.glb")
out = {}
for i, n in enumerate(g.names):
    if n.startswith('mixamorig:') or n in ('Armature','trick','mtb_bike','fork_bars','crank','pedal_L','pedal_R'):
        W = world(g, None, i, 0.0)
        out[n] = [list(r) for r in W]
        if not n.startswith('mixamorig:H') or 'Hips' in n or 'Head' in n:
            t = W.translation
            if 'Hand' not in n or n.endswith('Hand'): print('REST', n, [round(v,4) for v in t])
json.dump(out, open(r"C:/Users/micha/Pictures/Claude Folder/Blender Lanes/work/a-tmp/hare_rest.json", 'w'))
