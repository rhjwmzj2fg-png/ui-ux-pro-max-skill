#!/bin/bash
# очередь уточнений камер без искажения: rk.sh камера:радиус:пропуск(m|-)...
cd /tmp/claude-0/s/616312895387/scratchpad/x5; H="$(cat hidex.txt)"
for q in "$@"; do IFS=: read n r s <<< "$q"; K=""; [ "$s" = m ] && K="$(cat skipm.txt)"; timeout 260 ../venv/bin/python refine2.py $n "$H" $r "$K" k0 > r-$n.log 2>&1; done
