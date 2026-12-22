"""Proves that the new rider file still has the shipped Foxino: python hr_verify.py <foxino-snowrider.glb> <foxino-hp3.glb>
points, normals, UVs, skin, weights, old face keys and the colour picture byte for byte, the skeleton in its old places."""
import sys, json, struct


def read(p): b = open(p, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; return json.loads(b[20:20 + n]), b[28 + n:]


def data(J, B, i):
    a = J['accessors'][i]; out = [a['componentType'], a['count'], a['type'], a.get('normalized'), a.get('byteOffset', 0)]
    for k in ([a['bufferView']] if 'bufferView' in a else []) + ([a['sparse'][q]['bufferView'] for q in ('indices', 'values')] if 'sparse' in a else []): v = J['bufferViews'][k]; o = v.get('byteOffset', 0); out.append((v.get('byteStride'), B[o:o + v['byteLength']]))
    return out


(J, B), (K, C) = read(sys.argv[1]), read(sys.argv[2]); e = []; n = 0
for i, x in enumerate(J['nodes']):
    y = K['nodes'][i]
    if x.get('mesh') == 0 or 'BoardMesh' in x.get('name', ''): continue
    if any(x.get(k) != y.get(k) for k in ('name', 'translation', 'rotation', 'scale')): e.append(('node', x.get('name')))
s, t = J['skins'][0], K['skins'][0]; body = max((i for i, x in enumerate(J['nodes']) if 'mesh' in x), key=lambda i: J['accessors'][J['meshes'][J['nodes'][i]['mesh']]['primitives'][0]['indices']]['count']); p, q = (Z['meshes'][Z['nodes'][body]['mesh']] for Z in (J, K)); a, b = p['primitives'][0], q['primitives'][0]
if s['joints'] != t['joints'] or data(J, B, s['inverseBindMatrices']) != data(K, C, t['inverseBindMatrices']): e.append('skin')
if set(a['attributes']) != set(b['attributes']): e.append('attributes')
for k in a['attributes']: d = data(J, B, a['attributes'][k]); n += sum(len(v[1]) for v in d[5:]); e += [k] if d != data(K, C, b['attributes'][k]) else []
d = data(J, B, a['indices']); n += len(d[5][1]); e += ['triangles'] if d != data(K, C, b['indices']) else []
nm, nk = p['extras']['targetNames'], q['extras']['targetNames']; e += ['face names'] if nk != nm + ['Fierce'] else []
for u, v in zip(a['targets'], b['targets']):
    for k in u: d = data(J, B, u[k]); n += sum(len(x[1]) for x in d[5:]); e += [('face', k)] if d != data(K, C, v[k]) else []
def pic(Z, D, w): i = Z['images'][list((lambda t: t.get('extensions', {}) or {0: t})(Z['textures'][Z['materials'][w['material']]['pbrMetallicRoughness']['baseColorTexture']['index']]).values())[0]['source']]; o = Z['bufferViews'][i['bufferView']]; return D[o.get('byteOffset', 0):o.get('byteOffset', 0) + o['byteLength']]
n += len(pic(J, B, a)); e += ['picture'] if pic(J, B, a) != pic(K, C, b) else []
tri = {K['nodes'][i].get('name'): K['accessors'][K['meshes'][x['mesh']]['primitives'][0]['indices']]['count'] // 3 for i, x in enumerate(K['nodes']) if 'mesh' in x}
print('BODY THE SAME, byte for byte (%d bytes compared)' % n if not e else 'DIFFERENT: %s' % e[:8], '| triangles', tri, '| clips', len(K['animations'])); sys.exit(bool(e))
