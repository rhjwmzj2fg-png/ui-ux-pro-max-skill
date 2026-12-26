import numpy as np
z=np.load('dm.npz'); xs,zs,Y,I=z['xs'],z['zs'],z['Y'],z['I']
print('по высоте: z, крайние x детали 118 и y у края')
for zz in (.905,.88,.865,.85,.82,.78,.74,.70,.66,.62,.58,.55,.53,.51,.49,.475):
    a=np.argmin(abs(zs-zz)); b=np.where(I[a]==118)[0]
    print(zz,'зад',np.round(xs[b[0]],3),'перед',np.round(xs[b[-1]],3),'y',np.round(Y[a,b[0]],3),np.round(Y[a,b[min(8,len(b)-1)]],3),np.round(Y[a,b[-8]],3),np.round(Y[a,b[-1]],3))
print('по длине: x, низ z')
for xx in (1.55,1.5,1.45,1.4,1.35,1.3,1.2,1.1,1.0,.95,.9,.85,.82,.80,.78,.76):
    b=np.argmin(abs(xs-xx)); a=np.where(I[:,b]==118)[0]; print(xx,'низ',np.round(zs[a[-1]],3),'y',np.round(Y[a[-1],b],3),np.round(Y[a[-8],b],3),'верх',np.round(zs[a[0]],3),np.round(Y[a[0],b],3))
