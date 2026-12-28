#!/bin/bash
# runall.sh <out dir>: all avatars, two at a time
cd /tmp/claude-0/s/565722510795/scratchpad/chars; V=/tmp/claude-0/s/565722510795/scratchpad/work/venv/bin/python; O=$1; mkdir -p $O; A=($(ls rawav | sed 's/.npz//')); 
( $V /home/user/balagan/tools/characters/build_avatars.py rawav /home/user/balagan/game/assets/chars/clips.pack.json $O $(for((i=0;i<${#A[@]};i+=2));do echo ${A[i]};done) --meshopt $PWD/mo > log_a.txt 2>&1 ) &
$V /home/user/balagan/tools/characters/build_avatars.py rawav /home/user/balagan/game/assets/chars/clips.pack.json $O $(for((i=1;i<${#A[@]};i+=2));do echo ${A[i]};done) --meshopt $PWD/mo > log_b.txt 2>&1
wait; echo done
