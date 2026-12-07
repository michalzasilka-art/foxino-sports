# p3_table.py - Ollie (otter) pass 3: the per-clip table (BRIEF-P3.md) from p3_qa.py (otter and hare) and ot_surfqa.py
# (otter and hare) results:  python p3_table.py <p3_otter.json> <p3_hare.json> <sq_otter.json> <sq_hare.json> <out.md> [<out.json>]
import json, sys
a = sys.argv[1:]
PO, PH, SO, SH = (json.load(open(x))['clips'] for x in a[:4])
OUT = a[4]
SPEED_TOL = 1.15
EPS = 0.05          # deg: ties (the same motion as hare's, measured the same) are not over
PEAK_FLOOR = 2.0    # deg/frame: where hare all but holds still (peak under 2 deg/frame) the limit is 2 deg/frame
SPIKE_FLOOR = 1.0   # deg/frame^2: the same floor for the spike (a hare spike of 0.0 cannot be matched by a moving pose)
rows = []; js = {}; worst = []
hdr = ('| clip | body in bike mm, otter (where) / hare | seat gap / sink mm | sole gap mm (L/R) | hand depth mm (L/R) | grasp to axis mm | '
       'arms peak / hare (spike / hare) | legs peak / hare (spike / hare) | spine peak / hare (spike / hare) | flips | loop mm | ok |')
rows.append(hdr); rows.append('|' + '---|' * 12)
for cn in PO:
    o, h, so, sh = PO[cn], PH[cn], SO[cn], SH[cn]
    at = o['inbike_at'] or {}
    where = f"{at.get('part', '')}/{at.get('feature', '')}:{at.get('region', '')} f{at.get('frame', '')}" if at else ''
    fails = []
    if o['inbike_mm'] > 5.0: fails.append('inbike')
    sg = so.get('seat_gap_max'); ss = so.get('seat_sink_max')
    if so.get('seat_frames'):
        if sg is not None and sg > 5.0: fails.append('seat gap')
        if ss is not None and ss > 8.0: fails.append('seat sink')
    fg = [so.get('footL_gap_max'), so.get('footR_gap_max')]
    if any(x is not None and x > 3.0 for x in fg): fails.append('sole gap')
    hd = [so.get('handL_depth_max'), so.get('handR_depth_max')]
    if any(x is not None and x > 2.0 for x in hd): fails.append('hand depth')
    ga = [so.get('handL_grasp_axis_max'), so.get('handR_grasp_axis_max')]
    sp = []
    for g in ('arms', 'legs', 'spine'):
        a_, b_ = o['speed'][g], h['speed'][g]
        okp = a_['peak'] <= max(b_['peak'] * SPEED_TOL, PEAK_FLOOR) + EPS; oks = a_['spike'] <= max(b_['spike'], SPIKE_FLOOR) + EPS
        if not okp: fails.append(f'{g} peak')
        if not oks: fails.append(f'{g} spike')
        sp.append(f"{a_['peak']:.1f}{'' if okp else '!'} / {b_['peak']:.1f} ({a_['spike']:.1f}{'' if oks else '!'} / {b_['spike']:.1f})")
    if o.get('flips'): fails.append('flip')
    if o.get('bone_len_dev_mm', 0) > 0.5: fails.append('bone length')
    loop_bad = h['cyclic'] and o['loop_mm'] > 0.5
    if loop_bad: fails.append('loop')
    f2 = lambda x: '-' if x is None else f'{x:.1f}'
    rows.append(f"| {cn} | {o['inbike_mm']:.1f} ({where}) / {h['inbike_mm']:.1f} | {f2(sg)} / {f2(ss)} | {f2(fg[0])} / {f2(fg[1])} | {f2(hd[0])} / {f2(hd[1])} | "
                f"{f2(max([x for x in ga if x is not None] or [None]) if any(x is not None for x in ga) else None)} | {sp[0]} | {sp[1]} | {sp[2]} | {o.get('flips', 0)} | "
                f"{o['loop_mm']:.2f}{' (loop)' if h['cyclic'] else ''} | {'yes' if not fails else 'NO: ' + ', '.join(fails)} |")
    js[cn] = {'inbike_mm': o['inbike_mm'], 'inbike_at': at, 'hare_inbike_mm': h['inbike_mm'], 'allowed_mm': o['allowed_mm'], 'seat_gap': sg, 'seat_sink': ss,
              'sole_gap': fg, 'hand_depth': hd, 'grasp_axis': ga, 'speed': o['speed'], 'hare_speed': h['speed'], 'flips': o.get('flips'),
              'loop_mm': o['loop_mm'], 'hare_loop': h['cyclic'], 'fails': fails}
    worst.append((o['inbike_mm'], cn, where))
worst.sort(reverse=True)
txt = '\n'.join(rows) + f"\n\nWorst body in bike: {worst[0][0]:.1f} mm ({worst[0][1]}, {worst[0][2]}).\n"
open(OUT, 'w', encoding='utf-8').write(txt)
if len(a) > 5: json.dump(js, open(a[5], 'w'), indent=1)
print(txt)
