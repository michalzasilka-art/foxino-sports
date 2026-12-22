"""Proves that a new ride file still has the old rider: python tb_verify.py <old ride folder> <new ride folder> [riders]
<rider>-ride*.glb: same body, skin, face keys, pictures and clips, byte for byte (compressed data compared as it lies in the file), same named nodes in the same places (Foxino has one more face key).
<rider>-lite*.glb: the same skeleton and exactly the same clips as the full file."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tb_put import read
MC = 'EXT_meshopt_compression'


def data(J, B, i):
    a = J['accessors'][i]; out = [a['componentType'], a['count'], a['type'], a.get('normalized'), a.get('byteOffset', 0)]
    for k in ([a['bufferView']] if 'bufferView' in a else []) + ([a['sparse']['indices']['bufferView'], a['sparse']['values']['bufferView'], ] if 'sparse' in a else []):
        v = J['bufferViews'][k]; e = v.get('extensions', {}).get(MC); o = e or v; out.append((v.get('byteStride'), {k2: x for k2, x in (e or {}).items() if k2 not in ('buffer', 'byteOffset')}, B[o.get('byteOffset', 0):o.get('byteOffset', 0) + o['byteLength']]))
    return out


bad = 0
for who in (sys.argv[3].split() if len(sys.argv) > 3 else ('foxino', 'rob', 'bear', 'hare')):
    for m in ('', '-m'):
        (J, B), (K, C) = (read(f'{f}/{who}-ride{m}.glb') for f in sys.argv[1:3]); e = []
        for i, x in enumerate(J['nodes']):
            y = K['nodes'][i]
            if x.get('name') and any(x.get(k) != y.get(k) for k in ('name', 'translation', 'rotation', 'scale')): e.append(('node', x['name']))
        sj, sk = ([(i, x) for i, x in enumerate(Z['nodes']) if 'skin' in x] for Z in (J, K))
        for (i, x), (_, y) in zip(sj, sk):
            if any(x.get(k) != y.get(k) for k in ('translation', 'rotation', 'scale', 'name')): e.append('body node')
            p, q = J['meshes'][x['mesh']], K['meshes'][y['mesh']]
            if (p.get('extras') or {}).get('targetNames', []) != (q.get('extras') or {}).get('targetNames', [])[:5] or len(p['primitives']) != len(q['primitives']): e.append('body mesh')
            for a, b in zip(p['primitives'], q['primitives']):
                if set(a['attributes']) != set(b['attributes']) or data(J, B, a['indices']) != data(K, C, b['indices']) or any(data(J, B, a['attributes'][k]) != data(K, C, b['attributes'][k]) for k in a['attributes']): e.append('body data')
                for t, u in zip(a.get('targets', []), b.get('targets', [])):
                    if any(data(J, B, t[k]) != data(K, C, u[k]) for k in t): e.append('face keys')
                ma, mb = J['materials'][a['material']], K['materials'][b['material']]
                if ma['name'] != mb['name']: e.append('material')
                pics = lambda Z, D, w: [D[(lambda v: v.get('byteOffset', 0))(Z['bufferViews'][Z['images'][Z['textures'][w[k]['index']]['source']]['bufferView']]):][:Z['bufferViews'][Z['images'][Z['textures'][w[k]['index']]['source']]['bufferView']]['byteLength']] for k in sorted(w) if isinstance(w[k], dict) and 'index' in w[k]]
                if pics(J, B, {**ma, **ma.get('pbrMetallicRoughness', {})}) != pics(K, C, {**mb, **mb.get('pbrMetallicRoughness', {})}): e.append('pictures')
        s, t = J['skins'][0], K['skins'][0]
        if s['joints'] != t['joints'] or data(J, B, s['inverseBindMatrices']) != data(K, C, t['inverseBindMatrices']): e.append('skin')
        old = {a['name']: a for a in J['animations']}; new = {a['name']: a for a in K['animations']}
        for n, a in old.items():
            b = new.get(n)
            if not b or [c['target'] for c in a['channels']] != [c['target'] for c in b['channels']] or any(data(J, B, p[k]) != data(K, C, q[k]) for p, q in zip(a['samplers'], b['samplers']) for k in ('input', 'output')): e.append(('clip', n))
        bad += len(e); print(who + m, 'RIDER UNCHANGED' if not e else e[:6], len(B), '->', len(C), 'bytes; clips', len(old), '->', len(new), sorted(set(new) - set(old)))
for who in (sys.argv[3].split() if len(sys.argv) > 3 else ('rob', 'bear', 'hare')):
    for m in ('', '-m'):
        if who == 'foxino': continue
        (J, B), (K, C) = read(f'{sys.argv[2]}/{who}-ride{m}.glb'), read(f'{sys.argv[2]}/{who}-lite{m}.glb'); e = []; nm = lambda Z, i: Z['nodes'][i].get('name')
        for i, x in enumerate(J['nodes']):
            if 'skin' in x or '_LOD' in x.get('name', '') or (not x.get('name') and 'mesh' in x) or x.get('name') == 'HeadGlow': continue
            if any(x.get(k) != K['nodes'][i].get(k) for k in ('name', 'translation', 'rotation', 'scale')): e.append(('node', x.get('name')))
        if [nm(J, i) for i in J['skins'][0]['joints']] != [nm(K, i) for i in K['skins'][0]['joints']]: e.append('skin')
        for a, b in zip(J['animations'], K['animations']):
            if a['name'] != b['name'] or [(nm(J, c['target']['node']), c['target']['path']) for c in a['channels']] != [(nm(K, c['target']['node']), c['target']['path']) for c in b['channels']]: e.append(('clip', a['name'])); continue
            for p, q in zip(a['samplers'], b['samplers']):
                for k in ('input', 'output'):
                    u, v = data(J, B, p[k]), data(K, C, q[k])
                    if u[:4] != v[:4] or u[5:] != v[5:]: e.append(('keys', a['name']))
        if len(J['animations']) != len(K['animations']): e.append('number of clips')
        n = lambda Z, x: sum(Z['accessors'][p['indices']]['count'] // 3 for p in Z['meshes'][x['mesh']]['primitives']); body = sum(n(K, x) for x in K['nodes'] if 'skin' in x); rest = sum(n(K, x) for x in K['nodes'] if 'mesh' in x and 'skin' not in x); bad += len(e); print(who + '-lite' + m, 'SAME SKELETON AND CLIPS' if not e else e[:6], len(C), 'bytes; triangles: body', body, '+ bike', rest, '=', body + rest)
print('ALL FINE' if not bad else 'SOMETHING IS WRONG')
