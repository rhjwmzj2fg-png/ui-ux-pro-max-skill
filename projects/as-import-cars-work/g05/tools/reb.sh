#!/bin/bash
# пересчёт сглаженных деталей BMW и всех наружных узлов; конец: «КОНЕЦ» в reb.log
cd /tmp/claude-0/s/616312895387/scratchpad/x5
T0=900 ./p.sh slw.py Body > slw1.log 2>&1 & T0=900 ./p.sh slw.py -Body > slw2.log 2>&1 & wait
for m in front fix fog plate lampt lampf side gate post top rear glass exmir grip wiper; do rm -f cache/$m-*.npz; done
./node.sh front fix side gate; ./node.sh post top rear lampt; ./node.sh glass wiper plate grip lampf; ./node.sh exmir fog; echo КОНЕЦ
