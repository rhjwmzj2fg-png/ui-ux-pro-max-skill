#!/bin/bash
# короткий запуск сравнения: c.sh <камера> <рамка> <выход> <узлы> [сэмплы] [ширина] [объекты]
export X5DIR=/tmp/claude-0/s/616312895387/scratchpad/x5 X5TEX=/tmp/claude-0/s/616312895387/scratchpad/x5/tex
rm -f $X5DIR/"$3" $X5DIR/"$3".png; cd /home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail && ../../../../../../../tmp/claude-0/s/616312895387/scratchpad/venv/bin/python cmp.py "$1" "$2" $X5DIR/"$3" "${@:4}" 2>&1 | grep -v "^00:\|^Read\|^Fra\|^$\|render  " | tail -${T:-12}
