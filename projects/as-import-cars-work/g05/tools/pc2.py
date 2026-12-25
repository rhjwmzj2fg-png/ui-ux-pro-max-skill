# лучи снимка на готовые детали из кэша модуля: python pc2.py <имя кэша> <материалы через запятую|*> "c10:x,y x,y" "c14:…"
import sys,glob,os,json,numpy as np,tri3
sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail')
import lib as L
f=max(glob.glob(f'cache/{sys.argv[1]}-*.npz'),key=os.path.getmtime); Z=np.load(f,allow_pickle=True); key=json.loads(str(Z['meta']))['key']; ms=sys.argv[2].split(',')
P,N=[],[]
for i,k in enumerate(key):
    if ms!=['*'] and k[1] not in ms: continue
    P.append(Z[f'{i}P']); N.append(Z[f'{i}N'])
sk=L.Skin(dict(P=np.concatenate(P).astype(float),N=np.concatenate(N).astype(float)))
for a in sys.argv[3:]:
    c,pts=a.split(':'); C=tri3.cam(c); print(c)
    for q in pts.split():
        o,d=tri3.ray(C,*[float(v) for v in q.split(',')]); p,n=sk.ray(o,d); print('  ',q,None if p is None else (p.round(4).tolist(),n.round(2).tolist()))
