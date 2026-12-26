# карта высот потолка снизу: python rf.py x0 x1 dx y0 y1 dy [номера]
import sys; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail')
import numpy as np, car as C_, lib as L
a=[float(v) for v in sys.argv[1:7]]; ids=[int(t) for t in (sys.argv[7] if len(sys.argv)>7 else '433').split(',')]; c=C_.Car(); sk=L.Skin(*[c.raw(i) for i in ids]); ys=np.arange(a[3],a[4]+1e-9,a[5]); print('x\\y   '+' '.join('%5.0f'%(y*1e3) for y in ys))
for x in np.arange(a[0],a[1]+1e-9,a[2]):
    r=[]
    for y in ys:
        h=sk.ray(np.array([x,y,1.30]),np.array([0,0,1.]))[0]; r.append('  .  ' if h is None else '%5.0f'%(h[2]*1e4-10000))
    print('%.3f '%x+' '.join(r))
