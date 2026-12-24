"""blender-asset-qa on the finished file, the way a game puts a hero together: every form with fins and with ring, then every pair of eyes (two lights in front of the window: that they do not hang together is meant, that they float is not reported):
blender -b --factory-startup -P hero_qa.py -- <skill scripts folder> <heroes.glb>"""
import sys, re, bpy; a = sys.argv[sys.argv.index('--') + 1:]; sys.path.insert(0, a[0]); import qa_check
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=a[1], import_shading='NORMALS'); O = {o.name: o for o in bpy.data.objects if o.type == 'MESH'}; bad = 0; seen = {}
print('meshes', sorted(O)); print('materials', sorted(m.name for m in bpy.data.materials)); rig = [o for o in bpy.data.objects if o.type == 'ARMATURE']; print('joints', [len(r.data.bones) for r in rig])
names = {}
for o in O.values():
    n = o
    while n and not re.match(r'(Body|Lines|Jets|Fins|FinsLines|Halo|HaloLines|Face_[a-z_]+)(_LOD[12])?$', n.name): n = n.parent
    names.setdefault(n.name if n else re.sub(r'^m-|\.\d+$', '', o.name), []).append(o.name)
print('nodes', sorted(names))
def check(what, L, most):
    global bad
    ob = [x for n in L for x in names.get(n, [])]; r = qa_check.run(objects=ob, profile='game', max_tris=most); er = [str(x)[:330] for x in r['errors'] if 'UV' not in str(x) and not (what.startswith('Face_') and 'floating' in str(x))]; wa = [str(x)[:260] for x in r['warnings']]; new = [x for x in er + ['w ' + w for w in wa] if x not in seen]; seen.update(dict.fromkeys(new)); bad += len(er)
    print(what, sum(len(p.vertices) - 2 for n in ob for p in O[n].data.polygons), 'triangles', len(er), 'errors', len(wa), 'warnings'); [print('    ', x) for x in new]
for e, most in (('', 7200), ('_LOD1', 3300), ('_LOD2', 1000)):
    for who, own in (('VOLT', ['Fins', 'FinsLines']), ('PIX', ['Halo', 'HaloLines'])): check(who + (e or ' near'), [n + e for n in ['Body', 'Lines', 'Jets'] + own], most)
for n in sorted(names):
    if n.startswith('Face_'): check(n, [n], 120)
print('RESULT', 'PASS' if not bad else 'FAIL', bad)
