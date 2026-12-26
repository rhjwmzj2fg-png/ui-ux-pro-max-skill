# верхний силуэт готовой крышки против BMW (вид спереди), мм
import numpy as np, car, exmir as E
z=np.load('keep/exmir.npz',allow_pickle=True); c=car.Car(); T=E.loc(c.raw(1287)['P']); us=np.arange(912,1116,6.)
def prof(T):
    o=[]
    for u in us:
        zz,ww=-1e9,0
        for i in range(3):
            a,b=T[:,i],T[:,(i+1)%3]; m=(a[:,0]-u)*(b[:,0]-u)<=0
            if not m.any(): continue
            d=np.where(np.abs(b[m,0]-a[m,0])<1e-9,1e-9,b[m,0]-a[m,0]); t=(u-a[m,0])/d; y=a[m,1]+t*(b[m,1]-a[m,1]); w=a[m,2]+t*(b[m,2]-a[m,2]); j=y.argmax()
            if y[j]>zz: zz,ww=y[j],w[j]
        o.append((zz,ww))
    return np.array(o)
if __name__=="__main__":
  X=E.loc(z['0P'].astype(float).reshape(-1,3)).reshape(-1,3,3); a,b=prof(T),prof(X)
  print('u | BMW z, w | крышка z, w | разница')
  for r in np.c_[us,a,b,b[:,0]-a[:,0]]: print(' '.join('%8.1f'%x for x in r))
