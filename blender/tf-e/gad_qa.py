"""blender -b --factory-startup -P gad_qa.py : every gadget, near and far, at rest and at work, through the check of the skill blender-asset-qa (z-fighting, floating parts, normals, broken faces). No UV check: the five materials have no pictures. The loose drops and bubbles float on purpose: they are looked at apart."""
# blender -b --factory-startup -P gad_qa.py -- touch : the same for the five things both hands hold
import bpy, sys, os, json, mathutils
sys.path.insert(0, os.path.expanduser('~/.claude/skills/blender-asset-qa/scripts')); import qa_check
here = os.path.dirname(os.path.abspath(__file__)); bpy.ops.wm.read_factory_settings(use_empty=True); W = 'touch' if 'touch' in sys.argv else 'gadgets'; bpy.ops.import_scene.gltf(filepath=here + f'/../../tinyteam2/models/{W}.glb'); J = json.load(open(here + '/../../shared/future/models/gadgets.json'))[W]; bad = 0; ob = bpy.data.objects
FREE = {'bubble': 'move2', 'goo': 'move2'}      # small bubbles and the drop hang in the air
for n, g in J.items():
    for end in ('', '_far'):
        for k in (0, 1):
            names = []
            for t in ('body', 'pop', 'move', 'move2', 'screen', 'loose'):
                o = ob.get(f'{n}_{t}{end}')
                if o and o.type == 'MESH' and FREE.get(n) != t: names.append(o.name)
            keep, big = [], []
            for w, what, ax, a, b in g['move']:
                o = ob.get(f'{n}_{w}{end}'); v = a + (b - a) * k; o.rotation_mode = 'XYZ'; at = getattr(o, {'position': 'location', 'rotation': 'rotation_euler', 'scale': 'scale'}[what]); keep.append((at, tuple(at))) if what != 'scale' else None; S = [1., 1, 1]
                for c in ax:      # glTF x, y, z = Blender x, -z, y ... the importer turns the points, not the names: x -> x, y -> z, z -> -y
                    i, s = {'x': (0, 1), 'y': (2, 1), 'z': (1, -1)}[c]; S[i] = max(v, .01); at[i] = at[i] if what == 'scale' else v * s
                if what == 'scale': o.data.transform(mathutils.Matrix.Diagonal((*S, 1))); big.append((o, S))      # moved in the points, a scale on the node is no fault here
            bpy.context.view_layer.update(); r = qa_check.run(objects=names, profile='game', eps=.0008, uv=False); bad += not r['pass']; print('QA', n + end, 'work' if k else 'rest', 'PASS' if r['pass'] else 'FAIL', *[str(x)[:230] for x in r['errors']], '|', *([str(x)[:150] for x in r['warnings']] if k == 0 else []), sep='\n   ' if not r['pass'] else ' ')
            for at, v in keep: at[:] = v
            for o, S in big: o.data.transform(mathutils.Matrix.Diagonal((*S, 1)).inverted())
print('QA DONE, fails:', bad)
