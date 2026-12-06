# catlib.py: Mia the cat (MTB slim rider, key `cat`): the joint table and glTF-space helpers (lane A, 2026-12-06).
# Blender coords of the cleaned Tripo mesh: forward -Y, left +X, up +Z, feet on z=0. glTF (scene) = (x, z, -y).
import json, math
from mathutils import Matrix, Vector, Quaternion

P = 'mixamorig:'
# left side + centre joints in Blender coords (metres), placed from cross-sections of the 5M-tri Tripo mesh
J_B = {
    'Hips': (0, -0.035, 0.455), 'Spine': (0, -0.040, 0.510), 'Spine1': (0, -0.045, 0.565), 'Spine2': (0, -0.045, 0.625),
    'Neck': (0, -0.040, 0.705), 'Head': (0, -0.045, 0.765), 'HeadTop_End': (0, -0.030, 0.975),
    'LeftShoulder': (0.025, -0.040, 0.700), 'LeftArm': (0.090, -0.035, 0.735), 'LeftForeArm': (0.222, -0.036, 0.738),
    'LeftHand': (0.345, -0.040, 0.742),
    'LeftHandIndex1': (0.395, -0.058, 0.746), 'LeftHandIndex2': (0.412, -0.060, 0.746), 'LeftHandIndex3': (0.424, -0.061, 0.745), 'LeftHandIndex4': (0.435, -0.062, 0.744),
    'LeftHandMiddle1': (0.400, -0.044, 0.746), 'LeftHandMiddle2': (0.418, -0.045, 0.746), 'LeftHandMiddle3': (0.431, -0.045, 0.745), 'LeftHandMiddle4': (0.443, -0.045, 0.744),
    'LeftHandRing1': (0.398, -0.031, 0.745), 'LeftHandRing2': (0.414, -0.031, 0.745), 'LeftHandRing3': (0.426, -0.031, 0.744), 'LeftHandRing4': (0.437, -0.031, 0.743),
    'LeftHandPinky1': (0.392, -0.020, 0.743), 'LeftHandPinky2': (0.405, -0.019, 0.743), 'LeftHandPinky3': (0.414, -0.019, 0.742), 'LeftHandPinky4': (0.422, -0.019, 0.741),
    'LeftHandThumb1': (0.355, -0.060, 0.738), 'LeftHandThumb2': (0.370, -0.072, 0.738), 'LeftHandThumb3': (0.382, -0.079, 0.739), 'LeftHandThumb4': (0.392, -0.083, 0.739),
    'LeftUpLeg': (0.058, -0.035, 0.435), 'LeftLeg': (0.064, -0.045, 0.255), 'LeftFoot': (0.068, -0.032, 0.075),
    'LeftToeBase': (0.074, -0.110, 0.015), 'LeftToe_End': (0.077, -0.160, 0.015),
}
for k in list(J_B):
    if k.startswith('Left'):
        x, y, z = J_B[k]; J_B['Right' + k[4:]] = (-x, y, z)

PARENT = {'Hips': None, 'Spine': 'Hips', 'Spine1': 'Spine', 'Spine2': 'Spine1', 'Neck': 'Spine2', 'Head': 'Neck', 'HeadTop_End': 'Head'}
for s in ('Left', 'Right'):
    PARENT.update({s + 'Shoulder': 'Spine2', s + 'Arm': s + 'Shoulder', s + 'ForeArm': s + 'Arm', s + 'Hand': s + 'ForeArm',
                   s + 'UpLeg': 'Hips', s + 'Leg': s + 'UpLeg', s + 'Foot': s + 'Leg', s + 'ToeBase': s + 'Foot', s + 'Toe_End': s + 'ToeBase'})
    for f in ('Index', 'Middle', 'Ring', 'Pinky', 'Thumb'):
        PARENT[s + 'Hand' + f + '1'] = s + 'Hand'
        for i in (2, 3, 4):
            PARENT[s + 'Hand' + f + str(i)] = s + 'Hand' + f + str(i - 1)
# the child that gives each bone its direction
PRIMARY = {'Hips': 'Spine', 'Spine': 'Spine1', 'Spine1': 'Spine2', 'Spine2': 'Neck', 'Neck': 'Head', 'Head': 'HeadTop_End'}
for s in ('Left', 'Right'):
    PRIMARY.update({s + 'Shoulder': s + 'Arm', s + 'Arm': s + 'ForeArm', s + 'ForeArm': s + 'Hand', s + 'Hand': s + 'HandMiddle1',
                    s + 'UpLeg': s + 'Leg', s + 'Leg': s + 'Foot', s + 'Foot': s + 'ToeBase', s + 'ToeBase': s + 'Toe_End'})
    for f in ('Index', 'Middle', 'Ring', 'Pinky', 'Thumb'):
        for i in (1, 2, 3):
            PRIMARY[s + 'Hand' + f + str(i)] = s + 'Hand' + f + str(i + 1)

DEFORM = ['Hips', 'Spine', 'Spine1', 'Spine2', 'Neck', 'Head'] + [s + b for s in ('Left', 'Right') for b in
          ('Shoulder', 'Arm', 'ForeArm', 'Hand', 'UpLeg', 'Leg', 'Foot', 'ToeBase')]


def b2g(v):
    return Vector((v[0], v[2], -v[1]))


def g2b(v):
    return Vector((v[0], -v[2], v[1]))


def mat_from(rot3, t):
    M = rot3.to_4x4(); M.translation = Vector(t); return M
