import numpy as np, car, asm, post, lib as L
c=car.Car(); S={k:L.Skin(asm.smooth(c,(i,),4,True)) for k,i in (('B1',1020),('B2',1093),('M',1091),('C',1088))}; F=L.Skin(asm.smooth(c,(1,),3,False)); Q=L.Skin(asm.smooth(c,(1269,),4,True))
def h(T,x,z):
    r=T.ray(np.array([x*1e-3,-1.2,z*1e-3]),np.array([0,1.,0]))[0]; return np.nan if r is None else -r[1]*1e3
E=dict(B1=post.B1,B2=post.B2,M=post.M,C=post.C)
for k in S:
    print(k,'гладкая BMW минус моя (перед 15%, середина, зад 85%)')
    for z in (1200,1260,1320,1380,1440,1500,1560,1600):
        a,b=post.line(E[k][0],z),post.line(E[k][1],z); print('  ',z,[round(float(h(S[k],a+(b-a)*t,z)-post.H(k,a+(b-a)*t,z)),2) for t in (.15,.5,.85)],end='')
    print()
print('губа детали 1 относительно H(C) на dx=0.5,2,4,5.5 и стекло dx=11,13,17,22')
for z in (1230,1260,1320,1380,1440,1500,1560,1590,1605): e=float(post.line(post.C[1],z)); H0=float(post.H('C',e,z)); print(z,[round(float(h(F,e+d,z)-H0),2) for d in (.5,2,4,5.5,6.3)],[round(float(h(Q,e+d,z)-H0),2) for d in (11,13,17,22)])
