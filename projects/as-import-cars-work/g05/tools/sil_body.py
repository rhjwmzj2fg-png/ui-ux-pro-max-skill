# силуэт кузова модели по строкам снимка: самая внешняя точка слева и справа и её координаты
import sys, json, numpy as np; from tri3 import *; import car as C; from scipy.spatial.transform import Rotation as Ro
c=C.Car(); 
def pro(K,P): 
    R=Ro.from_rotvec(K['rvec']).as_matrix(); q=(P-np.array(K['eye']))@R.T; W,H=K['size']; f=K['f'] if 'f' in K else K['fpx']; return q
K=cam(sys.argv[1]); ids=[i for a in sys.argv[2].split(',') for i in (range(int(a.split('-')[0]),int(a.split('-')[-1])+1))]; rows=[float(v) for v in sys.argv[3].split(',')]
P=np.concatenate([c.raw(i,mend=False)['P'].reshape(-1,3) for i in ids]); 
# численная проверка: proj принимает одну точку - берём матрицу по 5 точкам нельзя, считаем пакетно
import inspect; src=inspect.getsource(proj); print(src) if len(sys.argv)>4 else None
from whl import Wh
w=object.__new__(Wh); w.C=K
try: uv=w.px(P)
except Exception as e: uv=np.array([proj(K,p) for p in P])
sc=1.
for v in rows:
    m=np.abs(uv[:,1]-v)<6
    if m.any(): i=np.where(m)[0]; a=i[uv[i,0].argmax()]; b=i[uv[i,0].argmin()]; print('строка %g: справа u=%.1f (%s) | слева u=%.1f (%s)'%(v,uv[a,0],np.round(P[a],3),uv[b,0],np.round(P[b],3)))
