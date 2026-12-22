import numpy as np
src=open('shot.py').read(); a=src.index('def basis'); b=src.index('def solve'); unit=lambda v: np.asarray(v,float)/np.linalg.norm(v); exec(src[a:b])
S=.3; asp=780/1688
def fit(eye,fov,roll,a,wa,q=(.35,.1)):
    q=np.array(q,float); f=lambda q: screen(a,eye,basis(q[0],q[1],roll),fov,asp)-wa
    for _ in range(80):
        e=f(q); J=np.stack([(f(q+np.eye(2)[i]*1e-4)-e)/1e-4 for i in range(2)],1); q=q-np.linalg.solve(J,e)*.6
    return q
for ex in (2.6,3.4,4.2):
  for fx,fy in ((8.4,12.0),(7.8,12.5),(7.8,14)):
    for roll in (-8,-13,-18):
        eye=np.array([ex,0,1.5]); fov=67; F=np.array([fx,fy,12.1-S*fy]); r=np.radians(roll); q=fit(eye,fov,r,F,(.58,.25)); B=basis(q[0],q[1],r); P=lambda *p: '%.2f,%.2f'%tuple(screen(p,eye,B,fov,asp))
        print(ex,(fx,fy),roll,'px %d'%(1.3/np.linalg.norm(F-eye)*1688/2/np.tan(np.radians(fov/2))),'gate foot L/R',P(-8,50,-15),P(8,50,-15),'top',P(-6,50,1),P(6,50,1),'lip',P(9.8,fy,7-S*fy),'floor10',P(0,10,-3),'foot8',P(2.6,8,-2.4),'leftlip30',P(-9.8,30,-2),'leftfoot25',P(-2.6,25,-7.5))
