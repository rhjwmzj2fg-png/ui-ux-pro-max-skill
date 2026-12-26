from vis import *
import lib as L
c=car.Car(); sk=L.Skin(c.smooth(433,k=4))
Y=np.arange(.430,.511,.005); print('y     '+' '.join('%5.0f'%(y*1e3) for y in Y))
for x in (1.70,1.90,2.05,2.18,2.3,2.7):
    r=[]; 
    for y in Y:
        p,n=sk.ray(np.array([x,y,1.25]),np.array([0,0,1.])); r.append(p[2]*1e3-1500 if p is not None else np.nan)
    print('%.2f BMW'%x+' '.join('%5.1f'%v for v in r)); print('     G '+' '.join('%5.1f'%(-v-1500) for v in G(-Y*1e3,np.full(len(Y),-x*1e3))))
