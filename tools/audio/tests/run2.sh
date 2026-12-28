#!/bin/bash
# run2.sh module name...  : one short process per sound, two at a time, index merged at the end
. "$(dirname "$0")/env.sh"; cd $S; mkdir -p log
m=$1; shift
printf '%s\n' "$@" | xargs -P 2 -I{} sh -c "timeout 600 nice -n 5 $PY $A/$m.py {} > log/$m.{}.log 2>&1; tail -n 1 log/$m.{}.log"
$PY -c "import sys; sys.path.insert(0,'$A'); import bank; print('index', len(bank.write_index()[0]))"
