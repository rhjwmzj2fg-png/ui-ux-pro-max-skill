#!/bin/bash
# крупный план: l.sh "(глаз)" "(цель)" фокус выход узлы [сэмплы] [ширина] [высота] [объекты]
export X5DIR=/tmp/claude-0/s/616312895387/scratchpad/x5 X5TEX=/tmp/claude-0/s/616312895387/scratchpad/x5/tex
rm -f $X5DIR/"$4"; cd /home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail && /tmp/claude-0/s/616312895387/scratchpad/venv/bin/python look.py "$1" "$2" "$3" $X5DIR/"$4" "${@:5}" 2>&1 | grep -v "^00:\|^Read\|^Fra\|^$\|render  \|Deprec\|use_nodes" | tail -${T:-8} | cut -c1-${C:-220}
