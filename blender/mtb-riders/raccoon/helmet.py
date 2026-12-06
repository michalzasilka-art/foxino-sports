import bpy, json, sys, statistics
M = json.load(open(r'C:/Users/micha/Pictures/Claude Folder/Blender Lanes/work/b-tmp/mesh.json'))
im = bpy.data.images.load(r'C:/Users/micha/Pictures/Claude Folder/Blender Lanes/work/b-tmp/rac_color_2048.jpg'); w, h = im.size; px = im.pixels[:]
pos = M['pos']; uv = M['uv']; n = len(pos)
ys = [p[1] for p in pos]; ymax = max(ys)
samp = []
for i in range(n):
    if pos[i][1] < ymax - 0.25: continue
    u, v = uv[i][0], 1 - uv[i][1]
    x = min(w - 1, int(u * w)); y = min(h - 1, int(v * h)); k = (y * w + x) * 4
    r, g, b = px[k], px[k + 1], px[k + 2]
    if r > 0.55 and r > g * 1.4 and g > b: samp.append((r, g, b))
print('HELMET n', len(samp), 'ymax', ymax)
med = [statistics.median(c[j] for c in samp) for j in range(3)]
print('HELMET hex #%02X%02X%02X' % tuple(round(c * 255) for c in med), med)
