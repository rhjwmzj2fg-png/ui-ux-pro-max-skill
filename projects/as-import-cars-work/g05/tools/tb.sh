#!/bin/bash
# полный след ошибки узла: tb.sh модуль
export X5DIR=/tmp/claude-0/s/616312895387/scratchpad/x5 X5TEX=/tmp/claude-0/s/616312895387/scratchpad/x5/tex
cd /home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail; timeout ${2:-55} /tmp/claude-0/s/616312895387/scratchpad/venv/bin/python -c "
import sys,os; sys.path.insert(0,'.'); import car,asm,importlib; c=car.Car(); ic=car.Icons(os.environ['X5TEX']); q=('$1'+'.main').split('.'); m=importlib.import_module(q[0]); o=car.Out(); getattr(m,q[1])(c,o,ic); print(o.stat())" 2>&1 | grep -v "^00:\|^    \^\|^$" | tail -${3:-24} | cut -c1-330
