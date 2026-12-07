# p3_merge.py - Ollie (otter) pass 3: one ot_anim.json from the p3_run.py outputs of several Blenders.
#   python p3_merge.py <out.json> <base.json> <clip[,clip...]=run.json> ...
# The base's joints / bike / clips, with the named clips (and their bike_throw, if any) taken from the other runs.
import json, sys
out, base = sys.argv[1], sys.argv[2]
a = json.load(open(base)); a.setdefault('p3_runs', {})
for spec in sys.argv[3:]:
    cns, fn = spec.split('='); b = json.load(open(fn))
    for cn in cns.split(','):
        a['clips'][cn] = b['clips'][cn]; a['p3_runs'][cn] = {'from': fn.replace('\', '/').split('/')[-1], 'summary': b.get('p3', {}).get('summary', {}).get(cn)}
        if cn in b.get('bike_throw', {}): a.setdefault('bike_throw', {})[cn] = b['bike_throw'][cn]
json.dump(a, open(out, 'w')); print('merged', out, sys.argv[3:])
