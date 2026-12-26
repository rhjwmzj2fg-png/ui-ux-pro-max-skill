import numpy as np; from tri3 import cam, ray, tri
np.set_printoptions(precision=1,suppress=True)
C3=dict(TL=(927.3,366),TR=(1149,374.5),BL=(919,421.5),BR=(1156,438)); C5=dict(TL=(655.5,252.5),TR=(829,206),BL=(652.5,335.5),BR=(849,297))
for c3 in ('c3','c3oh'):
    P={}
    for k in C3:
        X,_,r=tri([(c3,C3[k]),('c5',C5[k])]); P[k]=np.array(X); print(c3,k,(P[k]*1e3),'невязка',np.round(r,1))
    f=lambda a,b: np.linalg.norm(P[a]-P[b])*1e3
    print('  ширина верх %.0f низ %.0f, высота л %.0f п %.0f'%(f('TL','TR'),f('BL','BR'),f('TL','BL'),f('TR','BR')))
