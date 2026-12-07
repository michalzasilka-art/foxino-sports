# surf_table.py <surf.json from surf_qa.py>: the second-pass contact table, hare and the rider measured the same way on the skinned
# surface, every frame (30/s) where hare is on the contact. Limits: seat -8..+5 mm (sink..gap) where hare sits and no higher rise than
# hare's elsewhere, palm (fist centre to grip axis) <= 10 mm, sole on the pedal top -5..+5 mm, frame / crank / wheels <= 10 mm.
import sys, json
d = json.load(open(sys.argv[1])); W = {}
def upd(k, who, v, at, f=max):
    if v is None: return
    e = W.setdefault(k, {}).setdefault(who, [None, ''])
    if e[0] is None or f(v, e[0]) == v and v != e[0]: e[0] = v; e[1] = at
rows = []
for clip, fr in d['clips'].items():
    s = {'hare': {}, 'ride': {}}
    for r in fr:
        at = '%s#%d' % (clip, r['i'])
        for who in ('hare', 'ride'):
            m = r[who]; q = s[who]
            if r['flags']['seat'] and m['seat'] is not None:
                upd('seat sink (mm)', who, -m['seat'], at); upd('seat gap (mm)', who, m['seat'], at)
                q['seat'] = (min(q.get('seat', (9e9, -9e9))[0], m['seat']), max(q.get('seat', (9e9, -9e9))[1], m['seat']))
            for k in 'LR':
                if r['flags']['hand' + k]:
                    upd('palm %s to grip axis (mm)' % k, who, m['palm' + k][0], at); q['palm' + k] = max(q.get('palm' + k, 0), m['palm' + k][0])
                if r['flags']['foot' + k] and m['sole' + k] is not None:
                    upd('sole %s gap (mm)' % k, who, m['sole' + k], at); upd('sole %s sink (mm)' % k, who, -m['sole' + k], at)
                    q['sole' + k] = (min(q.get('sole' + k, (9e9, -9e9))[0], m['sole' + k]), max(q.get('sole' + k, (9e9, -9e9))[1], m['sole' + k]))
            for p, v in m['clash'].items():
                key = 'in %s (mm)' % p
                upd(key, who, v[0], at + ' ' + v[1]); q[p] = max(q.get(p, 0), v[0])
            upd('head/chest in bars (mm)', who, -m['head'], at)
            if not r['flags']['seat'] and r['hare']['seat'] is not None and r['ride']['seat'] is not None:
                # each rider's rise over its own resting seat value (rider -2 mm, hare -11 mm: hare rests 11 mm into its saddle)
                upd('off-seat rise over hare (mm)', who, ((m['seat'] + 2) - (r['hare']['seat'] + 11)) if who == 'ride' else 0.0, at)
    rows.append((clip, s))
fmt = lambda t: '-' if t is None else ('%.0f..%.0f' % t if isinstance(t, tuple) else '%.0f' % t)
print('%-15s | %-26s | %-26s' % ('clip', 'seat  palmL palmR  frame crank', 'hare: seat palmL palmR frame'))
for clip, s in rows:
    r, h = s['ride'], s['hare']
    print('%-15s | %9s %5s %5s %5s %5s | %9s %5s %5s %5s' % (clip, fmt(r.get('seat')), fmt(r.get('palmL')), fmt(r.get('palmR')), fmt(r.get('frame')), fmt(r.get('crank')),
          fmt(h.get('seat')), fmt(h.get('palmL')), fmt(h.get('palmR')), fmt(h.get('frame'))))
print()
print('%-30s %-34s %-34s' % ('worst over all contact frames', 'rider', 'hare'))
for k in sorted(W):
    e = W[k]; r = e.get('ride', [None, '']); h = e.get('hare', [None, ''])
    print('%-30s %7s %-26s %7s %-26s' % (k, '-' if r[0] is None else '%.1f' % r[0], r[1][:26], '-' if h[0] is None else '%.1f' % h[0], h[1][:26]))
