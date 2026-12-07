# p3_frames.py <qa.json> <clip> [hare_qa.json]: per-frame dump of one clip from p3_qa.py (overlaps in mm, limb speeds)
import json, sys
q = json.load(open(sys.argv[1])); clip = sys.argv[2]; h = json.load(open(sys.argv[3])) if len(sys.argv) > 3 else None
c = q['clips'][clip]; sp = c['sp']; hs = h['clips'][clip]['sp'] if h else None
for r in c['rows']:
    f = r['f']; ins = {k: (round(v[0] * 1000, 1), v[1][:5], v[3]) for k, v in r['ins'].items() if k in ('body', 'dense_body', 'seattop', 'sole', 'grip')}
    top = sorted(((sp[b][f - 1], b) for b in sp), reverse=True)[:3] if f else []
    ht = sorted(((hs[b][f - 1], b) for b in hs), reverse=True)[:2] if (f and hs) else []
    fl = ''.join(k[0] + k[-1] if v else '..' for k, v in r['contact'].items())
    print(f, fl, ins, [(round(a, 1), b) for a, b in top], 'hare', [(round(a, 1), b) for a, b in ht])
