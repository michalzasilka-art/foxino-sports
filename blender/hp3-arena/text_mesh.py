"""Plain words as flat triangles, for the side picture only (never on a game model).  blender -b -P text_mesh.py -- out.npz "word" "word" ..."""
import sys
import bpy
import numpy as np
out, *words = sys.argv[sys.argv.index('--') + 1:]
D = {}
for i, w in enumerate(words):
    c = bpy.data.curves.new(f't{i}', 'FONT')
    c.body, c.size, c.resolution_u, c.offset = w, 1.0, 4, .012
    o = bpy.data.objects.new(f't{i}', c)
    bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    m = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    m.calc_loop_triangles()
    D[w + '|V'] = np.array([v.co[:2] for v in m.vertices], 'f4')
    D[w + '|F'] = np.array([t.vertices[:] for t in m.loop_triangles], 'u4')
np.savez(out, **D)
print('TEXT', {w: (len(D[w + '|F']), round(float(D[w + '|V'][:, 0].max()), 2)) for w in words})
