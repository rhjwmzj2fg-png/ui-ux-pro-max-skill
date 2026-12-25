import numpy as np, json
from mir import mir
A=dict(in_rear_c=((725.4,1101.3),(812.3,898.3)),in_front_c=((776,1156),(842.9,934.9)),in_rear_o=((710,1139.1),(820.3,882)),in_front_o=((761.3,1195.1),(852.3,919.6)),in_icon=((749.9,1139.9),(837.9,904.9)),out_rear_c=((628,1324),(840,829.5)),out_front_c=((693.3,1393.6),(870,862.5)))
Q={}
for k,(a,b) in A.items(): p,e=mir('c10',a,b); Q[k]=p; print('%-12s'%k,np.round(p,4),'невязка %.1f мм'%(e*1e3))
print('шаг ISOFIX (норма 280 мм): %.1f и %.1f'%tuple(1e3*(Q['out_'+s]-Q['in_'+s])[1] for s in ('rear_c','front_c')))
print('ширина крышки %.1f %.1f, длина %.1f'%(1e3*(Q['in_rear_o']-Q['in_rear_c'])[1],1e3*(Q['in_front_o']-Q['in_front_c'])[1],1e3*np.linalg.norm(Q['in_rear_c']-Q['in_front_c'])))
