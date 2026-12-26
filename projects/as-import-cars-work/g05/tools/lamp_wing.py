import numpy as np; from tri3 import cam, proj
A,R,B,Q=cam('mw4L'),cam('mw4R'),cam('p44B'),cam('x27k')
def pr(C,P): r=proj(C,P); return np.array(r[0] if isinstance(r,tuple) else r).ravel()[:2]
def go(n,a,z,x0,view='mw4L',X=range(0,90,10)):
    e=np.array(cam(view)['eye'],float); m=np.array([1,-1,1]) if view=='mw4R' else 1; e=e*m; q=np.array([x0,-a,z])*1e-3; d=q-e; out=[]
    for b in X: P=e+d*((x0*1e-3+b*1e-3-e[0])/d[0]); u,w=pr(B,P),pr(Q,P); out.append('%d: a %.0f z %.0f P44(%d,%d) x27(%d,%d)'%(b,-P[1]*1e3,P[2]*1e3,(u[0]-620)/.14737,(u[1]-570)/.14745,(w[0]-620)/.15882,744+(w[1]-552)/.15882))
    print(n,view); print('   '+'\n   '.join(out))
go('верх правой руки (внешн.)',833,854,-567); go('верх R',834,853,-567,'mw4R'); go('низ правой руки',829.5,815,-567)
