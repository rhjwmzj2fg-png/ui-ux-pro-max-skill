#!/bin/bash
# три развёртки порога друг под другом: sill.sh x0 x1 z0 z1 мм/px выход [шаг x] [шаг z]
Y="500:924,900:923,1300:923,1700:921,2000:920,2200:926,2400:940,2600:955"
for c in x31s x28s x27s x32s; do $PY orsd.py s-$6-$c.png $c $5 $1,$2,$3,$4 $Y 1.35 ${7:-20} ${8:-5} & done; wait
$PY -c "
from PIL import Image
a=[Image.open('s-$6-%s.png'%c) for c in ('x31s','x28s','x27s','x32s')]; w,h=a[0].size; c=Image.new('RGB',(w,4*h+24)); [c.paste(i,(0,k*(h+8))) for k,i in enumerate(a)]; c.save('$6',quality=93); print(c.size)"
