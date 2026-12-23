"""all parts of the ULTRA Foxino in his rest pose. parts() -> list of Mesh (with weights), head mesh, head uv"""
from ru_feet import *
import ru_head as HE, ru_face as FA
def parts(tex):
    j = smooth(jacket(), 1, puffs, W=W); h = smooth(hood(), 1, hood_folds, W=W); t = smooth(trousers(), 1, pant_folds, W=W); g = smooth(glove(), 1, W=W); b = smooth(boot(), 1, W=W); so = sole(); hd, uv, sk = HE.head(); hd, uv, keys = FA.face(hd, uv, tex); G = dict(jacket=[j], hood=[h], trousers=[t], zip=zipper(j), cords=cords(h, j), pockets=pockets(j), cargo=cargo(t)); two = lambda L: L + [mir(m) for m in L]
    bt, bn = [b, so] + boot_bits(b), binding(b, so)
    for m in bt + bn: k = 1 + .15 * (1 - ss(.105, .160, m.v[:, 1])); m.v = m.v.copy(); m.v[:, 0] = FX + .003 * (k - 1) / .15 + (m.v[:, 0] - FX) * k; m.n = unit(m.n / np.stack([k, 0 * k + 1, 0 * k + 1], 1))          # broad toy boots
    G.update(gloves=two([g] + glove_bits(g)), boots=two(bt), bindings=two(bn), board=board(), goggles=[rigid(m, Head=1) for m in HE.goggles(sk) + HE.gstrap(sk)]); return G, hd, uv, keys
def count(G, hd): return {k: sum(len(m.t) for m in L) for k, L in G.items()} | {'head': len(hd.t)}
