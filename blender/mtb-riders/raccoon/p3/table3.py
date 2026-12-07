# table3.py <qa_rider.json> <qa_hare.json> [out.md] : the per-clip pass-3 table, rider vs hare (same script, same frames)
import json, sys
R = json.load(open(sys.argv[1])); H = json.load(open(sys.argv[2])); OUT = sys.argv[3] if len(sys.argv) > 3 else None
LIM = {'other': 5.0, 'grip': 2.0, 'sole': 3.0, 'saddle': 8.0}


def summ(C):
    rows = C['rows']; o = {}
    for cls in ('other', 'grip', 'sole', 'saddle', 'wrap'):
        v = [(max(r['in'].get(cls, [0])[0], r['bin'].get(cls, [0])[0]) * 1000, r['f'], (r['in'].get(cls) or r['bin'].get(cls) or [0, '', ''])) for r in rows]
        m = max(v, key=lambda x: x[0]); o[cls] = m
    seat = [r['seat'] * 1000 for r in rows if r.get('seat') is not None]
    sole = [r[k] * 1000 for r in rows for k in ('soleLeft', 'soleRight') if r.get(k) is not None]
    fist = [r[k] for r in rows for k in ('fistLeft', 'fistRight') if r.get(k)]
    o['seat'] = (min(seat), max(seat)) if seat else None
    o['sole'] = (min(sole), max(sole)) if sole else None
    o['fist'] = (max(f[0] for f in fist) * 1000, max(f[3] for f in fist) * 1000, max(f[2] for f in fist) * 1000) if fist else None
    o['speed'] = {k: (v['peak'], v['spike']) for k, v in C['speed'].items()}
    o['flips'] = len(C['flips']); o['loop'] = C['loop_deg']
    return o


lines = []
hdr = '| clip | body in bike (other) mm | grip / sole / saddle mm | seat gap..sink mm | sole mm | fist: centre / gap / pen mm | arms deg/f (spike) | legs | spine | flips |'
lines.append(hdr); lines.append('|' + '---|' * 10)
bad = []
for clip in R['clips']:
    r = summ(R['clips'][clip]); h = summ(H['clips'][clip]) if clip in H['clips'] else None
    f = lambda x: '-' if x is None else '%.1f..%.1f' % x
    fi = lambda x: '-' if x is None else '%.1f / %.1f / %.1f' % x
    def spd(g):
        a, b = r['speed'][g]; ha, hb = h['speed'][g]
        flag = '' if (a <= ha * 1.15 + 0.5 and b <= hb + 0.5) else ' **'
        if flag: bad.append((clip, g, round(a, 1), round(ha, 1), round(b, 1), round(hb, 1)))
        return '%.1f (%.1f) / hare %.1f (%.1f)%s' % (a, b, ha, hb, flag)
    oth = r['other'];
    for cls, lim in LIM.items():
        if r[cls][0] > lim: bad.append((clip, cls, round(r[cls][0], 1), r[cls][1], r[cls][2][1:]))
    lines.append('| %s | %.1f f%d %s/%s (hare %.1f) | %.1f / %.1f / %.1f | %s (hare %s) | %s (hare %s) | %s (hare %s) | %s | %s | %s | %d |' % (
        clip, oth[0], oth[1], oth[2][1] if len(oth[2]) > 1 else '', oth[2][2] if len(oth[2]) > 2 else '', h['other'][0],
        r['grip'][0], r['sole'][0], r['saddle'][0], f(r['seat']), f(h['seat']), f(r['sole']), f(h['sole']), fi(r['fist']), fi(h['fist']),
        spd('arms'), spd('legs'), spd('spine'), r['flips']))
txt = '\n'.join(lines)
print(txt)
print('\nOVER LIMIT:')
for b in bad: print('  ', b)
if OUT: open(OUT, 'w').write(txt + '\n')
