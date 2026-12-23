"""builds the pieces of one group for Graphics ULTRA: <OUT>/<group>-full.glb + <group>.json, the same node names and places as the shipped group (hp3-village.json), more levels.
    blender -b --factory-startup -P hu_build.py -- <OUT folder> <group> [group ...]      ONLY=home_l1,home_l2 makes only these new, the others stay as shipped (for a quick look)"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
MOD = os.path.join(HERE, '..', '..', 'sports', 'snow', 'models', 'hp3')
os.environ.setdefault('COURSE', os.path.join(MOD, 'course.json'))
import hu_lib as L  # noqa: E402

OLD = json.load(open(os.path.join(MOD, 'hp3-village.json')))
ONLY = [x for x in os.environ.get('ONLY', 'home_l1,home_l2,home_r1,home_r2').split(',') if x]                       # the four houses at the way; the ones behind them stay as shipped (the lead's order)


def street():
    import hu_home as H
    import hk_street as ST
    out = {}
    for n in OLD['hp3-street']:
        if ONLY and n not in ONLY:
            out[n] = dict(levels=[{'lantern': ST.lantern, 'sledge': ST.sledge}[n](q) for q in (0, 1)] if n in ('lantern', 'sledge') else [ST.home(n, q) for q in (0, 1, 2)])
        elif n in ST.SPEC:
            out[n] = dict(levels=[H.uhome(n, 0), H.uhome(n, 1), ST.home(n, 1)])
        else:
            out[n] = dict(levels=[{'lantern': ST.lantern, 'sledge': ST.sledge}[n](q) for q in (0, 1)])
        out[n]['place'] = OLD['hp3-street'][n].get('place')
    return out


def forest():
    import hu_forest as F
    out = F.pieces()
    for n in F.TREES:
        out[n]['steps'] = [22, 48, 90, 150]
    out['spruce_c']['steps'] = [10, 26, 55, 110]
    return out


def of(m):
    """a module with pieces(): the fine model first, then the two steps of the shipped file"""
    def f():
        import importlib
        return importlib.import_module(m).pieces()
    return f


GROUPS = {'hp3-street': street, 'hp3-forest': forest, 'hp3-houses': of('hu_house'), 'hp3-church': of('hu_church'), 'hp3-trunk': of('hu_trunk'), 'hp3-train': of('hu_train')}


def put(nm, t, up=None):
    """a tree of nodes: {'at': (x, y, z), 'bag': Bag or None, 'kids': {name: ...}}"""
    o = L.to_object(t['bag'], nm, up, t.get('at', (0, 0, 0))) if t.get('bag') else L.empty(nm, up, t.get('at', (0, 0, 0)))
    for k, c in t.get('kids', {}).items():
        put(k, c, o)


def cnt(t):
    return len(t.F) if isinstance(t, L.Bag) else (len(t['bag'].F) if t.get('bag') else 0) + sum(cnt(c) for c in t.get('kids', {}).values())

if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]
    os.makedirs(a[0], exist_ok=True)
    for g in a[1:]:
        L.clear()
        info = {}
        for name, d in GROUPS[g]().items():
            meta, lv = {k: v for k, v in d.items() if k != 'levels' and v is not None}, d['levels']
            for q, b in enumerate(lv):
                nm = name + ('_LOD%d' % q if q else '')
                L.to_object(b, nm) if isinstance(b, L.Bag) else put(nm, b)
                meta.setdefault('tris', []).append(cnt(b))
            info[name] = meta
            if not isinstance(lv[0], L.Bag):
                continue
            v = lv[0].V
            meta.update(lamps=L.lamps_json(lv[0]), box=[[round(min(p.x for p in v), 2), round(min(p.z for p in v), 2), round(min(-p.y for p in v), 2)], [round(max(p.x for p in v), 2), round(max(p.z for p in v), 2), round(max(-p.y for p in v), 2)]])
            info[name] = meta
            o = OLD.get(g, {}).get(name, {}).get('box')
            if o:
                print('BOX', name, 'new', meta['box'], 'old', o)
        L.export(os.path.join(a[0], g + '-full.glb'))
        json.dump(info, open(os.path.join(a[0], g + '.json'), 'w'), indent=1)
        print('BUILD', g, {k: v['tris'] for k, v in info.items()})
