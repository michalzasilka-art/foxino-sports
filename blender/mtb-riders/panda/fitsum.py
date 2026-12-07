# fitsum.py <fit log>: one line per clip from fit.py's FIT lines
import sys, json
for l in open(sys.argv[1], encoding='utf8', errors='replace'):
    if not l.startswith('FIT '):
        if 'rror' in l: print(l.strip())
        continue
    _, n, j = l.split(' ', 2); d = json.loads(j)
    sc = d.get('seat_c', {}); pl = d.get('palmL', {}).get('max_mm', -1); pr = d.get('palmR', {}).get('max_mm', -1)
    print(n.ljust(15), 'clear %5.1f lean %4.1f seat_c %6.1f..%5.1f palm %4.1f %4.1f' % (d['clear']['min_mm'], d['lean_max'], sc.get('min_mm', 0), sc.get('max_mm', 0), pl, pr),
          ' '.join('%s r%.2f/h%.2f' % (k, d[k]['reach_max'], d[k]['hare_reach_max']) for k in ('handL', 'handR', 'footL', 'footR')))
