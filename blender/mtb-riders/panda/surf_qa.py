# surf_qa.py: skinned-surface contact table of a ride file against hare's, on every contact frame of hare's (surf.py has the measures).
#   blender -b --factory-startup -P surf_qa.py -- <hare_dec.glb> <ride_dec.glb> <hare_points.json> <bar_drop[,saddle_drop] of the ride file> <out.json>
# Both files decoded with mtb-ready/decode.mjs. 30 samples a second, as contact.mjs. Hare's contact frames come from its joints, the
# same rule as contact.mjs: a hand where hare's palm point is within 35 mm of its grip centre, a foot where hare's ToeBase is within
# 75 mm of its pedal top, the seat where hare's Hips is within 115 mm of its saddle top.
import sys, os, json, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', '..', 'mtb-ready'))
from rd_lib import Gltf, world
import surf
from surf import P, np4, tf

a = sys.argv[sys.argv.index('--') + 1:]
HARE, RIDE, PTS, OUT = a[0], a[1], a[2], a[4]; DROP, SDROP = (list(map(float, a[3].split(','))) + [0.0])[:2]
ONLY = [c for c in os.environ.get('SQ_ONLY', '').split(',') if c]
pts = json.load(open(PTS))


def rider(path, drop, sdrop=0.0):
    g = Gltf(path); G = surf.BikeGeo(g, pts, drop, sdrop, geo_done=True); B = surf.Body.from_gltf(g)
    S = g.j['nodes'][g.node('mtb_bike')].get('scale', [1])[0]
    return g, G, B, S


H = rider(HARE, 0.0); R = rider(RIDE, DROP, SDROP)


def measure(rd, clip, t):
    g, G, B, S = rd
    cache = {}; w = lambda n: np4(world(g, clip, g.node(n), t, cache))
    JW = {n: w(n) for n in B.joints}
    Wv = B.skin(JW)
    bikeW = w('mtb_bike'); PW = {p: w(p) for p in surf.PARTS}
    out = {}
    sc, ns = surf.seat_metric(B, G, Wv[B.r_seat], bikeW, S); out['seat'] = sc
    for s in ('Left', 'Right'):
        out['palm' + s[0]] = min((surf.palm_metric(G, Wv[B.r_hand[s]], PW['fork_bars'], k) for k in 'LR'), key=lambda x: x[0])
        so = [surf.sole_metric(G, Wv[B.r_foot[s]], PW[k], k, S) for k in ('pedal_L', 'pedal_R')]
        so = [x for x in so if x[0] is not None]
        out['sole' + s[0]] = min(so, key=lambda x: abs(x[0]))[0] if so else None
    out['head'] = surf.head_metric(G, Wv[B.r_head], PW['fork_bars'], S)
    # clashes: body inside a part, minus the expected wraps
    L = tf(np.linalg.inv(bikeW), Wv); lo, hi = G.saddle_lo, G.saddle_hi
    sad = (L[:, 0] > lo[0] - 0.01) & (L[:, 0] < hi[0] + 0.01) & (L[:, 2] > lo[2] - 0.01) & (L[:, 2] < hi[2] + 0.01) & (L[:, 1] > lo[1] - 0.03)
    cl = {}
    for p in surf.PARTS:
        m = np.ones(len(Wv), bool)
        if p == 'fork_bars': m &= ~B.r_wrist
        if p in ('pedal_L', 'pedal_R'): m &= ~(B.r_foot['Left'] | B.r_foot['Right'])
        if p == 'frame': m &= ~(sad & B.r_seat)
        idx = np.where(m)[0]
        d, bi = surf.part_depth(G, p, Wv[idx], PW[p], S)
        if d > 0: cl[p] = (round(d * 1000, 1), B.top[idx[bi]], [round(x, 3) for x in L[idx[bi]]])
    out['clash'] = cl
    # hare-style joint points (for the contact flags)
    out['j_palm'] = {s: (w(P + s + 'Hand')[:3, 3] + w(P + s + 'HandMiddle1')[:3, 3]) * 0.5 for s in ('Left', 'Right')}
    out['j_toe'] = {s: w(P + s + 'ToeBase')[:3, 3] for s in ('Left', 'Right')}
    out['j_hips'] = w(P + 'Hips')[:3, 3]
    out['grips_w'] = [tf(PW['fork_bars'], G.grip[k][0][None])[0] for k in 'LR']
    out['ped_w'] = [tf(PW[k], G.pedal[k][0][None])[0] for k in ('pedal_L', 'pedal_R')]
    out['sad_w'] = tf(bikeW, G.s_top[None])[0]
    return out


rep = {'hare': HARE, 'ride': RIDE, 'clips': {}}
for an in H[0].j['animations']:
    name = an['name']
    if ONLY and name not in ONLY: continue
    ch = H[0].clip(name); cr = R[0].clip(name)
    dur = max(float(ch[k][0][-1]) for k in ch)
    n = max(2, round(dur * 30) + 1)
    rows = []
    for i in range(n):
        t = dur * i / (n - 1) * 0.99999
        h = measure(H, ch, t); r = measure(R, cr, t)
        fl = {'seat': float(np.linalg.norm(h['j_hips'] - h['sad_w'])) <= 0.115}
        for s in ('Left', 'Right'):
            fl['hand' + s[0]] = min(np.linalg.norm(h['j_palm'][s] - gw) for gw in h['grips_w']) <= 0.035
            fl['foot' + s[0]] = min(np.linalg.norm(h['j_toe'][s] - pw) for pw in h['ped_w']) <= 0.075
        row = {'i': i, 'flags': fl}
        for who, m in (('hare', h), ('ride', r)):
            row[who] = {k: (round(v * 1000, 1) if isinstance(v, float) else v) for k, v in m.items() if k in ('seat', 'soleL', 'soleR', 'head')}
            for s in 'LR': row[who]['palm' + s] = [round(x * 1000, 1) for x in m['palm' + s]]
            row[who]['clash'] = m['clash']
        rows.append(row)
    rep['clips'][name] = rows
    # per clip summary
    def worst(who, key, cond, f=max):
        v = [r_[who][key] for r_ in rows if cond(r_) and r_[who][key] is not None]
        return f(v) if v else None
    sm = {}
    for who in ('hare', 'ride'):
        q = {}
        q['seat_min'] = worst(who, 'seat', lambda r_: r_['flags']['seat'], min); q['seat_max'] = worst(who, 'seat', lambda r_: r_['flags']['seat'], max)
        for s in 'LR':
            v = [r_[who]['palm' + s][0] for r_ in rows if r_['flags']['hand' + s]]; q['palm' + s] = max(v) if v else None
            v = [r_[who]['sole' + s] for r_ in rows if r_['flags']['foot' + s] and r_[who]['sole' + s] is not None]
            q['sole' + s] = [min(v), max(v)] if v else None
        q['head_min'] = min(r_[who]['head'] for r_ in rows)
        cm = {}
        for r_ in rows:
            for p, v in r_[who]['clash'].items():
                if v[0] > cm.get(p, (0,))[0]: cm[p] = tuple(v) + (r_['i'],)
        q['clash'] = cm
        sm[who] = q
    rep.setdefault('summary', {})[name] = sm
    print('SQ', name, json.dumps(sm))
json.dump(rep, open(OUT, 'w'), default=lambda o: o.tolist() if hasattr(o, 'tolist') else str(o))
print('SQ_DONE')
