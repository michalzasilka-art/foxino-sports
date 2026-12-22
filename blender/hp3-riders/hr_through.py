"""Goes any part of him through the board? python hr_through.py <rider.glb> [clip,clip]   Fingers that wrap round the edge in a grab are normal (up to about 200 points, only hands); head, neck and chest never are."""
from hr_draft import *
# which parts of him go through the board: points under the deck, inside the outline, not of the feet
def through(r,TT,RR,body,ix,hw=.128,hl=.36,deck=.006):
    U=next(v for i,_,v,_,_ in r.skin(TT,RR) if i==body); P,Q=r.fk(TT,RR); b=ix['Board']; q=qmul(Q[b],qinv(Q0)); L=qrot(qinv(q),U-P[b]); L=L; m=(np.abs(L[:,0])<hl)&(np.abs(L[:,2])<hw)&(L[:,1]<deck)&(L[:,1]>-.16)&KEEP; return m,L
r=Rider(sys.argv[1]); r.skins(); ix={k.split(':')[-1].replace('mixamorig',''):i for k,i in r.ix.items()}; s=max(r._s,key=lambda q:len(q[2])); body=s[0]; nm=[r.name[q].split(':')[-1].replace('mixamorig','') for q in r.J]; dom=np.array(nm)[s[4][np.arange(len(s[4])),s[5].argmax(1)]]; KEEP=np.array([not('Foot' in d or 'Toe' in d or d=='Board') for d in dom]); Q0=r.fk(r.T0,r.R0)[1][ix['Board']]
for c in (sys.argv[2].split(',') if len(sys.argv)>2 else r.clips):
    T_=r.dur(c); n=max(8,int(T_*30)); o=[]
    for i in range(n+1):
        m,L=through(r,*r.sample(c,T_*i/n),body,ix)
        if m.sum()>3: d,k=np.unique(dom[m],return_counts=True); j=np.argsort(-k)[:3]; o.append((round(T_*i/n,2),int(m.sum()),round(float(-L[m][:,1].min()*1330)),[(d[x],int(k[x])) for x in j]))
    if o and "Foot" not in str(o[0]): w=max(o,key=lambda q:q[1]); print('%-16s from %.2f to %.2f s, worst %.2f s: %d points, %d mm deep %s'%(c,o[0][0],o[-1][0],w[0],w[1],w[2],w[3]))
