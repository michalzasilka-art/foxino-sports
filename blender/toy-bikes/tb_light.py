"""Light rivals for the MTB, step 1: a new colour picture for the light jet ski body, taken from the full MTB body (same colours as the accepted riders; the old light pictures were darker).
blender -b --factory-startup -P tb_light.py -- <folder with <rider>-dec.glb> <models/jetski> <out folder> [riders]   ->  <rider>-light.jpg (512) and -light-m.jpg (256)
<rider>-light.npz = the light body itself; its very small picture pieces (Rob's heart: less than a pixel, lying on somebody else's red) get a clean spot of the right colour.
Both bodies stand in the same T pose. For every point of the light body: straight in along its normal onto the full body, and the colour from there."""
import os, sys, tempfile
sys.dont_write_bytecode = True; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, '..', 'jetski-carve')]
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from jr_rig import *


def picture(r, prim):
    t = r.j['materials'][prim['material']]['pbrMetallicRoughness']['baseColorTexture']; im = r.j['images'][r.j['textures'][t['index']]['source']]; v = r.j['bufferViews'][im['bufferView']]; o = v.get('byteOffset', 0); f = os.path.join(tempfile.mkdtemp(dir=sys.argv[-1] if os.path.isdir(sys.argv[-1]) else None), 'p.jpg'); open(f, 'wb').write(r.bin[o:o + v['byteLength']])
    b = bpy.data.images.load(f); px = np.empty(b.size[0] * b.size[1] * 4, np.float32); b.pixels.foreach_get(px); e = t.get('extensions', {}).get('KHR_texture_transform', {}); size = tuple(b.size); os.remove(f); os.rmdir(os.path.dirname(f))
    return px.reshape(size[1], size[0], 4)[::-1, :, :3], r.acc(prim['attributes']['TEXCOORD_0']).astype(float) * e.get('scale', [1, 1]) + e.get('offset', [0, 0])


# Rob's screen lay pulled thin on the old picture (his smiling eyes became streaks): it gets a free corner of its own, seen straight from the front.
# box on the body (|x|, y from, y to, z from), free corner in points of the 512 picture (across, down, width, height); x of the body runs down the corner
SCREEN = {'rob': ((.135, .570, .738, .05), (398, 230, 104, 180))}


def screen(b, ul, box, room):
    f = b[6].copy(); q = b[2][f]; n = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    on = (n[:, 2] > .3) & (abs(q[..., 0]) < box[0]).all(1) & (q[..., 1] > box[1]).all(1) & (q[..., 1] < box[2]).all(1) & (q[..., 2] > box[3]).all(1); v = np.unique(f[on]); P = b[2][v]; lo = P.min(0); d = P.max(0) - lo; k = min(room[2] / d[1], room[3] / d[0])
    new = np.stack([room[0] + (P[:, 1] - lo[1]) * k, room[1] + (P[:, 0] - lo[0]) * k], 1) / 512; to = {int(a): len(b[2]) + i for i, a in enumerate(v)}; f[on] = [[to[int(a)] for a in t] for t in f[on]]
    print('SCREEN', int(on.sum()), 'triangles, detail', round(k), 'points a metre'); return list(b[:2]) + [np.concatenate([b[i], b[i][v]]) for i in (2, 3, 4, 5)] + [f] + list(b[7:]), np.concatenate([ul, new])


def bake(full, light, S, who=''):
    a = [s for s in full.skins() if s[4] is not None][0]; b = [s for s in light.skins() if s[4] is not None and 'body' in light.name[s[0]]][0]; prim = lambda r, s: r.j['meshes'][r.N[s[0]]['mesh']]['primitives'][s[1]]
    I, uv = picture(full, prim(full, a)); ul = light.acc(prim(light, b)['attributes']['TEXCOORD_0']).astype(float)
    if who in SCREEN: b, ul = screen(b, ul, *SCREEN[who])
    t = BVHTree.FromPolygons([tuple(v) for v in a[2]], [tuple(int(i) for i in f) for f in a[6]]); t_full = t; t_near = lambda q, v: q.find_nearest(Vector(v)); R = np.zeros((S, S, 3)); on = np.zeros((S, S), bool); H_, W_ = I.shape[:2]; miss = 0
    for f in b[6]:
        q = ul[f] * S; x0, x1 = int(max(q[:, 0].min(), 0)), int(min(q[:, 0].max() + 1, S)); y0, y1 = int(max(q[:, 1].min(), 0)), int(min(q[:, 1].max() + 1, S)); d = (q[1, 1] - q[2, 1]) * (q[0, 0] - q[2, 0]) + (q[2, 0] - q[1, 0]) * (q[0, 1] - q[2, 1])
        if abs(d) < 1e-9: continue
        px, py = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); u = ((q[1, 1] - q[2, 1]) * (px - q[2, 0]) + (q[2, 0] - q[1, 0]) * (py - q[2, 1])) / d; v = ((q[2, 1] - q[0, 1]) * (px - q[2, 0]) + (q[0, 0] - q[2, 0]) * (py - q[2, 1])) / d; w = 1 - u - v
        for i, j in zip(*np.nonzero((u > -.02) & (v > -.02) & (w > -.02))):
            k = np.array([u[i, j], v[i, j], w[i, j]]); p = k @ b[2][f]; n = k @ b[3][f]; n /= np.linalg.norm(n) + 1e-9; h = t.ray_cast(Vector(p + n * .02), Vector(-n), .045)
            if h[0] is None or h[1].dot(Vector(n)) < .1: h = t.find_nearest(Vector(p)); miss += 1
            g = a[6][h[2]]; A, B_, C = a[2][g]; e0, e1, e2 = B_ - A, C - A, np.array(h[0]) - A; d00, d01, d11, d20, d21 = e0 @ e0, e0 @ e1, e1 @ e1, e2 @ e0, e2 @ e1; dn = max(d00 * d11 - d01 * d01, 1e-18); bv = (d11 * d20 - d01 * d21) / dn; bw = (d00 * d21 - d01 * d20) / dn; c = np.clip([1 - bv - bw, bv, bw], 0, 1); c /= c.sum(); z = c @ uv[g] % 1; X, Y = z[0] * W_ - .5, z[1] * H_ - .5; xi, yi = int(np.floor(X)), int(np.floor(Y)); fx, fy = X - xi, Y - yi
            R[y0 + i, x0 + j] = (I[yi % H_, xi % W_] * (1 - fx) + I[yi % H_, (xi + 1) % W_] * fx) * (1 - fy) + (I[(yi + 1) % H_, xi % W_] * (1 - fx) + I[(yi + 1) % H_, (xi + 1) % W_] * fx) * fy; on[y0 + i, x0 + j] = True
    for _ in range(14):                                                                          # (a border round every piece, so that smaller versions do not bleed)
        k = np.zeros((S, S)); c = np.zeros((S, S, 3))
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)): o = np.roll(on, (dy, dx), (0, 1)); k += o; c += np.roll(R, (dy, dx), (0, 1)) * o[..., None]
        new = ~on & (k > 0); R[new] = (c[new].T / k[new]).T; on |= new
    R[~on] = R[on].mean(0)
    # ---- pieces smaller than 1.5 points of the 512 picture: a spot with an even colour that fits
    f = b[6].copy(); e = ul[f] * 512; ar = abs((e[:, 1, 0] - e[:, 0, 0]) * (e[:, 2, 1] - e[:, 0, 1]) - (e[:, 2, 0] - e[:, 0, 0]) * (e[:, 1, 1] - e[:, 0, 1])) / 2; small = np.nonzero(ar < 1.5)[0]; k = S // 128; P = R.reshape(128, k, 128, k, 3); mean, dev = P.mean((1, 3)), P.std((1, 3)).sum(-1); far = np.abs(b[2][f] - b[2][f].mean(1, keepdims=True)).max((1, 2)); take = {n: [x] for n, x in (('p', b[2]), ('n', b[3]), ('j', b[4]), ('w', b[5]), ('u', ul))}; n = len(b[2]); new = {}; done = 0
    for t in small:
        if far[t] < .004: continue                                                                # (too small on the body as well: nobody sees it)
        c = np.zeros(3)
        for q in list(b[2][f[t]]) + [b[2][f[t]].mean(0)] * 2: h = t_near(t_full, q); g = a[6][h[2]]; z = uv[g[np.linalg.norm(a[2][g] - np.array(h[0]), axis=1).argmin()]] % 1; c += I[int(z[1] * H_) % H_, int(z[0] * W_) % W_] / 5
        i = (((mean - c) ** 2).sum(-1) + dev * .15).ravel().argmin(); y, x = divmod(int(i), 128); at = np.array([(x + .5) / 128, (y + .5) / 128]); done += 1
        for m in range(3):
            key = (int(b[6][t, m]), int(i))
            if key not in new:
                new[key] = n + len(new)
                for nm, src in (('p', b[2]), ('n', b[3]), ('j', b[4]), ('w', b[5])): take[nm].append(src[key[0]][None])
                take['u'].append(at[None])
            f[t, m] = new[key]
    M = {nm: np.concatenate(v) for nm, v in take.items()}; use = np.unique(f); back = -np.ones(len(M['p']), int); back[use] = np.arange(len(use)); M = {nm: v[use] for nm, v in M.items()}; M['f'] = back[f]; return R, miss, M, done


if __name__ == '__main__':
    D, M, O = sys.argv[sys.argv.index('--') + 1:][:3]; who = sys.argv[sys.argv.index('--') + 4:]
    for w in (who[0].split() if who else ('rob', 'bear', 'hare')):
        R, miss, M_, done = bake(Rider(f'{D}/{w}-dec.glb'), Rider(f'{M}/{w}-jetski.glb'), 1024, w); np.savez(f'{O}/{w}-light.npz', ibm=(lambda r: r.acc(r.j['skins'][0]['inverseBindMatrices']))(Rider(f'{D}/{w}-dec.glb')), **M_); print('BODY', w, len(M_['f']), 'triangles', len(M_['p']), 'points,', done, 'small pieces moved'); sc = bpy.context.scene; sc.render.image_settings.file_format = 'JPEG'; sc.view_settings.view_transform = 'Standard'
        for S, q, nm in ((512, 88, ''), (256, 88, '-m')):
            k = 1024 // S; P = R.reshape(S, k, S, k, 3).mean((1, 3)); im = bpy.data.images.new('x', S, S); im.pixels.foreach_set(np.concatenate([P[::-1], np.ones((S, S, 1))], 2).astype(np.float32).ravel()); im.update(); f = f'{O}/{w}-light{nm}.jpg'; sc.render.image_settings.quality = q; im.save_render(f, scene=sc); print('LIGHT', w, S, os.path.getsize(f), 'points without a straight hit', miss, flush=True)
