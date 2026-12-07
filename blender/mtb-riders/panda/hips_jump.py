# hips_jump.py: how far the Hips joint moves between samples (30/s), in the bike's frame and in bike lengths (divided by the bike
# scale, so hare and the rider compare), per clip. Flags rider steps that are much bigger than hare's on the same step: a pop.
#   blender -b --factory-startup -P hips_jump.py -- <hare_dec.glb> <ride_dec.glb>
import sys, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', '..', 'mtb-ready'))
from rd_lib import Gltf, world
from surf import P, np4
a = sys.argv[sys.argv.index('--') + 1:]
def path(g, clip, n):
    S = g.j['nodes'][g.node('mtb_bike')].get('scale', [1])[0]
    dur = max(float(clip[k][0][-1]) for k in clip); m = int(round(dur * 30)) + 1; out = []
    for i in range(m):
        t = min(dur, i / 30.0); c = {}
        b = np4(world(g, clip, g.node('mtb_bike'), t, c)); h = np4(world(g, clip, g.node(P + 'Hips'), t, c))
        out.append((np.linalg.inv(b) @ h)[:3, 3])    # bike-local = already divided by the bike scale
    return np.array(out) * 1000
H = Gltf(a[0]); R = Gltf(a[1])
for an in H.j['animations']:
    n = an['name']; ph = path(H, H.clip(n), n); pr = path(R, R.clip(n), n)
    sh = np.linalg.norm(np.diff(ph, axis=0), axis=1); sr = np.linalg.norm(np.diff(pr, axis=0), axis=1)
    pops = [(i, round(float(sr[i]), 0), round(float(sh[i]), 0)) for i in range(len(sr)) if sr[i] > max(1.5 * sh[i], sh[i] + 30)]
    print('HJ %-15s ride max step %5.0f  hare max step %5.0f  pops %s' % (n, sr.max(), sh.max(), pops[:8]))
