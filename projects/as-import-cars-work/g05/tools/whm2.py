# 22-дюймовый диск M: углы + средняя картина сектора
from whs import solve5; from whm import *
q=lambda k,X_,Y_:(k,(X_-966)/3.2,(966-Y_)/3.2)
F={'носик L':[q(0,1130,643),q(1,1298,1002),q(2,998,1290),q(3,645,1105),q(4,715,707)],'носик R':[q(0,1200,695),q(1,1287,1088),q(2,935,1293),q(3,617,1035),q(4,785,652)],
 'A верх L':[q(0,1358,140),q(1,1880,1075),q(2,1145,1870),q(3,170,1403),q(4,310,327)],'A верх R':[q(0,1588,305),q(1,1805,1345),q(2,855,1870),q(3,78,1140),q(4,532,163)],
 'B верх L':[q(0,1278,130),q(1,1880,992),q(2,1232,1840),q(3,212,1480),q(4,255,403)],'B верх R':[q(0,1655,358),q(1,1757,1425),q(2,772,1858),q(3,70,1055),q(4,612,130)],
 'дырка':[q(0,985,768),q(1,1055,972),q(2,882,1110),q(3,702,985),q(4,760,770)]}
if __name__=='__main__':
    w=Wh('p44k','f'); z=solve5(w,55.8,F,(('носик L','носик R'),('A верх L','A верх R'),('B верх L','B верх R')))
    D=PchipInterpolator([0,30,59,109,130,180,284,300],[-42,-41,float(sys.argv[1]),float(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4]),1.,1.]) if len(sys.argv)>4 else None
    if D:
        K=3.3; xs=np.arange(-100,100,1/K); ys=np.arange(300,20,-1/K); XX,YY=np.meshgrid(xs,ys); S=[]
        L=[sector(w,z[0],k,XX,YY,m,D) for k in range(5) for m in (0,1)]; S.append(np.median(L,0)); S.append(np.median(L[0::2],0)); S.append(np.median(L[1::2],0)[:,::-1]*0+L[4])
        im=Image.new('RGB',(S[0].shape[1]*3+12,S[0].shape[0])); [im.paste(grid(Image.fromarray(np.clip(s,0,255).astype(np.uint8)),-100,300,K),(i*(s.shape[1]+6),0)) for i,s in enumerate(S)]; im.save(X+'t1.jpg',quality=90); print(im.size)
