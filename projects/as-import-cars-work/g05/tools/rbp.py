import numpy as np, rbf, lib as L
c=rbf.c
def near(n,u,z,r,k=1):
    P=c.raw(n)['P'].reshape(-1,3)*1e3; v=rbf.inv(P); m=np.hypot(v[:,0]-u,v[:,1]-z)<r; q=np.unique(v[m].round(1),axis=0); return q
for n,u,z,r in ((412,-290,510,26),(812,-838,540,28),(812,-1000,500,40)):
    q=near(n,u,z,r); print(n,'точек',len(q)); 
    # кандидаты на окружность: глубокие точки
    if len(q): h=q[:,2]; print(' h от %.1f до %.1f'%(h.min(),h.max())); 
    for l in L.borders(c.raw(n)):
        v=rbf.inv(l[0]*1e3)
        if l[2] and len(v)<60 and np.hypot(v[:,0].mean()-u,v[:,1].mean()-z)<60: print('  дыра: центр',v.mean(0).round(1),'размер',np.ptp(v,axis=0).round(1),len(v))
    print(q[np.argsort(q[:,2])][:14].tolist())
for n in (989,819,412,1154):
    for l in L.borders(c.raw(n)):
        v=rbf.inv(l[0]*1e3); 
        if len(v)>10: k=(v[:,0]<20); w=v[k]; print('B%d'%n,len(v),l[2],np.round(w[::max(1,len(w)//46)],1).tolist())
