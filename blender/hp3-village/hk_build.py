"""builds the pieces of one group and writes <OUT>/<group>-full.glb + <group>.json (triangles, lamps, box; game axes from the piece's origin).
    blender -b --factory-startup -P hk_build.py -- <OUT folder> <group> [group ...]"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import hk_lib as L  # noqa: E402


def houses():
    import hk_house as H
    out = {}
    for n in H.SPEC:
        s1 = H.ROOF[n]['ridge']
        out[n] = dict(levels=[H.house(n, 0), H.house(n, 1)], ground_at=[[round(H.CR.ground(s1 + s, d) - H.C_Y(s1), 2) for d in range(-14, 15, 2)] for s in range(-14, 15, 2)])
    return out


def group(g):
    if g == 'hp3-houses':
        return houses()
    import importlib
    return importlib.import_module({'hp3-train': 'hk_train', 'hp3-church': 'hk_church', 'hp3-trunk': 'hk_trunk', 'hp3-forest': 'hk_forest', 'hp3-street': 'hk_street'}[g]).pieces()


if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]
    os.makedirs(a[0], exist_ok=True)
    for g in a[1:]:
        L.clear()
        info = {}
        for name, lv in group(g).items():
            meta = {}
            if isinstance(lv, dict):
                meta, lv = {k: v for k, v in lv.items() if k != 'levels'}, lv['levels']
            for q, b in enumerate(lv):
                nm = name + ('_LOD%d' % q if q else '')
                if isinstance(b, L.Bag):
                    L.to_object(b, nm)
                    v = b.V
                    if q == 0:
                        meta.update(lamps=L.lamps_json(b), box=[[round(min(p.x for p in v), 2), round(min(p.z for p in v), 2), round(min(-p.y for p in v), 2)], [round(max(p.x for p in v), 2), round(max(p.z for p in v), 2), round(max(-p.y for p in v), 2)]])
                else:                                                     # a tree of nodes: {'at': (x, y, z), 'bag': Bag or None, 'kids': {name: ...}}
                    def put(nm, t, up=None):
                        o = L.to_object(t['bag'], nm, up, t.get('at', (0, 0, 0))) if t.get('bag') else L.empty(nm, up, t.get('at', (0, 0, 0)))
                        for k, c in t.get('kids', {}).items():
                            put(k, c, o)
                    put(nm, b)
                cnt = lambda t: len(t.F) if isinstance(t, L.Bag) else (len(t['bag'].F) if t.get('bag') else 0) + sum(cnt(c) for c in t.get('kids', {}).values())
                meta.setdefault('tris', []).append(cnt(b))
            info[name] = meta
        L.export(os.path.join(a[0], g + '-full.glb'))
        json.dump(info, open(os.path.join(a[0], g + '.json'), 'w'), indent=1)
        print('BUILD', g, {k: v['tris'] for k, v in info.items()})
