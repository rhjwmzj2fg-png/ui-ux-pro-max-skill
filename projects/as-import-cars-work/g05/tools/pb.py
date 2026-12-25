# линии с фото 10 -> на поверхность дивана BMW (правая половина), сравнение со швами BMW: вид сверху / спереди
import sys, os, json; sys.path.insert(0,'/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail'); os.environ['X5DIR']='/tmp/claude-0/s/616312895387/scratchpad/x5'
import numpy as np, car, lib as L
from tri3 import cam, ray
from mir2 import K as KC
from PIL import Image, ImageDraw
C=cam('c10'); c=car.Car(); S=json.load(open('seam-rb.json'))
def hit(sk,P):
    out=[]
    for p in P: o,d=ray(C,*p); h,n=sk.ray(tuple(o),tuple(d)); out.append(None if h is None else h)
    return [q for q in out if q is not None]
sk=L.Skin(c.smooth(537,543,544,k=4)); a=lambda t: t
R={k:hit(sk,v[0]) for k,v in KC.items()}
def pic(lines,seams,ax,box,k,out):
    W,H=int((box[1]-box[0])*k),int((box[3]-box[2])*k); im=Image.new('RGB',(W,H),(255,255,255)); d=ImageDraw.Draw(im); f=lambda p: ((p[ax[0]]-box[0])*k,H-(p[ax[1]]-box[2])*k)
    for t in np.arange(np.ceil(box[0]/.05)*.05,box[1],.05): d.line([((t-box[0])*k,0),((t-box[0])*k,H)],fill=(225,225,225)); d.text(((t-box[0])*k+2,2),'%.2f'%t,fill=(120,120,120))
    for t in np.arange(np.ceil(box[2]/.05)*.05,box[3],.05): d.line([(0,H-(t-box[2])*k),(W,H-(t-box[2])*k)],fill=(225,225,225)); d.text((2,H-(t-box[2])*k),'%.2f'%t,fill=(120,120,120))
    for q in seams: d.line([f(p) for p in q],fill=(30,30,220),width=2)
    for q in lines: d.line([f(p) for p in q],fill=(220,30,30),width=2)
    im.save(out)
pic(R.values(),[v for k,v in S.items() if k[0]=='C'],(1,0),(0,.74,2.04,2.56),1500,'pb-c.png')
json.dump({k:[list(map(float,p)) for p in v] for k,v in R.items()},open('pb-c.json','w'))
