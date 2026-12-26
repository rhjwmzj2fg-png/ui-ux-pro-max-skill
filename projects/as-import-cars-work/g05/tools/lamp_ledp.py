# светодиодная фара BMW: протяжённость деталей и островков световодов
import sys,os; D0='/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail'; sys.path.insert(0,D0); os.chdir(D0)
import numpy as np, car as K, geo
c=K.Car()
for i in (1216,1218,1168,1170,1172,1174,1176,1178,1182,1239,1241,1243,1245,1247,1249,1251,1253,1255,1257,1277,1295,1297,1291,1271):
    D=c.raw(i); P=D['P'].reshape(-1,3)*1e3; lo,hi=P.min(0),P.max(0); print(i,'x %.0f..%.0f |y| %.0f..%.0f z %.0f..%.0f'%(lo[0],hi[0],-hi[1],-lo[1],lo[2],hi[2]),len(D['P']))
D=c.raw(1216); P=D['P']*1e3; n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); A=np.linalg.norm(n,axis=1)/2; n/=np.maximum(np.linalg.norm(n,axis=1),1e-9)[:,None]; m=P.mean(1)
for k in np.argsort(-A)[:24]: print('пл %.0f мм2'%A[k],'центр',m[k].round(),'n',n[k].round(2),'углы',P[k].round().tolist())
