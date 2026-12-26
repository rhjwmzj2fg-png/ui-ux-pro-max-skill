import numpy as np, rbf, lib as L
c=rbf.c; D=c.smooth(819,k=4); P=D['P'].reshape(-1,3)*1e3; v=rbf.inv(P).reshape(-1,3,3); K=L.Skin(dict(P=v,N=np.tile([0,0,1.],(len(v),3,1))))
us=[-610,-600,-590,-580,-570,-560,-550,-540,-530,-520,-510,-500,-490,-480,-460,-440,-400,-350,-320,-300,-280,-260,-240,-200,-100,0]; print('z    ',' '.join('%6d'%u for u in us))
for z in list(range(490,340,-6))+[343]:
    r=[]
    for u in us:
        p=K.ray((float(u),float(z),200.),(0,0,-1.))[0]; r.append(np.nan if p is None else p[2])
    print('%4d '%z,' '.join('%6.1f'%x for x in r))
q=np.unique(rbf.inv(c.raw(819)['P'].reshape(-1,3)*1e3).round(1),axis=0); q=q[q[:,0]<5]; print(len(q)); print(q[np.lexsort((q[:,1],(q[:,0]/14).round()))].tolist())
