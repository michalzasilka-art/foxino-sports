# cl_rig.py - pose solver for the climb-*.glb rigs (B1 lane A, Summit Club climbing clips).
# World space of the file as Blender imports it: the climber faces -Y (the wall), +X is HIS LEFT, +Z up.
# A pose is a dict of plain numbers (see BASE); solve() turns it into world turns, positions and one uniform
# scale per bone. Arms: 2-bone IK with a stretch (uniform scale on the arm, undone at the hand);
# legs: 2-bone IK, knee side from a pole. Hinges come from the rest pose, so elbows and knees cannot bend backwards.
import bpy, math
from mathutils import Vector, Matrix, Quaternion

P = "mixamorig:"
I3 = Matrix.Identity(3)
LAST = None
EASE = False                            # cl_moves turns it on for the climbers whose wrists come near a half turn (Rob, Holly)
SIDES = (("L", "Left", 1.0), ("R", "Right", -1.0))


def rot(axis, deg):
    return Matrix.Rotation(math.radians(deg), 3, Vector(axis).normalized())


def pitch(d): return rot((1, 0, 0), d)     # + leans to the wall, - tips the face up / the chest back
def tilt(d): return rot((0, 1, 0), d)      # + leans to HIS LEFT
def yaw(d): return rot((0, 0, 1), d)       # + turns to HIS LEFT


def frame(y, n):
    y = y.normalized()
    x = (n - y * n.dot(y)).normalized()
    return Matrix((x, y, x.cross(y))).transposed()


def slerp(a, b, k):
    return a.to_quaternion().slerp(b.to_quaternion(), k).to_matrix()


# hx hy hz: hips offset (m, file units); h*: pelvis, s*: spine (shared), n*: head, all world angles in degrees
# per side: a?: hand (wrist) place, g?: 1 = gripping, 0 = loose; c?: clavicle up, u?: shoulder shrug (m along the reach)
# f?: ankle place, q?: foot pitch (+ toes up), y?: foot turned out, k?: knee out (0 to the wall .. 1 straight out to the side)
BASE = dict(hx=0.0, hy=0.0, hz=0.0, hyaw=0.0, hpitch=0.0, htilt=0.0, syaw=0.0, spitch=0.0, stilt=0.0,
            nlook=0.0, nturn=0.0, ntilt=0.0)
SIDE_KEYS = ("ax", "ay", "az", "g", "c", "u", "fx", "fy", "fz", "q", "y", "k", "m", "b", "o", "w", "j", "i", "e")
# w?: the loose hand flops (degrees); j?: 1 = the palm presses down on a ledge; the ice axe: m? 1 = the hand holds it by the shaft (0: no axe), b?: how far the axe is swung back over the shoulder, o?: leaned out (degrees); i?: the foot tips sideways with the leg (world tilt, for a body that swings out)
for _k in ("mL", "mR", "bL", "bR", "oL", "oR", "wL", "wR", "jL", "jR", "iL", "iR", "eL", "eR"):
    BASE[_k] = 0.0
FLIP = {"hx", "hyaw", "htilt", "syaw", "stilt", "nturn", "ntilt"}


def mirror(p):
    """the same pose for the other side"""
    o = {}
    for k, v in p.items():
        if k in FLIP:
            o[k] = -v
        elif k[-1] in "LR" and k[:-1] in SIDE_KEYS:
            o[k[:-1] + ("R" if k[-1] == "L" else "L")] = -v if k[:-1] in ("ax", "fx", "i") else v
        else:
            o[k] = v
    return o


class Rig:
    def __init__(self, src):
        global LAST
        LAST = self                             # (cl_five asks the rig itself where a shoulder is)
        for o in list(bpy.data.objects):
            bpy.data.objects.remove(o)
        bpy.ops.import_scene.gltf(filepath=src)
        self.arm = arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
        if arm.animation_data:
            arm.animation_data.action = None
        for pb in arm.pose.bones:
            pb.matrix_basis = Matrix()
            pb.rotation_mode = "QUATERNION"
        bpy.context.view_layer.update()
        self.mw = mw = arm.matrix_world.copy()
        BN = {b.name[len(P):]: b for b in arm.data.bones}
        self.H0 = {n: mw @ b.head_local for n, b in BN.items()}
        self.M0 = {n: mw @ b.matrix_local for n, b in BN.items()}
        self.R3 = {n: m.to_3x3().normalized() for n, m in self.M0.items()}
        self.PAR = {n: (b.parent.name[len(P):] if b.parent else None) for n, b in BN.items()}

        def depth(n):
            d = 0
            while self.PAR[n]:
                n, d = self.PAR[n], d + 1
            return d
        self.ORDER = sorted(BN, key=depth)
        H0 = self.H0
        self.SPINE = [n for n in ("Spine", "Spine1", "Spine2") if n in BN]
        self.body = max((o for o in bpy.data.objects if o.type == "MESH" and any(m.type == "ARMATURE" for m in o.modifiers)),
                        key=lambda o: len(o.data.vertices))
        self.h0 = H0["Hips"].z
        self.AL, self.LL, self.PALM, self.FING, self.CURL, self.TOE = {}, {}, {}, {}, {}, {}
        for s, S, sg in SIDES:
            self.AL[s] = ((H0[S + "ForeArm"] - H0[S + "Arm"]).length, (H0[S + "Hand"] - H0[S + "ForeArm"]).length)
            self.LL[s] = ((H0[S + "Leg"] - H0[S + "UpLeg"]).length, (H0[S + "Foot"] - H0[S + "Leg"]).length)
            f = (H0[S + "HandMiddle1"] - H0[S + "Hand"]).normalized()
            r = (H0[S + "HandIndex1"] - H0[S + "HandPinky1"]).normalized()
            pn = (r.cross(f) if s == "R" else f.cross(r)).normalized()
            self.FING[s], self.PALM[s] = f, pn
            t = H0[S + "Toe_End"] - H0[S + "Foot"]
            self.TOE[s] = Vector((t.x, t.y, 0)).normalized()
            c = []
            for fn, ang in (("Index", 1.0), ("Middle", 1.0), ("Ring", 1.0), ("Pinky", 1.0), ("Thumb", 0.5)):
                for i in (1, 2, 3):
                    n, m = "%sHand%s%d" % (S, fn, i), "%sHand%s%d" % (S, fn, i + 1)
                    if n in BN and m in BN:
                        c.append((n, (H0[m] - H0[n]).normalized().cross(pn).normalized(), ang))
            self.CURL[s] = c
        # the axe in the hand, at rest: X along the shaft to the head, Y along the pick
        self.AXE = {}
        for s, S, sg in SIDES:
            o = bpy.data.objects.get("IceAxe_" + s)
            if o:
                self.AXE[s] = o.matrix_world.to_3x3().normalized()
            else:                                       # (as the game puts the axe into a hand: the shaft along the knuckles, the pick with the fingers)
                f = self.FING[s]
                k = H0[S + "HandIndex1"] - H0[S + "HandPinky1"]
                k = (k - f * k.dot(f)).normalized()
                self.AXE[s] = Matrix((k, f, k.cross(f))).transposed()

    def fk(self, D, off, K):
        G, Hp, S = {}, {}, {}
        for n in self.ORDER:
            p = self.PAR[n]
            Gp, Sp = (G[p], S[p]) if p else (I3, 1.0)
            G[n] = Gp @ D.get(n, I3)
            S[n] = K[n] if n in K else Sp           # K: world scale from this bone on
            Hp[n] = (Hp[p] + Gp @ (self.H0[n] - self.H0[p]) * Sp + D.get(("t", n), Vector())) if p else (self.H0[n] + off)
        return G, Hp, S

    def solve(self, p, rise=0.0, smax=1.68, lmax=1.0):
        """rise: how far the root is up (m, file units); hands and feet are given in the wall's space, the body in the root's"""
        H0, D, K, info = self.H0, {}, {}, {}
        up = Vector((0, 0, rise))
        D["Hips"] = yaw(p["hyaw"]) @ tilt(p["htilt"]) @ pitch(p["hpitch"])
        ns = len(self.SPINE)
        sp = yaw(p["syaw"] / ns) @ tilt(p["stilt"] / ns) @ pitch(p["spitch"] / ns)
        for n in self.SPINE:
            D[n] = sp
        off = Vector((p["hx"], p["hy"], p["hz"]))
        G, Hp, S = self.fk(D, off, K)
        gs = G[self.SPINE[-1]]
        gt = yaw(p["nturn"]) @ tilt(p["ntilt"]) @ pitch(-p["nlook"])
        gn = slerp(gs, gt, 0.5)
        D["Neck"] = gs.transposed() @ gn
        D["Head"] = gn.transposed() @ gt
        for s, SS, sg in SIDES:
            D[SS + "Shoulder"] = tilt(-sg * p["c" + s])
        G, Hp, S = self.fk(D, off, K)
        for s, SS, sg in SIDES:
            a, b, c = SS + "Arm", SS + "ForeArm", SS + "Hand"
            T = Vector((p["ax" + s], p["ay" + s], p["az" + s])) - up
            A = Hp[a]
            g = p["g" + s]
            v = T - A
            sh = v.normalized() * p["u" + s]
            D[("t", a)] = sh
            A = A + sh
            v = T - A
            d = v.length
            l1, l2 = self.AL[s]
            k = min(max(1.0, d / (0.985 * (l1 + l2))), smax)
            info["reach" + s] = d / (l1 + l2)
            info["sh" + s], info["len" + s] = A.copy(), l1 + l2
            info["miss" + s] = max(0.0, d - 0.9995 * k * (l1 + l2))
            l1, l2 = l1 * k, l2 * k
            K[a] = k
            K[c] = 1.0 + 0.3 * (k - 1.0)            # (the hand hardly grows)
            u = v.normalized()
            dc = max(min(d, 0.9995 * (l1 + l2)), abs(l1 - l2) + 0.004)
            aa = (l1 * l1 - l2 * l2 + dc * dc) / (2 * dc)
            hh = math.sqrt(max(l1 * l1 - aa * aa, 1e-12))
            pole = Vector((sg * 0.75, 0.35, -0.55)).lerp(Vector((sg * 0.62, 0.78, 0.1)), 1 - g * (1 - p["j" + s]))
            if p.get("e" + s):                          # e? 1 = the elbow keeps its side of the chest (he lies in the wind)
                pole = slerp(I3, gs, p["e" + s]) @ pole
            pp = (pole - u * pole.dot(u)).normalized()
            E, W = A + u * aa + pp * hh, A + u * dc
            nt = (-pp).cross(u).normalized() * -1.0
            ur, fr = H0[b] - H0[a], H0[c] - H0[b]
            nr = ur.cross(fr).normalized()
            nt = (E - A).cross(W - E).normalized() if hh > 1e-4 else pp.cross(u).normalized() * -1.0
            gu = frame(E - A, nt) @ frame(ur, nr).transposed()
            gf = frame(W - E, nt) @ frame(fr, nr).transposed()
            fd = Vector((sg * 0.10, -0.42, 0.9)).normalized()         # gripping: fingers up over the hold, palm to the wall
            pn = Vector((0, -0.9, -0.42))
            grip = frame(fd, pn) @ frame(self.FING[s], self.PALM[s]).transposed()
            if p["j" + s] > 0:                       # pressing: palm down on the top, fingers to the wall and a bit inward
                grip = slerp(grip, frame(Vector((-sg * 0.35, -0.93, 0.05)), Vector((0, -0.12, -1))) @ frame(self.FING[s], self.PALM[s]).transposed(), p["j" + s])
            gh = slerp(gf, grip, g)
            if p["w" + s]:
                gh = tilt(sg * p["w" + s]) @ gh
            if p["m" + s] > 0:
                sw = pitch(-p["b" + s]) @ tilt(sg * p["o" + s])
                sh, pk = sw @ Vector((0, -0.3, 0.954)), sw @ Vector((0, -0.954, -0.3))
                gh = slerp(gh, Matrix((sh, pk, sh.cross(pk))).transposed() @ self.AXE[s].inverted(), p["m" + s])
            # half of the wrist's roll goes to the forearm (no candy-wrap at the wrist)
            ax = (W - E).normalized()
            q = (gh @ gf.transposed()).to_quaternion()
            tw = 2 * math.atan2(Vector((q.x, q.y, q.z)).dot(ax), q.w)
            tw = (tw + math.pi) % (2 * math.pi) - math.pi
            info["twist" + s] = math.degrees(tw)
            fade = min(1.0, max(0.0, (math.pi - abs(tw)) / 0.9)) if EASE else 1.0         # (nothing to share where the turn could go either way: no flip there)
            tw = max(-1.6, min(1.6, tw)) * fade * fade * (3 - 2 * fade)
            gf2 = Matrix.Rotation(0.5 * tw, 3, ax) @ gf
            gp = G[SS + "Shoulder"]
            D[a] = gp.transposed() @ gu
            D[b] = gu.transposed() @ gf2
            D[c] = gf2.transposed() @ gh
            curl = 14.0 + 22.0 * max(g, p["m" + s])
            for n, cax, w in self.CURL[s]:
                D[n] = Matrix.Rotation(math.radians(curl * w), 3, cax)
            info["elbow" + s] = math.degrees((E - A).angle(W - E))
            # legs
            a, b, c = SS + "UpLeg", SS + "Leg", SS + "Foot"
            T = Vector((p["fx" + s], p["fy" + s], p["fz" + s])) - up
            A = Hp[a]
            l1, l2 = self.LL[s]
            v = T - A
            d = v.length
            L0 = l1 + l2
            x = d / L0                                       # soft end: near full length the knee eases into straight, it never snaps
            sx = x if x < 0.97 else 0.97 + 0.0285 * (1 - math.exp(-(x - 0.97) / 0.0285))
            k = min((x / sx * L0 - l2) / l1, lmax)          # (the thigh only: a longer shin shows as a thin stick over the shoe)
            info["legreach" + s] = x
            info["legk" + s] = k
            K[a], K[b] = k, 1.0
            l1 = l1 * k
            u = v.normalized()
            dc = max(min(d, sx * (l1 + l2)), 0.42 * L0)
            info["legmiss" + s] = abs(dc - d)
            aa = (l1 * l1 - l2 * l2 + dc * dc) / (2 * dc)
            hh = math.sqrt(max(l1 * l1 - aa * aa, 1e-12))
            kk = p["k" + s]
            pole = Vector((sg * math.sin(kk * math.pi / 2), -math.cos(kk * math.pi / 2), 0.15))
            pp = (pole - u * pole.dot(u)).normalized()
            E, W = A + u * aa + pp * hh, A + u * dc
            nt = pp.cross(u).normalized()
            ur, fr = H0[b] - H0[a], H0[c] - H0[b]
            nr = ur.cross(fr).normalized()
            if nr.x < 0:                                              # the kneecap's hinge points to HIS LEFT on both legs: the knee opens to the front
                nr = -nr
            gth = frame(E - A, nt) @ frame(ur, nr).transposed()
            gsh = frame(W - E, nt) @ frame(fr, nr).transposed()
            foot = tilt(p["i" + s]) @ yaw(sg * p["y" + s]) @ pitch(-p["q" + s])
            ax = (W - E).normalized()                                 # the ankle: hardly twists about the shin (free to 20, never past 32 degrees)
            q = (foot @ gsh.transposed()).to_quaternion()
            tw = 2 * math.atan2(Vector((q.x, q.y, q.z)).dot(ax), q.w)
            tw = math.degrees((tw + math.pi) % (2 * math.pi) - math.pi)
            t2 = tw if abs(tw) < 20 else math.copysign(20 + 12 * math.tanh((abs(tw) - 20) / 12), tw)
            info["ankle" + s], info["ankle0" + s] = t2, tw
            foot = Matrix.Rotation(math.radians(t2 - tw), 3, ax) @ foot
            D[a] = G["Hips"].transposed() @ gth
            D[b] = gth.transposed() @ gsh
            D[c] = gsh.transposed() @ foot
            info["knee" + s] = math.degrees((E - A).angle(W - E))
        G, Hp, S = self.fk(D, off, K)
        return D, G, Hp, S, off, info

    def apply(self, D, S, off):
        """put a solved pose on the Blender rig"""
        for n in self.ORDER:
            pb, R = self.arm.pose.bones[P + n], self.R3[n]
            p = self.PAR[n]
            pb.rotation_quaternion = (R.transposed() @ D.get(n, I3) @ R).to_quaternion()
            k = S[n] / (S[p] if p else 1.0)
            pb.scale = (k, k, k)
            loc = off if n == "Hips" else None
            if ("t", n) in D:
                pg = self._G[p]
                loc = pg.transposed() @ D[("t", n)] / S[p]
            pb.location = (R.transposed() @ loc) if loc is not None else Vector()
        bpy.context.view_layer.update()

    def show(self, p, rise=0.0, **kw):
        D, G, Hp, S, off, info = self.solve(p, rise, **kw)
        self._G = G
        self.apply(D, S, off)
        return G, Hp, S, info
