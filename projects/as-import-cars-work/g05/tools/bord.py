# открытые края деталей: python bord.py <номера> [мин. точек]
import sys, os; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail'); os.environ.setdefault('X5DIR','/tmp/claude-0/s/616312895387/scratchpad/x5')
import numpy as np, car, lib as L
c=car.Car()
for i in [int(x) for x in sys.argv[1].split(',')]:
    D=c.raw(i)
    for P,N,cl in L.borders(D)[:6]: print(i,len(P),'замкнут' if cl else 'открыт',' '.join('%.3f,%.3f,%.3f'%tuple(p) for p in P[::max(1,len(P)//26)]))
