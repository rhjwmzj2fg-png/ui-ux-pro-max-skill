from hl import *
for u in (0,30,60,75,85,92):
    print('u',u,'зад',' '.join('%d:%.1f'%(v,h(u,v)) for v in range(-160,-120,3))); print('     перед',' '.join('%d:%.1f'%(v,h(u,v)) for v in range(106,140,3)))
# по лучам из центра: радиус, на котором обшивка ближе всего к зрителю (гребень) и где начинается ниша
for a in range(0,181,10):
    t=np.radians(a-90); d=np.array([np.cos(t),np.sin(t)]); R=np.arange(60,190,1.); c=np.array([0,-10]); H=np.array([h(*(c+d*r)) for r in R]); g=np.gradient(H); i=np.nanargmax(np.where((R>85),g,-9)); print('угол',a-90,'шаг наверх на r',R[i],'-> u %.0f v %.0f'%tuple(c+d*R[i]),'w %.1f -> %.1f'%(H[max(0,i-4)],H[min(len(H)-1,i+4)]))
