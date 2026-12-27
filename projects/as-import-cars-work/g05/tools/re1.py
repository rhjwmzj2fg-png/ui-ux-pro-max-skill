import numpy as np, car, asm, lib as L, top
c=car.Car(); C1,C2,F8,F9=(top.line(T) for T in (top.OUTB,top.INB,top.E8,top.E9)); xs=np.array([3180.,3200,3215,3225,3232,3237,3241.5])
for n,F in (('подложка сбоку',C1),('подложка к крыше',C2),('краска боковины',F8),('краска крыши',F9)): print(n,F(xs).round(1).tolist())
# задняя кромка краски: край зазора двери у 418, 408 и 563
S={i:L.Skin(dict(P=D['P'],N=D['N'])) for i,D in ((i,asm.smooth(c,(i,),4,True)) for i in (408,418,563))}
for y in (-500,-520,-535,-543,-548,-556,-566,-576,-586,-592,-600,-610,-620,-632):
    r=[]
    for i in (408,418,563):
        v=[]
        for x in np.arange(3205,3275,1.):
            p,n=S[i].ray((x*1e-3,y*1e-3,1.8),(0,0,-1.))
            if p is not None: v.append((x,p[2]*1e3,n))
        r.append('%d: x %.0f…%.0f z %.1f…%.1f'%(i,v[0][0],v[-1][0],v[0][1],v[-1][1]) if v else '%d: —'%i)
    print(y,' | '.join(r))
