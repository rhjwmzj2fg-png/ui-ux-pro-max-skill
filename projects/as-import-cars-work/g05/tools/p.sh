#!/bin/bash
# запуск любого инструмента с нужным окружением: ./p.sh файл.py аргументы (предел T0 секунд)
source /tmp/claude-0/s/616312895387/scratchpad/x5/env.sh; cd /tmp/claude-0/s/616312895387/scratchpad/x5
export PYTHONPATH=/home/user/ui-ux-pro-max-skill/projects/as-import-cars-work/g05/detail
exec timeout ${T0:-57} $PY "$@" 2>&1
