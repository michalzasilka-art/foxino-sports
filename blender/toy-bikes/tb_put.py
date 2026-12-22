"""Puts a toy bike into a copy of a packed ride file: python tb_put.py <old ride.glb> <bike.glb> <new ride.glb>
Everything of the rider stays: body, skin, face keys, clips, node order. The old bike's meshes come off, the named nodes stay (clips turn them) and
get the new meshes as named children (<node>_LOD0, _LOD1; mtb_bike_LOD2; HeadGlow). The bike is packed alone with gltfpack (meshopt), like the rest of the file.
The data is copied view by view, byte for byte; views nobody uses any more are left out."""
import glob, json, os, struct, subprocess, sys, time
import numpy as np
OLD = ('frame', 'fork_bars', 'wheel_front', 'wheel_rear', 'crank', 'pedal_L', 'pedal_R', 'pegs')


def read(p):
    b = open(p, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; return json.loads(b[20:20 + n]), b[28 + n:]


def view(J, data, a, typ, norm=False, target=None):
    """a new plain accessor behind the rest"""
    a = np.ascontiguousarray(a); J['bufferViews'].append({'buffer': 0, 'byteLength': a.nbytes, **({'byteStride': a.strides[0]} if target == 34962 else {}), **({'target': target} if target else {})}); data.append(a.tobytes()); ct = {np.dtype(np.uint8): 5121, np.dtype(np.int8): 5120, np.dtype(np.uint16): 5123, np.dtype(np.float32): 5126}[a.dtype]
    J['accessors'].append({'bufferView': len(J['bufferViews']) - 1, 'componentType': ct, 'count': len(a), 'type': typ, **({'normalized': True} if norm else {})}); return len(J['accessors']) - 1


def lightbody(J, data, body, pic):
    """the light body instead of the full one, on the same skeleton: body = npz of tb_light.py, pic = its picture"""
    M = np.load(body); n = next(x for x in J['nodes'] if 'skin' in x); [n.pop(k, None) for k in ('translation', 'rotation', 'scale')]; pad = lambda a: np.concatenate([a, np.zeros((len(a), 4 - a.shape[1]), a.dtype)], 1); P = M['p'].astype(np.float32); w = M['w'] / M['w'].sum(1, keepdims=True) * 255; W = np.floor(w).astype(int)
    for _ in range(4): k = 255 - W.sum(1); i = (w - W).argmax(1); q = k > 0; W[q, i[q]] += 1                                   # (weights in bytes that add up to one)
    j = np.where(W > 0, M['j'], 0).astype(np.uint8); at = {'POSITION': view(J, data, P, 'VEC3', target=34962), 'NORMAL': view(J, data, pad(np.round(np.clip(M['n'], -1, 1) * 127).astype(np.int8)), 'VEC3', True, 34962), 'TEXCOORD_0': view(J, data, np.round(np.clip(M['u'], 0, 1) * 65535).astype(np.uint16), 'VEC2', True, 34962), 'JOINTS_0': view(J, data, j, 'VEC4', target=34962), 'WEIGHTS_0': view(J, data, W.astype(np.uint8), 'VEC4', True, 34962)}
    J['accessors'][at['POSITION']].update(min=P.min(0).tolist(), max=P.max(0).tolist()); J['bufferViews'].append({'buffer': 0, 'byteLength': os.path.getsize(pic)}); data.append(open(pic, 'rb').read()); J['images'].append({'mimeType': 'image/jpeg', 'bufferView': len(J['bufferViews']) - 1}); J['textures'].append({'source': len(J['images']) - 1})
    J['materials'].append({'name': 'light_body', 'pbrMetallicRoughness': {'baseColorTexture': {'index': len(J['textures']) - 1}, 'metallicFactor': 0, 'roughnessFactor': .78}, 'doubleSided': True}); J['meshes'].append({'primitives': [{'attributes': at, 'indices': view(J, data, M['f'].astype(np.uint16).reshape(-1, 1), 'SCALAR', target=34963), 'material': len(J['materials']) - 1}]}); n['mesh'] = len(J['meshes']) - 1
    J['skins'][0]['inverseBindMatrices'] = view(J, data, M['ibm'].astype(np.float32), 'MAT4')


def facekey(J, data, name, d, dn):
    """one more face key: d, dn = shift and change of the normal for every point, metres"""
    n = next(x for x in J['nodes'] if 'skin' in x); m = J['meshes'][n['mesh']]; p = m['primitives'][0]; k = np.nonzero(np.abs(d).max(1) > 5e-5)[0]; assert len(d) == J['accessors'][p['attributes']['POSITION']]['count']; t = {}; v = {'POSITION': d[k] / n['scale'][0], 'NORMAL': dn[k]}
    J['bufferViews'].append({'buffer': 0, 'byteLength': 2 * len(k)}); data.append(k.astype('<u2').tobytes()); ix = len(J['bufferViews']) - 1
    for a, b in v.items():
        b = b.astype('<f4'); J['bufferViews'].append({'buffer': 0, 'byteLength': b.nbytes}); data.append(b.tobytes()); full = [np.minimum(b.min(0), 0).tolist(), np.maximum(b.max(0), 0).tolist()]
        J['accessors'].append({'componentType': 5126, 'count': len(d), 'type': 'VEC3', 'min': full[0], 'max': full[1], 'sparse': {'count': len(k), 'indices': {'bufferView': ix, 'componentType': 5123}, 'values': {'bufferView': len(J['bufferViews']) - 1}}}); t[a] = len(J['accessors']) - 1
    p['targets'].append(t); m['weights'].append(0); m['extras']['targetNames'].append(name); return len(k)


def put(ride, bike, out, keep_lods=(0, 1, 2), body=None, face=None):
    gp = glob.glob(os.environ['LOCALAPPDATA'].replace('\\', '/') + '/npm-cache/_npx/*/node_modules/gltfpack/cli.js')[0]; tmp = out + '.pk.glb'
    for k in range(5):                                                              # (node dies when the PC is short of memory for a moment: once more)
        if subprocess.run(['node', gp, '-i', bike, '-o', tmp, '-cc', '-kn', '-km', '-ke', '-vpf', '-vc', '8', '-vn', '8'], check=k == 4, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0: break
        time.sleep(4)
    J, B = read(ride); P, C = read(tmp); os.remove(tmp)
    ix = {n.get('name'): i for i, n in enumerate(J['nodes'])}; MC = 'EXT_meshopt_compression'
    ext = lambda v: v.get('extensions', {}).get(MC); own = lambda v, b: (lambda e: b[e.get('byteOffset', 0):e.get('byteOffset', 0) + e['byteLength']])(ext(v) or v); data = [own(v, B) for v in J['bufferViews']] + [own(v, C) for v in P['bufferViews']]
    vb, ab, mb, tb = (len(J.get(k, [])) for k in ('bufferViews', 'accessors', 'meshes', 'materials')); clone = lambda o: json.loads(json.dumps(o))
    J['bufferViews'] += clone(P['bufferViews'])
    for a in clone(P['accessors']): a['bufferView'] += vb; J['accessors'].append(a)
    for m in clone(P['meshes']):
        for p in m['primitives']: p['attributes'] = {k: a + ab for k, a in p['attributes'].items()}; p['indices'] += ab; p['material'] += tb
        J['meshes'].append(m)
    J['materials'] += clone(P['materials'])
    gone = set()                                                                    # ---- the old bike's mesh nodes stay as empty nodes, so no clip's node number moves
    for n in OLD:
        if n in ix:
            for c in [ix[n]] + J['nodes'][ix[n]].get('children', []):
                x = J['nodes'][c]
                if 'mesh' in x and not x.get('name'): gone.add(c); x.pop('mesh'); [x.pop(k, None) for k in ('translation', 'rotation', 'scale')]
    for x in J['nodes']:
        if 'children' in x: x['children'] = [c for c in x['children'] if c not in gone] or x.pop('children') and None
        if x.get('children', 1) is None: x.pop('children')
    PN = P['nodes']; add = []
    def tree(i):
        x = clone(PN[i]); ch = x.pop('children', [])
        if 'mesh' in x: x['mesh'] += mb
        J['nodes'].append(x); k = len(J['nodes']) - 1; kids = [tree(c) for c in ch]
        if kids: x['children'] = kids
        return k
    par = {c: i for i, x in enumerate(PN) for c in x.get('children', [])}
    for i, x in enumerate(PN):
        nm = x.get('name', '')
        if '_LOD' in nm or '_LITE' in nm or nm == 'HeadGlow':
            if '_LOD' in nm and int(nm[-1]) not in keep_lods: continue
            J['nodes'][ix[PN[par[i]]['name']]].setdefault('children', []).append(tree(i)); add.append(nm)
    if body: lightbody(J, data, *body); J['nodes'].append({'name': 'HeadGlow'}); J['nodes'][ix['frame']].setdefault('children', []).append(len(J['nodes']) - 1)      # (an empty HeadGlow: code that hides it finds it)
    if face: facekey(J, data, *face)
    # ---- leave out what nobody uses: meshes, accessors, materials, pictures, views
    def renum(key, used):
        m = {o: n for n, o in enumerate(sorted(used))}; J[key] = [J[key][o] for o in sorted(used)]; return m
    live = {i for i, x in enumerate(J['nodes']) if i not in gone}; m = renum('meshes', {J['nodes'][i]['mesh'] for i in live if 'mesh' in J['nodes'][i]})
    for x in J['nodes']:
        if 'mesh' in x: x['mesh'] = m[x['mesh']]
    pr = [p for q in J['meshes'] for p in q['primitives']]; m = renum('materials', {p['material'] for p in pr})
    for p in pr: p['material'] = m[p['material']]
    refs = []
    def walk(o):
        if isinstance(o, dict):
            for k, v in o.items():
                if k.endswith('Texture') and isinstance(v, dict): refs.append(v)
                walk(v)
        elif isinstance(o, list): [walk(v) for v in o]
    walk(J['materials']); m = renum('textures', {t['index'] for t in refs}); [t.update(index=m[t['index']]) for t in refs]; m = renum('images', {t['source'] for t in J['textures']}); [t.update(source=m[t['source']]) for t in J['textures']]
    sk, an = J.get('skins', []), J['animations']; A = {a for p in pr for a in list(p['attributes'].values()) + [p['indices']] + [v for t in p.get('targets', []) for v in t.values()]} | {s['inverseBindMatrices'] for s in sk} | {s[k] for a in an for s in a['samplers'] for k in ('input', 'output')}; m = renum('accessors', A)
    for p in pr: p['attributes'] = {k: m[a] for k, a in p['attributes'].items()}; p['indices'] = m[p['indices']]; [t.update({k: m[v] for k, v in t.items()}) for t in p.get('targets', [])]
    for s in sk: s['inverseBindMatrices'] = m[s['inverseBindMatrices']]
    for a in an: [s.update(input=m[s['input']], output=m[s['output']]) for s in a['samplers']]
    V = {a['bufferView'] for a in J['accessors'] if 'bufferView' in a} | {a['sparse'][k]['bufferView'] for a in J['accessors'] if 'sparse' in a for k in ('indices', 'values')} | {i['bufferView'] for i in J['images']}; data = [data[o] for o in sorted(V)]; m = renum('bufferViews', V)
    for a in J['accessors']:
        if 'bufferView' in a: a['bufferView'] = m[a['bufferView']]
        if 'sparse' in a: [a['sparse'][k].update(bufferView=m[a['sparse'][k]['bufferView']]) for k in ('indices', 'values')]
    for i in J['images']: i['bufferView'] = m[i['bufferView']]
    blob = bytearray(); fb = 0; F = next(i for i, b in enumerate(J['buffers']) if b.get('extensions', {}).get(MC, {}).get('fallback'))
    for v, d in zip(J['bufferViews'], data):
        blob += b'\0' * (-len(blob) % 4); e = ext(v)
        if e: e['buffer'], e['byteOffset'], v['buffer'] = 0, len(blob), F; fb += -fb % 4; v['byteOffset'] = fb; fb += v['byteLength']
        else: v['buffer'], v['byteOffset'] = 0, len(blob)
        blob += d
    blob += b'\0' * (-len(blob) % 4); J['buffers'][0]['byteLength'] = len(blob); J['buffers'][F]['byteLength'] = fb
    for k in ('extensionsUsed', 'extensionsRequired'): J[k] = sorted(set(J.get(k, [])) | set(P.get(k, [])))
    js = json.dumps(J, separators=(',', ':'), ensure_ascii=False).encode(); js += b' ' * (-len(js) % 4)
    open(out, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(blob)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(blob), 0x4E4942) + bytes(blob)); return add


if __name__ == '__main__':
    r, b, o = sys.argv[1:4]; a = put(r, b, o); print('PUT', os.path.basename(o), os.path.getsize(r), '->', os.path.getsize(o), a)
