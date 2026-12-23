"""ULTRA rivals, step 3: python rv_glb.py <work> rob|bear|hare <out.glb>   today's rider (uncompressed) stays inside as Body_LOD1 and Gear_LOD1: every point as it was, without its clips, the picture of the body in the colours of the fine one (rv_lod.py); beside it on the same skeleton: Body (the finer body with its picture, 1536 wide) and Gear (M_ToyShiny, M_ToyCloth, colours at the points)"""
import sys; from ru_glb import *; import rv_body as RB
NAME = dict(rob='RobU', bear='BrunoU', hare='HollyU'); PX = 1536
def picture(who, D):
    import OpenImageIO as oiio
    f = f'{D}/{who}-u.webp'; b = oiio.ImageBuf(f'{D}/riv/{who}-mtb.jpeg'); s = oiio.ImageBufAlgo.resize(b, filtername='lanczos3', roi=oiio.ROI(0, PX, 0, PX, 0, 1, 0, 3)); s.specmod().attribute('Compression', 'webp:86'); assert s.write(f, 'uint8'), s.geterror(); return f
def main(D, who, out):
    r = R.Rider(f'{D}/{who}-full.glb'); j = json.loads(json.dumps(r.j)); d = [r.bin[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']] for v in j['bufferViews']]; j.pop('animations', None); [v.pop('byteOffset', 0) for v in j['bufferViews']]; j, d = thin(j, d); names = [x.get('name', '') for x in j['nodes']]; root = j['scenes'][0]['nodes'][0]
    for n in ('Body', 'Gear'): j['nodes'][names.index(n)]['name'] = n + '_LOD1'
    for m in j['materials']: m.pop('doubleSided', None)          # near, today's model only throws the shadow, from its far side: no dots of shadow on the new figure
    r.skins(); J, nm = joints(r); assert abs(world(r, r.T0, r.R0) @ r.IBM - np.eye(4)).max() < 1e-4, 'the skin is not in its rest pose'
    G = Glb(j, d); Q = np.load(f'{D}/{who}-body.npz'); V, N, F, C, W, uv, sh, nb = [Q[k] for k in ('V', 'N', 'F', 'C', 'W', 'uv', 'shiny', 'nb')]; nb = int(nb); assert list(Q['J']) == nm; top = np.argsort(-W, 1)[:, :4]; w4 = np.take_along_axis(W, top, 1); lost = 1 - w4.sum(1).min(); w4 = np.where(w4 > 1e-4, w4, 0); w4 /= w4.sum(1, keepdims=True); top = np.where(w4 > 0, top, 0)
    lod = open(f'{D}/{who}-lod.webp', 'rb').read(); im = j['images'][0]; d[im['bufferView']] = lod; j['bufferViews'][im['bufferView']]['byteLength'] = len(lod); im['mimeType'] = 'image/webp'; [t.update(extensions=dict(EXT_texture_webp=dict(source=t.pop('source')))) for t in j['textures'] if t.get('source') == 0]          # the light model in the colours of the fine one (rv_lod.py)
    webp = picture(who, D); j['bufferViews'].append(dict(buffer=0, byteLength=os.path.getsize(webp))); d.append(open(webp, 'rb').read()); j['images'].append(dict(name=NAME[who], bufferView=len(d) - 1, mimeType='image/webp')); j['textures'].append(dict(**({'sampler': 0} if j.get('samplers') else {}), extensions=dict(EXT_texture_webp=dict(source=len(j['images']) - 1)))); m0 = len(j['materials']); pbr = dict(metallicFactor=0, roughnessFactor=.75)
    j['materials'] += [dict(name=NAME[who], doubleSided=True, pbrMetallicRoughness=dict(pbr, baseColorTexture=dict(index=len(j['textures']) - 1))), dict(name='M_ToyShiny', pbrMetallicRoughness=dict(pbr, roughnessFactor=.4)), dict(name='M_ToyCloth', doubleSided=True, pbrMetallicRoughness=dict(pbr, roughnessFactor=.9))]
    j['extensionsUsed'] = sorted({*j.get('extensionsUsed', []), 'EXT_texture_webp'}); tot = 0
    def prim(f, mat, pic=False):
        nonlocal tot
        u, i = np.unique(f, return_inverse=True); tot += len(u); at = dict(POSITION=G.put(V[u].astype(np.float32), 'VEC3', target=34962, mm=True), NORMAL=G.put(RB.unit(N[u]).astype(np.float32), 'VEC3', target=34962), COLOR_0=G.put((np.clip(np.c_[C[u], np.ones(len(u))], 0, 1) * 65535 + .5).astype(np.uint16), 'VEC4', True, 34962), JOINTS_0=G.put(top[u].astype(np.uint8), 'VEC4', target=34962), WEIGHTS_0=G.put(w4[u].astype(np.float32), 'VEC4', target=34962))
        if pic: at['TEXCOORD_0'] = G.put(uv[u].astype(np.float32), 'VEC2', target=34962)
        return dict(attributes=at, indices=G.put(i.reshape(-1).astype(np.uint32), 'SCALAR', target=34963), material=mat)
    j['meshes'] += [dict(name='Body', primitives=[prim(F[nb:], m0, True)]), dict(name='Gear', primitives=[prim(F[:nb][sh[:nb]], m0 + 1), prim(F[:nb][~sh[:nb]], m0 + 2)])]; k = len(j['nodes']); j['nodes'] += [dict(name='Body', mesh=len(j['meshes']) - 2, skin=0), dict(name='Gear', mesh=len(j['meshes']) - 1, skin=0)]; j['nodes'][root]['children'] += [k, k + 1]; G.save(out); print(os.path.basename(out), 'new', len(F), 'triangles', tot, 'points; weights cut off at most', round(float(lost), 3), 'picture', os.path.getsize(webp) // 1024, 'KB, file', os.path.getsize(out) // 1024, 'KB')
if __name__ == '__main__': main(*sys.argv[1:])
