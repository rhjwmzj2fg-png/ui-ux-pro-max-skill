# линии фото -> линии на детали: tr2.py <камера> файл.json ; {"имя": {"on":[номера], "p":"x,y x,y ..."}}
import sys, json; sys.path.insert(0,'.')
from trace import *
C=json.load(open(f'cam-{sys.argv[1]}.json')); c=car.Car(); e=np.array(C['eye']); J=json.load(open(sys.argv[2]))
for n,j in J.items():
    sk=L.Skin(c.smooth(*j['on'],k=4)); out=[]
    for q in j['p'].split():
        x,y=[float(t) for t in q.split(',')]; h,m=sk.ray(e,ray(C,x,y)); out.append(None if h is None else h)
    print(n,'= ['+', '.join('None' if h is None else '(%.4f, %.4f, %.4f)'%tuple(h) for h in out)+']')
