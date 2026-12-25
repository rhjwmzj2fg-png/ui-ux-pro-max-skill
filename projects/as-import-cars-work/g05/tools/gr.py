# канавки подушки дивана на сдвинутой сетке BMW: сечения по y при разных x
import sys; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail')
import car, geo, lib as L, numpy as np, bench as B
c=car.Car(); W=B.plan(); D=[c.raw(n) for n in (537,543,544)]; D=[geo.tess(geo.mend(dict(d,P=W(d['P'])),soft=19.),4) for d in D]; sk=L.Skin(dict(P=np.concatenate([d['P'] for d in D]),N=np.concatenate([d['N'] for d in D])))
def sec(x,y0,y1):
    Y=np.arange(y0,y1,.001); Z=np.array([ (h[2] if (h:=sk.ray((x,y,1.2),(0,0,-1))[0]) is not None else np.nan) for y in Y]); return Y,Z
for nm,y0,y1 in (('внутр.контур',.14,.26),('C3',.29,.38),('C2',.38,.46),('наружн.контур',.52,.66)):
    print(nm)
    for x in (2.08,2.10,2.13,2.16,2.19,2.22,2.26,2.30,2.34,2.38,2.42):
        Y,Z=sec(x,y0,y1); g=np.gradient(Z)*1e3; k=np.arange(len(Y)); ok=~np.isnan(Z)
        if ok.sum()<20: print(x,'нет'); continue
        f=np.polyval(np.polyfit(Y[ok],Z[ok],3),Y); r=(Z-f)*1e3; j=np.nanargmin(r); s=np.nanargmax(np.abs(g)); print(x,'мин y=%.3f глуб %.1f'%(Y[j],r[j]),'крутизна y=%.3f (%.1f мм/мм)'%(Y[s],g[s]),'z',np.round(Z[::12]*1e3).tolist(),'пусто',int((~ok).sum()))
