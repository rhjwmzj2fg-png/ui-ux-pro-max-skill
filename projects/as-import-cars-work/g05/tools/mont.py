# плитки вокруг отмеченных точек, чтобы снять их точнее: mont.py p-<имя>.json <выход> [полуширина px] [плиток в ряд]
import sys, json; from PIL import Image, ImageDraw
J=json.load(open(sys.argv[1])); im=Image.open(J['photo']).convert('RGB'); s=im.width/J['size'][0]; h=float(sys.argv[3]) if len(sys.argv)>3 else 40; n=int(sys.argv[4]) if len(sys.argv)>4 else 4; T=400; P=J['pts']; r=-(-len(P)//n); S=Image.new('RGB',(n*(T+6),r*(T+6)))
for i,p in enumerate(P):
    x,y=p[0],p[1]; t=im.crop([int((x-h)*s),int((y-h)*s),int((x+h)*s),int((y+h)*s)]).resize((T,T),Image.LANCZOS); d=ImageDraw.Draw(t); k=T/(2*h)
    for g in range(-int(h)//10*10,int(h)+1,10): c=T/2+g*k; col=(255,60,60) if g==0 else (120,120,120); d.line([(c,0),(c,T)],fill=col,width=1); d.line([(0,c),(T,c)],fill=col,width=1)
    d.text((5,5),'%s %d,%d'%(p[-1],x,y),fill=(255,255,0)); S.paste(t,((i%n)*(T+6),(i//n)*(T+6)))
S.save(sys.argv[2],quality=88); print(S.size)
