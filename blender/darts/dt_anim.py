# dt_anim.py - darts clips (dart_throw 0.75 s, dart_aim 2 s loop) for the climb rigs (B1 lane A).
#
# blender -b --factory-startup -P dt_anim.py -- <rig.glb> <tag> <clips_out.glb> <verify_out.glb>
#
# The poses are built in world space from each rig's own measurements (shoulder, arm lengths, head
# size, hips height): torso and head by small world-axis turns, right arm by upper-arm direction
# + elbow hinge angle (a real forearm snap), legs by 2-bone IK to planted feet. The aim pose is
# searched per rig so the dart hand sits beside the head with a clear gap (the heads are big).
# Each bone's world motion is then turned into the ORIGINAL glTF joint frames (inverse bind
# matrices), so the clips play on the shipped climb-*.glb rigs as they are: no rig is re-exported,
# no body mesh is touched. <verify_out.glb> = the original rig with these clips in place of its
# own, for the check/render script.
import bpy, sys, json, struct, math
from mathutils import Vector, Matrix, Quaternion
from mathutils.bvhtree import BVHTree

A = sys.argv[sys.argv.index("--") + 1:]
SRC, TAG, OUT, VERIFY = A[0], A[1], A[2], A[3]
P = "mixamorig:"
I3 = Matrix.Identity(3)
RT, FW, UP, LF = Vector((-1, 0, 0)), Vector((0, -1, 0)), Vector((0, 0, 1)), Vector((1, 0, 0))
RELEASE = 0.45


def rot(axis, deg):
    return Matrix.Rotation(math.radians(deg), 3, Vector(axis).normalized())


def rx(d): return rot((1, 0, 0), d)      # + leans the body forward, - tips the face up
def ry(d): return rot((0, 1, 0), d)      # + lifts the right clavicle / lowers the left arm
def rz(d): return rot((0, 0, 1), d)      # + brings the right shoulder forward
def rf(d): return rot(FW, d)


def frame(y, n):
    y = y.normalized()
    x = (n - y * n.dot(y)).normalized()
    return Matrix((x, y, x.cross(y))).transposed()


# ---------------------------------------------------------------- import + measure
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
bpy.ops.import_scene.gltf(filepath=SRC)
arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
arm.animation_data.action = None
for pb in arm.pose.bones:
    pb.matrix_basis = Matrix()
bpy.context.view_layer.update()
mw = arm.matrix_world.copy()
BN = {b.name[len(P):]: b for b in arm.data.bones}
H0 = {n: mw @ b.head_local for n, b in BN.items()}
M0 = {n: mw @ b.matrix_local for n, b in BN.items()}
R3 = {n: m.to_3x3() for n, m in M0.items()}
PAR = {n: (b.parent.name[len(P):] if b.parent else None) for n, b in BN.items()}


def depth(n):
    d = 0
    while PAR[n]:
        n, d = PAR[n], d + 1
    return d


ORDER = sorted(BN, key=depth)
SPINE = [n for n in ("Spine", "Spine1", "Spine2") if n in BN]
h0 = H0["Hips"].z

body = max((o for o in bpy.data.objects if o.type == "MESH" and any(m.type == "ARMATURE" for m in o.modifiers)),
           key=lambda o: len(o.data.vertices))
gnames = [g.name[len(P):] if g.name.startswith(P) else g.name for g in body.vertex_groups]
dom = []
for v in body.data.vertices:
    dom.append(gnames[max(v.groups, key=lambda g: g.weight).group] if v.groups else None)
VW = [body.matrix_world @ v.co for v in body.data.vertices]
HEADSET = {"Head", "HeadTop_End"}
HANDSET = {n for n in BN if n.startswith("RightHand")} | {"RightForeArm"}
hpolys = [list(p.vertices) for p in body.data.polygons if all(dom[i] in HEADSET for i in p.vertices)]
HEAD_BVH = BVHTree.FromPolygons(VW, hpolys)
hv = [VW[i] for i, d in enumerate(dom) if d in HEADSET]
HX = max(abs(p.x) for p in hv)
HY0, HY1 = min(p.y for p in hv), max(p.y for p in hv)
HZ0, HZ1 = min(p.z for p in hv), max(p.z for p in hv)
HANDPTS = [(d, VW[i]) for i, d in enumerate(dom) if d in HANDSET][::2]
hc = [VW[i] for i, d in enumerate(dom) if d and d.startswith("RightHand")]
HAND_C = sum(hc, Vector()) / len(hc) - H0["RightHand"]
EAR = Vector((-(HX * 0.95 + 0.02), (HY0 + HY1) / 2 - 0.25 * (HY1 - HY0) / 2, HZ0 + 0.25 * (HZ1 - HZ0)))
# right hand frame at rest: fingers f, radial side r (pinky -> index), palm normal = r x f (right hand)
_f = (H0["RightHandMiddle1"] - H0["RightHand"]).normalized()
_r = (H0["RightHandIndex1"] - H0["RightHandPinky1"]).normalized()
PALM_N = _r.cross(_f).normalized()
FLEX_AX = _f.cross(PALM_N).normalized()          # + turns the fingers toward the palm
CURL, CURL_AX = {}, {}
for fname, ang in (("Index", 18.0), ("Middle", 34.0), ("Ring", 44.0), ("Pinky", 50.0)):
    for k in (1, 2, 3):
        n = "RightHand%s%d" % (fname, k)
        if n in BN and ("RightHand%s%d" % (fname, k + 1)) in BN:
            fd = (H0["RightHand%s%d" % (fname, k + 1)] - H0[n]).normalized()
            CURL[n], CURL_AX[n] = ang, fd.cross(PALM_N).normalized()
for k in (1, 2):
    n = "RightHandThumb%d" % k
    if n in BN:
        fd = (H0["RightHandThumb%d" % (k + 1)] - H0[n]).normalized()
        CURL[n], CURL_AX[n] = 16.0, fd.cross(PALM_N).normalized()
TWIST = [0.0]
TWIST_MAX = math.radians(70.0)
L1 = (H0["RightForeArm"] - H0["RightArm"]).length
L2 = (H0["RightHand"] - H0["RightForeArm"]).length
print("@@RIG", TAG, "h0 %.3f arm %.3f+%.3f head x%.3f z%.3f..%.3f ear %s handpts %d headpolys %d" % (
    h0, L1, L2, HX, HZ0, HZ1, [round(c, 3) for c in EAR], len(HANDPTS), len(hpolys)))

# stance: left (front) foot a small step forward and turned out, right foot back and turned out more
FT = {"Left": H0["LeftFoot"] + FW * 0.10 * h0 + LF * 0.015 * h0,
      "Right": H0["RightFoot"] - FW * 0.06 * h0 + RT * 0.01 * h0}
FYAW = {"Left": 8.0, "Right": -22.0}


# ---------------------------------------------------------------- pose builder
def fk(D, off):
    G, Hp = {}, {}
    for n in ORDER:
        p = PAR[n]
        Gp = G[p] if p else I3
        G[n] = Gp @ D.get(n, I3)
        Hp[n] = (Hp[p] + Gp @ (H0[n] - H0[p])) if p else (H0[n] + off)
    return G, Hp


def hinge(a, b, c):
    u, f = H0[b] - H0[a], H0[c] - H0[b]
    return u, f, u.cross(f).normalized()


def torso(p):
    D = {}
    D["Hips"] = rz(p["hyaw"]) @ rx(p["hpitch"]) @ rf(p["hroll"])
    sp = rz(p["syaw"] / len(SPINE)) @ rx(p["spitch"] / len(SPINE)) @ rf(p["sroll"] / len(SPINE))
    for n in SPINE:
        D[n] = sp
    off = (LF * p["hx"] + FW * p["hy"] + UP * p["hz"]) * h0
    G, Hp = fk(D, off)
    gs = G[SPINE[-1]]
    gt = rz(p["hturn"]) @ rx(-p["look"])
    gn = gs.to_quaternion().slerp(gt.to_quaternion(), 0.45).to_matrix()
    D["Neck"] = gs.transposed() @ gn
    D["Head"] = gn.transposed() @ gt
    D["RightShoulder"] = ry(p["rc_up"]) @ rz(p["rc_fwd"])
    D["LeftShoulder"] = ry(-p["lc_up"])
    ul, fl, nl = hinge("LeftArm", "LeftForeArm", "LeftHand")
    D["LeftArm"] = rx(-p["la_fwd"]) @ ry(p["la_low"])
    D["LeftForeArm"] = Matrix.Rotation(math.radians(p["lphi"]), 3, nl)
    G, Hp = fk(D, off)
    return D, G, Hp, off


def right_arm(p, D, G, Hp):
    e, a = math.radians(p["e"]), math.radians(p["a"])
    d1 = (FW * math.cos(a) + RT * math.sin(a)) * math.cos(e) + UP * math.sin(e)
    n0 = d1.cross(UP).normalized()
    nt = Matrix.Rotation(math.radians(p["tau"]), 3, d1) @ n0
    d2 = Matrix.Rotation(math.radians(p["phi"]), 3, nt) @ d1
    ur, fr, nr = hinge("RightArm", "RightForeArm", "RightHand")
    gu = frame(d1, nt) @ frame(ur, nr).transposed()
    gf = frame(d2, nt) @ frame(fr, nr).transposed()
    want = Vector((p["pw_x"], p["pw_y"], p["pw_z"]))
    pn = gf @ PALM_N
    a1 = pn - d2 * pn.dot(d2)
    a2 = want - d2 * want.dot(d2)
    chi = math.atan2(d2.dot(a1.cross(a2)), a1.dot(a2)) if a1.length > 1e-6 and a2.length > 1e-6 else 0.0
    chi = max(-TWIST_MAX, min(TWIST_MAX, chi))           # keep the wrist believable (no twist bones)
    gt = Matrix.Rotation(chi, 3, d2) @ gf
    gf2 = Matrix.Rotation(0.4 * chi, 3, d2) @ gf
    flex = (gt @ FLEX_AX).normalized()
    gh = Matrix.Rotation(math.radians(p["psi"]), 3, flex) @ gt
    gp = G["RightShoulder"]
    D["RightArm"] = gp.transposed() @ gu
    D["RightForeArm"] = gu.transposed() @ gf2
    D["RightHand"] = gf2.transposed() @ gh
    for n, ang in CURL.items():
        D[n] = Matrix.Rotation(math.radians(ang * p["grip"]), 3, CURL_AX[n])
    TWIST[0] = math.degrees(chi)
    S = Hp["RightArm"]
    el = S + d1 * L1
    wr = el + d2 * L2
    return el, wr, wr + gh @ HAND_C, gh


STRETCH = [0.0]


def legs(D, G, Hp):
    for s in ("Left", "Right"):
        up, lo, ft = s + "UpLeg", s + "Leg", s + "Foot"
        S, T = Hp[up], FT[s]
        a1, a2 = (H0[lo] - H0[up]).length, (H0[ft] - H0[lo]).length
        u = T - S
        dd = u.length
        u.normalize()
        STRETCH[0] = max(STRETCH[0], dd / (a1 + a2))
        dc = min(dd, 0.9995 * (a1 + a2))
        aa = (a1 * a1 - a2 * a2 + dc * dc) / (2 * dc)
        hh = math.sqrt(max(a1 * a1 - aa * aa, 1e-12))
        pole = rz(FYAW[s]) @ FW
        pp = (pole - u * pole.dot(u)).normalized()
        E, T2 = S + u * aa + pp * hh, S + u * dc
        nt = pp.cross(u).normalized()
        ur, fr, nr = hinge(up, lo, ft)
        gth = frame(E - S, nt) @ frame(ur, nr).transposed()
        gsh = frame(T2 - E, nt) @ frame(fr, nr).transposed()
        D[up] = G["Hips"].transposed() @ gth
        D[lo] = gth.transposed() @ gsh
        D[ft] = gsh.transposed() @ rz(FYAW[s])


def build(p):
    D, G, Hp, off = torso(p)
    info = right_arm(p, D, G, Hp)
    G, Hp = fk(D, off)
    legs(D, G, Hp)
    G, Hp = fk(D, off)
    return D, G, Hp, off, info


def clearance(G, Hp, pts=None):
    """min signed distance (m, file units) of the right hand+forearm points to the head surface (rigid model)"""
    gH, hH = G["Head"].transposed(), Hp["Head"]
    best = 9.0
    for b, v in (pts or HANDPTS):
        p = Hp[b] + G[b] @ (v - H0[b])
        q = H0["Head"] + gH @ (p - hH)
        loc, nrm, _, dist = HEAD_BVH.find_nearest(q)
        if loc is None:
            continue
        best = min(best, -dist if inside(q) else dist)
    return best


def inside(q):
    """ray parity toward the rig's right (-X): the head is open only at the neck, so this is safe"""
    o, hits = q.copy(), 0
    for _ in range(24):
        loc, nrm, idx, d = HEAD_BVH.ray_cast(o, RT)
        if loc is None:
            break
        hits += 1
        o = loc + RT * 1e-5
    return hits % 2 == 1


# ---------------------------------------------------------------- key poses
BASE = dict(hx=0.0, hy=0.02, hz=-0.04, hyaw=-5.0, hpitch=0.0, hroll=0.0, syaw=-6.0, spitch=2.0, sroll=0.0,
            hturn=0.0, look=6.0, rc_up=8.0, rc_fwd=4.0, lc_up=0.0, la_low=6.0, la_fwd=10.0, lphi=22.0,
            e=20.0, a=30.0, tau=0.0, phi=120.0, psi=-25.0, pw_x=0.55, pw_y=-0.7, pw_z=-0.15, grip=1.0)
WIND = dict(hyaw=-7.0, syaw=-9.0, spitch=1.0)
MARGIN = 0.015


WINDS = [(18, 12), (12, 10), (6, 8), (0, 10)]
TIERS = [("strict", 0.25, -0.15, 0.35, 0.0), ("relaxed", 0.10, -0.6, 0.0, 0.2)]


def search():
    torsos = {}
    shaped = {t[0]: [] for t in TIERS}
    n = 0
    for rc in (0.0, 10.0, 20.0):
        for tau in range(-60, 61, 20):
            for e10 in range(-10, 71, 5):
                for a10 in range(0, 71, 5):
                    for phi in range(20, 151, 10):
                        n += 1
                        p = dict(BASE, rc_up=rc, rc_fwd=rc * 0.5, tau=float(tau), e=float(e10), a=float(a10), phi=float(phi))
                        if rc not in torsos:
                            torsos[rc] = torso(p)
                        D, G, Hp, off = torsos[rc]
                        el, wr, hcen, gh = right_arm(p, dict(D), G, Hp)
                        S = Hp["RightArm"]
                        d2 = (wr - el).normalized()
                        for name, fwd, upm, fz, back in TIERS:
                            if el.y > S.y - fwd * L1 or el.z < S.z + upm * L1 or d2.z < fz:
                                continue
                            if hcen.y > (HY0 + HY1) / 2 + back * (HY1 - HY0) / 2:
                                continue
                            pen = (0.02 * p["a"] / 30.0 + 0.02 * max(0.0, -p["e"]) / 10.0 + 0.01 * abs(p["tau"]) / 60.0
                                   + 0.03 * max(0.0, 80.0 - p["phi"]) / 40.0)
                            shaped[name].append(((hcen - EAR).length + pen, p))
    for name, *_ in TIERS:
        sc_list = sorted(shaped[name], key=lambda s: s[0])
        for sc, p in sc_list[:4000]:
            D, G, Hp, off, info = build(p)
            if clearance(G, Hp, HANDPTS[::4]) < MARGIN or clearance(G, Hp) < MARGIN:
                continue
            for dphi, dpsi in WINDS:
                w = dict(p, **WIND, phi=min(p["phi"] + dphi, 160), psi=p["psi"] - dpsi)
                Dw, Gw, Hw, ow, iw = build(w)
                cw = clearance(Gw, Hw)
                if cw >= MARGIN:
                    print("@@SEARCH", TAG, "tier", name, "candidates", n, "shaped", len(sc_list), "wind", dphi)
                    return p, sc, clearance(G, Hp), cw, (dphi, dpsi), name
    raise SystemExit("no clear aim pose for " + TAG)


AIM, score, ca, cw, WD, TIER = search()
build(AIM)
print("@@TWIST", TAG, "aim forearm twist %.0f deg" % TWIST[0])
print("@@AIM", TAG, TIER, {k: AIM[k] for k in ("rc_up", "e", "a", "tau", "phi")}, "ear miss %.3f clear %.3f/%.3f" % (score, ca, cw))

K_WIND = dict(AIM, **WIND, phi=min(AIM["phi"] + WD[0], 160), psi=AIM["psi"] - WD[1])
K_MICRO = dict(AIM, phi=AIM["phi"] - 3, e=AIM["e"] + 1)
K_REL = dict(AIM, hx=0.02, hy=0.05, hz=-0.045, hyaw=1.0, syaw=4.0, spitch=5.0, e=AIM["e"] - 4,
             a=AIM["a"] * 0.75, phi=AIM["phi"] * 0.45, psi=-5.0, pw_x=0.35, pw_y=-0.7, pw_z=-0.45, la_fwd=4.0, rc_fwd=AIM["rc_fwd"] + 4)
K_FOL = dict(AIM, hx=0.035, hy=0.07, hz=-0.05, hyaw=4.0, syaw=10.0, spitch=9.0, sroll=-2.0, look=4.0,
             e=max(AIM["e"] - 14, 2.0), a=8.0, phi=8.0, psi=22.0, pw_x=0.2, pw_y=-0.35, pw_z=-0.9, la_fwd=0.0, la_low=4.0, lphi=30.0,
             rc_fwd=AIM["rc_fwd"] + 8)
THROW_KEYS = [(0.0, AIM), (0.15, K_MICRO), (0.28, K_WIND), (RELEASE, K_REL), (0.54, K_FOL), (0.75, AIM)]
NAMES = list(BASE)


def pchip(ts, ys):
    n = len(ts)
    h = [ts[i + 1] - ts[i] for i in range(n - 1)]
    d = [(ys[i + 1] - ys[i]) / h[i] for i in range(n - 1)]
    m = [0.0] * n
    for i in range(1, n - 1):
        if d[i - 1] * d[i] > 0:
            w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])

    def f(t):
        i = max(0, min(n - 2, max(k for k in range(n - 1) if ts[k] <= t + 1e-9)))
        s = (t - ts[i]) / h[i]
        h00, h10, h01, h11 = 2 * s ** 3 - 3 * s ** 2 + 1, s ** 3 - 2 * s ** 2 + s, -2 * s ** 3 + 3 * s ** 2, s ** 3 - s ** 2
        return h00 * ys[i] + h10 * h[i] * m[i] + h01 * ys[i + 1] + h11 * h[i] * m[i + 1]
    return f


CURVES = {k: pchip([t for t, _ in THROW_KEYS], [kp[k] for _, kp in THROW_KEYS]) for k in NAMES}


def throw_pose(t):
    return {k: CURVES[k](t) for k in NAMES}


def aim_pose(t):
    b, c = math.sin(2 * math.pi * t / 2.0), math.sin(4 * math.pi * t / 2.0)
    p = dict(AIM)
    p["spitch"] -= 1.0 * b
    p["rc_up"] += 1.5 * b
    p["phi"] += 2.0 * b + 0.6 * c
    p["e"] += 0.8 * b
    p["psi"] -= 1.5 * c
    p["hz"] += 0.004 * b
    p["look"] += 0.5 * c
    return p


# ---------------------------------------------------------------- glTF joint frames
def glb_read(path):
    b = open(path, "rb").read()
    n = struct.unpack_from("<I", b, 12)[0]
    js = json.loads(b[20:20 + n])
    off = 20 + n
    bl = struct.unpack_from("<I", b, off)[0]
    return js, bytearray(b[off + 8:off + 8 + bl])


def node_local(nd):
    if "matrix" in nd:
        m = nd["matrix"]
        return Matrix([m[0:4], m[4:8], m[8:12], m[12:16]]).transposed()
    r = nd.get("rotation", [0, 0, 0, 1])
    return Matrix.LocRotScale(Vector(nd.get("translation", [0, 0, 0])), Quaternion((r[3], r[0], r[1], r[2])),
                              Vector(nd.get("scale", [1, 1, 1])))


JS, BIN = glb_read(SRC)
NODES = JS["nodes"]
NPAR = {}
for i, nd in enumerate(NODES):
    for c in nd.get("children", []):
        NPAR[c] = i


def nworld(i):
    m = node_local(NODES[i])
    while i in NPAR:
        i = NPAR[i]
        m = node_local(NODES[i]) @ m
    return m


skin = JS["skins"][0]
JOINTS = skin["joints"]
ac = JS["accessors"][skin["inverseBindMatrices"]]
bv = JS["bufferViews"][ac["bufferView"]]
o0 = bv.get("byteOffset", 0) + ac.get("byteOffset", 0)
IBM = []
for k in range(ac["count"]):
    m = struct.unpack_from("<16f", BIN, o0 + 64 * k)
    IBM.append(Matrix([m[0:4], m[4:8], m[8:12], m[12:16]]).transposed())
A4 = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1)))
JN = [NODES[j]["name"][len(P):] for j in JOINTS]
JSET = set(JOINTS)
C = {}
worst = 0.0
rdiff = 0.0
for k, j in enumerate(JOINTS):
    n = JN[k]
    # joint frame at bind = the node's default world matrix (gltfpack folds the dequantisation into the
    # IBMs of the quantised rigs, so IBM^-1 is not a joint frame there); checked below against Blender's rest
    C[n] = (A4 @ M0[n]).inverted() @ nworld(j)
    worst = max(worst, C[n].translation.length)
    ib = (A4 @ M0[n]).inverted() @ IBM[k].inverted()
    rdiff = max(rdiff, C[n].to_quaternion().rotation_difference(ib.to_quaternion()).angle) if ib.translation.length < 1e-3 else rdiff
print("@@CJ", TAG, "max joint offset %.6f (0 = node rest pose is Blender's rest)  node-vs-IBM rot diff %.4f deg" % (worst, math.degrees(rdiff)))
STATIC = {j: nworld(j) for j in set(NPAR.get(j) for j in JOINTS) if j is not None and j not in JSET}


def gltf_locals(G, Hp):
    W = {}
    out = {}
    for k, j in enumerate(JOINTS):
        n = JN[k]
        mb = Matrix.Translation(Hp[n]) @ (G[n] @ R3[n]).to_4x4()
        W[j] = A4 @ mb @ C[n]
    for k, j in enumerate(JOINTS):
        pj = NPAR.get(j)
        wp = W[pj] if pj in W else STATIC[pj]
        out[j] = (wp.inverted() @ W[j]).decompose()
    return out


# sanity: Blender's own evaluation of one built pose against the FK used here
D, G, Hp, off, info = build(K_REL)
for n in ORDER:
    pb = arm.pose.bones[P + n]
    pb.rotation_mode = "QUATERNION"
    pb.rotation_quaternion = (R3[n].normalized().transposed() @ D.get(n, I3) @ R3[n].normalized()).to_quaternion()
    pb.location = (R3["Hips"].normalized().transposed() @ off) if n == "Hips" else Vector()
bpy.context.view_layer.update()
err = max((mw @ arm.pose.bones[P + n].head - Hp[n]).length for n in ORDER)
print("@@FKCHECK", TAG, "max bone head error %.6f" % err)

# ---------------------------------------------------------------- sample clips
CLIPS = []
mins = {}
EXPECT = {}
for name, dur, fps, fn in (("dart_throw", 0.75, 60, throw_pose), ("dart_aim", 2.0, 30, aim_pose)):
    nk = int(round(dur * fps)) + 1
    times = [k / fps for k in range(nk)]
    tracks = {j: [] for j in JOINTS}
    cmin, twm = 9.0, 0.0
    STRETCH[0] = 0.0
    hand_rel = None
    for t in times:
        D, G, Hp, off, info = build(fn(t))
        twm = max(twm, abs(TWIST[0]))
        cmin = min(cmin, clearance(G, Hp))
        if name == "dart_throw" and abs(t - RELEASE) < 1e-6:
            hand_rel = (Hp["RightHand"], G["RightHand"])
        for j, v in gltf_locals(G, Hp).items():
            tracks[j].append(v)
        EXPECT.setdefault(name, []).append({n: list(Hp[n]) for n in ("Hips", "Head", "RightHand", "RightForeArm", "LeftHand", "LeftFoot", "RightFoot", "LeftToeBase")})
    mins[name] = (cmin, STRETCH[0])
    CLIPS.append((name, times, tracks))
    print("@@CLIP", TAG, name, "keys", nk, "min head clearance %.4f" % cmin, "leg reach %.3f" % STRETCH[0], "max twist %.0f" % twm)
    if hand_rel:
        hp, gh = hand_rel
        k = JN.index("RightHand")
        wq = (A4 @ (Matrix.Translation(hp) @ (gh @ R3["RightHand"]).to_4x4()) @ C["RightHand"]).to_quaternion()
        fwd = wq.to_matrix().transposed() @ Vector((0, 0, 1))      # rig forward (+Z in the file) in RightHand's frame
        print("@@HAND", TAG, "release wrist (file m) %s; rig-forward in RightHand local axes %s" % (
            [round(c, 3) for c in (A4 @ hp.to_4d()).xyz], [round(c, 3) for c in fwd]))


# ---------------------------------------------------------------- write GLBs
def pack(chunks, data, fmt, items, comps, typ, minmax=False):
    while len(data) % 4:
        data.append(0)
    off = len(data)
    flat = [c for it in items for c in it]
    data += struct.pack("<%d%s" % (len(flat), fmt), *flat)
    chunks["bufferViews"].append({"buffer": 0, "byteOffset": off, "byteLength": len(data) - off})
    acc = {"bufferView": len(chunks["bufferViews"]) - 1, "componentType": 5126, "count": len(items), "type": typ}
    if minmax:
        acc["min"] = [min(it[i] for it in items) for i in range(comps)]
        acc["max"] = [max(it[i] for it in items) for i in range(comps)]
    chunks["accessors"].append(acc)
    return len(chunks["accessors"]) - 1


def add_anims(js, data, nodemap):
    anims = []
    for name, times, tracks in CLIPS:
        tf = pack(js, data, "f", [(t,) for t in times], 1, "SCALAR", True)
        t2 = pack(js, data, "f", [(times[0],), (times[-1],)], 1, "SCALAR", True)
        an = {"name": name, "channels": [], "samplers": []}
        if name == "dart_throw":
            an["extras"] = {"release_time": RELEASE}
        for j in JOINTS:
            seq = tracks[j]
            qs, prev = [], None
            for loc, q, sc in seq:
                if prev is not None and prev.dot(q) < 0:
                    q = -q
                qs.append(q)
                prev = q
            const = all(max(abs(a - b) for a, b in zip(q, qs[0])) < 1e-5 for q in qs)
            vals = [(q.x, q.y, q.z, q.w) for q in (qs[:1] * 2 if const else qs)]
            an["samplers"].append({"input": t2 if const else tf, "output": pack(js, data, "f", vals, 4, "VEC4"),
                                   "interpolation": "LINEAR"})
            an["channels"].append({"sampler": len(an["samplers"]) - 1, "target": {"node": nodemap[j], "path": "rotation"}})
            if JN[JOINTS.index(j)] == "Hips":
                vals = [tuple(loc) for loc, q, sc in seq]
                an["samplers"].append({"input": tf, "output": pack(js, data, "f", vals, 3, "VEC3"),
                                       "interpolation": "LINEAR"})
                an["channels"].append({"sampler": len(an["samplers"]) - 1,
                                       "target": {"node": nodemap[j], "path": "translation"}})
        anims.append(an)
    return anims


def glb_write(js, data, path):
    while len(data) % 4:
        data.append(0)
    js["buffers"] = [{"byteLength": len(data)}]
    jb = json.dumps(js, separators=(",", ":")).encode()
    jb += b" " * ((4 - len(jb) % 4) % 4)
    out = struct.pack("<III", 0x46546C67, 2, 12 + 8 + len(jb) + 8 + len(data))
    out += struct.pack("<II", len(jb), 0x4E4F534A) + jb + struct.pack("<II", len(data), 0x004E4942) + bytes(data)
    open(path, "wb").write(out)


# clips-only file: the Armature root + the 65 joints with their names, no mesh, no skin
root = next(i for i in range(len(NODES)) if i not in NPAR and any(c in JSET for c in NODES[i].get("children", [])))
keep = [root] + JOINTS
nmap = {o: k for k, o in enumerate(keep)}
nodes = []
for o in keep:
    nd = {k: v for k, v in NODES[o].items() if k in ("name", "translation", "rotation", "scale", "matrix")}
    ch = [nmap[c] for c in NODES[o].get("children", []) if c in nmap]
    if ch:
        nd["children"] = ch
    nodes.append(nd)
cj = {"asset": {"version": "2.0", "generator": "FoxSports B1 dt_anim.py"}, "scene": 0, "scenes": [{"nodes": [0]}],
      "nodes": nodes, "bufferViews": [], "accessors": []}
data = bytearray()
cj["animations"] = add_anims(cj, data, nmap)
cj["extras"] = {"rig": TAG, "clips": {"dart_throw": {"duration": 0.75, "release_time": RELEASE}, "dart_aim": {"duration": 2.0, "loop": True}}}
glb_write(cj, data, OUT)

# verify file: the shipped rig with these two clips instead of its own
vj = json.loads(json.dumps(JS))
vd = bytearray(BIN)
vj["animations"] = add_anims(vj, vd, {j: j for j in JOINTS})
glb_write(vj, vd, VERIFY)
json.dump(EXPECT, open(VERIFY + ".expect.json", "w"))
print("@@DONE", TAG, json.dumps({"clips_bytes": len(open(OUT, "rb").read()), "aim": {k: AIM[k] for k in ("rc_up", "e", "a", "tau", "phi")}, "tier": TIER, "wind": WD,
                                  "clear_throw": round(mins["dart_throw"][0], 4), "clear_aim": round(mins["dart_aim"][0], 4)}))
