#!/bin/bash
# lx3.sh <out> <level> ids… : one row per avatar, current settings of one level
cd /tmp/claude-0/s/565722510795/scratchpad/chars; V=/tmp/claude-0/s/565722510795/scratchpad/work/venv/bin/python; O=$1; L=$2; shift 2; $V lxm.py $O $L "$@"
