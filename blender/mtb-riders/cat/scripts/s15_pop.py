# s15_pop.py: knee / elbow popping check on the baked keys: largest per-frame turn of every limb bone (local rotation),
# and the knee / elbow bend angle range (a flip shows as a jump through straight).
import json, sys, math
A = json.load(open(sys.argv[1]))
def ang(a, b):
    d = abs(sum(x * y for x, y in zip(a, b))); return math.degrees(2 * math.acos(min(1.0, d)))
worst = {}
for clip, c in A['clips'].items():
    row = {}
    for k, v in c['keys'].items():
        if not k.endswith('rotation'): continue
        b = k.split(':')[1].split('|')[0]
        if not any(t in b for t in ('UpLeg', 'Leg', 'Foot', 'Arm', 'ForeArm', 'Hand', 'Spine', 'Neck', 'Head')): continue
        m = max([ang(v[i], v[i - 1]) for i in range(1, len(v))] or [0]); row[b] = round(m, 1)
    top = sorted(row.items(), key=lambda kv: -kv[1])[:3]
    bend = {}
    for b in ('LeftLeg', 'RightLeg', 'LeftForeArm', 'RightForeArm'):
        v = c['keys']['mixamorig:' + b + '|rotation']; a_ = [ang(q, [0, 0, 0, 1]) for q in v]
        bend[b] = (round(min(a_)), round(max(a_)))
    print('POP', clip, 'max deg/frame', top, 'bend', bend)
