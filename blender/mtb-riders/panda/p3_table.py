# p3_table.py <rider p3.json> <hare p3.json> [out.txt]: the pass-3 per-clip table (qa_p3.py output), the rider against hare.
#   bib     body in bike, worst frame (mm; limit 5), where
#   seat    shorts over the saddle top on hare's seated frames, min..max (mm; gap <= 5, sink <= 8)
#   sole    sole over its pedal top on hare's foot frames, worst gap L / R (mm; <= 3, plus hare's own gap on that frame when hare's
#           sole is already off its pedal: the last flagged frame of a lift, where hare's foot leaves first)
#   palm    palm skin to the grip rubber on hare's hand frames, worst L / R (mm; <= 5, plus however far hare's own palm is off its
#           usual grip distance on that frame: the first / last frame of a grab or a release, where hare's paw rolls on or off)
#   gin     hand skin into the rubber (mm), shown with hare's; a note, not a limit: the panda paw is a thin mitten closed to hare's
#           finger curl, so its inner skin sits deeper in the rubber than hare's (hare itself 7-11 mm)
#   slide   the hand's move along its grip from the grip key on hare's hand frames (mm; <= 15, plus however far hare's own hand is
#           from its usual place along the grip on that frame: in trick_360 hare slides its paws 20-30 mm along the bar as it lets go
#           and re-grabs)
#   fist    fist centre to the grip axis, worst L / R (pass 2's number)
#   speed   peak turn per frame (deg) arms / legs / spine, rider vs hare (limit hare x 1.15); d2 the same for the 2nd difference (<= hare)
import sys, json
R = json.load(open(sys.argv[1])); H = json.load(open(sys.argv[2]))
out = []
def p(s=''): out.append(s); print(s)
def rng(v): return '-' if not v else '%.0f..%.0f' % (min(v), max(v))
def mx(v): return '-' if not v else '%.1f' % max(v)
p('%-15s | %-34s | %-7s | %-9s | %-9s | %-11s | %-11s || %-22s | %-22s | %-14s | flips loop' % (
    'clip', 'body in bike (mm, frame, where)', 'hare', 'seat', 'sole L/R', 'palm L/R', 'gin/fist', 'speed a/l/s (hare)', 'd2 a/l/s (hare)', 'hips mm/f (h)'))
fails = []; notes = []
for clip, d in R['clips'].items():
    rows = d['rows']; s = d['summary']; hs = H['clips'][clip]['summary']; hr = H['clips'][clip]['rows']
    w = max(rows, key=lambda r: r['bib']); at = w['bib_at']
    where = '' if not at else '%s %s %s' % (at.get('part', ''), at.get('bone', ''), 'b>' if at.get('dir') == 'bike_in' else '')
    seat = [r['seat'] for r in rows if r['flags']['seat'] and r['seat'] is not None]
    sole = {k: [r['sole' + k] for r in rows if r['flags']['foot' + k] and r['sole' + k] is not None] for k in 'LR'}
    stol = {k: [3 + max(0.0, hr[i]['sole' + k] or 0.0) for i, r in enumerate(rows) if r['flags']['foot' + k] and r['sole' + k] is not None] for k in 'LR'}
    palm = {k: [r['palm' + k] for r in rows if r['flags']['hand' + k] and r['palm' + k] is not None] for k in 'LR'}
    ptol = {}
    for k in 'LR':
        dhs = sorted(r['flags'].get('dh' + k, 0) for r in rows if r['flags']['hand' + k])
        med = dhs[len(dhs) // 2] if dhs else 0
        ptol[k] = [5 + max(0.0, r['flags'].get('dh' + k, 0) - med) for r in rows if r['flags']['hand' + k] and r['palm' + k] is not None]
    hgin = [r['grip_in' + k] for r in hr for k in 'LR' if r['flags']['hand' + k]]
    gin = [r['grip_in' + k] for r in rows for k in 'LR' if r['flags']['hand' + k]]
    fist = [r['fist' + k] for r in rows for k in 'LR' if r['flags']['hand' + k]]
    sp = s['speed']; hsp = hs['speed']; d2 = s['d2']; hd2 = hs['d2']
    def cmp(a, b, k): return '%.0f/%.0f/%.0f (%.0f/%.0f/%.0f)' % (a['arms'][0], a['legs'][0], a['spine'][0], b['arms'][0], b['legs'][0], b['spine'][0])
    lc = '-' if not s['loop_close'] else '%.1f' % s['loop_close'][0]
    p('%-15s | %5.1f #%-2d %-25s | %7.1f | %-9s | %4s %4s | %4s %4s | %4s %5s | %-22s | %-22s | %5.0f (%3.0f) | %d %s' % (
        clip, w['bib'], w['i'], where[:25], hs['bib_max'], rng(seat), mx(sole['L']), mx(sole['R']), mx(palm['L']), mx(palm['R']),
        mx(gin), mx(fist), cmp(sp, hsp, 0), cmp(d2, hd2, 0), sp['hips_mm'][0], hsp['hips_mm'][0], len(s['flips']), lc))
    if w['bib'] > 5: fails.append('%s bib %.1f #%d %s' % (clip, w['bib'], w['i'], where))
    for g in ('arms', 'legs', 'spine'):
        if sp[g][0] > hsp[g][0] * 1.15 + 0.5: fails.append('%s speed %s %.1f > hare %.1f x1.15 (%s)' % (clip, g, sp[g][0], hsp[g][0], sp[g][1]))
        if d2[g][0] > hd2[g][0] + 0.5: fails.append('%s d2 %s %.1f > hare %.1f (%s)' % (clip, g, d2[g][0], hd2[g][0], d2[g][1]))
    if seat and (max(seat) > 5 or min(seat) < -8): fails.append('%s seat %s' % (clip, rng(seat)))
    for k in 'LR':
        sb = [(v, t) for v, t in zip(sole[k], stol[k]) if v > t]
        if sb: fails.append('%s sole %s gap %.1f (allowed %.1f)' % (clip, k, max(sb)[0], max(sb)[1]))
        bad = [(v, t) for v, t in zip(palm[k], ptol[k]) if v > t]
        if bad: fails.append('%s palm %s %.1f (allowed %.1f)' % (clip, k, max(bad)[0], max(bad)[1]))
    for k in 'LR':
        ha = sorted(abs(x['along' + k]) for x in hr if x['flags']['hand' + k] and x.get('along' + k) is not None)
        hmed = ha[len(ha) // 2] if ha else 0.0
        al = [(abs(r['along' + k]), 15 + max(0.0, abs(hr[i].get('along' + k) or 0.0) - hmed)) for i, r in enumerate(rows)
              if r['flags']['hand' + k] and r.get('along' + k) is not None]
        bad = [(v, t) for v, t in al if v > t]
        if bad: fails.append('%s %s hand slid along its grip %.0f mm (allowed %.0f)' % (clip, k, max(bad)[0], max(bad)[1]))
    if gin and hgin: notes.append('%s hand skin into the rubber %.1f (hare %.1f)' % (clip, max(gin), max(hgin)))
    if s['flips']: fails.append('%s flips %s' % (clip, s['flips']))
    if s['knee_back']: fails.append('%s knees back %s' % (clip, s['knee_back'][:4]))
    hl = hs['loop_close'] or [0, 0]      # the bike's own keys (hare's) are 0.6-0.9 deg off between the first and last key, and the
    # measure is bike-relative: the rider's own keys close within 0.06 deg (stand, air, tuck), so up to 0.25 deg over hare's is that
    if s['loop_close'] and (s['loop_close'][0] > max(0.5, hl[0]) + 0.25 or s['loop_close'][1] > max(0.5, hl[1])): fails.append('%s loop %s' % (clip, s['loop_close']))
p()
p('NOT MET (%d):' % len(fails))
for f in fails: p('  ' + f)
p('NOTES (%d):' % len(notes))
for f in notes: p('  ' + f)
if len(sys.argv) > 3: open(sys.argv[3], 'w').write('\n'.join(out) + '\n')
