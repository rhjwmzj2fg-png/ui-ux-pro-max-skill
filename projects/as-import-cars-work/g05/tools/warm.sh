#!/bin/bash
# собрать кэш узлов и сглаженных деталей BMW без рендера: warm.sh модули [BODY=1]
export X5DIR=/tmp/claude-0/s/616312895387/scratchpad/x5 X5TEX=/tmp/claude-0/s/616312895387/scratchpad/x5/tex
cd /home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail
s=$(date +%s); /tmp/claude-0/s/616312895387/scratchpad/venv/bin/python -c "
import sys; sys.path.insert(0,'.'); import asm; c,O,M=asm.cabin('$1'.split(',')); print(sum(sum(len(q[0]) for l in ms.values() for q in l) for ms in O.d.values()),'треугольников')" 2>&1 | grep -v "^00:" | tail -3 | cut -c1-300; echo "готово за $(( $(date +%s)-s )) с"
