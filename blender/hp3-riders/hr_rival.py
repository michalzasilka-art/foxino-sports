"""Rob, Bruno and Holly on boards. Their light bodies come from the jet ski game (sports/snow/models/jetski), byte for byte; vest, gloves, helmet and jet ski stay out.
base(who) -> bytes of a clean rider file: the body in its bind pose, the 65 joints standing there, one more joint 'Board'."""
import struct
from hr_draft import *
FILES = dict(rob='rob-jetski.glb', bear='bear-jetski.glb', hare='hare-jetski.glb'); TITLE = dict(rob='Rob', bear='Bruno', hare='Holly')


def base(who):
    r = Rider(os.path.join(MODELS, 'jetski', FILES[who])); J, sk = r.j, r.j['skins'][0]; r.skins(); joints = sk['joints']; W = np.linalg.inv(r.IBM); bn = next(i for i, n in enumerate(r.N) if n.get('name', '').endswith('_jetski_body')); pr = J['meshes'][r.N[bn]['mesh']]['primitives'][0]
    N = [dict(name=TITLE[who], children=[1, 2]), dict(name='Board'), dict(name='Body', mesh=0, skin=0)]; new = {o: i + 3 for i, o in enumerate(joints)}; q = {o: quat(W[i][:3, :3]) for i, o in enumerate(joints)}; p = {o: W[i][:3, 3] for i, o in enumerate(joints)}
    for o in joints:
        a = r.par[o]; up = a in new; t, s = (qrot(qinv(q[a]), p[o] - p[a]), qmul(qinv(q[a]), q[o])) if up else (p[o], q[o]); N.append(dict(name=r.name[o], translation=[float(v) for v in t], rotation=[float(v) for v in s / np.linalg.norm(s)], **({'children': [new[c] for c in r.N[o].get('children', []) if c in new]} if any(c in new for c in r.N[o].get('children', [])) else {})))
        if not up: N[0]['children'].append(new[o])
    views, acc, B = [], [], bytearray()
    def view(b, **k): B.extend(b'\0' * (-len(B) % 4)); views.append(dict(buffer=0, byteOffset=len(B), byteLength=len(b), **k)); B.extend(b); return len(views) - 1
    def take(i, **k): a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; w = NC[a['type']] * np.dtype(CT[a['componentType']]).itemsize; st = v.get('byteStride', w); o = v.get('byteOffset', 0) + a.get('byteOffset', 0); raw = r.bin[o:o + st * (a['count'] - 1) + w]; acc.append({**{x: y for x, y in a.items() if x not in ('bufferView', 'byteOffset')}, 'bufferView': view(raw, **({'byteStride': st} if st != w else {}), **k)}); return len(acc) - 1
    at = {k: take(i, target=34962) for k, i in pr['attributes'].items()}; ix = take(pr['indices'], target=34963); m = json.loads(json.dumps(J['materials'][pr['material']])); m['name'] = TITLE[who]; im = J['images'][J['textures'][m['pbrMetallicRoughness']['baseColorTexture']['index']]['source']]; iv = J['bufferViews'][im['bufferView']]; o = iv.get('byteOffset', 0); tx = J['textures'][m['pbrMetallicRoughness']['baseColorTexture']['index']]; m['pbrMetallicRoughness'] = {**m['pbrMetallicRoughness'], 'baseColorTexture': {'index': 0}}; m = {k: v for k, v in m.items() if k in ('name', 'pbrMetallicRoughness', 'doubleSided')}
    ib = np.concatenate([r.IBM, np.eye(4)[None]]).transpose(0, 2, 1).astype('<f4'); acc.append(dict(bufferView=view(ib.tobytes()), componentType=5126, count=len(ib), type='MAT4')); pic = os.path.join(os.path.dirname(os.path.abspath(__file__)), who + '-bright.jpg'); pv = view(open(pic, 'rb').read() if os.path.exists(pic) else r.bin[o:o + iv['byteLength']])      # (Rob: the brighter picture Blender A made, 620db5df)
    j = dict(asset=dict(version='2.0', generator='hr_rival.py'), scene=0, scenes=[dict(nodes=[0])], nodes=N, meshes=[dict(name=TITLE[who], primitives=[dict(attributes=at, indices=ix, material=0)])], materials=[m], textures=[dict(source=0, **({'sampler': 0} if J.get('samplers') else {}))], images=[dict(bufferView=pv, mimeType=im['mimeType'])], skins=[dict(joints=[new[o] for o in joints] + [1], inverseBindMatrices=len(acc) - 1)], accessors=acc, bufferViews=views, buffers=[dict(byteLength=len(B))], animations=[])
    if J.get('samplers'): j['samplers'] = [J['samplers'][tx.get('sampler', 0)]]
    B.extend(b'\0' * (-len(B) % 4)); j['buffers'][0]['byteLength'] = len(B); return soles(glb(j, B))[0] if who == 'rob' else glb(j, B)


def soles(glb_, low=.045, soft=.03):
    """a sole stays with its boot: the lowest points of the feet hang on the foot joint only. (Rob's heel hung on the shin with half its weight, so it came out under the base of the board whenever he bent his knees.) Only weights change."""
    import tempfile
    f = os.path.join(tempfile.gettempdir(), 'hr_soles%d.glb' % os.getpid()); open(f, 'wb').write(glb_); r = Rider(f); os.remove(f); i, k, V, _, J, W, _ = max(r.skins(), key=lambda q: len(q[2])); at = r.j['meshes'][r.N[i]['mesh']]['primitives'][k]['attributes']; nm = [r.name[q].split(':')[-1] for q in r.J]; W = W.copy(); n = 0
    for side in ('Left', 'Right'):
        leg, foot = nm.index(side + 'Leg'), nm.index(side + 'Foot'); w = np.clip((low + soft - V[:, 1]) / soft, 0, 1)
        for v in np.where(w > 0)[0]:
            a, b = [c for c in range(4) if J[v, c] == leg and W[v, c] > 0], [c for c in range(4) if J[v, c] == foot and W[v, c] > 0]
            if a and b: d = W[v, a[0]] * w[v]; W[v, a[0]] -= d; W[v, b[0]] += d; n += d > .01
    c = r.j['accessors'][at['WEIGHTS_0']]; o = r.j['bufferViews'][c['bufferView']]; assert c['componentType'] == 5123 and o.get('byteStride', 8) == 8; q = np.round(W * 65535).astype(int); q[np.arange(len(q)), q.argmax(1)] += 65535 - q.sum(1); B = bytearray(r.bin); s_ = o.get('byteOffset', 0) + c.get('byteOffset', 0); B[s_:s_ + 8 * len(q)] = q.astype('<u2').tobytes(); return glb(r.j, B), n


# how each of them stands: half stance, turn of the feet, size of the board, how the legs compare to Foxino's (k), seat = how much higher and further out he must sit because of his belly
FIT = dict(rob=dict(stance=.135, duck=(16, -10), board=.86, k=.80, seat=(.075, .035), follow=.35), bear=dict(stance=.190, duck=(20, -10), board=1.06, k=1.16, seat=(.045, .020)), hare=dict(stance=.180, duck=(20, -10), board=1.0, k=1.10, seat=(.0, .0)))
EYES = dict(rob=(.772, .026, 54, 'FFB42E', '1B1740', '1B1740'), bear=(.806, .036, 58, 'FFC02E', '14301E', 'FFC928'), hare=(.676, .032, 60, 'FF7DB6', '1D2C66', 'FF5FA2'))      # height of the eyes, half height, half angle; lens, frame, strap
WARM = dict(rob=None, bear=('E8452E', .008), hare=('FF5FA2', .006))                     # a warm tube round the neck
CUFF = dict(rob=None, bear=('2B3A2E', 'FFC928'), hare=('F2F5FF', 'FF5FA2'))               # high boot shafts over the bare shins


class Rival(Fox):
    def __init__(s, who, path=None, gear=True):
        s.who = who; f = s.fit = FIT[who]; r = s.r = Rider(path); r.ix = {k.split(':')[-1]: i for k, i in r.ix.items()}; s.body = 2; s.pic = {2: K.picture(r, 2)}; s.p = RivalPuppet(r, f); s.board = BD.board(who, nx=18, k=f['board'], claws=False)
        s.r.skins(); s.sk = max(s.r._s, key=lambda q: len(q[2])); s.dom = np.array([s.r.name[q].split(':')[-1] for q in s.r.J])[s.sk[4][np.arange(len(s.sk[4])), s.sk[5].argmax(1)]]; s.legs = np.array(['Leg' in d or d == 'Hips' for d in s.dom])
        s.p.boardpts = np.vstack([p.V for p in s.board]); s.gear = rival_gear(s) if gear else []


def deep(s, TT, RR, step=6):
    """how far a thigh, a shin or the seat stands out under the base of the board, millimetres of the game"""
    r, b, kb, w = s.r, s.p.X['Board'], s.fit['board'], 0.
    for i in range(0, len(TT), step): U = next(v for j, _, v, *_ in r.skin(TT[i], RR[i]) if j == s.sk[0]); P, Q = r.fk(TT[i], RR[i]); L = qrot(qinv(qmul(Q[b], qinv(s.p.Q0[b]))), U - P[b]); x = L[:, 0] / kb; lo = L[:, 1] - BD.rise(x) * kb; e = BD.half(np.clip(x, -BD.LEN, BD.LEN)) * kb - np.abs(L[:, 2]); w = max(w, 1330 * float(np.where(s.legs & (np.abs(x) < .47) & (lo > -.16), np.minimum(e, -lo), 0).max()))
    return w
Rival.deep = deep


WRIST, GAP = 72., .003                                                                 # how far a wrist bends at most; air between palm and edge


class RivalPuppet(Puppet):
    """takes Foxino's poses and fits them to other legs, another belly, another board"""
    def __init__(s, r, f): super().__init__(r, f['stance'], f['duck'], .022 * f['board']); s.f = f; s.fold = f.get('fold', .50); s.follow = f.get('follow', 0); s.MID = np.array([0, .30 * f['k'] + .02, 0]); s.palms = {}; s.gone = []; s.still = None
    def fitted(s, p):
        f, q = s.f, dict(p); k, kb, up, out = f['k'], f['board'], *f['seat']; ank = np.mean([s.P0[s.X[a + 'Foot']][1] for a in ('Left', 'Right')]) + s.sole; h = np.array(p['hips'], float); low = np.clip((.30 - h[1]) / .15, 0, 1.2)
        B = EB(p['board']); n = qrot(B, np.array([0, 1., 0])); side = np.sign(h[2]) if abs(h[2]) > .02 else -1.
        q['hips'] = np.array([h[0] * k, ank + (h[1] - .118) * k, h[2] * k]) + low * (n * up + np.array([0, 0, side * out])); q['lift'] = np.array(p['lift'], float) * kb
        for a in ('L', 'R'): q['grab' + a] = np.array(p['grab' + a], float) * [1, kb * (s.stance / .185 / kb), kb, kb]; q['snow' + a] = np.array(p['snow' + a], float) * [1, k, 1, 1.05]
        return q
    def world(s, p):
        """a hand that holds the board lies flat against the outside of the edge, palm to the board, the knuckles at the base, so the fingers go round under it (before: straight on along the arm, through the board)"""
        q = s.fitted(p); s.clasp = {}; P, Q = super().world(q); use = [k for k in 'LR' if q['grab' + k][0] > 1e-3]
        for it in range(4 if use else 0):
            want = {k: s.hold(q, k, P, Q) for k in use}; s.clasp = {k: v[0] for k, v in want.items()}; P, Q = super().world(q)
        for k in use:                                                                    # the wrist turns to it, the forearm takes half of the roll
            _, H = s.hold(q, k, P, Q); side = 'Left' if k == 'L' else 'Right'; w = float(np.clip(q['grab' + k][0], 0, 1)); w = w * w * (3 - 2 * w); i, b = s.X[side + 'Hand'], s.X[side + 'ForeArm']; h0 = qmul(Q[i], qinv(s.Q0[i])); h1 = slerp(h0, H, w); rel = qmul(h1, qinv(h0)); d = unit(P[i] - P[b]); tw = 2 * np.degrees(np.arctan2(rel[:3] @ d, rel[3])); tw = (tw + 180) % 360 - 180
            Q[b] = qmul(axis(d, tw * .5), Q[b]); Q[i] = qmul(h1, s.Q0[i])
        s.clasp = {}
        for side, k, sg in (('Left', 'L', 1), ('Right', 'R', -1)): s.keepout(q, side, k, sg, P, Q)
        return P, Q

    def keepout(s, q, side, k, sg, P, Q):
        """a hand on its way to the edge goes round it on the outside, a free one stays above the deck; the arm is solved again to the new place, the hand keeps its turn"""
        i, a, b = s.X[side + 'Hand'], s.X[side + 'Arm'], s.X[side + 'ForeArm']; kb = s.f['board']; B = EB(q['board']); w = float(np.clip(q['grab' + k][0] / .35, 0, 1)); w = w * w * (3 - 2 * w); sd = np.sign(q['grab' + k][3]) or 1.; H = Q[i]; U = qrot(qmul(H, qinv(s.Q0[i])), s.palm(side)[4]); pb = P[s.X['Board']]
        n = unit([0, 1 - w, sd * w]); go = np.zeros(3); full = q['grab' + k][0] > .97
        if s.still is not None: go = qrot(B, s.still.get(side, np.zeros(3)))
        for _ in range(3 if s.still is None else 0):
            L = qrot(qinv(B), P[i] + go + U - pb); x = np.clip(L[:, 0] / kb, -BD.LEN, BD.LEN); on = np.abs(L[:, 0] / kb) < BD.LEN * .985; e = BD.half(x) * kb - L[:, 2] * sd; e2 = BD.half(x) * kb - np.abs(L[:, 2]); lo = L[:, 1] - BD.rise(x) * kb; hi = BD.thick(x) * kb - lo; ins = on & (e2 > .002) & (hi > .001) & (lo > (.002 if full else -.05 * (1 - w)))
            if not ins.any(): break
            need = np.minimum(hi / n[1] if n[1] > 1e-3 else 9, e / abs(n[2]) if abs(n[2]) > 1e-3 else 9)[ins]; go = go + qrot(B, n) * min(float(np.percentile(need, 92 if full else 100)) + .001, .05 if full else .09)
        s.gone.append((side, qrot(qinv(B), go)))
        if np.linalg.norm(go) < 1e-5: return
        f0 = qmul(Q[b], qinv(s.Q0[b])); pole = P[b] - P[a]; keep = s.poles.pop('Arm' + str(a), None); seen = s.seen.get('Arm' + str(a)); s.limb(Q, P, side, 'Arm', 'ForeArm', 'Hand', P[i] + go, pole); Q[i] = H
        if keep is not None: s.poles['Arm' + str(a)] = keep
        if seen is not None: s.seen['Arm' + str(a)] = seen

    def palm(s, side):
        """in the rest pose: where the fingers point, where the palm looks, how thick the hand is on that side, wrist to knuckles"""
        if side in s.palms: return s.palms[side]
        X, P0 = s.X, s.P0; h = P0[X[side + 'Hand']]; g = lambda n: P0[X[side + 'Hand' + n]] - h; mid = (g('Index1') + g('Middle1') + g('Ring1') + g('Pinky1')) / 4; d = unit(mid); n = unit(np.cross(d, g('Index1') - g('Pinky1'))); n = n if (g('Middle4') - g('Middle1')) @ n > 0 else -n
        s.r.skins(); sk = max(s.r._s, key=lambda q: len(q[2])); V = next(v for j, _, v, *_ in s.r.skin(s.r.T0, s.r.R0) if j == sk[0]); top = np.array([s.r.name[q].split(':')[-1] for q in s.r.J])[sk[4][np.arange(len(sk[4])), sk[5].argmax(1)]]; m = top == side + 'Hand'; U = V[m] - h; U = U[(U @ d > .3 * np.linalg.norm(mid))]; thick = float(np.percentile(U @ n, 85)) if len(U) else .02; long = float(np.linalg.norm(mid))
        all_ = V[np.char.startswith(top.astype(str), side + 'Hand')] - h; th = V[np.char.startswith(top.astype(str), side + 'HandThumb')] - h; th = th[th @ n > thick + .004]; low = float((th @ d).max()) if len(th) else long * .5; s.palms[side] = (d, n, thick, long, all_, low); return s.palms[side]

    def hold(s, q, k, P, Q):
        """(place of the wrist, turn of the hand) for a grab at the edge"""
        side = 'Left' if k == 'L' else 'Right'; i, b = s.X[side + 'Hand'], s.X[side + 'ForeArm']; kb = s.f['board']; B = EB(q['board']); x, sd = q['grab' + k][1], np.sign(q['grab' + k][3]) or 1.; d0, n0, thick, long, _, low = s.palm(side); out, up, al = (qrot(B, np.array(v, float)) for v in ((0, 0, sd), (0, 1, 0), (1, 0, 0)))
        arm = unit(P[i] - P[b]); d = unit(-up + al * np.clip(arm @ al, -.7, .7) * .8); H = quat(frame(d, -out) @ frame(d0, n0).T); h0 = qmul(Q[b], qinv(s.Q0[b])); rel = qmul(H, qinv(h0)); swing = np.degrees(np.arccos(np.clip(arm @ d, -1, 1)))
        if swing > WRIST: a = unit(np.cross(d, arm)); H = qmul(axis(a, swing - WRIST), H)     # (no wrist bends more than that)
        kn = np.clip(BD.thick(x / kb) * kb + .002 - (long - low), -.026, .15 * BD.TOP * kb)            # (the knuckles so far down that the thumb lies on the deck)
        e = np.array([x, BD.rise(x / kb) * kb + kn, sd * (BD.half(x / kb) * kb + GAP)]); at = qrot(B, e) + np.array(q['lift'], float); return at - qrot(H, d0) * long - qrot(H, n0) * thick, H


def rival_gear(s):
    r, who = s.r, s.who; V, N, F = next((V, N, F) for i, k, V, N, F in r.skin(r.T0, r.R0) if i == s.body); X, P0 = s.p.X, s.p.P0; C = BD.C; out = []; T = [X[n] for n in ('Head',)]; from hr_gear import rays, smooth_normals, whole
    y0, hh, A, lens, frame, strap = EYES[who]; hd = F[V[F][:, :, 1].min(1) > y0 - .16]; mz = P0[X['Head']][2]; at = lambda a, y, q: np.array([np.sin(np.radians(a)) * q, y, mz + np.cos(np.radians(a)) * q]); hor = lambda a, y: max(0, rays(V, hd, np.array([0, y, mz]), np.array([[np.sin(np.radians(a)), 0, np.cos(np.radians(a))]]))[0])
    # goggles: one curved shell, frame round a coloured mirror lens, and a strap round the back
    ang = np.linspace(-A, A, 9); m = np.array([max(hor(a, y0 + h) for h in (np.linspace(0, hh, 4) if abs(a) < 24 else np.linspace(-hh, hh, 6))) for a in ang]); m = np.maximum(m, m[::-1]); m = np.convolve(np.pad(m, 1, 'edge'), [.25, .5, .25], 'valid'); m = np.maximum(m, np.array([hor(a, y0 + hh * .5) for a in ang])) + .010
    prof = [(1.0, -.016, 0), (1.0, .004, 0), (.72, .006, 1), (.0, .010, 1)]; prof = [(-h, d, c) for h, d, c in prof] + [(h, d, c) for h, d, c in prof[-2::-1]]; W, col, G = [], [], []; rows = [(h, d) for h, d, c in prof]
    for j, (h, d) in enumerate(rows):
        for i, a in enumerate(ang): e = 1 - .22 * (abs(a) / A) ** 4; W.append(at(a, y0 + h * hh * e, m[i] + d - (.004 if i in (0, 8) else 0)))
    W = np.array(W); Q = lambda a, b, n: [t for i in range(n) for t in ((a + i, a + i + 1, b + i + 1), (a + i, b + i + 1, b + i))]
    for nm, js, c, g in (('frame', (0, 1, 4, 5), frame, .3), ('lens', (2, 3), lens, .9)):
        Fc = np.array(sum((Q(j * 9, (j + 1) * 9, 8) for j in js), [])); Fc = whole(W, Fc, at(0, y0, 0)); u = np.unique(Fc); b = np.zeros(len(W), int); b[u] = np.arange(len(u)); Vn = W[u]; Fn = b[Fc]; out.append(('Head', BD.Part(nm, Vn, smooth_normals(Vn, Fn), Fn, np.tile(C(c), (len(Vn), 1)), 'M_ToyShiny', 'Head', g)))
    st = np.linspace(A - 3, 360 - A + 3, 13); W = []
    for i, a in enumerate(st):
        t = np.clip(min(i, 12 - i) / 1., 0, 1); q = max(hor(a, y0 + h) for h in (-.014, 0, .014)) + .006; q = q * t + (m[0] - .004) * (1 - t)
        for h in (-.015, .015): W.append(at(a, y0 + h, q))
    W = np.array(W); Fc = whole(W, np.array([t for i in range(12) for t in ((2 * i, 2 * i + 1, 2 * i + 3), (2 * i, 2 * i + 3, 2 * i + 2))]), at(0, y0, 0)); out.append(('Head', BD.Part('strap', W, smooth_normals(W, Fc), Fc, np.tile(C(strap), (len(W), 1)), 'M_ToyShiny', 'Head', .12)))
    def tube(rings, c, n):
        W = np.vstack(rings); Fc = np.array([t for j in range(len(rings) - 1) for i in range(n) for t in ((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n), (j * n + i, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))]); return W, Fc
    if WARM[who]:
        c, off = WARM[who]; nk = P0[X['Neck']]; yy = nk[1]; az = np.arange(12) * 30.; tr = F[(V[F][:, :, 1].max(1) > yy - .06) & (V[F][:, :, 1].min(1) < yy + .07)]; R_ = lambda a, y, o: np.array([nk[0], y, nk[2]]) + np.array([np.sin(np.radians(a)), 0, np.cos(np.radians(a))]) * (min(max(0, rays(V, tr, np.array([nk[0], y, nk[2]]), np.array([[np.sin(np.radians(a)), 0, np.cos(np.radians(a))]]))[0]), .115) + o)
        rg = [np.array([R_(a, yy + dy + .012 * np.cos(np.radians(a)) * -1, o) for a in az]) for dy, o in ((-.022, .002), (-.012, off + .010), (.014, off + .012), (.028, .002))]; W, Fc = tube(rg, c, 12); Fc = whole(W, Fc, W.mean(0)); out.append(('Neck', BD.Part('warm', W, smooth_normals(W, Fc), Fc, np.tile(C(c), (len(W), 1)), 'M_ToyShiny', 'Neck', .1)))
    for side in ('Left', 'Right'):
        a, kn = P0[X[side + 'Foot']], P0[X[side + 'Leg']]; sg = 1 if side == 'Left' else -1
        if CUFF[who]:
            c, c2 = CUFF[who]; d = kn - a; n = 9; tr = F[(np.abs(V[F].mean(1)[:, 0] - a[0]) < .08) & (V[F].mean(1)[:, 1] < kn[1] + .03)]; rg = []
            for u, o in ((-.12, .004), (.05, .011), (.62, .013), (.72, .009), (.70, -.004)):
                m_ = a + d * u; q = [max(0, rays(V, tr, m_, np.array([[np.sin(t), 0, np.cos(t)]]))[0]) for t in np.arange(n) / n * 2 * np.pi]; q = np.minimum(q, .060); rg.append(np.array([m_ + np.array([np.sin(t), 0, np.cos(t)]) * (max(q[i], np.mean(q) * .9) + o) for i, t in enumerate(np.arange(n) / n * 2 * np.pi)])) if o > 0 else rg.append(m_ + (rg[-1] - rg[-1].mean(0)) * .35)      # (closed on top, the leg stands in it)
            W, Fc = tube(rg, c, n); Fc = whole(W, Fc, W.mean(0)); cc = np.tile(C(c), (len(W), 1)); cc[3 * n:] = C(c2); out.append((side + 'Leg', BD.Part('cuff' + side[0], W, smooth_normals(W, Fc), Fc, cc, 'M_ToyShiny', side + 'Leg', .2)))      # (the shaft follows the shin)
    s.bind = bindings(s, V, F); s.board += s.bind; return out


def bindings(s, V, F):
    """under and behind each boot: a base, a high back and a strap over the instep; fixed to the board"""
    out = []; C = BD.C; k = s.fit['board']; from hr_gear import smooth_normals, whole; dark, acc = C('1B1F33'), C({'rob': '2E9BE0', 'bear': 'FFC928', 'hare': 'FF5FA2'}[s.who])
    for side, sg in (('Left', 1), ('Right', -1)):
        i = s.p.X[side + 'Foot']; an, q = s.p.ankle(side, np.array([0, 0, 0, 1.]), np.zeros(3)); foot = V[(np.abs(V[:, 0] - s.p.P0[i][0]) < .075) & (V[:, 1] < s.p.P0[i][1] + .03)]; foot = foot[(foot[:, 0] > 0) == (sg > 0)]; to = lambda p: qrot(q, np.atleast_2d(p) - s.p.P0[i]) + an; lo, hi = foot.min(0), foot.max(0); cx, w = (lo[0] + hi[0]) / 2, (hi[0] - lo[0]) / 2 + .006; z0, z1 = lo[2], hi[2]; y = BD.TOP * k - (an[1] - s.p.P0[i][1])
        O = [(cx - w * .75, z0 - .012), (cx + w * .75, z0 - .012), (cx + w, z0 + .03), (cx + w, z1 - .035), (cx - w, z1 - .035), (cx - w, z0 + .03)]; n = len(O); W = np.array([(x, y - .001, z) for x, z in O] + [(x, y + .020, z) for x, z in O]); Fc = whole(W, np.array([t for a in range(n) for t in ((a, (a + 1) % n, n + (a + 1) % n), (a, n + (a + 1) % n, n + a))] + [(n, n + a, n + a + 1) for a in range(1, n - 1)]), W.mean(0)); W = to(W); out.append(BD.Part('plate' + side[0], W, flat(W, Fc)[0], flat(W, Fc)[1], np.tile(dark, (len(Fc) * 3, 1)), 'M_ToyShiny')); out[-1].V = W[Fc].reshape(-1, 3)
        # the high back: a curved shell behind the heel, seen from outside and inside
        H = []; hb = s.p.P0[i][1] + .055 * k
        for yy, ww, zz in ((y + .012, .95, z0 - .012), (y + .05, 1.0, z0 - .016), (hb + .03, .70, z0 - .004)): H += [(cx - w * ww, yy, zz + .034), (cx - w * ww * .55, yy, zz), (cx + w * ww * .55, yy, zz), (cx + w * ww, yy, zz + .034)]
        H = np.array(H); Fc = np.array([t for r_ in range(2) for a in range(3) for t in ((4 * r_ + a, 4 * r_ + a + 1, 4 * r_ + a + 5), (4 * r_ + a, 4 * r_ + a + 5, 4 * r_ + a + 4))]); g = np.cross(H[Fc[:, 1]] - H[Fc[:, 0]], H[Fc[:, 2]] - H[Fc[:, 0]]); Fc = Fc if g[:, 2].sum() < 0 else Fc[:, ::-1]; nn = smooth_normals(H, Fc); back = H - nn * .005; W = to(np.vstack([H, back])); N_ = np.vstack([nn, -nn]); N_ = qrot(q, N_); out.append(BD.Part('high' + side[0], W, N_, np.vstack([Fc, Fc[:, ::-1] + len(H)]), np.tile(acc, (len(W), 1)), 'M_ToyShiny'))
        zs = z0 + (z1 - z0) * .56; top = foot[np.abs(foot[:, 2] - zs) < .03][:, 1].max() + .006; S = [];
        for x, yy in ((-1.02, y + .012), (-.86, y + (top - y) * .72), (-.40, top), (.40, top), (.86, y + (top - y) * .72), (1.02, y + .012)): S += [(cx + x * w, yy, zs - .014), (cx + x * w, yy, zs + .014)]
        S = np.array(S); Fc = whole(S, np.array([t for a in range(5) for t in ((2 * a, 2 * a + 1, 2 * a + 3), (2 * a, 2 * a + 3, 2 * a + 2))]), np.array([cx, y, zs])); W = to(S); out.append(BD.Part('strap' + side[0], W, qrot(q, smooth_normals(S, Fc)), Fc, np.tile(dark, (len(W), 1)), 'M_ToyShiny'))
    return out


def flat(W, F): g = np.cross(W[F[:, 1]] - W[F[:, 0]], W[F[:, 2]] - W[F[:, 0]]); g /= np.linalg.norm(g, axis=1, keepdims=True); return np.repeat(g, 3, 0), np.arange(len(F) * 3).reshape(-1, 3)


def slam_fit(s):
    """the flight before a slam ends at the height where this rider's slam begins"""
    from hr_clips import slam_air, CATCH, CATCHB, CLIPS as C; out = {}; b = s.p.X['Board']
    for n, end, sg, up in (('slam_air_a', CATCH, 1, .0764), ('slam_air_b', CATCHB, -1, .0576)):
        _, _, fn, y = C['slam' + n[-2:]]; start = s.p.local(fn(0.), y(0.) if callable(y) else y)[0][b, 1]
        for _ in range(3): up += start - s.p.local(slam_air(end, sg, up)[2](.8), None)[0][b, 1]
        out[n] = slam_air(end, sg, up)
    return out


def rival_file(who, path, names=None):
    import hr_pack as PK; tmp = path + '.base'; open(tmp, 'wb').write(base(who)); fox = Rival(who, tmp); os.remove(tmp); o = PK.Out(fox.r); n = PK.gear_in(o, fox, fox.body, 0); next(m for m in o.j['materials'] if m['name'] == 'M_ToyShiny')['doubleSided'] = True; PK.boots(o, fox); PK.CLIPS.update(slam_fit(fox)); info = PK.animate(o, fox, fox.body, names or list(PK.CLIPS), ((.25, 5e-4), (.45, 1e-3))); o.write(path); return n + len(fox.r.skins()[0][6]), info


if __name__ == '__main__':
    out = sys.argv[1]; names = sys.argv[3].split(',') if len(sys.argv) > 3 else None
    for who in (sys.argv[2].split(',') if len(sys.argv) > 2 else FILES): p = f'{out}/{who}-hp3.glb'; n, info = rival_file(who, p, names); print(who, n, 'triangles', os.path.getsize(p), 'bytes, clips', sum(v[1] for v in info.values()), 'worst swings', sorted(((v[2], k) for k, v in info.items()), reverse=True)[:6], flush=True)
