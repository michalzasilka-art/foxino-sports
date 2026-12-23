"""colours of the ULTRA Foxino: one colour per part, the lens runs from orange to yellow with a glint; the shade of the corners is baked in by ru_ao.py"""
from ru_lib import *
import ru_see as S, ru_head as HE
K = S.K; hx = lambda h: K.lin(K.h2(h)); SH = np.array([.42, .30, .62])
def lens(V):
    x, y, h = HE.glocal(V); t = np.clip((y + .040) / .082, 0, 1)[:, None]; c = hx('E8621A') * (1 - ss(0, .55, t)) + hx('F79A1E') * ss(0, .55, t); c = c * (1 - ss(.45, 1, t)) + hx('FFCB3E') * ss(.45, 1, t); u = x * .8 + y; g = (ss(.030, .040, u) * ss(.062, .052, u) + ss(.069, .074, u) * ss(.084, .079, u)) * ss(-.036, -.020, y); return c * (1 - .42 * g[:, None]) + hx('FFF1C4') * .42 * g[:, None]
def colours(m):
    """split where two colours meet -> V, N, T, part of a vertex, colour of a vertex (linear), weights"""
    out = []; n0 = 0
    for p in np.unique(m.p):
        t = m.t[m.p == p]; u, i = np.unique(t, return_inverse=True); V = m.v[u]; c = lens(V) if p == 'lens' else np.tile(hx(S.COL[str(p)]), (len(u), 1)); out.append((V, m.n[u], i.reshape(-1, 3), str(p), c, None if m.w is None else m.w[u]))
    return out
def shade(c, ao): t = np.clip(ao * 1.18, 0, 1)[:, None]; return c * (SH + (1 - SH) * t)
