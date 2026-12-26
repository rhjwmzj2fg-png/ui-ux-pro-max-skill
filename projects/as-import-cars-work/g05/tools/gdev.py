import numpy as np, car, lib as L, glass, asm, base
c=car.Car()
for n,f,bx,grp in ((1082,glass.TAIL,(-700,700,-290,270),'Glass_Tail'),(1268,glass.FRONT,(-840,840,-520,520),'Glass_Front')):
    G=glass.Pane(c,n,f,bx); S=L.Skin(asm.smooth(c,[n],4,1)) if 0 else L.Skin(c.smooth(n,k=4)); rng=np.random.default_rng(1); x0,y0,x1,y1=G.edge.buffer(-15).bounds; P=np.c_[rng.uniform(x0,x1,3000),rng.uniform(y0,y1,3000)]
    import shapely; P=P[shapely.contains_xy(G.edge.buffer(-10),P[:,0],P[:,1])]; d=[]
    for a,b in P:
        q=S.ray((G.o+G.R[0]*a+G.R[1]*b+G.R[2]*150)*1e-3,-G.R[2])[0]; d.append((np.array(q)*1e3-G.o)@G.R[2]-G.g.ev(a,b) if q is not None else np.nan)
    d=np.array(d); print(n,'отклонение стекла от поверхности печати, мм: мин %.3f макс %.3f, 1%%/99%% %.3f/%.3f'%(np.nanmin(d),np.nanmax(d),*np.nanpercentile(d,[1,99])),'пропусков',np.isnan(d).sum())
