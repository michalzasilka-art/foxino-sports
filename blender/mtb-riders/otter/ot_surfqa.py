# ot_surfqa.py - rider-on-bike fit measured on the SKINNED MESH SURFACE, every frame of every clip (Blender 5.2, headless).
#   blender -b --factory-startup -P ot_surfqa.py -- <decoded ride glb> <out.json> <bike_geo.json> [hare_sq.json]
# bike_geo.json comes from ot_bikegeo.py. Without hare_sq.json the file's own pose decides the contact frames (run it on
# hare-ride.glb first: its output carries the flags and hare's per-frame rows); with it, the contact frames are hare's.
# Per frame (integer frames of each action at 30 fps), in the local space of the bike part, so steering, crank and
# pedals are followed:
#  seat  : the saddle is a slab (top / underside height fields). Shorts vertices (skin led by Hips / UpLeg) over the
#          saddle and not under it: d = z - saddle top; past the saddle's outline (rear / sides, within 3 cm) and not
#          below its top there: the distance to the nearest saddle-top point (no jump as the bottom slides off the edge).
#          seat = min d (> 0: air under the shorts; < 0: -d = sink).
#  feet  : the pedal top plane and platform footprint. Shoe vertices (Foot / ToeBase / Toe_End skin) over the footprint
#          and less than 3 cm under the top: d = z - top. sole = min d (> 0 gap, < 0 sink).
#  hands : the grip is a hexagonal tube (axis from its end rings, apothem 14.3 mm, corners 16.5 mm). Hand skin along the
#          grip: depth = how far a vertex is inside the hexagon (max over the hand = the deepest finger / palm point;
#          < 0 = the hand does not touch, -depth = gap). grasp = the centre of the hollow between the palm and the curled
#          fingers, found once in hand space (the fingers are not animated): in the hand's cross-section across the four
#          fingers, the largest circle inside the section's convex hull with no skin point in it, then the least-squares
#          circle through the skin points that bound it (palm and finger pads): its centre's distance to the grip axis, and
#          along the axis from the grip's middle.
#          palmJ = the bone palm point (half way wrist -> middle knuckle) to the axis (the old joint metric).
# Contact frames: palm point < 35 mm from the grip middle, ToeBase < 65 mm from the pedal top centre (the joint rules
# of the first pass), seat = hare's shorts less than 5 mm above the saddle top (or in it).
import bpy, sys, os, json, math
import numpy as np
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'mtb-ready'))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'mtb-ready'))
import rd_pose, rd_qa

a = sys.argv[sys.argv.index('--') + 1:]
glb, out, GEO = a[0], a[1], json.load(open(a[2]))
HARE = json.load(open(a[3])) if len(a) > 3 else None
sc = bpy.context.scene
for o in list(sc.objects): bpy.data.objects.remove(o)
sc.render.fps = 30
bpy.ops.import_scene.gltf(filepath=glb)
rd_pose.set_action(sc, 'stand'); sc.frame_set(0); bpy.context.view_layer.update()
arm = sc.objects['Armature']; body = rd_qa.body_obj(sc)
N = lambda n: sc.objects[n].matrix_world
P = 'mixamorig:'
VG = {g.index: g.name.replace(P, '') for g in body.vertex_groups}
top_bone = np.array([VG[max(v.groups, key=lambda g: g.weight).group] if len(v.groups) else '' for v in body.data.vertices]).astype(str)

S_ = GEO['saddle']
H = np.array([[np.nan if v is None else v for v in r] for r in S_['top']]); Bt = np.array([[np.nan if v is None else v for v in r] for r in S_['bot']])

def saddle_gap(L, G, Ht, Hb, C):
    """per vertex (Blender frame-local L, n x 3): the shorts-to-saddle distance. Over the saddle (a top cell under it) and
    not under its underside: z - top (< 0 = in it). Past the saddle's outline (its rear and sides, up to 3 cm) and no lower
    than 2 mm under the top there: the distance to the nearest top cell (so the measure does not jump as the bottom slides
    off the saddle's edge). inf elsewhere."""
    ix = np.round((L[:, 0] - G['x0']) / G['step']).astype(int); iy = np.round((L[:, 1] - G['y0']) / G['step']).astype(int)
    inb = (ix >= 0) & (ix < G['nx']) & (iy >= 0) & (iy < G['ny'])
    hz = np.full(len(L), np.nan); bz = hz.copy(); hz[inb] = Ht[ix[inb], iy[inb]]; bz[inb] = Hb[ix[inb], iy[inb]]
    d = np.full(len(L), np.inf)
    m = ~np.isnan(hz) & (L[:, 2] > bz - 0.001); d[m] = L[m, 2] - hz[m]
    o = np.nonzero(np.isnan(hz) & (L[:, 0] > C[:, 0].min() - 0.03) & (L[:, 0] < C[:, 0].max() + 0.03) & (L[:, 1] > C[:, 1].min() - 0.03)
                   & (L[:, 1] < C[:, 1].max() + 0.03) & (L[:, 2] > C[:, 2].min() - 0.002))[0]
    if len(o):
        dz_ = L[o, None, 2] - C[None, :, 2]
        q = (L[o, None, 0] - C[None, :, 0]) ** 2 + (L[o, None, 1] - C[None, :, 1]) ** 2 + np.maximum(dz_, 0.0) ** 2
        q = np.where(dz_ > -0.002, q, np.inf); d[o] = np.sqrt(q.min(1))
    return d
def saddle_cells(G, Ht):
    ii, jj = np.nonzero(~np.isnan(Ht))
    return np.stack([G['x0'] + ii * G['step'], G['y0'] + jj * G['step'], Ht[ii, jj]], 1)
SC_ = saddle_cells(S_, H)
PED = {pn: dict(GEO[pn], c=Vector((sum(GEO[pn]['x']) / 2, sum(GEO[pn]['y']) / 2, GEO[pn]['top']))) for pn in ('pedal_L', 'pedal_R')}
GRIP = {}
for sgn, nm in ((-1, 'grip_L'), (1, 'grip_R')):
    gg = GEO[nm]; ci, co = np.array(gg['inner']), np.array(gg['outer'])
    L = float(np.linalg.norm(co - ci)); ax = (co - ci) / L
    GRIP[sgn] = dict(gg, ci=ci, ax=ax, L=L, e1=np.array(gg['e1']), e2=np.array(gg['e2']),
                     nrm=np.array([[math.cos(gg['ang0'] + math.pi / 6 + k * math.pi / 3), math.sin(gg['ang0'] + math.pi / 6 + k * math.pi / 3)] for k in range(6)]))
def grip_local(g, Xl):
    """fork_bars-local points -> (s along the axis from the inner ring, 2D radial vector in (e1, e2))"""
    D = Xl - g['ci']; s = D @ g['ax']; R = D - np.outer(s, g['ax'])
    return s, np.stack([R @ g['e1'], R @ g['e2']], 1)
def hex_depth(g, Q):                      # > 0 inside the hexagonal tube
    return g['apothem'] - (Q @ g['nrm'].T).max(1)

def skinned():
    e = body.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = e.to_mesh()
    X = np.array([(body.matrix_world @ v.co)[:] for v in me.vertices]); e.to_mesh_clear(); return X
def bone_head(n): return arm.matrix_world @ arm.pose.bones[P + n].head
def bone_mat(n): return arm.matrix_world @ arm.pose.bones[P + n].matrix
def to_local(X, node):
    M = N(node).inverted(); return X @ np.array(M.to_3x3()).T + np.array(M.translation[:])

# ---- the grasp hollow in hand space ----
X0 = skinned()
HOLLOW = {}
for side in ('Left', 'Right'):
    Mi = bone_mat(side + 'Hand').inverted()
    idx = np.nonzero(np.char.startswith(top_bone, side + 'Hand'))[0]
    Lh = np.array([(Mi @ Vector(X0[i]))[:] for i in idx])
    hl = lambda n: Mi @ bone_head(side + 'Hand' + n)
    lat = hl('Pinky1') - hl('Index1'); wid = lat.length; lat.normalize()
    fdir = hl('Middle1') - (Mi @ bone_head(side + 'Hand'))
    e1 = (fdir - lat * fdir.dot(lat)).normalized(); e2 = lat.cross(e1)
    mid = (hl('Index1') + hl('Pinky1')) / 2
    lc = (Lh - np.array(mid[:])) @ np.array(lat[:])
    sl = Lh[np.abs(lc) < wid / 2 + 0.002]
    Q = np.stack([(sl - np.array(mid[:])) @ np.array(e1[:]), (sl - np.array(mid[:])) @ np.array(e2[:])], 1)
    # the grasp hollow: (1) the largest circle inside the convex hull of the hand's cross-section (palm + fingers, over the
    # four fingers' width) with no hand vertex in it, (2) a least-squares circle through the hand skin that bounds it (the
    # vertices within its radius + 3 mm): the centre and radius of the hand's grip socket
    from mathutils.geometry import convex_hull_2d
    hull = Q[convex_hull_2d([tuple(q) for q in Q])]
    gu, gw = np.meshgrid(np.arange(Q[:, 0].min(), Q[:, 0].max(), 0.0004), np.arange(Q[:, 1].min(), Q[:, 1].max(), 0.0004), indexing='ij')
    G = np.stack([gu.ravel(), gw.ravel()], 1)
    E0 = hull; E1 = np.roll(hull, -1, axis=0); Ed = E1 - E0
    cr = Ed[None, :, 0] * (G[:, None, 1] - E0[None, :, 1]) - Ed[None, :, 1] * (G[:, None, 0] - E0[None, :, 0])
    ins = (cr >= 0).all(1) | (cr <= 0).all(1)
    tt = np.clip(((G[:, None, :] - E0[None]) * Ed[None]).sum(2) / (Ed ** 2).sum(1)[None], 0, 1)
    dedge = np.linalg.norm(G[:, None, :] - (E0[None] + tt[..., None] * Ed[None]), axis=2).min(1)
    dpts = np.full(len(G), np.inf)
    for k0 in range(0, len(Q), 200):
        dpts = np.minimum(dpts, np.linalg.norm(G[:, None, :] - Q[None, k0:k0 + 200], axis=2).min(1))
    dm = np.where(ins, np.minimum(dedge, dpts), 0.0); k = int(np.argmax(dm))
    best = (float(dm[k]), (float(G[k, 0]), float(G[k, 1])))
    r0, c0 = best
    S = Q[np.sqrt(((Q - c0) ** 2).sum(1)) < r0 + 0.003]
    A_ = np.c_[2 * S[:, 0], 2 * S[:, 1], np.ones(len(S))]; sol = np.linalg.lstsq(A_, (S ** 2).sum(1), rcond=None)[0]
    u, w = sol[0], sol[1]; rfit = math.sqrt(max(sol[2] + u * u + w * w, 0.0))
    best = (rfit, (u, w))
    HOLLOW[side] = {'p': mid + e1 * u + e2 * w, 'r': float(rfit), 'r_empty': float(r0)}
    print('SQ', side, 'empty circle', round(r0, 4), 'fit from', len(S), 'skin points')
    print('SQ', side, 'grasp hollow radius', round(best[0], 4), 'hand-local', [round(x, 4) for x in HOLLOW[side]['p']], 'hand width', round(wid, 4))

SEATV = np.isin(top_bone, ['Hips', 'LeftUpLeg', 'RightUpLeg'])
FI = {s: np.nonzero(np.isin(top_bone, [s + 'Foot', s + 'ToeBase', s + 'Toe_End']))[0] for s in ('Left', 'Right')}
HI = {s: np.nonzero(np.char.startswith(top_bone, s + 'Hand'))[0] for s in ('Left', 'Right')}
res = {'file': glb, 'hollow_r': {s: HOLLOW[s]['r'] for s in HOLLOW}, 'hollow_r_empty': {s: HOLLOW[s]['r_empty'] for s in HOLLOW}, 'clips': {}, 'flags': {}, 'rows': {}}
r4 = lambda v: None if v is None else round(float(v), 5)
for an in [x.name for x in bpy.data.actions]:
    rd_pose.set_action(sc, an); act = bpy.data.actions[an]
    f0, f1 = int(act.frame_range[0]), int(math.ceil(act.frame_range[1]))
    rows = []; fl = []
    for f in range(f0, f1 + 1):
        sc.frame_set(f); bpy.context.view_layer.update()
        X = skinned(); row = {'f': f}
        # seat
        XL = to_local(X, 'frame')
        dS = saddle_gap(XL[SEATV], S_, H, Bt, SC_)
        row['seat'] = r4(dS.min()) if np.isfinite(dS).any() else None
        # feet
        for side in ('Left', 'Right'):
            toe = bone_head(side + 'ToeBase')
            pn = min(PED, key=lambda p: (N(p).inverted() @ toe - PED[p]['c']).length); pd = PED[pn]
            XP = to_local(X[FI[side]], pn)
            m = (XP[:, 0] > pd['x'][0]) & (XP[:, 0] < pd['x'][1]) & (XP[:, 1] > pd['y'][0]) & (XP[:, 1] < pd['y'][1]) & (XP[:, 2] > pd['top'] - 0.03)
            row['foot' + side[0]] = r4((XP[m, 2] - pd['top']).min()) if m.any() else None
            row['toe' + side[0]] = r4((N(pn).inverted() @ toe - pd['c']).length)
        # hands
        for side in ('Left', 'Right'):
            Mb = N('fork_bars').inverted()
            pj = Mb @ ((bone_head(side + 'Hand') + bone_head(side + 'HandMiddle1')) / 2)
            g = GRIP[-1 if pj.x < 0 else 1]
            s, Q = grip_local(g, to_local(X[HI[side]], 'fork_bars'))
            on = (s > -0.002) & (s < g['L'] + 0.002)
            row['depth' + side[0]] = r4(hex_depth(g, Q[on]).max()) if on.any() else None
            if on.any(): row['depthB' + side[0]] = str(top_bone[HI[side]][on][int(np.argmax(hex_depth(g, Q[on])))])
            hc = np.array((Mb @ (bone_mat(side + 'Hand') @ HOLLOW[side]['p']))[:])
            sh, Qh = grip_local(g, hc[None]); row['grasp' + side[0]] = r4(np.linalg.norm(Qh[0])); row['graspAx' + side[0]] = r4(abs(sh[0] - g['L'] / 2))
            sj, Qj = grip_local(g, np.array(pj[:])[None]); row['palmJ' + side[0]] = r4(np.linalg.norm(Qj[0]))
            row['palmC' + side[0]] = r4(math.hypot(np.linalg.norm(Qj[0]), sj[0] - g['L'] / 2))
        rows.append(row)
        fl.append({'handL': row['palmCL'] < 0.035, 'handR': row['palmCR'] < 0.035, 'footL': row['toeL'] < 0.065, 'footR': row['toeR'] < 0.065,
                   'seat': row['seat'] is not None and row['seat'] < 0.005})
    res['flags'][an] = fl; res['rows'][an] = rows
    flags = HARE['flags'][an] if HARE else fl
    def worst(key, fk, fn, allf=False):
        vals = [r[key] for r, fg in zip(rows, flags) if (allf or fg[fk]) and r.get(key) is not None]
        return round(fn(vals) * 1000, 1) if vals else None
    neg = lambda v: None if v is None else -v
    c = {'frames': len(rows), 'seat_frames': sum(1 for x in flags if x['seat'])}
    c['seat_gap_max'] = worst('seat', 'seat', max); c['seat_sink_max'] = neg(worst('seat', 'seat', min))
    for s in 'LR':
        c['foot%s_frames' % s] = sum(1 for x in flags if x['foot' + s])
        c['foot%s_gap_max' % s] = worst('foot' + s, 'foot' + s, max); c['foot%s_sink_max' % s] = neg(worst('foot' + s, 'foot' + s, min))
        c['foot%s_sink_any' % s] = neg(worst('foot' + s, 'foot' + s, min, True))
        c['hand%s_frames' % s] = sum(1 for x in flags if x['hand' + s])
        c['hand%s_depth_max' % s] = worst('depth' + s, 'hand' + s, max); c['hand%s_depth_min' % s] = worst('depth' + s, 'hand' + s, min)
        c['hand%s_grasp_axis_max' % s] = worst('grasp' + s, 'hand' + s, max); c['hand%s_grasp_along_max' % s] = worst('graspAx' + s, 'hand' + s, max)
        c['hand%s_palmjoint_axis_max' % s] = worst('palmJ' + s, 'hand' + s, max)
    res['clips'][an] = c
    print('SQ', an, json.dumps(c))
json.dump(res, open(out, 'w'))
print('SQ_DONE')
