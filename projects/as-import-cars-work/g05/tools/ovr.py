import os,sys,json; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail'); import numpy as np, car, lib as L
c=car.Car(); D=c.raw(433); B=L.borders(D); o={'проём':np.vstack([B[1][0],B[1][0][:1]]).tolist(),'край':np.vstack([B[0][0],B[0][0][:1]]).tolist()}
z=np.load('hm.npz'); 
def ln(P): 
    r=[]
    for x,y in P: i,j=int(round((x-z['xs'][0])/.004)),int(round((y-z['ys'][0])/.004)); r.append([x,y,float(z['Z'][i,j])]) 
    return r
for g,n in ((-1,'л'),(1,'п')):
    o['карман перед '+n]=ln([(1.425,.57*g),(1.43,.50*g),(1.45,.475*g),(1.61,.475*g),(1.65,.57*g)]); o['карман зад '+n]=ln([(2.22,.56*g),(2.225,.50*g),(2.24,.495*g),(2.45,.48*g),(2.47,.56*g)]); o['микрофон '+n]=ln([(1.40,.392*g),(1.40,.44*g),(1.44,.44*g),(1.44,.392*g),(1.40,.392*g)]); o['козырёк '+n]=ln([(1.15,.145*g),(1.385,.145*g),(1.385,.56*g),(1.16,.57*g),(1.15,.145*g)])
json.dump(o,open('ovl.json','w'))
