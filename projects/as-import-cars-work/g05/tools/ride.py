# высота посадки и проверка камеры по центрам колёс: x должен совпасть с CAD
import json, sys, os, numpy as np; from tri3 import cam, proj, ray
hub=dict(f=[-.0635,-.9145,.3765],r=[2.9335,-.9145,.3765]); obs=dict(x31=dict(f=(714.4,714),r=(1706.8,590)),x27=dict(f=(1003.4,894.4),r=(1787.2,614)),x32=dict(r=(1059.4,728.6),f=(149.8,627.4)),x28=dict(r=(997.4,815.2),f=(131.8,626.6)),p44=dict(f=(971,884),r=(1660,644.5)))
for n,o in obs.items():
    for m in (n,n+'k'):
        if not os.path.exists(f'cam-{m}.json'): continue
        C=cam(m); s=[]
        for k,p in o.items():
            P=np.array(hub[k]); e,d=ray(C,*p); t=(P[1]-e[1])/d[1]; Q=e+d*t; s.append('%s: dx %.0f dz %.0f'%(k,*((Q-P)[[0,2]]*1e3)))
        print(m,'глаз',np.round(C['eye'],2),'f %.0f'%(C['f']/C['size'][0]*36),'мм |',' ; '.join(s))
