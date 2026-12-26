import sys,os; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail'); os.environ.setdefault('X5DIR','/tmp/claude-0/s/616312895387/scratchpad/x5')
import bpy, numpy as np, car, lib as L, roof
c=car.Car(); G=roof.surface(c); np.set_printoptions(precision=1,suppress=True,linewidth=200)
for H in (roof.HF, roof.HR): t,d=roof.niche(H); print('вырез ручки u',t[:,0].min(),t[:,0].max(),'v',t[:,1].min(),t[:,1].max())
U=np.arange(432,476,3.); print(U)
for v in (-1470,-1500,-1700,-2000,-2300,-2550,-2700,-2900): print(v,G(U,np.full(len(U),v))-G(432,v))
sk=L.Skin(c.raw(1215,1214))
for u in (0,150,300,345,360,375,385):
    print(u,[ (round(sk.ray(np.array([-v*1e-3,-u*1e-3,1.2]),np.array([0,0,1.]))[0][2]*1e3+G(u,v),1) if sk.ray(np.array([-v*1e-3,-u*1e-3,1.2]),np.array([0,0,1.]))[0] is not None else None) for v in (-1440,-1447,-1455,-1470,-1490,-1600,-2000,-2590,-2602)])
