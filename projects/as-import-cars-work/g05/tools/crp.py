# вырезки из большого фото с линейкой в пикселях кадра 1920: python crp.py <фото> <выход> <ширина плитки> <столбцов> x0,y0,x1,y1[:гамма] …
import sys; from PIL import Image, ImageDraw
im=Image.open(sys.argv[1]).convert('RGB'); s=im.size[0]/1920; W=int(sys.argv[3]); C=int(sys.argv[4]); T=[]
for a in sys.argv[5:]:
    b,_,g=a.partition(':'); x0,y0,x1,y1=map(float,b.split(',')); g=float(g or 1); k=W/(x1-x0); q=im.crop([int(v*s) for v in (x0,y0,x1,y1)]).resize((W,int((y1-y0)*k)),Image.LANCZOS).point(lambda v:min(255,int((v/255)**g*255))); d=ImageDraw.Draw(q)
    st=next(v for v in (1,2,5,10,20,50,100) if v*k>=38)
    for i in range(int(x0//st+1),int(x1//st+1)): X=(i*st-x0)*k; d.line((X,0,X,7),fill=(255,60,60)); d.text((X+2,0),str(i*st),fill=(255,60,60))
    for i in range(int(y0//st+1),int(y1//st+1)): Y=(i*st-y0)*k; d.line((0,Y,7,Y),fill=(255,60,60)); d.text((9,Y-5),str(i*st),fill=(255,60,60))
    T.append(q)
R=[T[i:i+C] for i in range(0,len(T),C)]; H=[max(q.size[1] for q in r) for r in R]; O=Image.new('RGB',(C*(W+6),sum(H)+6*len(H)),(255,255,255)); y=0
for r,h in zip(R,H):
    for i,q in enumerate(r): O.paste(q,(i*(W+6),y))
    y+=h+6
O.save(sys.argv[2],quality=90); print(O.size)
