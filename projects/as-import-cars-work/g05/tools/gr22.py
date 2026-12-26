import sys, itertools; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail')
import numpy as np, front
X=np.array([0,.1,.2,.3,.4,.5,.6,.7,.8,.9,1.])
def worst(B):
    front.BEND.update(B); S,kt,I,E,U,M=front.rails(); Q=np.stack([front.bow(E,M,U,x) for x in X]); a=np.roll(Q,-1,1)-Q; d=np.diff(Q,axis=0); J=a[:-1,:,0]*d[:,:,1]-a[:-1,:,1]*d[:,:,0]; J=J*np.sign(np.median(J)); n=J/(np.linalg.norm(a[:-1],axis=2)*np.linalg.norm(d,axis=2)+1e-9)
    m=(kt>=23)|(kt<=2.); return n[:,m].min(),(n[:,m]<.05).sum()
print('сейчас',worst({}))
best=[]
for m24 in itertools.product((643,645.5,648,650.5),(574.5,576.5,578.5)):
    for m0 in itertools.product((646,648.5,651,653.5),(577,579.5,582)):
        for m1 in ((652,583),(655,584),(658,585.5),(655,581.5)): 
            for m23 in ((646,577.3),(641,575),(648,581)): w=worst({24:m24,0:m0,1:m1,23:m23}); best.append((w[0],-w[1],m23,m24,m0,m1))
best.sort(reverse=True); print(*best[:6],sep='\n')
