"""blender -b --factory-startup -P gad_qa.py : every gadget, near and far, at rest and at work, through the check of the skill blender-asset-qa (z-fighting, floating parts, normals, broken faces). The loose drops and bubbles float on purpose: they are looked at apart."""
import bpy, sys, os, json
sys.path.insert(0, os.path.expanduser('~/.claude/skills/blender-asset-qa/scripts')); import qa_check
here = os.path.dirname(os.path.abspath(__file__)); bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=here + '/../../tinyteam2/models/gadgets.glb'); J = json.load(open(here + '/../../tinyteam2/models/gadgets.json'))['gadgets']; bad = 0; ob = bpy.data.objects
FREE = {'bubble': 'move2', 'goo': 'move2'}      # small bubbles and the drop hang in the air
for n, g in J.items():
    for end in ('', '_far'):
        for k in (0, 1):
            names = []
            for t in ('body', 'pop', 'move', 'move2', 'screen', 'loose'):
                o = ob.get(f'{n}_{t}{end}')
                if o and o.type == 'MESH' and FREE.get(n) != t: names.append(o.name)
            keep = []
            for w, what, ax, a, b in g['move']:
                o = ob.get(f'{n}_{w}{end}'); v = a + (b - a) * k; o.rotation_mode = 'XYZ'; at = getattr(o, {'position': 'location', 'rotation': 'rotation_euler', 'scale': 'scale'}[what]); keep.append((at, tuple(at)))
                for c in ax:      # glTF x, y, z = Blender x, -z, y ... the importer turns the points, not the names: x -> x, y -> z, z -> -y
                    i, s = {'x': (0, 1), 'y': (2, 1), 'z': (1, -1)}[c]; at[i] = v * (1 if what == 'scale' else s)
            bpy.context.view_layer.update(); r = qa_check.run(objects=names, profile='game', eps=.0008); bad += not r['pass']; print('QA', n + end, 'work' if k else 'rest', 'PASS' if r['pass'] else 'FAIL', *[str(x)[:230] for x in r['errors']], '|', *([str(x)[:150] for x in r['warnings']] if k == 0 else []), sep='\n   ' if not r['pass'] else ' ')
            for at, v in keep: at[:] = v
print('QA DONE, fails:', bad)
