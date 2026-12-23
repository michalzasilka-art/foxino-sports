# does any lens see the back of a face? (that would be a hole in the game)
import bpy,sys,numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector as V
A=sys.argv[sys.argv.index("--")+1:]
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=A[0]); bpy.context.view_layer.update()
rs=np.random.RandomState(1)
for t in sorted({o.name[5:] for o in bpy.data.objects if o.name.startswith("Boat_")}):
    vs,fs,nm=[],[],[]
    for o in bpy.data.objects:
        r=o
        while r.parent and not r.name.startswith("Boat_"): r=r.parent
        if o.type!="MESH" or r.name!="Boat_"+t: continue
        b=len(vs); vs+=[o.matrix_world@v.co for v in o.data.vertices]
        for p in o.data.polygons: fs.append([b+i for i in p.vertices]); nm.append(o.name)
    B=BVHTree.FromPolygons(vs,fs); P=np.array(vs); c=P.mean(0); hit=back=0; W={}; DD=[]; NN=[]
    for _ in range(40000):
        el=rs.uniform(0.02,1.4); az=rs.uniform(0,6.283); o_=V((np.cos(az)*np.cos(el)*12,np.sin(az)*np.cos(el)*14,np.sin(el)*10+0.1)); q=V(P[rs.randint(len(P))]+rs.normal(0,.12,3)); d=(q-o_).normalized()
        h,n,i,_d=B.ray_cast(o_,d)
        if h is None or h.z<0.02: continue
        hit+=1
        if n.dot(d)>0.02:
            p=h
            for _k in range(12):
                p2,n2,i2,_=B.ray_cast(p+d*1e-4,d)
                if p2 is None or n2.dot(d)<-0.0: break
                p=p2
            dist=9 if p2 is None else (p2-h).length
            if dist<0.05: continue
            DD.append(round(dist,2)); NN.append(n.dot(d)); back+=1; k=(nm[i],tuple(np.round((h.x,h.z,-h.y),1))); W[k]=W.get(k,0)+1
    if A[1:] and t==A[1]:
        import collections; print("BYDIST",sorted(DD)[::max(1,len(DD)//12)]); print("DOT",[round(x,2) for x in sorted(NN)[::max(1,len(NN)//12)]])
    print("FRONT",t,"hits",hit,"backs",back,sorted(W.items(),key=lambda q:-q[1])[:6])
