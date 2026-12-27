import numpy as np, car, asm, lib as L, top
c=car.Car(); D=asm.smooth(c,(409,418),4,True); K=L.Skin(dict(P=D['P'],N=D['N'])); T=L.Skin((lambda q:dict(P=q['P'],N=q['N']))(asm.smooth(c,(563,),4,True)))
for y in (-440,-470,-500,-515,-522,-526,-529,-531):
    v=[(x,)+tuple(K.ray((x*1e-3,y*1e-3,1.8),(0,0,-1.))) for x in np.arange(3195,3250,.5)]; v=[q for q in v if q[1] is not None]; t=[(x,)+tuple(T.ray((x*1e-3,y*1e-3,1.8),(0,0,-1.))) for x in np.arange(3230,3270,.5)]; t=[q for q in t if q[1] is not None]
    print(y,'крыша x %.1f…%.1f'%(v[0][0],v[-1][0]),' '.join('%.1f:%.2f(%.2f %.2f)'%(q[0],q[1][2]*1e3,q[2][0],q[2][2]) for q in v[-14::2]) if v else '—','| дверь от %.1f z %.1f'%(t[0][0],t[0][1][2]*1e3))
_,o=asm.node('top',c,None) if False else (0,asm.node('top',c,None)[1])
R=np.concatenate([q[0].reshape(-1,3) for m in o.d['Rail_L'].values() for q in m])*1e3
for x0 in (3200,3215,3225,3230,3234,3236):
    k=np.abs(R[:,0]-x0)<2.5; q=R[k]; print('рейлинг у x %d: |y| %.1f…%.1f z %.1f…%.1f'%(x0,-q[:,1].max(),-q[:,1].min(),q[:,2].min(),q[:,2].max()),len(q)) if len(q) else print(x0,'—')
print('конец рейлинга x',R[:,0].max())
