# aqlib.py - shared helpers for the Aqua Islands slim (parts, clusters, colour)
import bmesh
from collections import Counter
from mathutils import Vector
def hx(c): return '#%02x%02x%02x'%tuple(int(round(max(0,min(1,x))**(1/2.2)*255)) for x in c[:3])
def parts(bm):
    bm.faces.ensure_lookup_table(); seen=set(); out=[]
    for f in bm.faces:
        if f.index in seen: continue
        st=[f]; seen.add(f.index); comp=[]
        while st:
            g=st.pop(); comp.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h.index not in seen: seen.add(h.index); st.append(h)
        vs=list({l.vert for g in comp for l in g.loops})
        lo=Vector([min(v.co[k] for v in vs) for k in range(3)]); hi=Vector([max(v.co[k] for v in vs) for k in range(3)])
        out.append({'faces':comp,'verts':vs,'lo':lo,'hi':hi,'n':len(comp)})
    return out
def clusters(ps, gap=0.08, skip=lambda p: False):
    # union parts whose boxes come within gap
    idx=[i for i,p in enumerate(ps) if not skip(p)]; par={i:i for i in idx}
    def f(i):
        while par[i]!=i: par[i]=par[par[i]]; i=par[i]
        return i
    cell={}; C=2.0
    for i in idx:
        p=ps[i]
        for cx in range(int((p['lo'].x-gap)//C), int((p['hi'].x+gap)//C)+1):
            for cy in range(int((p['lo'].y-gap)//C), int((p['hi'].y+gap)//C)+1):
                cell.setdefault((cx,cy),[]).append(i)
    for L in cell.values():
        for a in range(len(L)):
            for b in range(a+1,len(L)):
                i,j=L[a],L[b]; p,q=ps[i],ps[j]
                if all(p['lo'][k]-gap<=q['hi'][k] and q['lo'][k]-gap<=p['hi'][k] for k in range(3)):
                    ri,rj=f(i),f(j)
                    if ri!=rj: par[ri]=rj
    g={}
    for i in idx: g.setdefault(f(i),[]).append(i)
    return list(g.values())

def strip_blocks(bm):
    """quad columns from the generator's face order: runs of quads (2 tris) where each quad shares an edge with the one before.
    Returns blocks: {'faces', 'L', 'R'} (vertex lines, profile side), lines oriented by rung order. bm faces must keep source order."""
    bm.faces.ensure_lookup_table(); F = list(bm.faces); blocks = []; i = 0; cur = []
    def flush():
        if len(cur) >= 2: blocks.append(cur[:])
        cur.clear()
    while i < len(F) - 1:
        a, b = F[i], F[i + 1]; sh = set(a.verts) & set(b.verts)
        if len(a.verts) == 3 and len(b.verts) == 3 and len(sh) == 2:
            q = (a, b, frozenset(sh)); vs = set(a.verts) | set(b.verts)
            if cur and len(vs & (set(cur[-1][0].verts) | set(cur[-1][1].verts))) == 2: cur.append(q)
            else: flush(); cur.append(q)
            i += 2
        else: flush(); i += 1
    flush()
    out = []
    for qs in blocks:
        vsets = [set(a.verts) | set(b.verts) for a, b, d in qs]
        rungs = []
        for r in range(len(qs) - 1): rungs.append(list(vsets[r] & vsets[r + 1]))
        e0 = list(vsets[0] - set(rungs[0])); eN = list(vsets[-1] - set(rungs[-1]))
        if len(e0) != 2 or len(eN) != 2 or any(len(x) != 2 for x in rungs): continue
        rungs = [e0] + rungs + [eN]
        L = [rungs[0][0]]; R = [rungs[0][1]]; ok = True
        for r in range(len(qs)):
            a, b, diag = qs[r]; p, q = rungs[r + 1]
            def edge(u, v): return any(v in e.verts for e in u.link_edges) and frozenset((u, v)) != diag
            if edge(L[-1], p) and edge(R[-1], q): L.append(p); R.append(q)
            elif edge(L[-1], q) and edge(R[-1], p): L.append(q); R.append(p)
            else: ok = False; break
        if ok: out.append({'faces': [f for a, b, d in qs for f in (a, b)], 'L': L, 'R': R})
    return out

def thin_columns(bm, tol=0.08, passes=2, protect=lambda co: False, long_strip=20):
    """drop every other column of the generator's quad strips (bank rim, cliff wall, spikes together: lines that share verts
    are removed as one 'super line') where every vert sits within tol of the chord between its neighbour columns.
    The removed line is welded onto the previous column: the next column's quads stretch over and keep their own corner colours.
    Faces of long strips (underside / bed, lines >= long_strip verts) may be touched: they just re-fan."""
    removed = 0
    for _ in range(passes):
        bl = strip_blocks(bm); sides = {}; inblock = {}
        for k, b in enumerate(bl):
            for f in b['faces']: inblock[f] = k
            for s_ in ('L', 'R'): sides.setdefault(frozenset(b[s_]), []).append((k, s_))
        cand = []
        for key, ent in sides.items():
            if len(ent) != 2: continue
            (ka, sa), (kb, sb) = ent
            if ka == kb: continue
            A, B = bl[ka], bl[kb]; line = A[sa]
            prev = A['R' if sa == 'L' else 'L']; nxt = B['R' if sb == 'L' else 'L']
            if B[sb] == line: pass
            elif B[sb] == line[::-1]: nxt = nxt[::-1]
            else: continue
            ok = True
            for r, v in enumerate(line):
                p0, p1 = prev[r].co, nxt[r].co; d = p1 - p0
                t = max(0.0, min(1.0, (v.co - p0).dot(d) / max(d.length_squared, 1e-12)))
                if (p0 + d * t - v.co).length > tol or protect(v.co): ok = False; break
            cand.append({'line': line, 'prev': prev, 'blocks': (ka, kb), 'ok': ok})
        # union lines that share verts
        owner = {}; par = list(range(len(cand)))
        def fd(i):
            while par[i] != i: par[i] = par[par[i]]; i = par[i]
            return i
        for i, c in enumerate(cand):
            for v in c['line']:
                if v in owner: par[fd(i)] = fd(owner[v])
                else: owner[v] = i
        groups = {}
        for i in range(len(cand)): groups.setdefault(fd(i), []).append(i)
        target = {}; used = set(); moved = set()
        for g in groups.values():
            C = [cand[i] for i in g]
            if not all(c['ok'] for c in C): continue
            blks = set(k for c in C for k in c['blocks'])
            if blks & used: continue
            own = set(f for k in blks for f in bl[k]['faces']); tm = {}; bad = False
            for c in C:
                for r, v in enumerate(c['line']):
                    for f in set(v.link_faces) - own:
                        k = inblock.get(f)
                        if k is not None and len(bl[k]['L']) < long_strip: bad = True
                    p = c['prev'][r]
                    if tm.get(v, p) is not p or p in moved or p in target: bad = True
                    tm[v] = p
            if bad: continue
            target.update(tm); moved.update(tm.keys()); used |= blks
            # the neighbours of these blocks may not be thinned in the same pass
            removed += 1
        if not target: break
        bmesh.ops.weld_verts(bm, targetmap=target)
        bm.faces.ensure_lookup_table()
    return removed

def thin_every_other(bm, verts_ok, protect, min_len=5, long_strip=12, passes=1):
    """weld every other column cross-section (all strip lines sharing verts: bank, wall, underside rims) onto the previous one,
    except protected verts (the beach rows at the water), only within verts_ok (the island ground)."""
    total = 0
    for _ in range(passes):
        bl = strip_blocks(bm); sides = {}; inblock = {}
        for k, b in enumerate(bl):
            for f in b['faces']: inblock[f] = k
            for s_ in ('L', 'R'): sides.setdefault(frozenset(b[s_]), []).append((k, s_))
        cand = []
        for key, ent in sides.items():
            if len(ent) != 2: continue
            (ka, sa), (kb, sb) = ent; A, B = bl[ka], bl[kb]; line = A[sa]
            if ka == kb or len(line) < min_len or len(line) >= long_strip or not all(v.is_valid and v in verts_ok for v in line): continue
            oa = A['R' if sa == 'L' else 'L']; ob = B['R' if sb == 'L' else 'L']
            if B[sb] == line: pass
            elif B[sb] == line[::-1]: ob = ob[::-1]
            else: continue
            cand.append({'line': line, 'opts': (oa, ob), 'blocks': (ka, kb)})
        owner = {}; par = list(range(len(cand)))
        def fd(i):
            while par[i] != i: par[i] = par[par[i]]; i = par[i]
            return i
        for i, c in enumerate(cand):
            for v in c['line']:
                if v in owner: par[fd(i)] = fd(owner[v])
                else: owner[v] = i
        groups = {}
        for i in range(len(cand)): groups.setdefault(fd(i), []).append(i)
        target = {}; used = set(); n = 0
        for g in sorted(groups.values(), key=lambda g: min(min(cand[i]['blocks']) for i in g)):
            C = [cand[i] for i in g]; blks = set(k for c in C for k in c['blocks'])
            if blks & used: continue
            own = set(f for k in blks for f in bl[k]['faces'])
            best = None
            for first in (0, 1):
                tm = {}; bad = False; order = sorted(C, key=lambda c: -len(c['line']))
                for j, c in enumerate(order):
                    choices = [first] if j == 0 else [0, 1]; okc = None
                    for o in choices:
                        prev = c['opts'][o]; t2 = {}; b2 = False
                        for r, v in enumerate(c['line']):
                            if protect(v.co): continue
                            p = prev[r]
                            if (v in tm and tm[v] is not p) or p in target: b2 = True; break
                            for f in set(v.link_faces) - own:
                                k = inblock.get(f)
                                if k is not None and len(bl[k]['L']) < long_strip and p not in f.verts: b2 = True; break
                            if b2: break
                            t2[v] = p
                        if not b2: okc = t2; break
                    if okc is None: bad = True; break
                    tm.update(okc)
                if not bad and tm and not any(p in tm for p in tm.values()): best = tm; break
            if best is None: continue
            target.update(best); used |= blks; n += 1
        if not target: break
        bmesh.ops.weld_verts(bm, targetmap=target); bm.faces.ensure_lookup_table(); total += n
    return total

def thin_rows(bm, line_len, keep=lambda r, n: r % 2 == 0):
    """weld the interior verts of every strip line of this length (rows across the strip) onto the kept row before them;
    the line ends (the strip's outline rails) never move."""
    bl = [b for b in strip_blocks(bm) if len(b['L']) == line_len]; tm = {}
    for b in bl:
        for side in ('L', 'R'):
            line = b[side]; n = len(line)
            for r in range(1, n - 1):
                if keep(r, n) or line[r].is_boundary: continue   # the surface's outline never moves
                k = r - 1
                while not keep(k, n): k -= 1
                p = line[k]
                if line[r] in tm and tm[line[r]] is not p:
                    # opposite orientation: map toward the other end instead
                    continue
                tm[line[r]] = p
    tm = {v: p for v, p in tm.items() if p not in tm}
    bmesh.ops.weld_verts(bm, targetmap=tm); return len(tm)

def thin_stride(bm, verts_ok, protect, keep_every=3, min_len=5, long_strip=12):
    """like thin_every_other but in one go: of every keep_every column cross-sections keep one; the others are welded,
    each onto the column before it (chains resolve to the kept one)."""
    bl = strip_blocks(bm); sides = {}
    for k, b in enumerate(bl):
        for s_ in ('L', 'R'): sides.setdefault(frozenset(b[s_]), []).append((k, s_))
    cand = []
    for key, ent in sides.items():
        if len(ent) != 2: continue
        (ka, sa), (kb, sb) = ent; A, B = bl[ka], bl[kb]; line = A[sa]
        if ka == kb or len(line) < min_len or len(line) >= long_strip or not all(v in verts_ok for v in line): continue
        oa = A['R' if sa == 'L' else 'L']; ob = B['R' if sb == 'L' else 'L']
        if B[sb] == line: pass
        elif B[sb] == line[::-1]: ob = ob[::-1]
        else: continue
        cand.append({'line': line, 'opts': (oa, ob), 'blocks': (ka, kb)})
    owner = {}; par = list(range(len(cand)))
    def fd(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    for i, c in enumerate(cand):
        for v in c['line']:
            if v in owner: par[fd(i)] = fd(owner[v])
            else: owner[v] = i
    groups = {}
    for i in range(len(cand)): groups.setdefault(fd(i), []).append(i)
    G = sorted(groups.values(), key=lambda g: min(min(cand[i]['blocks']) for i in g))
    gid = {}
    for n, g in enumerate(G):
        for i in g:
            for v in cand[i]['line']: gid[v] = n
    target = {}; removed = 0
    for n, g in enumerate(G):
        if n % keep_every == 0: continue
        tm = {}; bad = False
        for c in sorted((cand[i] for i in g), key=lambda c: -len(c['line'])):
            pick = None
            for o in (0, 1):
                prev = c['opts'][o]
                # walk backward only: the line we weld onto must belong to the group before (or to no group)
                if any(gid.get(p, -1) not in (n - 1, -1) for p in prev): continue
                t2 = {}; okk = True
                for r, v in enumerate(c['line']):
                    if protect(v.co): continue
                    if v in tm and tm[v] is not prev[r]: okk = False; break
                    t2[v] = prev[r]
                if okk: pick = t2; break
            if pick is None: bad = True; break
            tm.update(pick)
        if bad or not tm: continue
        target.update(tm); removed += 1
    # resolve chains
    fin = {}
    for v, p in target.items():
        seen = set()
        while p in target and p not in seen: seen.add(p); p = target[p]
        if p is not v: fin[v] = p
    bmesh.ops.weld_verts(bm, targetmap=fin); bm.faces.ensure_lookup_table()
    return removed

def qa_fix(bm, eps=0.001, tol=0.002, push=0.0015, keep_islands=(), max_float_verts=12, allowed=(), dry=False):
    """fix what blender-asset-qa (game profile) flags, with its own tests: z-fight pairs (same-facing coplanar overlaps) -> the
    smaller part moves 2 mm along the face normal; back-to-back hidden faces of a smaller part -> deleted; tiny parts that
    touch nothing -> deleted. keep_islands: parts that must never move (indices into parts(bm) by size rank not used)."""
    from mathutils.bvhtree import BVHTree
    from collections import Counter
    out = Counter()
    for it in range(0 if dry else 4):
        bm.verts.index_update(); bm.faces.index_update(); bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
        ps = parts(bm); isl = {}
        for k, p in enumerate(ps):
            for f in p['faces']: isl[f] = k
        F = [f for f in bm.faces if len(f.verts) == 3 and f.calc_area() > 1e-9]
        verts = [v.co.copy() for v in bm.verts]; tris = [[v.index for v in f.verts] for f in F]
        bvh = BVHTree.FromPolygons(verts, tris, epsilon=0.0); ts = [set(t) for t in tris]
        zf, contact = set(), set()
        for ti, f in enumerate(F):
            n = f.normal; a, b, c = (verts[i] for i in tris[ti]); cen = (a + b + c) / 3
            for p in (cen, cen.lerp(a, .6), cen.lerp(b, .6), cen.lerp(c, .6)):
                for _, _, tj, _ in bvh.find_nearest_range(p, eps):
                    if tj is None or tj == ti or len(ts[ti] & ts[tj]) == 3: continue
                    n2 = F[tj].normal; d = n.dot(n2)
                    if abs(d) < 0.999: continue
                    a2, b2, c2 = (verts[i] for i in tris[tj]); q = p - n2 * n2.dot(p - a2)
                    from mathutils.geometry import intersect_point_tri
                    if intersect_point_tri(q, a2, b2, c2) is None: continue
                    (zf if d > 0 else contact).add((min(ti, tj), max(ti, tj)))
        big = max(range(len(ps)), key=lambda k: ps[k]['n'])
        moves = {}; kill = set()
        for i, j in zf:
            ki, kj = isl[F[i]], isl[F[j]]
            if ki == kj:      # a fold inside one part (two same-facing faces over each other): the smaller one is covered -> delete it
                f = F[i] if F[i].calc_area() < F[j].calc_area() else F[j]
                kill.add(f); out['zf_fold_deleted'] += 1; continue
            k = min((ki, kj), key=lambda k: (k in keep_islands, ps[k]['n']))
            if k in keep_islands: out['zf_kept'] += 1; continue
            moves.setdefault(k, F[i].normal.copy() if isl[F[i]] == k else F[j].normal.copy())
        for i, j in contact:
            ki, kj = isl[F[i]], isl[F[j]]
            if ki == kj: continue
            k, f = (ki, F[i]) if ps[ki]['n'] < ps[kj]['n'] else (kj, F[j])
            if k in keep_islands: continue
            kill.add(f)
        for k, n in moves.items():
            for v in ps[k]['verts']: v.co += n * push
        out['zf_moved'] += len(moves)
        if kill: bmesh.ops.delete(bm, geom=list(kill), context='FACES_ONLY' if False else 'FACES'); out['hidden_faces_deleted'] += len(kill)
        if not moves and not kill: break
    # floating tiny parts
    bm.verts.index_update(); bm.faces.index_update(); bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
    ps = parts(bm); F = [f for f in bm.faces]; verts = [v.co.copy() for v in bm.verts]; tris = [[v.index for v in f.verts] for f in F]
    bvh = BVHTree.FromPolygons(verts, tris, epsilon=0.0); isl = {}
    for k, p in enumerate(ps):
        for f in p['faces']: isl[f.index] = k
    big = max(range(len(ps)), key=lambda k: ps[k]['n']); dead = []
    for k, p in enumerate(ps):
        if k == big or len(p['verts']) > max_float_verts: continue
        touching = any(tj is not None and isl.get(tj) != k for v in p['verts'] for _, _, tj, _ in bvh.find_nearest_range(v.co, tol))
        if not touching:
            sub = BVHTree.FromPolygons(verts, [tris[f.index] for f in p['faces']], epsilon=0.0)
            touching = any(isl.get(j) != k for _, j in sub.overlap(bvh))
        if not touching:
            org = sum((v.co for v in p['verts']), Vector()) / len(p['verts']); d = Vector((0.137, 0.271, 0.953)).normalized(); hits = 0; q = org.copy()
            for _ in range(64):
                loc, _, tj, _ = bvh.ray_cast(q, d)
                if loc is None: break
                if isl.get(tj) != k: hits += 1
                q = loc + d * 1e-5
            if hits % 2 == 1: out['enclosed_kept'] += 1; continue
            if dry: out.setdefault('centres', []).append(org.copy()); continue
            if any((org - a).length < 0.05 for a in allowed): out['source_floating_kept'] += 1; continue
            dead += p['faces']; out['floating_deleted'] += 1
    if dead: bmesh.ops.delete(bm, geom=dead, context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    return dict(out)

def zf_pairs(bm, eps=0.001):
    """same-facing coplanar overlaps exactly as blender-asset-qa finds them (faces sharing a vertex count too)"""
    from mathutils.bvhtree import BVHTree
    from mathutils.geometry import intersect_point_tri
    bm.verts.index_update(); bm.faces.index_update(); bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
    F = list(bm.faces); verts = [v.co.copy() for v in bm.verts]; tris = [[v.index for v in f.verts] for f in F]; ts = [set(t) for t in tris]
    bvh = BVHTree.FromPolygons(verts, tris, epsilon=0.0); out = set()
    for ti, f in enumerate(F):
        n = f.normal
        if n.length < 0.5: continue
        a, b, c = (verts[i] for i in tris[ti]); cen = (a + b + c) / 3
        for p in (cen, cen.lerp(a, .6), cen.lerp(b, .6), cen.lerp(c, .6)):
            for _, _, tj, _ in bvh.find_nearest_range(p, eps):
                if tj is None or tj == ti or ts[ti] & ts[tj]: continue
                n2 = F[tj].normal
                if n.dot(n2) < 0.999: continue
                a2, b2, c2 = (verts[i] for i in tris[tj]); q = p - n2 * n2.dot(p - a2)
                if intersect_point_tri(q, a2, b2, c2) is not None: out.add((min(ti, tj), max(ti, tj)))
    return [(F[i], F[j]) for i, j in out]

def zf_face_push(bm, protect=lambda v: False, step=0.0025, rounds=5):
    """last z-fight pass: of each pair, the face lying further along the normal moves further forward (its own verts only,
    so a thin slab just gets a hair thicker); each round pushes further so stacked triples resolve too"""
    moved = 0
    for k in range(rounds + 3):
        prs = zf_pairs(bm)
        if not prs: break
        disp = {}; dup = set()
        for f, g in prs:     # an exact copy of a face (same place, same size, 0.5 mm apart): drop the copy, nothing changes on screen
            if f in dup or g in dup: continue
            if (f.calc_center_median() - g.calc_center_median()).length < 0.005 and abs(f.calc_area() - g.calc_area()) < 0.01 * f.calc_area() \
                    and not any(protect(v) for v in g.verts): dup.add(g)
        if dup:
            bmesh.ops.delete(bm, geom=list(dup), context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
            moved += 0; continue
        for f, g in prs:
            n = f.normal.copy(); front, back = (f, g) if n.dot(f.calc_center_median() - g.calc_center_median()) >= 0 else (g, f)
            pick = front if not any(protect(v) for v in front.verts) else back
            d = n * (step * (k + 1)) * (1 if pick is front else -1)
            for v in pick.verts:
                if not protect(v) and (v not in disp or d.length > disp[v].length): disp[v] = d
        for v, d in disp.items(): v.co += d
        moved += len(disp)
    return {'zf_verts_pushed': moved, 'zf_left': len(zf_pairs(bm))}
