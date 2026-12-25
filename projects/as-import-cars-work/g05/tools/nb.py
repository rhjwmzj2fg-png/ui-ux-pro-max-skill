# треугольники детали у точки после чистки сетки: python nb.py <деталь> x,y,z радиус_мм
import sys; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail')
import car, numpy as np, geo
c=car.Car(); D=c.raw(int(sys.argv[1])); p=np.array(eval('('+sys.argv[2]+')')); r=float(sys.argv[3])*1e-3; P,N=D['P'],D['N']; w,V=geo.weld(P,1e-5)
def dist(t):   # расстояние от точки до треугольника (грубо: по сетке точек)
    q=np.array([(i/12,j/12,1-(i+j)/12) for i in range(13) for j in range(13-i)])@P[t]; return np.linalg.norm(q-p,axis=1).min()
g=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); a=np.linalg.norm(g,axis=1); g=g/np.maximum(a,1e-15)[:,None]
for t in range(len(P)):
    if dist(t)<r: print(t,w[t].tolist(),'площадь мм2',round(a[t]*5e5,1),[tuple(x) for x in P[t].round(4)],'угол нормали',[round(float(np.degrees(np.arccos(np.clip(abs(N[t,k]@g[t]),0,1))))) for k in range(3)],'n',[tuple(x) for x in N[t].round(2)])
