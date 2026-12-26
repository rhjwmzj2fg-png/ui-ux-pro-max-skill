import sys; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail')
import numpy as np, consr; from tri3 import cam, ray
C=cam('c10')
def hit(cy,p,h=0.):
    e,d=ray(C,*p); k=np.linspace(.9,1.4,1501)*0+np.linspace(1.0,2.2,1501); X=e+d[None]*k[:,None]/np.linalg.norm(d); S=np.linspace(-5,cy.n,1200); Q=cy.on(np.c_[0*S,-S,0*S+h])
    dd=((X[:,None,[0,2]]-Q[None][:,:,[0,2]])**2).sum(-1); i,j=np.unravel_index(dd.argmin(),dd.shape); return (X[i,1]*1e3).round(1),S[j].round(1),(X[i]*1e3).round(1),(np.sqrt(dd[i,j])*1e3).round(1)
for n,p in (('гнездо центр',(1554.6,1085.8)),('гнездо верх',(1552,1070)),('гнездо низ',(1557,1101)),('грань лев верх',(1508,1022)),('грань лев низ',(1520,1068)),('грань прав верх',(1520,1034)),('линия лев',(1521,1072)),('линия прав',(1592,1160)),('низ лев',(1518,1085)),('низ прав',(1614,1204))): print(n,hit(consr.BASE,p))
