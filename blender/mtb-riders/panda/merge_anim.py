# merge_anim.py <base anim.json> <out anim.json> <part anim.json>...: the clips of each part file (refine.py runs on a few clips each)
# replace the base file's clips; everything else of the base is kept.
import sys, json
base = json.load(open(sys.argv[1]))
for f in sys.argv[3:]:
    p = json.load(open(f))
    for k, v in p['clips'].items():
        base['clips'][k] = v
        base.setdefault('summary', {})[k] = p.get('summary', {}).get(k, {})
        print('merged', k, 'from', f)
json.dump(base, open(sys.argv[2], 'w'))
