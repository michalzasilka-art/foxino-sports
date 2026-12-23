"""read a skinned GLB (plain or quantised) to world space at rest: gl.load(path) -> dict per primitive; gl.show(...)"""
import json,struct,numpy as np,sys,os
sys.path[:0]=[os.path.dirname(os.path.abspath(__file__))]; import fx_look as K
CT={5120:'i1',5121:'u1',5122:'<i2',5123:'<u2',5125:'<u4',5126:'<f4'}; NC=dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4,MAT4=16); NM={5120:127.,5121:255.,5122:32767.,5123:65535.}
def load(p):
    b=open(p,'rb').read(); n=struct.unpack_from('<I',b,12)[0]; j=json.loads(b[20:20+n]); B=b[28+n:]
    def acc(i):
        a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; t=np.dtype(CT[a['componentType']]); c=NC[a['type']]; st=v.get('byteStride') or c*t.itemsize; o=v.get('byteOffset',0)+a.get('byteOffset',0)
        r=np.lib.stride_tricks.as_strided(np.frombuffer(B,'u1',offset=o)[:(a['count']-1)*st+c*t.itemsize],(a['count'],c*t.itemsize),(st,1)).copy().view(t).reshape(a['count'],c)
        return np.maximum(r/NM[a['componentType']],-1) if a.get('normalized') else r
    L=[]
    for q in j['nodes']:
        if 'matrix' in q: M=np.array(q['matrix'],float).reshape(4,4).T
        else:
            x,y,z,w=q.get('rotation',[0,0,0,1]); R=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]]); M=np.eye(4); M[:3,:3]=R*np.array(q.get('scale',[1,1,1])); M[:3,3]=q.get('translation',[0,0,0])
        L.append(M)
    W=[None]*len(L)
    def go(i,P):
        W[i]=P@L[i]
        for c in j['nodes'][i].get('children',[]): go(c,W[i])
    for r in j['scenes'][j.get('scene',0)]['nodes']: go(r,np.eye(4))
    out=[]
    for i,q in enumerate(j['nodes']):
        if 'mesh' not in q: continue
        for r in j['meshes'][q['mesh']]['primitives']:
            m={k:acc(v) for k,v in r['attributes'].items()}; m['I']=acc(r['indices']).reshape(-1,3).astype(int); P=m['POSITION'].astype(float); Nn=m['NORMAL'].astype(float)
            if 'skin' in q:
                s=j['skins'][q['skin']]; ib=acc(s['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1).astype(float); S=np.array([W[k]@ib[a] for a,k in enumerate(s['joints'])]); w=m['WEIGHTS_0'].astype(float); w/=w.sum(1,keepdims=True); X=(S[m['JOINTS_0'].astype(int)]*w[...,None,None]).sum(1); m['bones']={j['nodes'][k]['name'].split(':')[-1].replace('mixamorig',''):W[k] for k in s['joints']}; m['names']=[j['nodes'][k]['name'] for k in s['joints']]
            else: X=np.tile(W[i],(len(P),1,1))
            m['P']=np.einsum('nij,nj->ni',X[:,:3,:3],P)+X[:,:3,3]; v=np.einsum('nij,nj->ni',X[:,:3,:3],Nn); m['N']=v/np.maximum(np.linalg.norm(v,axis=1,keepdims=True),1e-9); tf=(j['materials'][r['material']].get('pbrMetallicRoughness',{}).get('baseColorTexture') or {}).get('extensions',{}).get('KHR_texture_transform')
            if tf and 'TEXCOORD_0' in m: m['TEXCOORD_0']=m['TEXCOORD_0']*np.array(tf.get('scale',[1,1]))+np.array(tf.get('offset',[0,0]))
            m['name']=q.get('name'); out.append(m)
    return out,j
