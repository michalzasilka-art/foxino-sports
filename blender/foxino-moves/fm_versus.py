"""python fm_versus.py out.png "fore:0,.1;back:0,.2" views(G D E L R) [width]: Coder 3's own tennis poses (first row, his code run in Node by fm_versus.mjs) over the finished file (second row), the same camera"""
import sys, subprocess; sys.path.insert(0,'.')
from fm_sheet import *
import tempfile; T=tempfile.mkdtemp().replace(chr(92),'/'); spec=sys.argv[2]; subprocess.run(['node',os.path.join(HERE,'fm_versus.mjs'),T,spec],check=True)
A=Athlete(); M=Moves(A,os.path.join(ROOT,OUT['tennis'][0])); meta=json.load(open(T+'/theirs.json')); raw=np.fromfile(T+'/theirs.bin','<f4').reshape(len(meta),-1,3).astype(float)
F=A.r.skins()[0][6][A.keep]; items(A,M.at('ready',0)); pic=_pic[A.body] if '_pic' in globals() else __import__('fm_draw')._pic[A.body]
REST=A.r.skin(*M.at('ready',0))[0][2]; key=np.unique(np.round(REST*2000).astype(int),axis=0,return_inverse=True)[1].ravel()
def norm(V):
    n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); S=np.zeros((key.max()+1,3))
    for j in range(3): np.add.at(S,key[F[:,j]],n)
    S/=np.linalg.norm(S,axis=1,keepdims=True)+1e-9; return S[key]
VW=dict(G=((0,3.0,-7.6),(0,.95,0),17),D=((1.4,1.4,7.4),(0,1.1,0),19),E=((-1.4,1.8,-7.4),(0,1.1,0),19),L=((7.4,1.3,.6),(0,1.0,0),19),R=((-7.4,1.3,.6),(0,1.0,0),19)); W=int(sys.argv[4]) if len(sys.argv)>4 else 200
def draw(V,rk,v): e,l,f=VW[v]; return K.render([(V,norm(V),F,pic,.08)]+racket(*rk),np.array(e,float),np.array(l,float),f,W,int(W*1.15),ss=2,sky=SKY,snow=GRASS)
rows=[]
for part in spec.split(';'):
    n,ts=part.split(':')
    for v in sys.argv[3]:
        a,b=[],[]
        for i,m in enumerate(meta):
            if m['n']!=n: continue
            a.append(draw(raw[i],[np.array(m[q]) for q in 'gyz'],v)); q=M.at(n,m['t'] if not M.h['moves'][n]['loop'] else m['t']%M.h['moves'][n]['T']); b.append(draw((A.r.skin(*q)[0][2]-A.O)*A.k,A.racket(*q),v))
        rows+=[a,b]
K.sheet(sys.argv[1],rows)
