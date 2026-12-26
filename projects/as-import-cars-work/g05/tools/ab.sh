#!/bin/bash
# ab.sh <узлы> <сэмплы> <ширина> <объекты> "камера:рамка:выход:краска[:exp]" … — два сравнения с фото одновременно, ждёт готовности
M=$1; S=$2; W=$3; O=$4; shift 4; F=()
for a in "$@"; do IFS=: read c r f p e <<< "$a"; rm -f $f; F+=($f); (THR=${THR:-2} EXP=${e:-.45} EXT=${EXT:-day} PAINT=$p T=1 timeout ${TO:-57} ./c.sh $c $r $f $M $S $W $O > ${f%.jpg}.log 2>&1 &); done
for i in $(seq 1 29); do sleep 2; n=0; for f in ${F[@]}; do [ -f $f ] && n=$((n+1)); done; [ $n = ${#F[@]} ] && break; done
for f in ${F[@]}; do [ -f $f ] && echo $f готов || { echo $f НЕТ; grep -v "^00:" ${f%.jpg}.log | tail -2; }; done
