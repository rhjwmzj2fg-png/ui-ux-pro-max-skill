#!/bin/bash
# dc.sh <файл keep> <функция> <камера> <рамка> <выход> <модули> [сэмплы] [ширина] [объекты]
export X5DIR=/tmp/claude-0/s/616312895387/scratchpad/x5 X5TEX=/tmp/claude-0/s/616312895387/scratchpad/x5/tex SCR=cmp.py
rm -f $X5DIR/"$5" $X5DIR/"$5".png; /tmp/claude-0/s/616312895387/scratchpad/venv/bin/python $X5DIR/dev.py "$1" "$2" "$3" "$4" $X5DIR/"$5" "${@:6}" 2>&1 | grep -v "^00:\|^Read\|^Fra\|^$\|render  \|Deprec" | tail -${T:-6} | cut -c1-${C:-320}
