"""python fm_same.py ball|tennis: joint places at some times for fm_same.mjs (delete fm_same.json afterwards)"""
from fm_pack import *
A = Athlete(); M = Moves(A, os.path.join(ROOT, OUT[sys.argv[1]][0])); out = []
for n, m in M.h['moves'].items():
    for u in (0, .13, .37, .61, .9): q = M.at(n, u * m['T']); P, _ = A.r.fk(*q); g, y, z = A.racket(*q); w = {'racket': g + y * SWEET, 'strings': g + y * SWEET + z * .1} if 'grip' in M.h else {}; out.append([n, u * m['T'], {b: [round(float(x), 5) for x in v] for b, v in [*((b, P[A.X[b]]) for b in BONES + ['LeftHandIndex3', 'RightHandThumb3']), *((b, v / A.k + A.O) for b, v in w.items())]}])
json.dump(out, open(os.path.join(HERE, 'fm_same.json'), 'w'))
