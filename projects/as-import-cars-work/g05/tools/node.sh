#!/bin/bash
# собрать узлы в кэш без рендера: node.sh модуль [модуль…]; keep/<имя>.npz = копия для проб
export X5DIR=/tmp/claude-0/s/616312895387/scratchpad/x5 X5TEX=/tmp/claude-0/s/616312895387/scratchpad/x5/tex
cd /home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail
for m in "$@"; do ( s=$(date +%s); /tmp/claude-0/s/616312895387/scratchpad/venv/bin/python -c "
import sys,os; sys.path.insert(0,'.'); import car,asm; c=car.Car(); ic=car.Icons(os.environ['X5TEX']); md,o=asm.node('$m',c,ic); print('$m',o.stat())" 2>&1 | grep -v "^00:" | tail -4 | cut -c1-400; f=$(ls -t $X5DIR/cache/$m-*.npz | head -1); cp $f $X5DIR/keep/$m.npz; echo "$m за $(( $(date +%s)-s )) с" ) & done; wait
