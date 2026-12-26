import json, numpy as np, sys, os
D0='/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail'; sys.path.insert(0,D0); os.chdir(D0)
import bpy, car as K
c=K.Car(); B='/tmp/claude-0/s/616312895387/scratchpad/ref/big/'; X='/tmp/claude-0/s/616312895387/scratchpad/x5/'
def ext(i,d): P=c.raw(i)['P'].reshape(-1,3); return P[np.argmax(P@np.array(d,float))].tolist()
W=dict(hfl=[-.0635,-.915,.3765],hrl=[2.9335,-.915,.3765],em=[-.8205,0,.968],et=[3.905,0,1.121],lz=[-.3412,-.9288,.8929],ln=[-.6774,-.7705,.754],lp=[-.8415,-.4915,.8337],qz=[3.2626,-.7202,1.3557],dn=[1.7598,-.8519,1.1303],wl=[1.2128,-.6413,1.5743],wr=[1.2128,.6413,1.5743],tt=ext(572,(-1,0,0)),r1=ext(989,(-1,-1,0)),r2=ext(989,(1,1,0)))
W['dg']=[1.7489,-.8721,1.1326]
S={'x31':('BMW X5 (G05) China (31).jpg',(1920,924),(-3.8,-6.5,1.4),(1.2,-.5,.8),dict(hfl=(714.4,714),hrl=(1706.8,590),em=(144,402),lz=(589.4,442.4),lp=(254.4,468),qz=(1720,184),dg=(1354.6,282.6),wl=(1096,90))),
 'x27':('BMW X5 (G05) China (27).jpg',(1920,1158),(-3.2,-3.8,1.5),(1.0,-.4,.8),dict(hfl=(1003.4,894.4),hrl=(1787.2,614),em=(226.6,546),lz=(874,586),lp=(432,647),qz=(1768.8,207.8),dg=(1533.6,315.4),wl=(1278.4,102.8),wr=(819,114))),
 'x32':('BMW X5 (G05) China (32).jpg',(1920,938),(7.,-6.3,1.4),(2.,-.5,.8),dict(hrl=(1059.4,728.6),hfl=(149.8,627.4),et=(1739,318.6),tt=(1270,341),qz=(1224.4,205.8),r1=(1381.2,623.6),r2=(1538.8,616.4))),
 'x28':('BMW X5 (G05) China (28).jpg',(1920,1039),(6.5,-5.,1.7),(2.,-.5,.8),dict(hrl=(997.4,815.2),hfl=(131.8,626.6),et=(1754,348),tt=(1223.4,398.2),qz=(1171,235),r1=(1355.8,722.6),r2=(1536,708.4)))}
for n,(f,s,e,t,p) in S.items(): json.dump(dict(name=n,photo=B+f,size=list(s),eye=e,tgt=t,f=1.6,k1=1,wf=.5,sc=40.,pts=[[*q,*W[k],k] for k,q in p.items()]),open(X+f'p-{n}.json','w'),ensure_ascii=False)
