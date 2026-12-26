# уточнение позы колеса: точки кромки, прочитанные по развёртке, затем местный поиск края
from whl import *
PK={('p44k','f',296.):[(27,295),(-297,-30),(-267,123),(-217,200),(-123,267),(137,270),(247,200),(30,-300),(103,-293),(203,-237),(293,-153),(-247,-160),(-163,-247),(-37,-297)],
 ('x27k','f',284.):[(-6,285),(-221,37),(-206,130),(-149,213),(-73,267),(74,270),(154,230),(251,130),(287,30),(277,-83),(227,-170),(141,-243),(47,-263),(-59,-237),(-159,-130),(-209,-37)],
 ('x32k','r',284.):[(-73,269),(-160,247),(-253,187),(-327,100),(-297,-183),(-223,-250),(-140,-290),(-67,-297),(13,-280),(100,-227),(167,-143),(203,-43),(207,37),(177,130),(127,197),(40,250)],
 ('x31k','f',284.):[(-3,285),(-96,260),(-176,217),(-256,100),(-283,7),(-273,-67),(-236,-150),(-169,-220),(-76,-270),(17,-283),(104,-270),(191,-220),(257,-133),(283,-13),(267,93),(201,200),(104,263)]}
def solve(w,R,q,sc=2.):
    t0=np.linspace(0,2*np.pi,721)
    def f(p): r=w.px(w.W(R*np.cos(t0),R*np.sin(t0),0,p)); d=np.linalg.norm(q[:,None]-r[None],axis=-1); i=d.argmin(1); a=r[(i-1)%720]; b=r[(i+1)%720]; T=b-a; T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9; e=q-r[i]; return e[:,0]*T[:,1]-e[:,1]*T[:,0]
    r=least_squares(f,w.p,loss='soft_l1',f_scale=sc,x_scale=[.01,.01,.01,1,1]); w.p=r.x; return f(r.x)
if __name__=='__main__':
    for (n,wh,R),pk in PK.items():
        if len(sys.argv)>1 and n not in sys.argv[1]: continue
        w=Wh(n,wh); pk=np.array(pk,float); q=w.px(w.W(pk[:,0],pk[:,1],0)); r=solve(w,R,q); print(n,'ручные точки: медиана %.1f мм'%(np.median(np.abs(r))*{'p44k':.9,'x27k':.78,'x32k':1.,'x31k':.98}[n]))
        for hw in (9,6,4,3):   # местный край
            t=np.linspace(0,2*np.pi,361)[:-1]; rr=np.arange(R-hw,R+hw,.25); g=gaussian_filter(w.g,.8); I=w.sample(rr[None]*np.cos(t)[:,None],rr[None]*np.sin(t)[:,None],0,img=g); G=-np.gradient(I,axis=1); i=G.argmax(1); v=G.max(1); ok=(v>np.percentile(v,35))&(i>1)&(i<len(rr)-2); e=rr[i]; q=w.px(w.W(e*np.cos(t),e*np.sin(t),0))[ok]; r=solve(w,R,q,1.)
        print('   центр мм',(w.p[:3]*1e3).round(1),'поворот %.2f развал %.2f'%tuple(w.p[3:]),'точек',ok.sum(),'медиана %.2f px'%np.median(np.abs(r))); json.dump(w.p.tolist(),open(X+'pose-%s-%s.json'%(n,wh),'w'))
