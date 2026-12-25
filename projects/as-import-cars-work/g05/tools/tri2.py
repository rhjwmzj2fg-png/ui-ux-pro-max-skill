import json, numpy as np
from scipy.spatial.transform import Rotation as Ro
n=lambda a:np.array(a,float)/np.linalg.norm(a)
u=np.array([0,1.,0]); v=n([-.99,0,-.14]); w=np.cross(u,v); o=np.array([1.278,0,.8329])
eye=lambda c: np.array(json.load(open(f'cam-{c}.json'))['eye'])
def mid(ca,pa,ha,cb,pb,hb):
    A=o+(u*pa[0]+v*pa[1]+w*ha)/1e3; B=o+(u*pb[0]+v*pb[1]+w*hb)/1e3; E,F=eye(ca),eye(cb); d,e=n(A-E),n(B-F); m=np.array([[d@d,-d@e],[d@e,-e@e]]); r=np.array([(F-E)@d,(F-E)@e]); s,t=np.linalg.solve(m,r); X,Y=E+d*s,F+e*t; M=(X+Y)/2; q=M-o; return [round(float(q@k)*1e3,1) for k in (u,v,w)], round(float(np.linalg.norm(X-Y))*1e3,1)
for nm,a,b in (('START',(-64.3,8),(-63.9,10.5)),('P тормоз',(-26,-83),(-24.5,-82.2)),('спуск',(1.4,-84),(4.3,-82)),('SPORT',(-57,-20),(-57.2,-17.9)),('COMFORT',(-59,-36),(-59.3,-35.1)),('ECO',(-58,-50),(-57.9,-50.1)),('ADAPT',(-58,-64),(-57.6,-63.5)),('AUTOH',(-56,-76),(-55.7,-76.7)),('хром Л',(-44,-39),(-46,-36.8)),('хром П',(-7,-38.6),(-8,-36.4)),('рамка Л',(-80.7,16),(-81.2,15.8)),('рамка Лн',(-73.6,-54),(-76.9,-48)),('OPTION',(61,-24),(64.9,-18.5)),('BACK',(26,-22),(29.9,-18.5)),('высота',(64,-51),(67,-45.2)),('R',(-23.4,1.4),(-28.8,4.6))):
    print(nm, *mid('c12',a,0,'b20',b,-4))
print('--- основание рычага, шайба')
for nm,a,ha,b,hb in (('рычаг осн',(-31.4,32),0,(-32.5,38.5),-4),('шайба верх центр',(33.5,42.),0,(45,5.6),22),('стрелка вниз',(33.5,18.5),0,(43.6,-14.),22),('HOME',(42,70),0,(46.1,77.6),-4),('MAP',(62,64),0,(26.1,72.7),-4)): print(nm,*mid('c12',a,ha,'b20',b,hb))
def cray(c,x,y):
    C=json.load(open(f'cam-{c}.json')); R=Ro.from_rotvec(C['rvec']).as_matrix(); W,H=C['size']; f,k=C['f'],C['k1']; X,Y=(x-W/2)/f,(y-H/2)/f; a,b=X,Y
    for _ in range(30): d=1+k*(a*a+b*b); a,b=X/d,Y/d
    return np.array(C['eye']), n(R.T@np.array([a,b,1.]))
def ony(c,x,y,Y): E,d=cray(c,x,y); P=E+d*((Y-E[1])/d[1]); q=P-o; return 'v %.1f w %.1f'%(q@v*1e3,q@w*1e3)
s=340/1500; f=lambda x,y:(560+x*s,740+y*s)
print('c8, шайба: верх дальний', ony('c8',*f(925,503),.045-.0285),'| верх ближний',ony('c8',*f(925,565),.045+.0285),'| низ накатки',ony('c8',*f(925,637),.045+.0285),'| низ основания',ony('c8',*f(925,662),.045+.0255),'| лев край',ony('c8',*f(776,560),.045),'| прав край',ony('c8',*f(1072,560),.045))
print('рамка у шайбы: низ рамки ближн.',ony('c8',*f(900,680),.0833),'верх внутр',ony('c8',*f(900,672),.080))
print('рычаг: верх',ony('c8',*f(1060,172),-.031),'основание',ony('c8',*f(935,500),-.031))
print('торец перед крышкой', ony('c8',*f(5,345),0.),)
