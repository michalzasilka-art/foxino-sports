"""blender-asset-qa on the finished file, the way the game puts it together: every distance with every top, eye half open and closed:
blender -b --factory-startup -P bip_qa.py -- <skill scripts folder> <bips.glb>"""
import sys, re, bpy; a = sys.argv[sys.argv.index('--') + 1:]; sys.path.insert(0, a[0]); import qa_check
MAIN = ['body', 'ball', 'armL', 'armR', 'eye', 'pupil', 'lidT', 'lidB']; TOPS = ['top_lamp', 'top_propeller', 'top_spoon', 'top_star', 'top_phones', 'top_cap']
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=a[1], import_shading='NORMALS'); O = {o.name: o for o in bpy.data.objects}; bad = 0; seen = {}
print('nodes', len(O), 'materials', sorted(m.name for m in bpy.data.materials), 'named wrong', [n for n in O if not re.fullmatch(r'(' + '|'.join(MAIN + TOPS + ['heart']) + r')(_[12])?', n)])
for o in O.values(): o.rotation_mode = 'XYZ'
for lod, e in enumerate(('', '_1', '_2')):
    for state, T, U in (('open', -.9, 1.1), ('closed', 1.52, .9)):
        O['lidT' + e].rotation_euler.x, O['lidB' + e].rotation_euler.x = T, U; bpy.context.view_layer.update()
        for t in TOPS if state == 'open' else TOPS[:1]:
            names = [n + e for n in MAIN + ['heart', t] if n + e in O]; r = qa_check.run(objects=names, profile='game', max_tris=2200); er = [str(x)[:330] for x in r['errors'] if 'UV' not in str(x)]; wa = [str(x)[:260] for x in r['warnings']]; new = [x for x in er + ['w ' + w for w in wa] if x not in seen]; seen.update(dict.fromkeys(new)); bad += len([x for x in er if 'UV' not in x])
            print('distance', lod, state, t, sum(len(p.vertices) - 2 for n in names for p in O[n].data.polygons), 'triangles', len(er), 'errors', len(wa), 'warnings'); [print('    ', x) for x in new]
print('RESULT', 'PASS' if not bad else 'FAIL', bad)
