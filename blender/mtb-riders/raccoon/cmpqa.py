import json, sys
r = json.load(open('qa/raccoon-qa.json')); h = json.load(open('qa/hare-qa.json'))
print('keys', [k for k in r if k != 'clips'])
for c in r['clips']:
    ri = r['clips'][c]['inside_max']; hi = h['clips'][c]['inside_max']
    bad = {p: (ri[p], hi[p]) for p in ri if p != 'fork_bars' and (ri[p][0] > hi[p][0] or ri[p][1] > hi[p][1] + 0.003) and ri[p][0] > 0}
    rc = r['clips'][c]['contact_max']; hc = h['clips'][c]['contact_max']
    print(c.ljust(15), 'BAD' if bad else 'ok ', bad, ' fb', ri['fork_bars'], hi['fork_bars'])
