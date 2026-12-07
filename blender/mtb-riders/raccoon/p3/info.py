import sys, json, math
sys.path.insert(0, r'C:/Users/micha/Pictures/Claude Folder/Blender Lanes/work/b-wt3/blender/mtb-ready')
from rd_lib import Gltf, world
import numpy as np
T='C:/Users/micha/Pictures/Claude Folder/Blender Lanes/work/b-tmp/'
for nm in ['hare','raccoon','cat','panda','otter']:
    g=Gltf(T+nm+'_dec.glb')
    A=world(g,None,g.node('Armature'),0).inverted()
    P=lambda n:(A@world(g,None,g.node('mixamorig:'+n),0)).translation
    hip=P('Hips'); 
    d=lambda a,b:(P(a)-P(b)).length
    leg=d('LeftUpLeg','LeftLeg')+d('LeftLeg','LeftFoot')
    arm=d('LeftArm','LeftForeArm')+d('LeftForeArm','LeftHand')
    tor=d('Hips','LeftArm')
    bk=g.j['nodes'][g.node('mtb_bike')]
    print(nm,'bike',bk.get('scale'),bk.get('translation'),'hipY %.3f upleg %.3f leg %.3f arm %.3f hips->shoulder %.3f footY %.3f toeY %.3f headtop %.3f shoulderW %.3f'%(hip.y,P('LeftUpLeg').y,leg,arm,tor,P('LeftFoot').y,P('LeftToeBase').y,P('HeadTop_End').y,d('LeftArm','RightArm')))
g=Gltf(T+'hare_dec.glb')
for a in g.j['animations']:
    ts=set()
    for s in a['samplers']: ts.add(len(g.acc(s['input'])))
    t=g.acc(a['samplers'][0]['input'])[:,0]
    print(a['name'],len(a['channels']),sorted(ts),'%.4f..%.4f'%(t[0],t[-1]), 'dt', np.round(np.diff(t)[:3],4))
for i,n in enumerate(g.j['nodes']):
    if n.get('name','').startswith('mixamorig'): continue
    print(i,n.get('name'),{k:n.get(k) for k in ('translation','rotation','scale','mesh','skin','children')})
