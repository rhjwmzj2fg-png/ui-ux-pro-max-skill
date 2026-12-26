#!/bin/bash
# несколько наружных кадров подряд в фоне: ev.sh <узлы> <сэмплы> <ширина> вид:выход ...
cd /tmp/claude-0/s/616312895387/scratchpad/x5; m="$1"; s=$2; w=$3; shift 3; rm -f ev.log
for q in "$@"; do T=2 THR=${THR:-4} timeout 600 ./e.sh "${q%%:*}" "${q##*:}" "$m" $s $w >> ev.log 2>&1; done; echo КОНЕЦ >> ev.log
