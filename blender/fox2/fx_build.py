"""puts Foxino together: head + body + weights -> parts-<sport>[-low].npz. python fx_build.py <folder with head3.npz, headlow.npz, face.npy> tennis|ball [low]"""
import sys; from fx_body import *; import fx_top as X, fx_rig as R
HS, HO = R.HS, R.HO          # the head's size and the place of its joint
FURUV = (.965, .5)          # a plain purple place in the head's picture
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def sm(c, *a, **k): return smooth(c, *a, W=R.W, **k)
def shoe(m): t = shoe_w(m.v)[:, None]; m.w = R.one(len(m.v), LeftFoot=1.) * (1 - t) + R.one(len(m.v), LeftToeBase=1.) * t; return m
def stick(m, on):
    """small parts take the weights of the nearest point they sit on"""
    m.w = np.array([on.w[np.argmin(((on.v - p) ** 2).sum(1))] for p in m.v]); return m
def onarm(m, t0): t = ss(.66, 1.06, t0); m.w = R.one(len(m.v), LeftForeArm=1 - t * .5, LeftHand=t * .5); return m
def under(m, cloth, k):
    """what the cloth hides moves with the cloth: k = how much, per point (0 at the hem)"""
    k = k[:, None]; q = np.array([cloth.w[np.argmin(((cloth.v - p) ** 2).sum(1))] for p in m.v]); m.w = m.w * (1 - k) + q * k; m.v = m.v - m.n * k * .0034; return m
def along(v, a, b): d = Bn[b] - Bn[a]; return ((v * [np.sign(v[:, :1].mean()), 1, 1] - Bn[a]) @ d) / (d @ d)
def body(sport):
    ten = sport == 'tennis'; low = LOW[0]; L = []; M = lambda m: m.mirror(R.swap); a = sm(arm()); l = sm(leg()); so = sm(sock() if ten else sock(top=.205, long=True, foot=.062)); L += [a, M(a), l, M(l), so, M(so)]
    c = shirt(); s = sm(c, 1, shirt_folds, lambda f, v: 'trim' if ten and v in c.stripe and c.p[f] == 'shirt' else None); c2 = shorts(); L += [s, sm(collar(s) if ten else neckring(s))]
    if ten and not low: L += [sm(placket(s)), stick(buttons(s), s)]
    L += ([M(onarm(band(), .79))] if ten else []) + [onarm(watch(), .872)]; sh = sm(c2, 1, shorts_folds, lambda f, v: 'stripe' if v in c2.stripe and c2.p[f] == 'shorts' else None); L.append(sh)
    for i in (0, 1): under(L[i], s, 1 - ss(.66, .90, along(L[i].v, 'Arm', 'ForeArm')))
    for i in (2, 3): under(L[i], sh, ss(.256, .284, L[i].v[:, 1]))
    u = upper(8 if low else 12); b = smooth(u, 1, None, lambda f, v: u.p[f] if u.p[f] != 'boots' else 'toe' if ten and v in u.toe else 'tongue' if v in u.eye else 'accent' if v in u.heel else None); w = sole(24); shoes = [b, w, laces(b)]
    if not ten:
        d = w.v - O; f, q = d @ FW, d @ SD; w.v = O + FW[None] * (.033 + (f - .033) * .968)[:, None] + SD[None] * (q * .925)[:, None] + Y3[None] * d[:, 1:2]          # (the boot's sole plate is flush with the leather)
        for m in shoes: m.v[:, 1] = boot_y(m.v[:, 1])
        shoes.append(studs())
    for m in shoes: shoe(m); L += [m, M(m)]
    return L
def head(D, band=True):
    """head with neck, tufts; headband"""
    Q = np.load(D + '/head3.npz'); V, F, uv = Q['V'], Q['F'], Q['uv']; tex = np.load(D + '/face.npy'); skin = X.skin_mask(V, F, uv, tex); N0, V0 = normals(V, F), V; one = R.one
    b = X.headband(V, F, skin) if band else None          # (lies on the full head, also in the light version)
    if LOW[0]: Q = np.load(D + '/headlow.npz'); V, F, uv = Q['V'], Q['F'], Q['uv']; skin = X.skin_mask(V, F, uv, tex); N1 = np.array([N0[np.argmin(((V0 - p) ** 2).sum(1))] for p in V])
    else: N1 = N0
    low = V[:, 1].min(); V = V.copy(); V[(V[:, 1] < low + .0005) & (np.hypot(V[:, 0], V[:, 2]) < .06), 1] -= .030          # (the open end of the neck goes deep into the shirt: the neckline is as low as the neck was long)
    h = Mesh(V, N1, F, ['head'] * len(F)); t, tuv = X.tufts(V, F, uv, skin)
    # the neck bends between Spine2, Neck and Head; ears and curl have bones of their own
    y = V[:, 1]; rad = np.hypot(V[:, 0], V[:, 2] + .004); nk = (y < -.004) & (rad < .055); a = np.where(nk, ss(-.045, .004, y), 1.)[:, None]; w = one(len(V), Head=1.) * a + one(len(V), Neck=1.) * (1 - a); k = np.where(nk, 1 - ss(-.085, -.045, y), 0.)[:, None]; w = w * (1 - k) + one(len(V), Spine2=1.) * k
    hp = np.unique(F[~skin]); hm = np.zeros(len(V), bool); hm[hp] = True
    for s, n in ((1, 'EarL'), (-1, 'EarR')): d = (V[:, 0] * s - .0526) * .751 + (y - .20) * .660; e = (np.where(hm, 0, ss(.004, .075, d)) * (V[:, 0] * s > .03))[:, None]; w = w * (1 - e) + one(len(V), **{n: 1.}) * e
    c = R.EXTRA['Curl']; e = np.where(hm, .9 * ss(.030, .095, np.linalg.norm(V - c, axis=1)), 0)[:, None]; w = w * (1 - e) + one(len(V), Curl=1.) * e; h.w = w; t.w = one(len(t.v), Head=1.)
    if band: b.w = one(len(b.v), Head=1.)
    for m in [h, t] + ([b] if band else []): m.v = m.v * HS + HO
    return h + t, np.concatenate([uv, tuv]), b
if __name__ == '__main__':
    D, sport = sys.argv[1:3]; LOW[0] = 'low' in sys.argv[3:]; name = 'parts-' + sport + ('-low' if LOW[0] else ''); L = body(sport); h, uv, hb = head(D, sport == 'tennis'); fur = [m for m in L if (m.p == 'fur').all()]; rest = ([hb] if hb else []) + [m for m in L if not (m.p == 'fur').all()]; M = h
    for m in fur: M = M + m; uv = np.concatenate([uv, np.broadcast_to(np.array(FURUV), (len(m.t), 3, 2))])
    nh = len(M.t)
    for m in rest: M = M + m
    i, w = R.four(M.w); assert (w.sum(1) == 255).all()
    u, ct = np.unique(M.p, return_counts=True); print(name, 'triangles', len(M.t), dict(zip(u.tolist(), ct.tolist()))); np.savez(D + f'/{name}.npz', V=M.v, N=M.n, T=M.t, p=M.p, uv=uv, nh=nh, J=i, W=w)
