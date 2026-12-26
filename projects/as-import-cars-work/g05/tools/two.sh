#!/bin/bash
# two.sh "вид1" "вид2" узел сэмплы объекты [ширина] [высота]: два студийных кадра рядом -> b3.jpg
cd /tmp/claude-0/s/616312895387/scratchpad/x5; source env.sh; rm -f b1.jpg b2.jpg
(T=1 THR=2 timeout 58 ./e.sh "$1" b1.jpg "$3" $4 ${6:-1200} ${7:-760} $5 > b1.log 2>&1) & (T=1 THR=2 timeout 58 ./e.sh "$2" b2.jpg "$3" $4 ${6:-1200} ${7:-760} $5 > b2.log 2>&1) & wait
$PY -c "
from PIL import Image
import os
a=[Image.open(f).convert('RGB') for f in ('b1.jpg','b2.jpg') if os.path.exists(f)];c=Image.new('RGB',(sum(i.size[0] for i in a)+8*(len(a)-1),max(i.size[1] for i in a)));x=0
for i in a: c.paste(i,(x,0)); x+=i.size[0]+8
c.save('b3.jpg',quality=92);print(len(a),c.size)"
