#!/bin/bash
# пересобрать все узлы заново в два потока: all.sh  (журнал all.log)
cd /tmp/claude-0/s/616312895387/scratchpad/x5; rm -f all.log
one(){ s=$(date +%s); FRESH=1 T=2 C=560 timeout 580 ./node.sh $1 >> all-$1.log 2>&1; echo "$1 $(( $(date +%s)-s )) c, код $? $(tail -c 120 all-$1.log | tr '\n' ' ')" >> all.log; rm -f all-$1.log; }
( for m in bench wheel console vents column audio pedals mirror consr belts; do one $m; done ) &
( for m in seat dash climate.climate lamp door doorr doorb roof pillar ohc floor; do one $m; done ) &
wait; echo КОНЕЦ >> all.log
