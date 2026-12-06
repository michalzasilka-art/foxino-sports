# pops.py : biggest per-key rotation step of each animated bone, raccoon (anim.json) vs hare (hare_dec.glb); flags steps > max(hare*1.5, 12 deg)
import sys, json, math
sys.path.insert(0, r'C:/Users/micha/Pictures/Claude Folder/Main Session/fs-int/blender/mtb-ready')
from rd_lib import Gltf
from mathutils import Quaternion
A = json.load(open('anim.json')); g = Gltf('hare_dec.glb')
def steps(qs):
    out = 0
    for a, b in zip(qs, qs[1:]):
        qa = Quaternion((a[3], a[0], a[1], a[2])); qb = Quaternion((b[3], b[0], b[1], b[2]))
        out = max(out, math.degrees(qa.rotation_difference(qb).angle))
    return out
j = g.j; nodes = j['nodes']; bad = 0; worst = (0, '')
for an in j['animations']:
    name = an['name']; ck = A['clips'][name]['keys']
    for ch in an['channels']:
        if ch['target']['path'] != 'rotation': continue
        nm = nodes[ch['target']['node']]['name'].replace('mixamorig:', '')
        k = nm + '|rotation'
        if k not in ck: continue
        hv = g.acc(an['samplers'][ch['sampler']]['output'])
        hs = steps([list(v) for v in hv]); rs = steps(ck[k])
        if rs - hs > worst[0]: worst = (rs - hs, f'{name} {nm} rac {rs:.1f} hare {hs:.1f}')
        if rs > max(hs * 1.5, 12): bad += 1; print('POP', name, nm, round(rs, 1), 'hare', round(hs, 1))
print('POPS', bad, 'worst excess', worst)
