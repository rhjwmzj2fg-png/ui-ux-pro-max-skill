# глубина поверхностей фары по лучам вдоль +x: x(|y|, z), мм
import sys,os; D0='/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail'; sys.path.insert(0,D0); os.chdir(D0)
import numpy as np, car as K, lib as L
c=K.Car(); PLS=dict(drl=([490,575,701,720,736,866,935],[-796,-744,-666.5,-655,-641,-541,-487]))
for ids in ([1309],[1235],[1199,1289],[1162]):
    sk=L.Skin(*[c.raw(i) for i in ids]); print(ids); Z=list(range(930,750,-15)); print('  z\\a '+' '.join('%5d'%a for a in range(495,935,25)))
    for z in Z:
        r=[]
        for a in range(495,935,25):
            p,n=sk.ray((-2.,-a*1e-3,z*1e-3),(1.,0,0)); r.append('   . ' if p is None else '%5.0f'%(p[0]*1e3))
        print(z,'  ',' '.join(r))
print('drl     ',' '.join('%5.0f'%np.interp(a,*PLS['drl']) for a in range(495,935,25)))
