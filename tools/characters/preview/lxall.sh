#!/bin/bash
# lxall.sh <level> <prefix>: that level of all avatars, six per sheet, two processes
cd /tmp/claude-0/s/565722510795/scratchpad/chars; A=($(ls surf | grep pkl$ | sed 's/.pkl//')); L=$1; O=$2; n=${#A[@]}
run() { for ((i=$1;i<n;i+=12)); do ./lx3.sh ${O}_$((i/6)) $L ${A[@]:i:6} 2>&1 | grep -v dark; done; }
run 0 > lxall_a.txt & run 6 > lxall_b.txt; wait; cat lxall_a.txt lxall_b.txt
