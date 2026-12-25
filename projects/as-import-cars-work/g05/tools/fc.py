import sys,time; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail')
import numpy as np, lib as L, car, bench, geo, tri3
c=car.Car(); W=bench.bplan(); d=c.raw(536); D=dict(d,P=W(d['P'])); sk=L.Skin(D); C=tri3.cam('c10')
q=lambda s:[tuple(float(v) for v in a.split(',')) for a in s.split()]
B=L.resample(W(np.array(bench.SIDE_I)),.001)
print('линия W(SIDE_I)',W(np.array(bench.SIDE_I)).round(4).tolist())
for a in q("579,628 580.5,640 581,650 580,662 578.5,672 575.5,682 573,690 572,701 572.9,725 578.6,743 590,767 602,791 617,821 632,850 650,890 668,930 690,985 706,1030"):
    o,dr=tri3.ray(C,*a); p,m=sk.ray(o,dr)
    if p is None: print(a,'мимо'); continue
    # ближайшая точка линии по экрану
    pr=np.array([tri3.proj(C,x) for x in B]); j=np.argmin(np.hypot(pr[:,0]-a[0],pr[:,1]-a[1])); print(a,p.round(4).tolist(),'нормаль',m.round(2).tolist(),'BMW',B[j].round(4).tolist(),'px',pr[j].round(1).tolist(),'сдвиг yz %.1f %.1f'%tuple((p-B[j])[1:]*1e3))
