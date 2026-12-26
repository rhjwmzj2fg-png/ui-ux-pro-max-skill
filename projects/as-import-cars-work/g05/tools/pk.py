import sys; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail')
import numpy as np, car as C_, lib as L
c=C_.Car(); sk=L.Skin(c.raw(3))
xs=np.arange(1.84,2.46,.04); print('z\\x  '+' '.join('%6.2f'%x for x in xs))
for z in np.arange(.92,.48,-.02):
    r=[]
    for x in xs:
        h=sk.ray(np.array([x,-.60,z]),np.array([0,-1.,0]))[0]; r.append('   .  ' if h is None else '%6.1f'%(h[1]*1e3))
    print('%.2f '%z+' '.join(r))
# второй слой: луч снаружи (из-за двери) в салон внутри кармана
print('сзади'); 
for z in np.arange(.90,.56,-.03):
    r=[]
    for x in xs:
        h=sk.ray(np.array([x,-.84,z]),np.array([0,1.,0]))[0]; r.append('   .  ' if h is None else '%6.1f'%(h[1]*1e3))
    print('%.2f '%z+' '.join(r))
