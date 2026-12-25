import sys; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail')
import numpy as np, lib as L
def chk(n,D,vol=True):
    P,N=D['P'],D['N']; c=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); bad=((c*N.sum(1)).sum(1)<=0).sum(); v=(P[:,0]*np.cross(P[:,1],P[:,2])).sum()/6; print('%-9s тр %6d против %d объём %.4f см3 нормали %.3f..%.3f uv %s'%(n,len(P),bad,v*1e6,np.linalg.norm(N,axis=2).min(),np.linalg.norm(N,axis=2).max(),np.isfinite(D['uv']).all()))
p=L.rnd([(0,0),(20,0),(24,12),(3,12)],2); chk('slab',L.slab(p,.003,k=.001,back=True)); chk('slab_h',L.slab(p,.003,k=.001,back=True,holes=[L.circle(3,24,(11,6))])); chk('dome',L.slab(L.circle(11,64),.002,k=.001,dome=.0005,back=True))
t=np.linspace(0,1,30); path=np.c_[t*.1,np.sin(t*3)*.02,0*t]; chk('tube',L.tube(path,.002)); chk('rev',L.revolve([(0,0),(.01,0),(.01,.005),(0,.005)])); print('ожидаю цилиндр',np.pi*.01**2*.005*1e6); chk('knurl',L.knurl(.0112,.0085,60)); N=np.tile([0,0,1.],(30,1)); chk('seam',L.seam(path,N)); chk('stitch',L.stitches(path,N))
a=np.linspace(0,2*np.pi,60,endpoint=False); ring=np.c_[np.cos(a)*.03,np.sin(a)*.03,0*a]; chk('ringtube',L.tube(ring,.002,closed=True)); print('ожидаю тор',2*np.pi**2*.03*.002**2*1e6); chk('sweepbox',L.sweep(ring,L.rect(.004,.002),closed=True))
