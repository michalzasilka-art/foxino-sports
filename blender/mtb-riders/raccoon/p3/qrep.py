# qrep.py <qa.json> [clip] : worst per class with where, contacts summary
import json, sys
R = json.load(open(sys.argv[1])); only = sys.argv[2].split(',') if len(sys.argv) > 2 else None
for clip, C in R['clips'].items():
    if only and clip not in only: continue
    rows = C['rows']; out = []
    for key in ('in', 'bin'):
        for cls in ('other', 'grip', 'sole', 'saddle', 'wrap'):
            v = [(r[key][cls][0], r['f'], r[key][cls][1], r[key][cls][2]) for r in rows if cls in r[key]]
            if v: m = max(v); out.append('%s.%s %.1f@%d %s/%s' % (key, cls, m[0] * 1000, m[1], m[2], m[3]))
    seat = [r['seat'] for r in rows if r.get('seat') is not None]
    sole = [r[k] for r in rows for k in ('soleLeft', 'soleRight') if r.get(k) is not None]
    fist = [r[k] for r in rows for k in ('fistLeft', 'fistRight') if r.get(k)]
    s = 'seat %.1f..%.1f' % (min(seat) * 1000, max(seat) * 1000) if seat else 'seat -'
    s += ' sole %.1f..%.1f' % (min(sole) * 1000, max(sole) * 1000) if sole else ' sole -'
    s += ' fist cen %.1f gap %.1f pen %.1f' % (max(f[0] for f in fist) * 1000, max(f[3] for f in fist) * 1000, max(f[2] for f in fist) * 1000) if fist else ' fist -'
    sp = ' '.join('%s %.1f/%.1f' % (k, v['peak'], v['spike']) for k, v in C['speed'].items())
    print(clip, '|', s, '|', sp, '| flips', len(C['flips']), '| loop', C['loop_deg'] and round(C['loop_deg'], 2))
    for o in out: print('    ', o)
