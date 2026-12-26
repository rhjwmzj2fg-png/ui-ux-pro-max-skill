# привязка снимков 3, 4, 5, 9 к консоли: симметричные точки + край у обшивки BMW (|u|=105.6, w=-8.4); у каждой камеры малый поворот (сдвиг px + крен)
from oh import *; from scipy.optimize import least_squares; import json
T={'T':dict(c3=((1187,238),(926,239)),c4=((1152,218),(896,228)),c9=((834,122),(785,200))),
'E':dict(c3=((1088,279),(1013,277)),c4=((1060,277),(981,278)),c9=((858,180),(838,206))),
'D':dict(c3=((1084,304),(1013,305)),c4=((1055,318),(985,320)),c9=((903,209),(884,230)),c5=((573,98),None)),
'C':dict(c4=((1080,337),(960,341)),c9=((942,214),(903,250)),c5=((647,111),None)),
'B':dict(c4=((1131,329),(912,336)),c9=((959,191),(890,259)),c5=((692,92),None)),
'делит верх':dict(c4=((1069,341),(970,345)),c5=((643,125),(550,148))),'делит низ':dict(c4=((1082,353),(958,356)),c5=((688,132),(562,161))),
'значок':dict(c4=((1100,345),(938,350)),c5=((693,119),(537,160)),c9=((963,211),(909,261))),
'ромб1':dict(c3=((1051,284),)*2,c4=((1022,289),)*2,c5=((485,72),)*2),'черта':dict(c3=((1051,288),)*2,c4=((1022,296),)*2,c5=((500,78),)*2),'ромб2':dict(c3=((1050,294.5),)*2,c4=((1022,305),)*2,c5=((515,90),)*2,c9=((878,210),)*2)}
EDGE=dict(c4=([(1184,202),(1180,220),(1176,238),(1170,256),(1164,273),(1157,290),(1151,307)],[(871,228),(874,245),(878,262),(882,279),(886,296),(892,312),(897,329)]),
 c3=([(1224,190),(1220,210),(1214,230),(1207,250),(1198,270),(1189,290)],[(898,190),(898,205),(900,222),(904,240),(909,260),(914,280),(920,300)]),c9=([(862,119),(880,127),(900,140),(920,152),(940,165),(960,178),(975,187)],[]))
K=list(T); cams=['c3','c4','c5','c9']; C={c:cam(c) for c in cams}
def corr(c,p,s): p=np.asarray(p,float)-[960,720]; a=s[2]/960; return np.array([p[0]*1-a*p[1]+s[0]+960,p[1]+a*p[0]+s[1]+720])      # исправленный пиксель модели
def unc(c,p,s): p=np.asarray(p,float)-[960+s[0],720+s[1]]; a=s[2]/960; return np.array([p[0]+a*p[1],p[1]-a*p[0]])/(1+a*a)+[960,720]
def rl(c,p,s): e,d=ray(C[c],*unc(c,p,s)); return loc(e),loc(e+d)-loc(e)
def un(q): return {c:q[3*i:3+3*i] for i,c in enumerate(cams)},q[3*len(cams):].reshape(-1,3)
def f(q,full=False,E0=(105.6,-8.4)):
    cs,X=un(q); r=[]; out={}
    for k,x in zip(K,X):
        for c,(R,Lf) in T[k].items():
            for s,p in ((-1,R),(1,Lf)):
                if p is None: continue
                e=corr(c,proj(C[c],wor((s*x[0],x[1],x[2]))),cs[c])-p; r+=list(e/1.5); out.setdefault(k,[]).append((c,*[float(t) for t in e.round(1)]))
    ed={}
    for c,(R,Lf) in EDGE.items():
        for s,l in ((-1,R),(1,Lf)):
            for p in l: e,d=rl(c,p,cs[c]); t=(s*E0[0]-e[0])/d[0]; w=e[2]+d[2]*t; t2=(E0[1]-e[2])/d[2]; u=e[0]+d[0]*t2; r.append((s*u-E0[0])/2); ed.setdefault(c+'RL'[s>0],[]).append(round(float(s*u),1))
    if full: return out,ed
    r+=[x[0]*.5 for k,x in zip(K,X) if k in('ромб1','черта','ромб2')]
    return np.r_[np.array(r),np.concatenate([cs[c] for c in cams])/10]
from osym import solve
x0=np.r_[np.zeros(3*len(cams)),np.concatenate([solve({c:v for c,v in T[k].items() if c!='c3'})[0] for k in K])]
if __name__=='__main__':
    print('до:',{k:v for k,v in f(x0,True)[1].items()})
    s=least_squares(f,x0,loss='soft_l1'); cs,X=un(s.x); print({c:v.round(1).tolist() for c,v in cs.items()}); o,ed=f(s.x,True); print('после:',ed)
    for k,x in zip(K,X): print('%-12s u %6.1f v %6.1f w %5.1f '%(k,*x),' '.join('%s(%.0f,%.0f)'%t for t in o[k]))
    json.dump({c:v.tolist() for c,v in cs.items()},open('ohcal2.json','w'))
