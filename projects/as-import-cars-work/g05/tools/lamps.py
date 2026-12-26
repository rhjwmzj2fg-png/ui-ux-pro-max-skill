# фара BMW: лицевой вид деталей (x, y) и слои; печать контуров
import sys,os; D0='/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail'; sys.path.insert(0,D0); os.chdir(D0)
import bpy, numpy as np, car as K, lib as L
c=K.Car()
for i in (1309,1235,1162,1199,1289,1295,1291,1216,1218,1168,1170,1164,1166):
    D=c.raw(i); b=L.borders(D); print(i,'тр',len(D['P']),'края',[(len(q[0]),q[2],round(float(np.linalg.norm(np.diff(q[0],axis=0),axis=1).sum()),3)) for q in b][:12])
