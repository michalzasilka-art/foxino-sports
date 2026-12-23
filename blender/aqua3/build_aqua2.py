# build_aqua2.py - Aqua Islands with the longer river (jet ski, toy lanes). Blender B, 22 Dec 2026.
#   blender -b --factory-startup --threads 4 -P build_aqua2.py -- --in aqua-map-1.glb --out aqua-map.glb [--report r.json]
# In: the slim copy of Michal's map (17 nodes, his names, x east / z south). Out: the same nodes and names; everything east of the two cut
# lines moved 50 m along heading -4 deg, 50 m of straight river built into each gap in his own generator's way (same cross-section at the
# joints, his palettes), his own palms / bushes / flowers / buoys / rocks copied onto the new banks, a pier and a sandbar in a small cove;
# and the three tracks of each ramp in the lane colours with a big triangle / circle / square (left / middle / right as the rider sees them).
import bpy, bmesh, sys, os, json, math, random
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from aqlib import parts, zf_face_push
from course import Course, TH, ADD, LIPS, RUN
argv = sys.argv[sys.argv.index('--') + 1:]
def arg(k, d=None): return argv[argv.index(k) + 1] if k in argv else d
K = Course(); D = Vector((math.cos(TH), -math.sin(TH), 0)); N = Vector((-D.y, D.x, 0)); UP = Vector((0, 0, 1))     # D: along the cut river (east), N: north of it
SH = D * ADD
CUT = {}
for nm, u in (('East Palms', K.cuts[0]), ('Sunset Bay', K.cuts[1])): x, z = K.route(u); CUT[nm] = Vector((x, -z, 0))
def rgb(h): return tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))
def mix(a, b, t): a = rgb(a) if isinstance(a, str) else a; b = rgb(b) if isinstance(b, str) else b; return tuple(x + (y - x) * t for x, y in zip(a, b))
def sm(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
STONE = ['#907582', '#947384', '#ac8c88', '#8a7589', '#755f7e', '#b28e82']
LANE = {'left': '#E84FB5', 'mid': '#FFC928', 'right': '#2F6BFF'}
PLAN = json.load(open(os.path.join(HERE, 'dressing.json')))

bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=arg('--in'))
OB = {o.name: o for o in bpy.data.objects if o.type == 'MESH'}
before = {k: len(o.data.polygons) for k, o in OB.items()}; REP = {}
def load(nm):
    bm = bmesh.new(); bm.from_mesh(OB[nm].data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); return bm, bm.loops.layers.color.get('Color')
def save(bm, nm):
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    me = OB[nm].data; bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = False
    if 'custom_normal' in me.attributes: me.attributes.remove(me.attributes['custom_normal'])
def tri(bm, col, a, b, c, colour, out=UP):
    """a triangle facing `out`; colour = one, or a list of three (per corner)"""
    if a is b or b is c or a is c: return None
    n = (b.co - a.co).cross(c.co - a.co)
    if n.length < 2e-6: return None
    cs = list(colour) if isinstance(colour, list) else [colour] * 3
    if n.dot(out) < 0: b, c = c, b; cs[1], cs[2] = cs[2], cs[1]
    try: f = bm.faces.new((a, b, c))
    except ValueError: return None
    for l, k in zip(f.loops, cs): l[col] = (*(rgb(k) if isinstance(k, str) else k), 1)
    return f
def zipper(P, Q, sp, sq, emit):
    """triangles between two vertex lines P and Q with rising parameters sp, sq; emit(a, b, c, mean parameter)"""
    i = j = 0
    while i < len(P) - 1 or j < len(Q) - 1:
        if j == len(Q) - 1 or (i < len(P) - 1 and sp[i + 1] <= sq[j + 1]): emit(P[i], P[i + 1], Q[j], (sp[i] + sp[i + 1]) / 2); i += 1
        else: emit(P[i], Q[j + 1], Q[j], (sq[j] + sq[j + 1]) / 2); j += 1

# ------------------------------------------------------------------ his props, picked out whole (before anything moves)
def ctr(p): return (p['lo'] + p['hi']) / 2
def kind(p): return p['n'], len(p['verts'])
TRUNK = [rgb('#c37a3c'), rgb('#ac6238')]
def is_trunk(p, col): c = p['faces'][0].loops[0][col]; return p['hi'].z - p['lo'].z > .5 and any(sum(abs(c[k] - t[k]) for k in range(3)) < .02 for t in TRUNK)
def groups(ps, col):
    """which parts belong together: palms (trunk, crown, mound, the bush at its foot), then whatever stands close together"""
    st = []
    for p in sorted([p for p in ps if is_trunk(p, col)], key=lambda p: p['lo'].z):
        for s in st:
            if abs(s[-1]['hi'].z - p['lo'].z) < .4 and (ctr(s[-1]) - ctr(p)).xy.length < .9: s.append(p); break
        else: st.append([p])
    G = [{'kind': 'palm', 'parts': list(s), 'at': ctr(s[0]).xy.to_3d(), 'top': ctr(s[-1])} for s in st if len(s) >= 2]; done = {id(p) for g in G for p in g['parts']}; rest = []
    for p in ps:
        if id(p) in done: continue
        c = ctr(p); hi = p['lo'].z > 2.4; dist = lambda g: ((g['top'] if hi else g['at']).xy - c.xy).length; g = min(G, key=dist, default=None)
        if g and dist(g) < (5.6 if hi else 1.7): g['parts'].append(p)
        else: rest.append(p)
    par = list(range(len(rest)))      # the rest: parts whose middles are near each other
    def fd(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    for i in range(len(rest)):
        for j in range(i):
            if (ctr(rest[i]) - ctr(rest[j])).length < 1.05: par[fd(i)] = fd(j)
    B = {}
    for i, p in enumerate(rest): B.setdefault(fd(i), []).append(p)
    for q in B.values():
        ks = {kind(p) for p in q}; k = 'buoy' if (52, 30) in ks else 'rock' if ks == {(20, 12)} else 'plants'
        c = ctr(next(p for p in q if kind(p) == (52, 30))) if k == 'buoy' else sum((ctr(p) for p in q), Vector()) / len(q); G.append({'kind': k, 'parts': q, 'at': c.xy.to_3d()})
    return G
def grouped(bm, col):
    ps = parts(bm); big = max(ps, key=lambda p: p['n']); return big, groups([p for p in ps if p is not big], col)
class Prop:
    """a copy of one of his groups, kept as plain data round its own foot"""
    def __init__(self, g, col, z0, src):
        self.kind, self.at, self.src, self.tris = g['kind'], g['at'].copy(), src, []; o = Vector((g['at'].x, g['at'].y, z0))
        for p in g['parts']:
            ix = {v: i for i, v in enumerate(p['verts'])}; self.tris.append(([v.co - o for v in p['verts']], [([ix[l.vert] for l in f.loops], [tuple(l[col])[:3] for l in f.loops]) for f in p['faces']]))
        self.n = sum(len(t[1]) for t in self.tris); cs = [c[0] for t in self.tris for _, c in t[1]]
        near = lambda h: any(sum(abs(c[k] - rgb(h)[k]) for k in range(3)) < .05 for c in cs); self.hue = 'violet' if near('#8830dd') else 'orange' if near('#ff7411') else ''
    def put(self, bm, col, at, yaw=0.0, k=1.0, squash=1.0):
        M = Matrix.Translation(at) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Diagonal((k, k, k * squash, 1))
        for co, fs in self.tris:
            vs = [bm.verts.new(M @ c) for c in co]
            for ix, cs in fs:
                f = bm.faces.new([vs[i] for i in ix])
                for l, c in zip(f.loops, cs): l[col] = (*c, 1)
        return self.n
LIB = {'palm': [], 'plants': [], 'rock': [], 'buoy': []}
for nm in ('East Palms', 'Sunset Bay', 'Coral Key', 'Shell Cove'):
    bm, col = load(nm); big, G = grouped(bm, col); gz = [(v.co.xy, v.co.z) for v in big['verts'] if .9 < v.co.z < 1.6]
    for g in G: LIB[g['kind']].append(Prop(g, col, 0.0 if g['kind'] in ('buoy', 'rock') else min(gz, key=lambda q: (q[0] - g['at'].xy).length)[1] - .08, nm))
    bm.free()
for k, v in LIB.items(): print('LIB', k, len(v), 'tris', sorted(p.n for p in v))
print('BUOYS', [(b.src, b.hue, b.n) for b in LIB['buoy']])

# ------------------------------------------------------------------ the new straight: one shape for the ground and the water
class Straight:
    ROW = 2.5
    def __init__(self, nm, P, seed):
        pl = PLAN[nm]; self.nm, self.P, self.R, self.cove, self.grass = nm, P, random.Random(seed), pl['cove'], {1: pl['grass'][0], -1: pl['grass'][1]}
        self.n = round(ADD / self.ROW); self.edge = {}      # edge: (side, row) -> (q, z) of the water's edge, shared by water and beach
    def w(self, t, q, z): return self.P + D * t + N * q + UP * z
    def env(self, t): return sm(min(t, ADD - t) / 9)
    def coves(self, side, t): s, t0, half, deep = self.cove; return deep * sm((1 - abs(t - t0) / half) * 1.35) if side == s else 0.0

def cut_and_move(bm, faces, P):
    """cut this connected surface along the plane through P; the far side gets its own verts, SH further. Returns the cut's edges and {vert: its far copy}"""
    cl = bm.loops.layers.color.get('Color')
    geom = list({v for f in faces for v in f.verts}) + list({e for f in faces for e in f.edges}) + list(faces)
    fset = set(faces); r = bmesh.ops.bisect_plane(bm, geom=geom, dist=2e-4, plane_co=P, plane_no=D)
    st = [f for g in r['geom_cut'] if isinstance(g, bmesh.types.BMVert) for f in g.link_faces]; comp = set(st)
    while st:
        f = st.pop()
        for e in f.edges:
            for h in e.link_faces:
                if h not in comp: comp.add(h); st.append(h)
    east = [f for f in comp if (f.calc_center_median() - P).dot(D) > 0]; west = [f for f in comp if (f.calc_center_median() - P).dot(D) <= 0]; vm = {}
    chain = [(e.verts[0], e.verts[1]) for e in {e for f in west for e in f.edges} if all(abs((v.co - P).dot(D)) < 3e-4 for v in e.verts)]
    for f in east:
        for v in f.verts:
            if v not in vm: vm[v] = bm.verts.new(v.co + SH)
        g = bm.faces.new([vm[v] for v in f.verts])
        for a, b in zip(g.loops, f.loops): a[cl] = tuple(b[cl])
    bmesh.ops.delete(bm, geom=east, context='FACES')
    return chain, vm
def walk(edges):
    adj = {}
    for a, b in edges: adj.setdefault(a, []).append(b); adj.setdefault(b, []).append(a)
    return adj
def rdp(pts, eps):
    if len(pts) < 3: return pts
    a, b = pts[0], pts[-1]; dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy) or 1; i, dm = 0, 0
    for k in range(1, len(pts) - 1):
        dd = abs(dy * (pts[k][0] - a[0]) - dx * (pts[k][1] - a[1])) / L
        if dd > dm: i, dm = k, dd
    return rdp(pts[:i + 1], eps)[:-1] + rdp(pts[i:], eps) if dm > eps else [a, b]

def build_straight(nm, P, seed):
    S = Straight(nm, P, seed); R = S.R; n = S.n; bm, col = load(nm); big, G = grouped(bm, col)
    # his props go to the side they stand on, whole groups
    moved = {'east': 0, 'west': 0, 'across': []}; ev, wv = set(), set()
    for g in G:
        al = [(v.co - P).dot(D) for p in g['parts'] for v in p['verts']]; a = (g['at'] - P).dot(D)
        if min(al) < 0 < max(al): moved['across'].append((g['kind'], round(min(al), 1), round(max(al), 1), 'east' if a > 0 else 'west'))
        moved['east' if a > 0 else 'west'] += 1
        (ev if a > 0 else wv).update(v for p in g['parts'] for v in p['verts'])
    assert not ev & wv, 'a vertex shared across the cut'
    for v in ev: v.co += SH      # (each vertex once: some props touch in a vertex)
    chain, vm = cut_and_move(bm, big['faces'], P); adj = walk(chain); q = lambda v: (v.co - P).dot(N)
    ends = [v for v in adj if len(adj[v]) == 1]; rim = [v for v in adj if len(adj[v]) == 3]
    assert len(ends) == 2 and len(rim) == 2, ('cut chain', len(ends), len(rim), len(adj))
    def follow(a, b, stop):
        out = [a, b]
        while out[-1] not in stop: nx = [x for x in adj[out[-1]] if x is not out[-2]]; assert len(nx) == 1; out.append(nx[0])
        return out
    bank = {1 if q(e) > 0 else -1: follow(e, adj[e][0], rim) for e in ends}; rr = {1 if q(v) > 0 else -1: v for v in rim}
    rock = min((follow(rr[1], b, [rr[-1]]) for b in adj[rr[1]] if b is not bank[1][-2]), key=lambda c: min(v.co.z for v in c))      # north rim, down round the keel, south rim
    # key profile of a bank: his eight rows, at heights 0, .145, .46, .77, 1.08, top, .75, -.45
    KEY, PAR = {}, {}
    for s, c in bank.items():
        z = [v.co.z for v in c]; m = max(range(len(c)), key=lambda i: z[i]); kz = [z[0], .145, .46, .77, 1.08, z[m]]; dz = [z[m], .75, z[-1]]; par = []
        for i in range(len(c)):
            if i <= m: k = next((k for k in range(5) if z[i] <= kz[k + 1] + 1e-6), 4); f = (z[i] - kz[k]) / max(1e-6, kz[k + 1] - kz[k])
            else: k = 5 if z[i] >= .75 - 1e-6 else 6; f = (dz[k - 5] - z[i]) / (dz[k - 5] - dz[k - 4])
            par.append(max(par[-1] if par else 0.0, k + max(0.0, min(1.0, f))))
        def at(k):
            for i in range(1, len(par)):
                if par[i] >= k - 1e-9: f = max(0.0, (k - par[i - 1]) / max(1e-9, par[i] - par[i - 1])); a, b = c[i - 1], c[i]; return abs(q(a)) + (abs(q(b)) - abs(q(a))) * f, a.co.z + (b.co.z - a.co.z) * f
            return abs(q(c[-1])), c[-1].co.z
        KEY[s] = [at(k) for k in range(8)]; PAR[s] = par
    REP[nm] = {'props': moved, 'water_half_at_the_cut': {s: round(KEY[s][0][0], 3) for s in KEY}, 'key': {s: [(round(a, 2), round(b, 2)) for a, b in KEY[s]] for s in KEY}}
    rp = [(q(v), v.co.z) for v in rock]; mid = min(range(len(rp)), key=lambda i: rp[i][1]); rk = rdp(rp[:mid + 1], .3)[:-1] + rdp(rp[mid:], .3); cum = [0.0]
    for a, b in zip(rp, rp[1:]): cum.append(cum[-1] + math.dist(a, b))
    rkp = [cum[min(range(len(rp)), key=lambda i: math.dist(rp[i], k))] for k in rk]
    # ---- rows of the banks: the cut's own profile, its widths swaying a little (none at the joints), the water never narrower than the cut
    ph = [R.uniform(0, 6.28) for _ in range(8)]; BR = {s: [None] * (n + 1) for s in (1, -1)}; prof = {s: [None] * (n + 1) for s in (1, -1)}
    for j in range(1, n):
        t = j * S.ROW; e = S.env(t)
        for s in (1, -1):
            k0 = KEY[s]; cv = S.coves(s, t); w0 = k0[0][0] + e * (.18 + .18 * math.sin(t * .42 + ph[0] + s) + R.uniform(0, .16)) + cv
            sand = e * (.45 + .4 * math.sin(t * .31 + ph[1] + 2 * s) + R.uniform(-.12, .12)); g = e * (S.grass[s] * (.62 + .38 * math.sin(t * .23 + ph[2] + s)) + R.uniform(-.3, .3)) - cv * .35
            of = [k0[k][0] - k0[0][0] + (0, e * R.uniform(-.03, .12), sand * .5, sand, sand, sand + g, sand + g, sand + g)[k] for k in range(8)]
            z = [k0[0][1] * (1 - e) + e * R.uniform(-.05, .05)] + [k0[k][1] for k in (1, 2, 3, 4)] + [k0[5][1] + e * R.uniform(-.16, .1), k0[6][1], k0[7][1]]
            prof[s][j] = [(s * (w0 + of[k]), z[k]) for k in range(8)]; S.edge[s, j] = prof[s][j][0]
            BR[s][j] = [bm.verts.new(S.w(t, *prof[s][j][k])) if (k <= 2 or j % 2) else None for k in range(8)]      # beach every 2.5 m, the rest every 5 m
    C7 = ['#fff2b5', '#ffdb83', '#ffca68', '#8bcf21', '#8bdb2d', '#56b42a', '#a57652']
    def bcol(k): k = max(0, min(6, int(k))); return mix(C7[k], '#4cbb33' if k > 2 else '#ffef9f', R.random() * .34)
    for s in (1, -1):
        out = UP + N * s * .6
        for far, j in ((False, 1), (True, n - 1)):      # from the cut to the first full row
            c = [vm[v] for v in bank[s]] if far else bank[s]; quad = {}
            zipper(c, BR[s][j], PAR[s], list(range(8)), lambda a, b, d, p: tri(bm, col, a, b, d, quad.setdefault(int(p), bcol(p)), out))
        for k in range(7):
            sa, sb = (1 if kk <= 2 else 2 for kk in (k, k + 1)); A = list(range(1, n, sa)); B = list(range(1, n, sb)); quad = {}
            zipper([BR[s][j][k] for j in A], [BR[s][j][k + 1] for j in B], A, B, lambda a, b, d, p: tri(bm, col, a, b, d, quad.setdefault(int((p - 1) // sb), bcol(k)), out if k < 6 else N * s))
    # ---- the hanging rock, rows every 5 m
    RING = [['#e7aa62', '#d89859', '#f5bd71', '#df9954'], ['#b9805b', '#cc9266', '#c08562'], STONE, ['#695978', '#6a627d', '#795e79', '#716587']]
    def rcol(z): return RING[0 if z > -2.9 else 1 if z > -5.7 else 2 if z > -8.8 else 3]
    def rtri(a, b, c, base):
        zs = [v.co.z for v in (a, b, c)]; m = (a.co + b.co + c.co) / 3; ax = S.P + D * (m - S.P).dot(D) + UP * -2.5
        tri(bm, col, a, b, c, [mix(base, '#6b5270', .29 * (max(zs) - v) / max(.5, max(zs) - min(zs))) for v in zs], m - ax)
    rows = {}; wN, wS = KEY[1][7][0], KEY[-1][7][0]
    for j in range(1, n, 2):
        t = j * S.ROW; e = S.env(t); deep = 1 + e * (.16 * math.sin(t * .33 + ph[3]) + R.uniform(-.1, .22)); row = [BR[1][j][7]]; kn, ks = prof[1][j][7][0] / wN, -prof[-1][j][7][0] / wS
        for qq, zz in rk[1:-1]:
            f = max(0, min(1, (qq + wS) / (wN + wS))); w = ks + (kn - ks) * f
            row.append(bm.verts.new(S.w(t + e * R.uniform(-.7, .7), qq * w + e * R.uniform(-.55, .55), zz * (deep if zz < -4 else 1) + e * R.uniform(-.45, .45))))
        rows[j] = row + [BR[-1][j][7]]
    for far, j in ((False, 1), (True, n - 1)):
        c = [vm[v] for v in rock] if far else rock; pal = {}
        zipper(c, rows[j], cum, rkp, lambda a, b, d, p: rtri(a, b, d, pal.setdefault(round(p / 2.5), R.choice(rcol((a.co.z + b.co.z + d.co.z) / 3)))))
    js = sorted(rows)
    for a, b in zip(js, js[1:]):
        for i in range(len(rk) - 1): v = (rows[a][i], rows[b][i], rows[b][i + 1], rows[a][i + 1]); base = R.choice(rcol(sum(x.co.z for x in v) / 4)); rtri(v[0], v[1], v[2], base); rtri(v[0], v[2], v[3], base)
    S.prof = prof; dress(S, bm, col)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3]); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    return S, bm

# ------------------------------------------------------------------ a little life on the new banks
def top_at(S, s, t, f=.5):
    """a place on the grass, his 8 cm in: f = 0 at the inner grass edge, 1 at the rim"""
    j = max(1, min(S.n - 1, t / S.ROW)); a = min(S.n - 1, int((j - 1) // 2) * 2 + 1); b = min(S.n - 1, a + 2); u = 0 if a == b else (j - a) / (b - a)
    p = [[x + (y - x) * u for x, y in zip(S.prof[s][a][k], S.prof[s][b][k])] for k in (4, 5)]
    return S.w(t, p[0][0] + (p[1][0] - p[0][0]) * f, p[0][1] + (p[1][1] - p[0][1]) * f - .08)
def box(bm, col, o, size, colour, bottom=False):
    v = [bm.verts.new(o + sum(((1 if i >> k & 1 else -1) * ax * size[k] / 2 for k, ax in enumerate((D, N, UP))), Vector())) for i in range(8)]
    for f in [(4, 5, 7, 6), (1, 3, 7, 5), (0, 4, 6, 2), (0, 1, 5, 4), (2, 6, 7, 3)] + ([(0, 2, 3, 1)] if bottom else []):
        c = sum((v[i].co for i in f), Vector()) / 4
        for t in ((f[0], f[1], f[2]), (f[0], f[2], f[3])): tri(bm, col, *(v[i] for i in t), colour, c - o)
def post(bm, col, a, h, r, colour, cap, n=5):
    ring = lambda z, k: [bm.verts.new(a + Vector((math.cos(6.2832 * i / n) * r * k, math.sin(6.2832 * i / n) * r * k, z))) for i in range(n)]
    A, B = ring(0, 1), ring(h, .9); c = bm.verts.new(a + UP * (h + r * .4))
    for i in range(n):
        k = (i + 1) % n; o = (A[i].co + A[k].co) / 2 - a; tri(bm, col, A[i], A[k], B[k], colour, o); tri(bm, col, A[i], B[k], B[i], colour, o); tri(bm, col, B[i], B[k], c, cap)
def pier(S, bm, col, s, t, q_in, q_out):
    """a small wooden jetty from the beach (q_out from the middle) to q_in over the water; planks in his palm-trunk browns"""
    PL = ['#c37a3c', '#ac6238']; m = max(3, round((q_out - q_in) / .62)); L = (q_out - q_in) / m; z = .62
    for sg in (-1, 1): box(bm, col, S.w(t + sg * .62, s * (q_in + q_out) / 2, z - .12), (.16, q_out - q_in - .1, .16), '#8a4b2c', True)
    for i in range(m): box(bm, col, S.w(t + S.R.uniform(-.06, .06), s * (q_in + L * (i + .5)), z), (1.9, L - .07, .1), PL[i % 2])
    for f in (.1, .6):
        for sg in (-1, 1): post(bm, col, S.w(t + sg * 1.0, s * (q_in + (q_out - q_in) * f), -.35), 1.75 if f < .5 else 1.45, .13, '#8a4b2c', '#ffc056')
def sandbar(S, bm, col, s, t, q, hl, wide):
    """a low sand islet in the cove, in the colours of his landing lanes' sandbars: foam, sand, a little grass on top"""
    m = 10; R = S.R; wob = [R.uniform(.86, 1.12) for _ in range(m)]; ring = lambda k, z: [bm.verts.new(S.w(t + hl * k * wob[i] * math.cos(6.2832 * i / m), s * q + wide * k * wob[i] * math.sin(6.2832 * i / m), z)) for i in range(m)]
    A, B, C_ = ring(1.0, -.04), ring(.84, .13), ring(.45, .42); top = bm.verts.new(S.w(t, s * q, .52))
    for i in range(m):
        k = (i + 1) % m; f, sa, g = mix('#bcfffa', '#ffffff', R.random() * .3), mix('#ffde82', '#ffef9f', R.random() * .5), mix('#98dc2f', '#4cbb33', R.random() * .3)
        tri(bm, col, A[i], A[k], B[k], f); tri(bm, col, A[i], B[k], B[i], f); tri(bm, col, B[i], B[k], C_[k], sa); tri(bm, col, B[i], C_[k], C_[i], sa); tri(bm, col, C_[i], C_[k], top, g)
def dress(S, bm, col):
    R = S.R; was = len(bm.faces); PL = PLAN[S.nm]; half = lambda s, t: abs(S.prof[s][max(1, min(S.n - 1, round(t / S.ROW)))][0][0])
    palms = sorted([p for p in LIB['palm'] if p.src in ('East Palms', 'Sunset Bay', 'Coral Key')], key=lambda p: p.n)
    plants = [p for p in LIB['plants'] if 20 <= p.n <= 60]; small = [p for p in LIB['plants'] if 6 <= p.n < 20]
    for s, t, f, k, which in PL['palms']: palms[which].put(bm, col, top_at(S, s, t, f), yaw=R.uniform(0, 6.28), k=k)
    for s, t, f, k in PL['plants']: R.choice(plants).put(bm, col, top_at(S, s, t, f), yaw=R.uniform(0, 6.28), k=k)
    for s, t, f, k in PL['small']: R.choice(small).put(bm, col, top_at(S, s, t, f), yaw=R.uniform(0, 6.28), k=k)
    for s, t, qo, z, k in PL['rocks']: R.choice(LIB['rock']).put(bm, col, S.w(t, s * (half(s, t) + qo), z - .75 * k), yaw=R.uniform(0, 6.28), k=k, squash=.85)
    for s, t, hue in PL['buoys']: next(x for x in LIB['buoy'] if x.hue == hue).put(bm, col, S.w(t, s * 5.65, 0), yaw=R.uniform(0, 6.28))
    s, t = PL.get('pier', (0, 0)); near = [max(1, min(S.n - 1, round(t / S.ROW) + d)) for d in (-1, 0, 1)]
    if s: pier(S, bm, col, s, t, min(abs(S.prof[s][j][0][0]) for j in near) - PL['pier_out'], max(abs(S.prof[s][j][3][0]) for j in near) + .1)
    s, t, off, hl, wide = PL['bar']; w = half(s, t); sandbar(S, bm, col, s, t, w - off, hl, wide); min(LIB['plants'], key=lambda p: abs(p.n - 24)).put(bm, col, S.w(t + .3, s * (w - off), .38), yaw=1.0, k=.8)
    REP[S.nm]['dress_tris'] = len(bm.faces) - was

SS = {}
for nm, seed in (('East Palms', 41), ('Sunset Bay', 87)): S, bm = build_straight(nm, CUT[nm], seed); SS[nm] = S; save(bm, nm)

# ------------------------------------------------------------------ the water
bm, col = load('Lagoon water'); U = [-1, -.907, -.81, -.42, -.19, .19, .42, .81, .907, 1]
def wcol(u, R):
    e = abs(u)
    if e > .999: return rgb(R.choice(['#e4fffc', '#86faf2', '#d3ffef']))
    if e > .9: return mix('#39edd3', '#c3fff4', max(0, min(1, (e - .92) * 11 + .3 * R.random())))
    return mix('#0a9ed7', '#01e9d1', min(1, e ** 1.45 * .93 + .14 * R.random()))
for v in {v for p in parts(bm) if p['lo'].x > 30 for v in p['verts']}: v.co += SH      # (the far island's water moves as a whole)
for nm, S in SS.items():
    P, R = S.P, S.R; q = lambda v: (v.co - P).dot(N)
    w = next(p for p in parts(bm) if p['lo'].x < P.x < p['hi'].x and p['hi'].x - p['lo'].x < 70 and (p['lo'].y > 0) == (P.y > 0))
    chain, vm = cut_and_move(bm, w['faces'], P); c = sorted(walk(chain), key=q); wn, ws = abs(q(c[-1])), abs(q(c[0])); par = [q(v) / (wn if q(v) > 0 else ws) for v in c]; vc, ec = {}, {}
    for line in (c, [vm[v] for v in c]):      # the colours already at the cut (his water has steps between its bands), so the joint does not show: they fade into the new water over the first row
        for a, b in zip(line, line[1:]):
            f = next(f for f in a.link_faces if b in f.verts); k = {l.vert: tuple(l[col])[:3] for l in f.loops}; ec[frozenset((a, b))] = {a: k[a], b: k[b]}
        for v in line: cs = [e[v] for e in ec.values() if v in e]; vc[v] = tuple(sum(x) / len(cs) for x in zip(*cs))
    rows = []
    for j in range(1, S.n):
        row = []
        for u in U: e = abs(u); jit = 1 - e; qq, z = S.edge[1 if u > 0 else -1, j]; v = bm.verts.new(S.w(j * S.ROW + R.uniform(-.37, .37) * jit, qq * e + R.uniform(-.28, .28) * jit, z if e == 1 else R.uniform(-.064, .064))); vc[v] = wcol(u, R); row.append(v)
        rows.append(row)
    lines = [(c, par)] + [(r, U) for r in rows] + [([vm[v] for v in c], par)]
    for (A, pa), (B, pb) in zip(lines, lines[1:]): zipper(A, B, pa, pb, lambda a, b, d, p: tri(bm, col, a, b, d, [next((e[v] for k, e in ec.items() if v in k and k <= {a, b, d}), vc[v]) for v in (a, b, d)]))
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3]); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); save(bm, 'Lagoon water')

# ------------------------------------------------------------------ everything else: whole pieces to their side
for nm in OB:
    if nm in SS or nm == 'Lagoon water': continue
    bm, col = load(nm); far = set()
    for vs in ([p['verts'] for p in parts(bm)] if nm == 'Waterfalls' else [list(bm.verts)]):
        c = sum((v.co for v in vs), Vector()) / len(vs)
        if (c - CUT['East Palms' if c.y > 0 else 'Sunset Bay']).dot(D) > 0: far.update(vs)
    for v in far: v.co += SH
    REP.setdefault('moved', {})[nm] = '%d of %d verts' % (len(far), len(bm.verts)); save(bm, nm)

# ------------------------------------------------------------------ the ramps' three tracks
def ramp_tracks(nm, i):
    bm, col = load(nm); x, z = K.route2(K.new(K.lift(i))); a = K.angle(K.lift(i)); F = Vector((math.cos(a), -math.sin(a), 0)); L = Vector((-F.y, F.x, 0)); O = Vector((x, -z, 0)) - F * RUN[i]      # F: up the ramp, L: the rider's left
    h = lambda s: LIPS[i] * max(0, min(1, s / RUN[i])) ** 2; W = lambda s, q, up: O + F * s + L * q + UP * (h(s) + up); HALF, TOP = 2.7, .25; ps = parts(bm); big = max(ps, key=lambda p: p['n'])
    kill = [f for p in ps if kind(p) == (4, 6) for f in p['faces']]; chev = len(kill)       # his nine chevrons: the big shapes take their place, at their height
    for f in big['faces']:      # the deck under the new boards is never seen
        qs = [(v.co - O).dot(L) for v in f.verts]; ups = [v.co.z - h((v.co - O).dot(F)) for v in f.verts]
        if min(ups) > -.05 and f.normal.z > .3 and any(min(qs) > c - HALF + .02 and max(qs) < c + HALF - .02 for c in (-6.15, 0, 6.15)): kill.append(f)
    hid = len(kill) - chev; bmesh.ops.delete(bm, geom=kill, context='FACES')
    s0, s1, start, step, r = .31 * RUN[i], .965 * RUN[i], .12, RUN[i] / 12, .30; rowS = [step * k for k in range(1, 13)]; made = 0
    for side, c in (('left', 6.15), ('mid', 0.0), ('right', -6.15)):
        base = LANE[side]; rim = {'left': '#8d1a68', 'mid': '#a35400', 'right': '#0f2f9e'}[side]; rs = r * 1.5; Lq = s1 - s0
        if side == 'left':      # triangle, pointing up the ramp
            hw = 2.15; ap = r * math.hypot(hw, Lq) / hw; outl = lambda s: hw * (s1 - s) / Lq if s0 <= s <= s1 else None; inn = lambda s: hw * (s1 - ap - s) / Lq if s0 + rs <= s <= s1 - ap else None; ex = [s0, s0 + rs, s1 - ap, s1]
        elif side == 'mid':     # circle, longer along the ramp so it reads round from the water
            m, A, B = (s0 + s1) / 2, 1.75, Lq / 2; outl = lambda s: A * math.sqrt(max(0, 1 - ((s - m) / B) ** 2)) if abs(s - m) <= B else None; inn = lambda s: (A - r) * math.sqrt(max(0, 1 - ((s - m) / (B - rs)) ** 2)) if abs(s - m) <= B - rs else None
            ex = [m + g * B * f for g in (-1, 1) for f in (1, .975, .9)] + [m + g * (B - rs) * f for g in (-1, 1) for f in (1, .965)]
        else:                   # square
            hw = 1.62; outl = lambda s: hw if s0 <= s <= s1 else None; inn = lambda s: hw - r if s0 + rs <= s <= s1 - rs else None; ex = [s0, s0 + rs, s1 - rs, s1]
        ls = []
        for s in sorted([start] + rowS + ex):
            if not ls or s - ls[-1] > 1e-4: ls.append(s)
        up = lambda s: .10 + (TOP - .10) * min(1, (s - start) / (step - start)); VS, FT = {}, {}
        def vert(store, s, qx, hgt):
            k = (round(s, 4), round(qx, 4))
            if k not in store: store[k] = bm.verts.new(W(s, c + qx, hgt))
            return store[k]
        V = lambda s, qx: vert(VS, s, qx, up(s)); low = lambda s, qx: vert(FT, s, qx, -.02)
        def bounds(s, d): o_, i_ = outl(s + d * 1e-7), inn(s + d * 1e-7); return tuple(None if v is None else 0.0 if v < 2e-3 else round(v, 4) for v in (o_, i_))      # the outlines at s, looking into the strip on side d
        on = {s: sorted({-HALF, HALF} | {g * v for d in (-1, 1) for v in bounds(s, d) if v is not None for g in (-1, 1)}) for s in ls}
        for k in on: on[k] = [x for j, x in enumerate(on[k]) if j == 0 or x - on[k][j - 1] > 1e-6]
        for a0, a1 in zip(ls, ls[1:]):
            m_ = (a0 + a1) / 2; lane = mix(base, '#ffffff', .16) if int(m_ / step) % 2 else rgb(base); (o0, i0), (o1, i1) = bounds(a0, 1), bounds(a1, -1)
            if outl(m_) is None: reg = [(-HALF, HALF, -HALF, HALF, lane)]
            else:
                o0, o1 = o0 or 0.0, o1 or 0.0; reg = [(-HALF, -o0, -HALF, -o1, lane), (o0, HALF, o1, HALF, lane)]
                if inn(m_) is not None: i0, i1 = i0 or 0.0, i1 or 0.0; reg += [(-o0, -i0, -o1, -i1, rim), (i0, o0, i1, o1, rim), (-i0, i0, -i1, i1, '#ffffff')]
                else: reg.append((-o0, o0, -o1, o1, rim))
            for l0, r0, l1, r1, cc in reg:
                A_ = [x for x in on[a0] if l0 - 1e-6 <= x <= r0 + 1e-6]; B_ = [x for x in on[a1] if l1 - 1e-6 <= x <= r1 + 1e-6]
                zipper([V(a0, x) for x in A_], [V(a1, x) for x in B_], [(x - l0) / max(1e-6, r0 - l0) for x in A_], [(x - l1) / max(1e-6, r1 - l1) for x in B_], lambda p, q_, w_, t_: tri(bm, col, p, q_, w_, cc))
        edge = mix(base, rim, .55); es = [start] + rowS      # the board's own edges, down into the deck
        for g in (-1, 1):
            for a0, a1 in zip(es, es[1:]):
                on_ = [s for s in ls if a0 - 1e-6 <= s <= a1 + 1e-6]; zipper([V(s, g * HALF) for s in on_], [low(a0, g * HALF), low(a1, g * HALF)], [(s - a0) / (a1 - a0) for s in on_], [0, 1], lambda p, q_, w_, t_: tri(bm, col, p, q_, w_, edge, L * g))
        for s, d in ((ls[0], -1), (ls[-1], 1)): zipper([V(s, x) for x in on[s]], [low(s, -HALF), low(s, HALF)], [(x + HALF) / (2 * HALF) for x in on[s]], [0, 1], lambda p, q_, w_, t_: tri(bm, col, p, q_, w_, edge, F * d))
    REP.setdefault('ramps', {})[nm] = {'chevron_tris_off': chev, 'hidden_deck_off': hid, 'tris': len(bm.faces)}; save(bm, nm)
for i, nm in enumerate(('Pontoon', 'Breakwater', 'Golden wings', 'Pearl shell')): ramp_tracks(nm, i)

# ------------------------------------------------------------------ last clean-up and export
for nm in OB:
    bm, col = load(nm); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    bad = [f for f in bm.faces if f.calc_area() < 1e-6]
    if bad: bmesh.ops.delete(bm, geom=bad, context='FACES')
    if nm in SS: P = SS[nm].P; REP[nm]['zf'] = zf_face_push(bm, protect=lambda v: v.co.z < .3 and abs((v.co - P).dot(N)) < 12)
    save(bm, nm)
after = {k: len(o.data.polygons) for k, o in OB.items()}; REP['tris'] = {k: [before[k], after[k]] for k in sorted(after)}; REP['total'] = [sum(before.values()), sum(after.values())]
print('REP', json.dumps(REP, default=str))
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=arg('--out'), export_format='GLB', use_selection=False, export_yup=True, export_apply=True, export_texcoords=False, export_normals=True,
                          export_materials='EXPORT', export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_extras=False, export_animations=False)
if arg('--report'): json.dump(REP, open(arg('--report'), 'w'), indent=1, default=str)
print('BUILD_DONE')
