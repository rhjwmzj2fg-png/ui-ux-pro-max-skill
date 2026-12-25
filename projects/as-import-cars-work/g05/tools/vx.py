# координаты вершин исходной сетки (номера как у rawq.py): python vx.py <деталь> n,n,…
import sys; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail')
import car, numpy as np, geo
c=car.Car(); D=c.raw(int(sys.argv[1]),mend=False); w,V=geo.weld(D['P'],2e-5)
for n in sys.argv[2].split(','): print(n,'(%.4f, %.4f, %.4f)'%tuple(V[int(n)]))
print('пределы',V.min(0).round(4),V.max(0).round(4))
