# зеркальное стерео: пара точек справа/слева на симметричной детали -> 3D
import sys, numpy as np
from tri3 import cam, ray, proj
def mir(cn, R, L_):
    C=cam(cn); o1,d1=ray(C,*R); o2,d2=ray(C,*L_); o2=np.array(o2)*[1,-1,1]; d2=np.array(d2)*[1,-1,1]; o1,d1=np.array(o1),np.array(d1)
    n=np.cross(d1,d2); A=np.stack([d1,-d2,n],1); t=np.linalg.solve(A,o2-o1); p=o1+d1*t[0]; q=o2+d2*t[1]; return (p+q)/2, np.linalg.norm(p-q)
if __name__=='__main__':
    for nm,R,L_ in [('внутр. угол полосы',(821,1208),(899,889)),('внешний поперечный шов',(829,1361),(930,836)),('внутр. поперечный шов',(874,1121),(914,911)),('внеш. угол полосы',(808,1264),(900,877))]:
        p,e=mir('c10',R,L_); print('%-26s'%nm,np.round(p,4),'невязка мм %.1f'%(e*1e3))
