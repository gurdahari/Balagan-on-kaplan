#!/bin/bash
# run1.sh module name... : one process, lowest priority, index merged at the end
. "$(dirname "$0")/env.sh"; cd $S; mkdir -p log
m=$1; shift
for n in "$@"; do timeout 600 nice -n 19 $PY $A/$m.py $n > log/$m.$n.log 2>&1; tail -n 1 log/$m.$n.log; done
$PY -c "import sys; sys.path.insert(0,'$A'); import bank; print('index', len(bank.write_index()[0]))"
