# корма: угловые точки деталей (левая сторона), м
import numpy as np, car
np.set_printoptions(suppress=True,precision=4,linewidth=200); c=car.Car()
def ext(n,dirs,sel=None):
    P=np.unique(c.raw(n)['P'].reshape(-1,3).round(5),axis=0); P=P if sel is None else P[sel(P)]
    return {k:P[(P@np.array(d,float)).argmax()] for k,d in dirs.items()}
D={'верх-вн':(.3,1,1),'низ-вн':(.3,1,-1),'верх-нар':(.3,-1,1),'низ-нар':(.3,-1,-1),'вн':(0,1,0),'нар':(0,-1,0)}
for n in (572,1315,989): print(n); [print('   %-9s'%k,v) for k,v in ext(n,D).items()]
for n in (563,564,565,566,567,568,569,570,571,1267,1082,1323,412,809,807): 
    P=c.raw(n)['P'].reshape(-1,3); print(n,'тр',len(P)//3,'lo',P.min(0),'hi',P.max(0))
for n in (1267,): print(n,'левая половина'); [print('   %-9s'%k,v) for k,v in ext(n,D,lambda P:P[:,1]<0).items()]
