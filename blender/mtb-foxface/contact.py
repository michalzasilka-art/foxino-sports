# contact.py: hand-to-grip and foot-to-pedal drift of every clip (glTF FK on the decoded GLB), against stand frame 0's contact points
# python contact.py out_dec.glb report.json
import sys, os, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gltflib import GLB, world
g = GLB(sys.argv[1]); N = g.name2node
pairs = [('mixamorig:LeftHand', 'fork_bars'), ('mixamorig:RightHand', 'fork_bars'), ('mixamorig:LeftFoot', 'pedal_L'), ('mixamorig:RightFoot', 'pedal_R')]
def loc(W, a, b):
    return (np.linalg.inv(W[N[b]]) @ W[N[a]][:, 3])[:3] * np.linalg.norm(W[N[b]][:3, 0])   # in the part's frame, metres
st = g.clip('stand'); W0 = world(g, clip=st, t=0.0); ref = {a: loc(W0, a, b) for a, b in pairs}
rep = {}
for an in g.j['animations']:
    c = g.clip(an['name']); T = max(v[0][-1] for ch in c.values() for v in ch.values())
    ts = np.arange(0, T + 1e-6, 1 / 30); worst = {a.split(':')[1]: 0.0 for a, _ in pairs}
    for t in ts:
        W = world(g, clip=c, t=t)
        for a, b in pairs: worst[a.split(':')[1]] = max(worst[a.split(':')[1]], float(np.linalg.norm(loc(W, a, b) - ref[a])))
    rep[an['name']] = {k: round(v * 1000, 2) for k, v in worst.items()}
    print('CONTACT %-15s' % an['name'], ' '.join('%s %6.2f mm' % (k, v) for k, v in rep[an['name']].items()))
hands_on = ['stand', 'pedal', 'tuck', 'pump', 'takeoff', 'air', 'land', 'wobble', 'bush_land', 'idle_start', 'spot_left', 'spot_right', 'look_back', 'trick_tabletop', 'trick_360', 'trick_backflip']
wc = {k: max(rep[c][k] for c in rep if c != 'ready') for k in rep['ready']}
print('CONTACT worst of the 19 clips (mm)', wc)
print('CONTACT ready (mm)', rep['ready'], 'PASS' if all(rep['ready'][k] <= wc[k] + 1e-6 for k in wc) else 'FAIL')
json.dump({'clips': rep, 'worst_19': wc}, open(sys.argv[2], 'w'), indent=1)
