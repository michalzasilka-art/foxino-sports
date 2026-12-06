# fitsum.py <fit log>: one line per clip from fit.py's FIT lines
import sys, json
for l in open(sys.argv[1], encoding='utf8', errors='replace'):
    if not l.startswith('FIT '): 
        if 'rror' in l: print(l.strip())
        continue
    _, n, j = l.split(' ', 2); d = json.loads(j)
    print(n.ljust(15), 'clear %6.1f sh %3.0f lean %4.1f seat %5.1f/h%5.1f' % (d['clear']['min_mm'], d.get('shift',{}).get('max_mm',0), d['lean_max'], d['seat']['contact_max'], d['seat']['hare_contact_max']),
          ' '.join('%s c%.0f r%.2f/h%.2f' % (k, d[k]['contact_max'], d[k]['reach_max'], d[k]['hare_reach_max']) for k in ('handL', 'handR', 'footL', 'footR')))
