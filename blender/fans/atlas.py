"""blender -b --factory-startup -P atlas.py -- <out folder> <summer|winter> [names of heads and torsos, comma separated]
Lays every piece out on one sheet, seen from all its sides, and photographs it three times with a straight-on lens: colour, direction of the surface (normals), and mask + soft shade.
-> <season>-a.webp (colour x shade, premultiplied, + coverage), <season>-b.webp (normal x, normal y, mask), <season>.json (where everything lies), look-<season>.png (a lit picture to look at)"""
import json
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
A = sys.argv[sys.argv.index('--') + 1:]
OUT, SEASON, ONLY = A[0], A[1], (A[2].split(',') if len(A) > 2 else None)
bpy.ops.wm.read_factory_settings(use_empty=True)
import people as P
if SEASON == 'winter':
    import winter as W

PPM, WIDE = 2048 / 11.84, 2048                                          # pixels for one metre, the sheet's width
VH, VC, VT = (0, 30, 60, 90, 135, 180), (0, 30, 60), (0, 45, 90, 135, 180)     # views of a head, of its laughing face, of a torso

cells = []                                                             # name, view, w, h (pixels), centre (x, z), meshes
S = W if SEASON == 'winter' else P
HS = S.heads(ONLY)
for h in HS:
    for v in VH:
        cells.append([f'h:{h.name}', v, 128, 128, (0, .045), h.parts + h.calm])
    for v in VC:
        cells.append([f'j:{h.name}', v, 128, 128, (0, .045), h.parts + h.cheer])
TS = S.torsos(ONLY)
for n, t in TS.items():
    for v in VT:
        cells.append([f't:{n}', v, 128, 112, (0, .83), t['parts']])
SIZE = dict(ua=(40, 76, 0, -.135), fa=(40, 84, .006, -.1727), th=(44, 84, 0, -.1427), sh=(56, 84, 0, -.1627), foam=(56, 80, .024, .145), flag=(88, 156, .215, .325), popcorn=(36, 52, 0, .045), scarf=(164, 36, 0, .03), binoculars=(40, 28, 0, 0), cup=(36, 44, 0, .04), bell=(40, 44, 0, .0))
LIMBS = S.limbs()


def placed(me, d, half=False):
    """a copy of a piece somewhere else; half = what the game colours (mask 1) becomes .5, the third colour"""
    q = me.copy()
    q.transform(Matrix.Translation(d))
    if half:
        a = q.color_attributes['Msk'].data
        M = np.empty(len(a) * 4, np.float32)
        a.foreach_get('color', M)
        M[0::4] *= .5
        a.foreach_set('color', M)
    return q


for k, sh in (('long', 'sh_long'), ('shorts', 'sh_bare'), ('bare', 'sh_bare')):      # both legs in one picture: for people far away
    LIMBS['pair_' + k] = [placed(me, (s * .088, 0, 0)) for s in (1, -1) for me in LIMBS['th_' + k]] + [placed(me, (s * .088, 0, -.28), SEASON == 'summer' and sh == 'sh_bare') for s in (1, -1) for me in LIMBS[sh]]
SIZE['pa'] = (76, 128, 0, -.312)
for n, ms in LIMBS.items():
    w, hh, cx, cz = SIZE[n[:2]]
    for v in ((0, 90, 180) if n[:2] in ('sh', 'pa') else (0,)):
        cells.append([f'l:{n}', v, w, hh, (cx, cz), ms])
for n, ms in S.things().items():
    w, hh, cx, cz = SIZE[n]
    cells.append([f'p:{n}', 0, w, hh, (cx, cz), ms])

# the minis: a whole person in one small picture, for people of a few pixels. They are put together further down from the pictures of the pieces
MINI, MW, MH = 6, 28, 56
for h in HS:
    for v in (0, 45, 200, 245):                                    # arms down, and (200 +) arms up
        cells.append([f'm:{h.name}', v, MW, MH, (0, MH / 2 / PPM), []])

# ---------- the packing: every piece goes into the free field it fits best; the lowest sheet that holds them all (phones: 2048 x 1744 are 8 MB at half the size)
def pack(high):
    free, at = [(0, 0, WIDE, high)], {}
    for i in sorted(range(len(cells)), key=lambda i: (-cells[i][3], -cells[i][2])):
        w, h = cells[i][2] + 4, cells[i][3] + 4
        fit = [(min(F[2] - w, F[3] - h), F[1], F[0]) for F in free if F[2] >= w and F[3] >= h]
        if not fit:
            return None
        _, y, x = min(fit)
        at[i] = (x + 2, y + 2)
        new = []
        for (a, b, c, d) in free:
            if x >= a + c or x + w <= a or y >= b + d or y + h <= b:
                new.append((a, b, c, d))
                continue
            new += [q for q in ((a, b, x - a, d), (x + w, b, a + c - x - w, d), (a, b, c, y - b), (a, y + h, c, b + d - y - h)) if q[2] > 3 and q[3] > 3]
        new = list(set(new))
        free = [p for p in new if not any(q != p and q[0] <= p[0] and q[1] <= p[1] and q[0] + q[2] >= p[0] + p[2] and q[1] + q[3] >= p[1] + p[3] for q in new)]
    return at


HIGH = 1600
while not (at := pack(HIGH)):
    HIGH += 8
print('FANS sheet', WIDE, 'x', HIGH, len(cells), 'cells,', round(sum(c[2] * c[3] for c in cells) / WIDE / HIGH, 2), 'full')

# ---------- the scene: one lens looks along +Y, one metre = PPM pixels
sc = bpy.context.scene
ob_of = []
for i, (n, v, w, hh, (cx, cz), ms) in enumerate(cells):
    x, y = at[i]
    X, Z = (x + w / 2) / PPM, (HIGH - y - hh / 2) / PPM
    a = -math.radians(v)
    for me in ms:
        o = bpy.data.objects.new(n, me)
        o.rotation_euler = (0, 0, a)
        o.location = (X - cx, 0, Z - cz)
        sc.collection.objects.link(o)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.type, cam.data.ortho_scale, cam.data.clip_end = 'ORTHO', max(WIDE, HIGH) / PPM, 20
cam.location, cam.rotation_euler = (WIDE / PPM / 2, -5, HIGH / PPM / 2), (math.pi / 2, 0, 0)

mat = bpy.data.materials.new('fan')
mat.use_nodes = True
nt = mat.node_tree
nt.nodes.clear()
N = lambda t, **k: (lambda q: [setattr(q, a, b) for a, b in k.items()] and q or q)(nt.nodes.new(t))
out, em = N('ShaderNodeOutputMaterial'), N('ShaderNodeEmission')
nt.links.new(em.outputs[0], out.inputs[0])
c1, c2, geo = N('ShaderNodeVertexColor', layer_name='Col'), N('ShaderNodeVertexColor', layer_name='Msk'), N('ShaderNodeNewGeometry')
nm = N('ShaderNodeVectorMath', operation='MULTIPLY_ADD')
nm.inputs[1].default_value, nm.inputs[2].default_value = (.5, -.5, .5), (.5, .5, .5)
nt.links.new(geo.outputs['Normal'], nm.inputs[0])
ao = N('ShaderNodeAmbientOcclusion', samples=8)
ao.inputs['Distance'].default_value = .16
sep, comb = N('ShaderNodeSeparateColor'), N('ShaderNodeCombineColor')
nt.links.new(c2.outputs[0], sep.inputs[0])
nt.links.new(sep.outputs[0], comb.inputs[0]), nt.links.new(sep.outputs[1], comb.inputs[1]), nt.links.new(ao.outputs['AO'], comb.inputs[2])
SRC = dict(col=c1.outputs[0], nrm=nm.outputs[0], msk=comb.outputs[0])
for me in bpy.data.meshes:
    me.materials.clear()
    me.materials.append(mat)
r = sc.render
r.engine = 'CYCLES'
sc.cycles.device, sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.use_adaptive_sampling = 'CPU', 48, False, False
sc.cycles.max_bounces, sc.cycles.pixel_filter_type, sc.cycles.filter_width = 0, 'BLACKMAN_HARRIS', 1.3
r.film_transparent, r.resolution_x, r.resolution_y, r.resolution_percentage = True, WIDE, HIGH, 100
r.threads_mode, r.threads = 'FIXED', 6
sc.view_settings.view_transform = 'Raw'
r.image_settings.file_format, r.image_settings.color_mode, r.image_settings.color_depth = 'OPEN_EXR', 'RGBA', '16'
wo = bpy.data.worlds.new('w')
sc.world = wo
PASS = {}
for k, sock in SRC.items():
    nt.links.new(sock, em.inputs[0])
    r.filepath = os.path.join(OUT, f'{SEASON}-{k}.exr')
    bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(r.filepath)
    im.colorspace_settings.name = 'Non-Color'
    q = np.empty(WIDE * HIGH * 4, np.float32)
    im.pixels.foreach_get(q)
    PASS[k] = q.reshape(HIGH, WIDE, 4)[::-1].copy()
    bpy.data.images.remove(im)
    os.remove(r.filepath)
al = np.clip(PASS['col'][..., 3], 0, 1)
un = lambda q: q[..., :3] / np.maximum(al, 1e-4)[..., None]
col, nrm, msk = un(PASS['col']), un(PASS['nrm']), un(PASS['msk'])


def spread(q, a, n=10):
    """the colours run a few pixels over the edge, so that no filter ever mixes in the empty sheet"""
    w = (a > .02).astype(np.float32)
    q = q * w[..., None]
    for _ in range(n):
        s, k = np.zeros_like(q), np.zeros_like(w)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (-1, -1), (1, -1), (-1, 1)):
            s += np.roll(q, (dy, dx), (0, 1))
            k += np.roll(w, (dy, dx), (0, 1))
        new = (w == 0) & (k > 0)
        q[new] = s[new] / k[new][:, None]
        w[new] = 1
    return q, w


# ---------- colour x soft shade. The shade is violet, as everywhere in the toy style
sh = np.clip(msk[..., 1] * (.30 + .70 * np.clip(msk[..., 2] * 1.12, 0, 1)), 0, 1)
lin = np.where(col <= .04045, col / 12.92, ((np.clip(col, 0, 1) + .055) / 1.055) ** 2.4)
tint = np.stack([.30 + .70 * sh, .22 + .78 * sh, .42 + .58 * sh], -1)
srgb = lambda v: np.where(v <= .0031308, v * 12.92, 1.055 * np.clip(v, 0, 1) ** (1 / 2.4) - .055)
aa = np.clip(srgb(lin * tint), 0, 1)
a_out = np.concatenate([aa * al[..., None], np.maximum(al, 1 / 255)[..., None]], -1)      # (never quite 0: a WebP writer would put its own colours there)
# ---------- arms and legs join without a seam: at a joint the light falls as on one long tube, not as on a ball
for i, (n, v, w, hh, (cx, cz), _) in enumerate(cells):
    if n[:2] != 'l:':
        continue
    x, y = at[i]
    z = cz + (hh / 2 - np.arange(hh) - .5) / PPM
    k = {'ua': np.clip((z + .09) / .06, 0, 1), 'th': z * 0, 'fa': np.clip((-.05 - z) / .08, 0, 1), 'sh': np.clip((-.05 - z) / .08, 0, 1), 'pa': z * 0 + 1}[n[2:4]]
    q = nrm[y:y + hh, x:x + w, 2]
    nrm[y:y + hh, x:x + w, 2] = .5 + (q - .5) * k[:, None]
# ---------- the minis. Three colours of the game are enough: the coat (1), hair or hat (.5); skin, legs and shoes are painted in
WHERE = {(c[0], c[1]): i for i, c in enumerate(cells)}
LIN = lin * tint
unhex = lambda c: np.array([(q / 12.92 if q <= .04045 else ((q + .055) / 1.055) ** 2.4) for q in ((c >> 16 & 255) / 255, (c >> 8 & 255) / 255, (c & 255) / 255)])
WH = np.ones(3)


def lay(M, name, v, ox, oz, turn=0.0, k=1.0, zero=WH, mid=WH, one=WH, to=(0, .5, 1)):
    """lays the picture of a piece on the big canvas M: its own middle at (ox, oz), turned and k times as big; zero / mid / one: paint for the parts of mask 0, .5, 1; to: their new masks"""
    i = WHERE[(name, v)]
    x, y = at[i]
    w, hh, (cx, cz) = cells[i][2], cells[i][3], cells[i][4]
    H, W = M.shape[:2]
    X, Z = np.meshgrid((np.arange(W) + .5 - W / 2) / PPM - ox, (H - np.arange(H) - .5) / PPM - oz)
    c, s = math.cos(turn), math.sin(turn)
    sx, sy = np.floor(w / 2 + ((X * c + Z * s) / k - cx) * PPM).astype(int), np.floor(hh / 2 - ((-X * s + Z * c) / k - cz) * PPM).astype(int)
    ok = (sx >= 0) & (sx < w) & (sy >= 0) & (sy < hh)
    sx, sy = x + np.clip(sx, 0, w - 1), y + np.clip(sy, 0, hh - 1)
    a, m, n = al[sy, sx] * ok, msk[sy, sx, 0], nrm[sy, sx] * 2 - 1
    w1, w0 = np.clip(m * 2 - 1, 0, 1), np.clip(1 - m * 2, 0, 1)
    wm = 1 - w1 - w0
    new = np.concatenate([LIN[sy, sx] * (w0[..., None] * zero + wm[..., None] * mid + w1[..., None] * one), (n[..., 0] * c - n[..., 2] * s)[..., None], (n[..., 0] * s + n[..., 2] * c)[..., None], (w0 * to[0] + wm * to[1] + w1 * to[2])[..., None]], -1)
    M[..., :6] = M[..., :6] * (1 - a[..., None]) + new * a[..., None]
    M[..., 6] = M[..., 6] * (1 - a) + a


HATTY = {}
for j, h in enumerate(HS):
    i = WHERE[(f'h:{h.name}', 0)]
    x, y = at[i]
    top = slice(y + 8, y + 48), slice(x, x + 128)
    HATTY[h.name] = int((msk[top][..., 0] * (al[top] > .5) > .75).sum() > .45 * (al[top] > .5).sum())
    tn = [n for n in TS if not h.old or n in ('cardigan', 'polo', 'shirt', 'wrap', 'toggle', 'parka', 'jumper')]
    tn = tn[j * 3 % len(tn)]
    T, skin, cold = TS[tn], unhex(h.skin), SEASON == 'winter'
    legs, hand = unhex((0x3f62b4, 0x2b2f5c, 0x4a3f86, 0x34507e)[j % 4]), unhex((0xff8a3c, 0x2fb8a6, 0xffd23e, 0xf6f2ff)[j % 4]) if cold else skin
    hair = unhex(h.hairs[0] if h.hairs else 0x5a3a2a)
    kind = {'shorts': 'shorts', 'bare': 'bare'}.get(T['legs'], 'long')
    hs = 1.2 if h.kid else 1.0
    for v in (0, 45):
        for up in (0, 200):
            M = np.zeros((MH * MINI, MW * MINI, 7), np.float32)
            c = math.cos(math.radians(v))
            lay(M, f'l:pair_{kind}', 0, 0, .66, zero=WH if kind == 'long' else hand if cold else skin, one=legs, to=(0, 0, 0))
            lay(M, f'{"j" if up else "h"}:{h.name}', (60 if v else 0) if up else 60 if v else 0, 0, 1.12 + .245 * hs, k=hs, mid=hair if HATTY[h.name] else WH, to=(0, 0, .5) if HATTY[h.name] else (0, .5, 1))
            lay(M, f't:{tn}', v, 0, 0, to=(0, 1, 1))
            for s in (1, -1):
                k, t1, t2 = (1.16, math.pi - (.10 + .42 * c), math.pi + .06 * c) if up else (1.0, .20 * c, .06 * c)
                S = (s * .2 * c, 1.015 + (.05 if up else 0))
                El = (S[0] + .26 * k * math.sin(t1) * s, S[1] - .26 * k * math.cos(t1))
                sl = 'long' if T['sleeve'] == 'long' else 'short'
                lay(M, f'l:ua_{sl}', 0, *S, turn=t1 * s, k=k, zero=skin)
                lay(M, f'l:fa_{"long" if sl == "long" else "bare"}', 0, *El, turn=t2 * s, k=k, zero=hand if sl == 'long' else skin)
            # six pixels become one; of the three masks the one that covers most of them wins, so that no line of a wrong colour runs along an edge
            B = M.reshape(MH, MINI, MW, MINI, 7).transpose(0, 2, 1, 3, 4).reshape(MH, MW, MINI * MINI, 7)
            a = B[..., 6]
            m = B[..., 5] / np.maximum(a, 1e-4)
            K = np.stack([a * (np.abs(m - q) < .25) for q in (0, .5, 1)], -1)
            best = K.sum(2).argmax(-1)
            W9 = np.take_along_axis(K, best[..., None, None], -1)[..., 0]
            i = WHERE[(f'm:{h.name}', v + up)]
            x, y = at[i]
            cut = slice(y, y + MH), slice(x, x + MW)
            al[cut] = a.mean(2)
            aa[cut] = np.clip(srgb((B[..., :3] / np.maximum(a, 1e-4)[..., None] * W9[..., None]).sum(2) / np.maximum(W9.sum(2), 1e-4)[..., None]), 0, 1)
            nn = B[..., 3:5].sum(2) / np.maximum(a.sum(2), 1e-4)[..., None]
            nrm[cut] = np.stack([nn[..., 0] * .5 + .5, nn[..., 0] * 0 + .5, nn[..., 1] * .5 + .5], -1)
            msk[y:y + MH, x:x + MW, 0] = best * .5
print('FANS minis with a hat', HATTY)
a_out = np.concatenate([aa * al[..., None], np.maximum(al, 1 / 255)[..., None]], -1)
q, w = spread(np.stack([nrm[..., 0], nrm[..., 2], msk[..., 0]], -1), al)        # x = right, z = up
q[w == 0] = (.5, .5, 0)
b_out = np.concatenate([np.clip(q, 0, 1), np.ones((HIGH, WIDE, 1))], -1)


def save(name, arr, alpha, quality, fmt='WEBP'):
    im = bpy.data.images.new(name, arr.shape[1], arr.shape[0], alpha=alpha)
    im.colorspace_settings.name = 'Non-Color'
    im.alpha_mode = 'CHANNEL_PACKED'
    im.pixels.foreach_set(arr[::-1].astype(np.float32).ravel())
    s = r.image_settings
    s.file_format, s.color_mode, s.quality = fmt, 'RGBA' if alpha else 'RGB', quality
    if fmt == 'PNG':
        s.color_depth = '8'
    im.file_format = fmt
    f = os.path.join(OUT, name + ('.webp' if fmt == 'WEBP' else '.png'))
    im.save(filepath=f, quality=quality)
    bpy.data.images.remove(im)
    print('FANS file', os.path.basename(f), os.path.getsize(f) // 1024, 'KB')


save(f'{SEASON}-a', a_out, True, 92)
save(f'{SEASON}-b', b_out, False, 96)
# ---------- half the size for phones: a filled up picture, so that no edge gets darker
quarter = lambda q: (q[0::2, 0::2] + q[1::2, 0::2] + q[0::2, 1::2] + q[1::2, 1::2]) / 4
save(f'{SEASON}-a-low', np.maximum(quarter(a_out), (0, 0, 0, 1 / 255)), True, 92)
save(f'{SEASON}-b-low', quarter(b_out), False, 95)
J = dict(w=WIDE, h=HIGH, ppm=round(PPM, 3), cells={})
for i, (n, v, w, hh, c, _) in enumerate(cells):
    J['cells'][f'{n}:{v}'] = [at[i][0], at[i][1], w, hh]
# ---------- how much of its field a piece really fills, over all its views (half width, lowest, highest; metres from the middle): nothing empty is painted
J['box'] = {}
for i, (n, v, w, hh, c, _) in enumerate(cells):
    x, y = at[i]
    a = al[y:y + hh, x:x + w] > .03
    X, Y = np.nonzero(a.any(0))[0], np.nonzero(a.any(1))[0]
    b = [max(w / 2 - X[0], X[-1] + 1 - w / 2) + 1, hh / 2 - Y[-1] - 2, hh / 2 - Y[0] + 1]
    k = n[2:] if n[0] in 'hj' else n
    o = J['box'].get(k, [0, 999, -999])
    J['box'][k] = [max(o[0], min(b[0], w / 2)), min(o[1], max(b[1], -hh / 2)), max(o[2], min(b[2], hh / 2))]
J['box'] = {k: [round(q / PPM, 4) for q in b] for k, b in J['box'].items()}
J['mid'] = {c[0]: list(c[4]) for c in cells if c[0][0] in 'lpm'}


def half(i, z):
    """how wide a body is at this height (half of it, in metres)"""
    x, y, (cx, cz) = *at[i], cells[i][4]
    row = int(round(y + cells[i][3] / 2 - (z - cz) * PPM))
    return float(al[row - 2:row + 3, x:x + cells[i][2]].sum() / 5 / PPM / 2)


wide = {c[0][2:] + str(c[1]): (half(i, .90), half(i, .63)) for i, c in enumerate(cells) if c[0][:2] == 't:'}
J['torsos'] = {n: [t['sleeve'], t['legs']] + [round(q, 4) for q in (wide[n + '0'][0], wide[n + '0'][1], wide[n + '90'][0] / wide[n + '0'][0], wide[n + '90'][1] / wide[n + '0'][1])] for n, t in TS.items()}
print('FANS bodies', J['torsos'])
J['heads'] = {h.name: [h.skin, int(h.kid), int(h.old), h.hairs, HATTY[h.name]] for h in HS}
json.dump(J, open(os.path.join(OUT, SEASON + '.json'), 'w'), separators=(',', ':'))

# ---------- a lit picture to look at: team colour violet, sun from the upper left
n3 = np.stack([q[..., 0] * 2 - 1, q[..., 1] * 2 - 1], -1)
nz = np.sqrt(np.clip(1 - (n3 ** 2).sum(-1), 0, 1))
nl = n3[..., 0] * -.45 + n3[..., 1] * .62 + nz * .64
lit = np.clip((nl + .15) / .7, 0, 1)
lit = lit * lit * (3 - 2 * lit)
base = np.where(aa <= .04045, aa / 12.92, ((aa + .055) / 1.055) ** 2.4)
tc = np.array((.34, .13, .80))
base = base * (1 + (tc - 1) * msk[..., 0:1])
o = base * np.array((.535, .429, .518)) * (1 - lit[..., None]) + base * lit[..., None] + np.array((0, 0, .06)) * (1 - lit[..., None])
o += (np.clip((nl - .86) / .14, 0, 1) ** 2 * .18)[..., None]
bg = np.array((.16, .14, .36))
o = srgb(np.clip(o * al[..., None] + bg * (1 - al[..., None]), 0, 1))
save(f'look-{SEASON}', np.concatenate([o, np.ones((HIGH, WIDE, 1))], -1), False, 100, 'PNG')
