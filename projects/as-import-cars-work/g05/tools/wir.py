import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter1d as g
from scipy.signal import find_peaks
A=np.asarray(Image.open('w6.png').convert('RGB'),float)[:1150]; O=A[...,0]-A[...,2]*1.0; mm=.4; U0,V1=-600,230
P=[]
for u in range(-560,430,10):
    j=int((u-U0)/mm); 
    # усредняем вдоль наклона линий (-0.08..-0.02)
    prof=sum(np.interp(np.arange(O.shape[0]),np.arange(O.shape[0])+(-.055*k),O[:,j+k]) for k in range(-6,7) if 0<=j+k<O.shape[1])/13
    prof=g(prof,1.2)-g(prof,12); pk,_=find_peaks(prof,height=max(6,.35*np.sort(prof)[-15]),distance=30)
    P+=[(u,V1-(i+.5)*mm,prof[i]) for i in pk]
P=np.array(P); print(len(P)); np.save('wir.npy',P)
for u in (-540,-500,-450,-400,-350,-300,-250,-200,-150,-100,-50,0,50,100,150,200,250,300,350,400): q=P[P[:,0]==u]; print(u,' '.join('%.0f'%v for v in q[:,1]))
