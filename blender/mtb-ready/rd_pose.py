# rd_pose.py: build the "ready" (attack position) pose on an imported MTB rider (lane C).
# Works on the Blender scene made by the glTF importer from a decoded *-ride.glb.
# The base is `stand` at t=0 (cranks level, feet and hands on the bike). Hands and feet are pinned
# to their `stand` world matrices with an analytic two-bone IK (explicit elbow / knee direction),
# so the contacts equal stand's.
import bpy, math
from mathutils import Matrix, Vector, Quaternion

P = 'mixamorig:'
CH_BONES = ['Hips', 'LeftUpLeg', 'LeftLeg', 'LeftFoot', 'RightUpLeg', 'RightLeg', 'RightFoot', 'Spine', 'Spine1', 'Spine2',
            'LeftArm', 'LeftForeArm', 'LeftHand', 'Neck', 'Head', 'RightArm', 'RightForeArm', 'RightHand']


def set_action(sc, name, objs=('trick', 'Armature', 'mtb_bike', 'crank', 'pedal_L', 'pedal_R')):
    a = bpy.data.actions[name] if name else None
    for o in sc.objects:
        ad = o.animation_data
        if ad and o.name in objs:
            ad.action = a
            if a:
                sl = [s for s in a.slots if s.identifier == 'OB' + o.name]
                ad.action_slot = sl[0] if sl else None


class Rider:
    def __init__(self, sc, base_clip='stand'):
        self.sc = sc
        self.arm = sc.objects['Armature']
        set_action(sc, base_clip); sc.frame_set(0); bpy.context.view_layer.update()
        pb = self.arm.pose.bones
        for b in pb:
            for c in list(b.constraints):
                b.constraints.remove(c)
        bpy.context.view_layer.update()
        self.base = {b.name: b.matrix_basis.copy() for b in pb}
        self.stand_world = {b.name: (self.arm.matrix_world @ b.matrix).copy() for b in pb}
        self.arm.animation_data.action = None
        self.reset()

    def reset(self):
        for b in self.arm.pose.bones:
            b.matrix_basis = self.base[b.name]
        bpy.context.view_layer.update()

    # ---- world-space edits (armature matrix_world is a rigid transform) ----
    def W(self, bone):
        return self.arm.matrix_world @ self.arm.pose.bones[P + bone].matrix

    def _set_world(self, bone, Mw):
        self.arm.pose.bones[P + bone].matrix = self.arm.matrix_world.inverted() @ Mw
        bpy.context.view_layer.update()

    def _rot_world_q(self, bone, q):
        M = self.W(bone); h = M.translation.copy()
        self._set_world(bone, Matrix.Translation(h) @ q.to_matrix().to_4x4() @ Matrix.Translation(-h) @ M)

    def _rot_world(self, bone, axis_world, ang):
        self._rot_world_q(bone, Quaternion(Vector(axis_world).normalized(), ang))

    def _move_world(self, bone, dv):
        M = self.W(bone).copy(); M.translation = M.translation + Vector(dv)
        self._set_world(bone, M)

    def _aim(self, bone, child, point):
        """rotate `bone` (shortest arc) so the head of `child` lands on `point`."""
        h = self.W(bone).translation.copy(); c = self.W(child).translation.copy()
        q = (c - h).rotation_difference(point - h)
        self._rot_world_q(bone, q)

    def two_bone(self, upper, lower, end, target_world, hint):
        """place end's head at target (world) with the middle joint bending toward `hint`; end keeps target rotation."""
        S = self.W(upper).translation.copy(); E0 = self.W(lower).translation.copy(); T0 = self.W(end).translation.copy()
        a = (E0 - S).length; b = (T0 - E0).length
        T = target_world.translation.copy()
        d = (T - S).length; dd = min(max(d, abs(a - b) + 1e-4), (a + b) * 0.9995)
        u = (T - S).normalized()
        x = (a * a - b * b + dd * dd) / (2 * dd); hh = math.sqrt(max(a * a - x * x, 0.0))
        n = Vector(hint); n = (n - n.dot(u) * u).normalized()
        E = S + u * x + n * hh
        self._aim(upper, lower, E)
        self._aim(lower, end, T)
        M = target_world.copy(); M.translation = self.W(end).translation.copy()
        self._set_world(end, M)
        return (self.W(end).translation - T).length

    def pose(self, p, ph):
        """p: params dict, ph: loop phase 0..1. Forward is -Y, left is +X, up is +Z (Blender world)."""
        self.reset()
        s = 0.5 - 0.5 * math.cos(2 * math.pi * ph)  # absorb 0..1..0 over the loop: 0 = base pose (t=0), 1 = lowest (t=1 s)
        X = (1, 0, 0)
        self._move_world('Hips', (0, p['hip_back'] + p['ab_back'] * s, p['hip_up'] - p['ab_down'] * s))
        sp = p['spine'] + p['ab_spine'] * s       # chest toward the bars (+ about +X pitches forward)
        for bone, w in zip(('Spine', 'Spine1', 'Spine2'), p.get('spine_w', (0.4, 0.35, 0.25))):
            self._rot_world(bone, X, sp * w)
        hd = sp + p['head_up']                    # head up, looking down the trail
        self._rot_world('Neck', X, -hd * 0.45)
        self._rot_world('Head', X, -hd * 0.55)
        err = []
        for side, sg in (('Left', 1), ('Right', -1)):
            eh = p['elbow_hint']; kh = p['knee_hint']
            err.append(self.two_bone(side + 'Arm', side + 'ForeArm', side + 'Hand', self.stand_world[P + side + 'Hand'],
                                     (sg * eh[0], eh[1], eh[2])))
            if p.get('legs_ik', True):
                err.append(self.two_bone(side + 'UpLeg', side + 'Leg', side + 'Foot', self.stand_world[P + side + 'Foot'],
                                         (sg * kh[0], kh[1], kh[2])))
        return max(err)
