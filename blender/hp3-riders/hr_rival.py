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
    ib = np.concatenate([r.IBM, np.eye(4)[None]]).transpose(0, 2, 1).astype('<f4'); acc.append(dict(bufferView=view(ib.tobytes()), componentType=5126, count=len(ib), type='MAT4')); pv = view(r.bin[o:o + iv['byteLength']])
    j = dict(asset=dict(version='2.0', generator='hr_rival.py'), scene=0, scenes=[dict(nodes=[0])], nodes=N, meshes=[dict(name=TITLE[who], primitives=[dict(attributes=at, indices=ix, material=0)])], materials=[m], textures=[dict(source=0, **({'sampler': 0} if J.get('samplers') else {}))], images=[dict(bufferView=pv, mimeType=im['mimeType'])], skins=[dict(joints=[new[o] for o in joints] + [1], inverseBindMatrices=len(acc) - 1)], accessors=acc, bufferViews=views, buffers=[dict(byteLength=len(B))], animations=[])
    if J.get('samplers'): j['samplers'] = [J['samplers'][tx.get('sampler', 0)]]
    B.extend(b'\0' * (-len(B) % 4)); j['buffers'][0]['byteLength'] = len(B); return glb(j, B)


# how each of them stands: half stance, turn of the feet, size of the board, how the legs compare to Foxino's (k), seat = how much higher and further out he must sit because of his belly
FIT = dict(rob=dict(stance=.135, duck=(16, -10), board=.86, k=.80, seat=(.075, .035), follow=.35), bear=dict(stance=.190, duck=(20, -10), board=1.06, k=1.16, seat=(.045, .020)), hare=dict(stance=.180, duck=(20, -10), board=1.0, k=1.10, seat=(.0, .0)))
EYES = dict(rob=(.772, .026, 54, 'FFB42E', '1B1740', '1B1740'), bear=(.806, .036, 58, 'FFC02E', '14301E', 'FFC928'), hare=(.676, .032, 60, 'FF7DB6', '1D2C66', 'FF5FA2'))      # height of the eyes, half height, half angle; lens, frame, strap
WARM = dict(rob=None, bear=('E8452E', .008), hare=('FF5FA2', .006))                     # a warm tube round the neck
CUFF = dict(rob=None, bear=('2B3A2E', 'FFC928'), hare=('F2F5FF', 'FF5FA2'))               # high boot shafts over the bare shins


class Rival(Fox):
    def __init__(s, who, path=None, gear=True):
        s.who = who; f = s.fit = FIT[who]; r = s.r = Rider(path); r.ix = {k.split(':')[-1]: i for k, i in r.ix.items()}; s.body = 2; s.pic = {2: K.picture(r, 2)}; s.p = RivalPuppet(r, f); s.board = BD.board(who, nx=18, k=f['board'], claws=False)
        s.p.boardpts = np.vstack([p.V for p in s.board]); s.gear = rival_gear(s) if gear else []


class RivalPuppet(Puppet):
    """takes Foxino's poses and fits them to other legs, another belly, another board"""
    def __init__(s, r, f): super().__init__(r, f['stance'], f['duck'], .022 * f['board']); s.f = f; s.fold = f.get('fold', .50); s.follow = f.get('follow', 0); s.MID = np.array([0, .30 * f['k'] + .02, 0])
    def fitted(s, p):
        f, q = s.f, dict(p); k, kb, up, out = f['k'], f['board'], *f['seat']; ank = np.mean([s.P0[s.X[a + 'Foot']][1] for a in ('Left', 'Right')]) + s.sole; h = np.array(p['hips'], float); low = np.clip((.30 - h[1]) / .15, 0, 1.2)
        B = EB(p['board']); n = qrot(B, np.array([0, 1., 0])); side = np.sign(h[2]) if abs(h[2]) > .02 else -1.
        q['hips'] = np.array([h[0] * k, ank + (h[1] - .118) * k, h[2] * k]) + low * (n * up + np.array([0, 0, side * out])); q['lift'] = np.array(p['lift'], float) * kb
        for a in ('L', 'R'): q['grab' + a] = np.array(p['grab' + a], float) * [1, kb * (s.stance / .185 / kb), kb, kb]; q['snow' + a] = np.array(p['snow' + a], float) * [1, k, 1, 1.05]
        return q
    def world(s, p): return super().world(s.fitted(p))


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
