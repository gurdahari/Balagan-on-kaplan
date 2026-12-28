#!/bin/bash
# rebuilds the whole city from the downloaded data: tools/map/build_all.sh [first stage 1-4]
cd "$(dirname "$0")"; PY=${PY:-/tmp/claude-0/s/565722510795/scratchpad/work/venv/bin/python}; L=${LOG:-/tmp/claude-0/s/565722510795/scratchpad/gis/build.log}; : > $L
for s in build_ground build_city build_city2 build_city3; do i=$((i+1)); [ $i -lt ${1:-1} ] && continue; echo "== $s" >> $L; timeout 240 $PY -u $s.py >> $L 2>&1 || { echo "FAILED $s" >> $L; exit 1; }; done; echo "== done" >> $L
