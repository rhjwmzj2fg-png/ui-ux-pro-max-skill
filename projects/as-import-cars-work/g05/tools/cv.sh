#!/bin/bash
# несколько сравнений с наружными фото подряд: cv.sh <узлы> <сэмплы> <ширина> камера:рамка:выход[:объекты] ...
cd /tmp/claude-0/s/616312895387/scratchpad/x5; m="$1"; s=$2; w=$3; shift 3; L=cv-$$.log
for q in "$@"; do IFS=: read c b o ob <<< "$q"; T=2 THR=${THR:-4} EXT=${EXT:-day} timeout 900 ./c.sh $c $b $o "$m" $s $w $ob >> $L 2>&1; done; echo КОНЕЦ >> $L
