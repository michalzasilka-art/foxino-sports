# clipdiag.py <qa.json> <anim.json> <clip> [qa_hare_om.json] : per-frame overview of one clip (depths, contacts, weights, speeds)
import json, sys
R = json.load(open(sys.argv[1])); A = json.load(open(sys.argv[2])); clip = sys.argv[3]
H = json.load(open(sys.argv[4])) if len(sys.argv) > 4 else None
C = R['clips'][clip]; I = A['clips'][clip]['info']
for r, i in zip(C['rows'], I):
    f = r['f']
    d = []
    for k in ('in', 'bin'):
        for cls, v in r[k].items():
            if cls == 'wrap' or v[0] * 1000 < 2: continue
            d.append('%s.%s %.1f %s/%s' % (k, cls, v[0] * 1000, v[1], v[2]))
    fl = r['flags']; fs = ''.join(c if fl.get(k) else '-' for k, c in (('handLeft', 'L'), ('handRight', 'R'), ('footLeft', 'l'), ('footRight', 'r'), ('seat', 's')))
    w = i['w']
    ws = 'w %.2f %.2f %.2f %.2f %.2f' % (w['handLeft'], w['handRight'], w['footLeft'], w['footRight'], w['seat'])
    seat = '' if r.get('seat') is None else 'seat %.1f' % (r['seat'] * 1000)
    sole = ' '.join('%s %.1f' % (k[4], r[k] * 1000) for k in ('soleLeft', 'soleRight') if r.get(k) is not None)
    print('%2d %s %s phi %s hy %.3f al %s/%s %s %s | %s' % (f, fs, ws, i.get('phi'), i.get('hy', 0), i['alpha']['Left'], i['alpha']['Right'], seat, sole, '; '.join(d)))
om = C.get('om')
if om:
    for b in sys.argv[5].split(',') if len(sys.argv) > 5 else []:
        print(b, 'rac', om[b])
        if H and clip in H['clips']: print(b, 'har', H['clips'][clip]['om'][b])
