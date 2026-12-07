import sys, json
sys.path.insert(0, r'C:/Users/micha/Pictures/Claude Folder/Blender Lanes/work/b-wt3/blender/mtb-ready')
sys.path.insert(0, r'C:/Users/micha/Pictures/Claude Folder/Blender Lanes/work/b-tmp/s')
from rd_lib import Gltf
import numpy as np
from surf import BikeGeo, SEAT_AX, saddle_sel
T='C:/Users/micha/Pictures/Claude Folder/Blender Lanes/work/b-tmp/'
g=Gltf(T+'hare_dec.glb'); pts=json.load(open(T+'hare_points.json'))
G=BikeGeo(g,pts)
V=G.local['frame']; Tr=G.tris['frame']
sel=saddle_sel(V)
print('saddle sel n',sel.sum(),'y range',V[sel,1].min(),V[sel,1].max())
# seat-tube top region: verts within 0.03 of the seat tube axis line through BB
BB=np.array([0,-0.11765884,0.06753438]); SD=SEAT_AX
d=V-BB; along=d@SD; perp=np.linalg.norm(d-np.outer(along,SD),axis=1)
m=(perp<0.03)&(along>0.15)
for a_ in np.unique(np.round(along[m],3)):
    mm=m&(np.abs(along-a_)<0.0006)
    print('along %.3f n %d perp %.4f..%.4f y %.4f..%.4f sel %d'%(a_,mm.sum(),perp[mm].min(),perp[mm].max(),V[mm,1].min(),V[mm,1].max(),sel[mm].sum()))
ST=np.array(pts['points']['saddleTop']); print('ST',ST,'along',(ST-BB)@SD)
# saddle underside lowest along SD
sv=V[sel]; print('sel along min %.4f'%(((sv-BB)@SD).min()))
fb=G.local['fork_bars']; print('fork_bars local y range',fb[:,1].min(),fb[:,1].max())
