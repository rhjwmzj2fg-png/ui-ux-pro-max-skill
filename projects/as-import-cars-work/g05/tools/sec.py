# сечение детали плоскостью y=const: контур (x,z) мм; python sec.py <деталь> y,y,…
import sys; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail')
import car, numpy as np
c=car.Car(); D=c.smooth(int(sys.argv[1]),k=4); P=D['P']
for y0 in [float(v) for v in sys.argv[2].split(',')]:
    S=[]
    for a,b in ((0,1),(1,2),(2,0)):
        u=P[:,a,1]-y0; v=P[:,b,1]-y0; k=(u*v)<0; t=(u/(u-v+1e-15))[k]; S.append(P[k,a]+(P[k,b]-P[k,a])*t[:,None])
    S=np.concatenate(S)[:,[0,2]]; c0=(S.min(0)+S.max(0))/2; an=np.degrees(np.arctan2(S[:,1]-c0[1],S[:,0]-c0[0])); print('y',y0,'центр',c0.round(4),'рамка',S.min(0).round(4),S.max(0).round(4))
    print('  ',[(int(g),*(S[k][np.linalg.norm(S[k]-c0,axis=1).argmax()].round(4).tolist())) for g in range(-180,180,15) if (k:=np.abs((an-g+180)%360-180)<4).any()])
