# qamap.py <workdir> <qa dir>: the face scripts' vertex lists (merged face blend) -> the unmerged QA blend's vertex indices
# (prep.py NOMERGE=1 on out_dec.glb keeps the glTF order: old glTF verts, then the new mouth-line + lid verts). Face indices stay.
import json, sys, os
W, Q = sys.argv[1], sys.argv[2]; os.makedirs(Q, exist_ok=True); L = lambda f: json.load(open(os.path.join(W, f)))
mp = L('map.json'); gmap = mp['gmap']; NG = mp['NG']; NB = mp['NB']
inv = {}
for g, m in enumerate(gmap): inv.setdefault(m, []).append(g)
conv = lambda vs: sorted(set(x for v in vs for x in (inv[v] if v < NB else [NG + v - NB])))
c = L('mouth_cls.json'); json.dump({'inside': c['inside'], 'rim': conv(c['rim']), 'iv': conv(c['iv']), 'skin': c['skin']}, open(os.path.join(Q, 'mouth_cls.json'), 'w'))
r = L('roles.json'); json.dump({k: conv(v) for k, v in r.items()}, open(os.path.join(Q, 'roles.json'), 'w'))
e = L('eyes_rep.json'); e['lid_first_vertex'] = NG + e['lid_first_vertex'] - NB; json.dump(e, open(os.path.join(Q, 'eyes_rep.json'), 'w'))
print('QAMAP lid_first_vertex', e['lid_first_vertex'])
