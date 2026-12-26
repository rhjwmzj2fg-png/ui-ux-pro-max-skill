# симметричные пары на одном снимке -> x, z, полуширина: python pair.py камера 'имя:xl,yl/xr,yr' ...
import sys, numpy as np; from tri3 import cam, proj
from scipy.optimize import least_squares
def solve(C,l,r,x0=(1.85,.09,.75)):
    f=lambda q: np.r_[proj(C,(q[0],-q[1],q[2]))-l, proj(C,(q[0],q[1],q[2]))-r]; s=least_squares(f,x0,x_scale=[.1,.05,.1]); return s.x, np.linalg.norm(s.fun)/2
if __name__=='__main__':
    C=cam(sys.argv[1])
    for a in sys.argv[2:]:
        n,v=a.split(':'); l,r=[np.array([float(t) for t in q.split(',')]) for q in v.split('/')]; q,e=solve(C,l,r); print('%-14s x %.4f  полуширина %.4f  z %.4f  ошибка px %.1f'%(n,q[0],q[1],q[2],e))
