"""python build_neon.py <out.glb> <out.json>     planet 7, NEON CANYON: all pieces"""
import neon_lib as K
from neon_lib import *
import importlib, os
for m in ("moth", "traffic", "canyon", "station") + (("rough_b",) if os.environ.get("ROUGH") else ()):
    try: importlib.import_module(m)
    except ModuleNotFoundError as e:
        if e.name != m: raise
def info():
    J = {}
    for n in K.N:
        V = []
        def walk(q, o, M):
            o = o + M @ np.array(q.at, float); M = M @ turn_of(q.name)
            for p in q.parts: V.append(np.array(p.V) @ M.T + o)
            for k in q.kids: walk(k, o, M)
        walk(n, np.zeros(3), np.eye(3)); V = np.concatenate(V); J[n.name] = {"tris": n.count(), "min": [round(float(x), 3) for x in V.min(0)], "max": [round(float(x), 3) for x in V.max(0)], **({"kids": [k.name for k in n.all()[1:]]} if n.kids else {}), **n.info}
    return J
if __name__ == "__main__":
    names = [q.name for n in K.N for q in n.all()]; assert len(set(names)) == len(names), [n for n in names if names.count(n) > 1]
    size = write_glb(sys.argv[1], K.N); turns(sys.argv[1]); J = info(); open(sys.argv[2], "w", encoding="utf8", newline="\n").write("{\n" + ",\n".join(f' {json.dumps(k)}: {json.dumps(v)}' for k, v in J.items()) + "\n}\n"); print(size, len(K.N), "pieces", len(names), "nodes")
