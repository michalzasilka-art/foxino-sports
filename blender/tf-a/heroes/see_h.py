"""quick numpy pictures of the heroes at rest:  python see_h.py <out.png> <height> <1V|2P|...[:turned by[:face]]> ..."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "planet5")); A = sys.argv[:]; sys.argv = [A[0], os.devnull, "8"]; import see5 as P, rough_h as R; import numpy as np
im = []
for s in A[3:]:
    q = s.split(":") + ["", ""]; T = []
    for n in R.N:
        if n.name.startswith(q[0] + ":") or n.name == q[0][0] + ":face-" + (q[2] or "soft"): T += P.tris_of(n)
    im.append(P.picture(T, int(A[2]), int(int(A[2]) * .62), float(q[1] or 0), 8, 1.0))
P.save(A[1], np.concatenate(im, 1))
