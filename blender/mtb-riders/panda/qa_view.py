# qa_view.py <qa.json>: one line per clip from qa_ride.py's report
import sys, json
d = json.load(open(sys.argv[1]))
for n, c in d['clips'].items():
    cl = {p: (e['n'], e['depth_mm'], sorted(e['bones'].items(), key=lambda x: -x[1])[:2]) for p, e in c['clash'].items()}
    print(n.ljust(15), 'grip %5.1f sink %5.1f gap %s flips %s kneeback %d clash %s' % (c['grip_max_mm'], c['seat_sink_mm'], c['seat_gap_mm'], c['flips'][:3], len(c['knee_back']), cl))
print('TOTAL', d['total'])
