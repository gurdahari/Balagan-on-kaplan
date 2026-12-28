#!/bin/bash
# waits for the surfaces, then levels of all avatars from the cache into avt3 (one process)
cd /tmp/claude-0/s/565722510795/scratchpad/chars; V=/tmp/claude-0/s/565722510795/scratchpad/work/venv/bin/python
while pgrep -f surf1.py > /dev/null; do sleep 2; done
$V lt.py avt3 $(ls surf | grep 'pkl$' | sed 's/.pkl//') > avbg.txt 2>&1; echo finished >> avbg.txt
