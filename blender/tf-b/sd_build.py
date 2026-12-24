# sd_build.py <out folder> [name,name]: builds the raw GLB files (both distances) and prints a table of triangles and sizes. Run it with Blender's python.exe
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sd_lib as K, sd_diner, sd_cook
try: import sd_food
except ImportError: sd_food = None
out = sys.argv[1]; only = sys.argv[2].split(',') if len(sys.argv) > 2 else None; os.makedirs(out, exist_ok=True)
def far(n):
    return K.Node(n.name + '_LOD1' if '_' not in n.name else n.name.replace('_', '_LOD1_', 1), n.parts, n.at, [far(k) for k in n.kids])
for name, mod in (('diner', sd_diner), ('food', sd_food), ('alive', sd_cook)):
    if not mod: continue
    nodes, tab = [], []
    for f in mod.PIECES:
        t = time.time(); K.L = 0; a = f()
        if only and a.name not in only: continue
        K.L = 1; b = f(); b = K.Node(b.name + '_low', b.parts) if name == 'alive' else far(b); K.L = 0; nodes += [a, b]; bb = a.boxed(); tab.append((a.name, a.tris(), b.tris(), bb))
        print('BUILT %-12s %5d %5d   x %6.2f %6.2f  y %6.2f %6.2f  z %6.2f %6.2f  %.1f s' % (a.name, a.tris(), b.tris(), bb[0][0], bb[1][0], bb[0][1], bb[1][1], bb[0][2], bb[1][2], time.time() - t), flush=True)
    if nodes: K.write(os.path.join(out, name + '-raw.glb'), nodes); print('TOTAL', name, sum(t[1] for t in tab), sum(t[2] for t in tab))
