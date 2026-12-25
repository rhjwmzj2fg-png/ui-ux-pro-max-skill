#!/bin/bash
# dl.sh <файл keep> <функция> "(глаз)" "(цель)" фокус выход модули [сэмплы w h объекты]
export X5DIR=/tmp/claude-0/s/616312895387/scratchpad/x5 X5TEX=/tmp/claude-0/s/616312895387/scratchpad/x5/tex
rm -f $X5DIR/"$6"; /tmp/claude-0/s/616312895387/scratchpad/venv/bin/python $X5DIR/dev.py "$1" "$2" "$3" "$4" "$5" $X5DIR/"$6" "${@:7}" 2>&1 | grep -v "^00:\|^Read\|^Fra\|^$\|render  \|Deprec" | tail -${T:-8} | cut -c1-${C:-320}
