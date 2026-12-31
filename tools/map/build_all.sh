#!/bin/bash
# rebuilds the whole city from the downloaded data: tools/map/build_all.sh [first stage 1-4] [last stage]
# settings: WORK (pickles between the stages), CITYOUT (folder of the pack), PY (python with shapely, numpy, pyarrow, pillow, mapbox_earcut), LOG
cd "$(dirname "$0")"; S=/tmp/claude-0/s/565722510795/scratchpad; PY=${PY:-$S/work/venv/bin/python}; export WORK=${WORK:-$S/work/}; L=${LOG:-${WORK}build.log}; : > "$L"
for s in build_ground build_city build_city2 build_city3; do i=$((i+1)); [ $i -lt ${1:-1} ] && continue; [ $i -gt ${2:-4} ] && continue; echo "== $s $(date +%T)" >> "$L"; timeout 900 "$PY" -u $s.py >> "$L" 2>&1 || { echo "FAILED $s" >> "$L"; exit 1; }; done; echo "== done $(date +%T)" >> "$L"
