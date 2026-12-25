import sys; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail')
import car, numpy as np, lib as L, bench, tri3
R=bench.Roll(bench.HO,**bench.OUTER); M=bench.Roll(bench.HM,0.); print('сглаживание',R.sm,M.sm); C=tri3.cam('c10')
def go(nm,B,pts,sd=1):
    s=L.Skin(B.mesh()); print(nm)
    for q in pts.split():
        o,d=tri3.ray(C,*[float(v) for v in q.split(',')]); p,n=s.ray(o,d)
        print('  ',q,None if p is None else (p.round(4).tolist(),B.ua([p],sd)[0].round(3).tolist()))
go('внешний А','' or R,'100,350 115,349 130,347 142,342 152,333 159,320 162.5,300 163,280 161,260 157,235 152,210 147,185 143,160 141,140 142,125 146,112 152,104')
go('внешний Б',R,'150,366 175,361 195,352 207,340 213,322 214.5,300 212,275 207,240 200,205 193,175 186,150')
go('средний А',M,'448,407 449,395 450,380 449,365 447,350 442,338 434,330 425,327 410,327 395,328 380,330')
go('средний Б',M,'476,418 479,405 481,390 482,375 481,355 477,340 470,329 463,323')
