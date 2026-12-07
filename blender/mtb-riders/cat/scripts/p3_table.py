# p3_table.py: the per-clip table (BRIEF-P3 "one measure") from p3_qa.py outputs, the cat next to hare.
#   python p3_table.py <qa_cat.json> <qa_hare.json> > table.md
# body = deepest counted overlap (classes body / dense_body; seattop over 8 mm, sole over 3 mm, grip skin over 2 mm count
# too), mm, with frame / part / bone; contacts = seat gap / sink, sole gap / sink, palm-to-grip, paw skin in / gap to the
# rubber (mm); speed = peak deg / frame per group (arms / legs / spine), limit hare x 1.15 (at least 1), spike = peak
# 2nd difference, limit hare's (at least 1); flip = elbow / knee bend-direction change per frame (deg); loop = frame 0 vs
# last (deg, looping clips); thr = frames the cat's closed paw is threaded on the bar while hare's hand is already off.
import json, sys
c = json.load(open(sys.argv[1])); h = json.load(open(sys.argv[2]))
G = ('arms', 'legs', 'spine')
LIM = {'body': 0.005, 'dense_body': 0.005, 'seattop': 0.008, 'dense_seattop': 0.008, 'sole': 0.003, 'dense_sole': 0.003,
       'grip': 0.002, 'dense_grip': 0.002}


def worst(w):
    """deepest counted overlap as a fraction of its limit -> (ratio, mm, class, frame, part, bone)."""
    best = (0.0, 0.0, '-', '', '', '')
    for k, v in w['inside'].items():
        if k not in LIM: continue
        d = v[0]; ex = d / LIM[k] if k.endswith('body') else (d - LIM[k]) / 0.005 + 1 if d > LIM[k] else 0
        if ex > best[0]: best = (ex, d * 1000, k, v[1], v[2], v[4])
    return best


def mm(x): return '-' if x is None else '%.1f' % (x * 1000)


print('| clip | rider | body-in-bike mm (class, frame, part, bone) | seat gap/sink | sole gap/sink | palm | grip in/gap | arms pk/sp | legs pk/sp | spine pk/sp | flip | loop | thr |')
print('|---|---|---|---|---|---|---|---|---|---|---|---|---|')
for clip in c['clips']:
    for who, q in (('cat', c), ('hare', h)):
        w = q['clips'][clip]['worst']; wb = worst(w); hs = h['clips'][clip]['worst']['speed']; sp = w['speed']
        cells = []
        for g in G:
            pk, s2 = sp[g]['peak'], sp[g]['spike']; flag = ''
            if who == 'cat':
                if pk > max(hs[g]['peak'] * 1.15, 1.0): flag += ' P!'
                if s2 > max(hs[g]['spike'], 1.0): flag += ' S!'
            cells.append('%.1f/%.1f%s' % (pk, s2, flag))
        rows = q['clips'][clip]['rows']; thr = sum(1 for r in rows for sd in 'LR' if r.get('thr', {}).get(sd, [False])[0])
        body = '%.1f (%s, f%s, %s, %s)%s' % (wb[1], wb[2], wb[3], wb[4], wb[5], ' OVER' if wb[0] > 1 else '') if wb[1] else '0'
        print('| %s | %s | %s | %s/%s | %s/%s | %s | %s/%s | %s | %s | %s | %s | %s | %s |' % (
            clip if who == 'cat' else '', who, body, mm(w['seat_gap']), mm(w['seat_sink']), mm(w['foot_gap']), mm(w['foot_sink']),
            mm(w['hand']), mm(w['grip_in']), mm(w['grip_gap']), cells[0], cells[1], cells[2], w['flip'][0],
            '-' if w['loop'] is None else round(w['loop'], 2), thr))
