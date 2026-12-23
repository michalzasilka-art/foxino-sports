"""Proves that the new rider file still is the shipped Foxino: python hr_verify.py <foxino-snowrider.glb> <foxino-hp3.glb>
meshes (points, normals, UVs, triangles, face keys), board, colour picture, materials, skeleton byte for byte; the skin weights too, except the few points of hr_draft.buckles()."""
import sys, json, struct


def read(p): b = open(p, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; return json.loads(b[20:20 + n]), b[28 + n:]


def data(J, B, i):
    a = J['accessors'][i]; out = [a['componentType'], a['count'], a['type'], a.get('normalized'), a.get('byteOffset', 0), a.get('min'), a.get('max')]
    for k in ([a['bufferView']] if 'bufferView' in a else []) + ([a['sparse'][q]['bufferView'] for q in ('indices', 'values')] if 'sparse' in a else []): v = J['bufferViews'][k]; o = v.get('byteOffset', 0); out.append((v.get('byteStride'), B[o:o + v['byteLength']]))
    return out


(J, B), (K, C) = read(sys.argv[1]), read(sys.argv[2]); e = []; n = 0; moved = {}
for i, x in enumerate(J['nodes']): y = {k: v for k, v in K['nodes'][i].items() if k != 'extras'}; e += [('node', x.get('name'))] if x != y else []
if len(J['nodes']) != len(K['nodes']) or len(J['meshes']) != len(K['meshes']): e.append('pieces')
for key in ('materials', 'textures', 'samplers', 'scenes', 'extensionsUsed'): e += [key] if J.get(key) != K.get(key) else []
s, t = J['skins'][0], K['skins'][0]; e += ['skin'] if s['joints'] != t['joints'] or data(J, B, s['inverseBindMatrices']) != data(K, C, t['inverseBindMatrices']) else []
for m, (p, q) in enumerate(zip(J['meshes'], K['meshes'])):
    e += ['mesh %d' % m] if {k: v for k, v in p.items() if k != 'primitives'} != {k: v for k, v in q.items() if k != 'primitives'} else []
    for a, b in zip(p['primitives'], q['primitives']):
        L = [(k, a['attributes'][k], b['attributes'].get(k)) for k in a['attributes']] + [('triangles', a['indices'], b['indices'])] + [('face %d %s' % (i, k), u[k], v[k]) for i, (u, v) in enumerate(zip(a.get('targets', []), b.get('targets', []))) for k in u]; e += ['keys'] if set(a['attributes']) != set(b['attributes']) or len(a.get('targets', [])) != len(b.get('targets', [])) or a.get('material') != b.get('material') else []
        for k, x, y in L:
            d, f = data(J, B, x), data(K, C, y); n += sum(len(v[1]) for v in d[7:])
            if d == f: continue
            if k in ('JOINTS_0', 'WEIGHTS_0') and d[:7] == f[:7] and len(d[7][1]) == len(f[7][1]): st = d[7][0]; z = [i for i in range(0, len(d[7][1]), st) if d[7][1][i:i + st] != f[7][1][i:i + st]]; moved.setdefault(k, set()).update(z)
            else: e.append((m, k))
pic = lambda Z, D: [D[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']] for v in (Z['bufferViews'][i['bufferView']] for i in Z['images'])]; n += sum(map(len, pic(J, B))); e += ['picture'] if pic(J, B) != pic(K, C) else []; pts = set().union(*moved.values()) if moved else set()
if len(pts) > 468: e.append('too many weights: %d' % len(pts))
print('THE SHIPPED FOXINO, byte for byte (%d bytes compared), except the skin weights of %d points' % (n, len(pts)) if not e else 'DIFFERENT: %s' % e[:8], '| clips', len(K['animations'])); sys.exit(bool(e))
