#!/bin/bash
# запрос к серверу рендера: v.sh "<строка>" "<строка>" ...; ждёт до ${TO:-55} с
Q=/tmp/claude-0/s/616312895387/scratchpad/x5/srv; n=$(date +%s%N); for l in "$@"; do o=$(echo "$l" | grep -o "out=[^ ]*" | cut -d= -f2); [ -n "$o" ] && rm -f $Q/../$o; echo "$l"; done > $Q/$n.tmp0; mv $Q/$n.tmp0 $Q/$n.req
for i in $(seq 1 $((${TO:-55}*4))); do [ -f $Q/$n.done ] && { cat $Q/$n.done; echo; exit 0; }; sleep .25; done; echo "ещё идёт ($n):"; cat $Q/$n.part 2>/dev/null; exit 0
