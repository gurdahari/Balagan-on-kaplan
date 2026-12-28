#!/bin/bash
# rebuild.sh type...  (at most two at a time)
cd /tmp/claude-0/s/565722510795/scratchpad/veh; mkdir -p log
printf '%s\n' "$@" | xargs -P 2 -I{} sh -c 'nice -n 5 ../work/bvenv/bin/python /home/user/balagan/tools/vehicles/build_vehicle.py {} > log/{}.txt 2>&1; tail -1 log/{}.txt'
