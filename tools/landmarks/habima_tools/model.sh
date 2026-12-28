#!/bin/bash
# model.sh <id>: (re)load the model viewer with one model and cut the holes of the pack into its floor
cd /tmp/claude-0/s/565722510795/scratchpad/lm_habima; id=${1:-$(cat cur)}; echo -n $id > cur; curl -s -m 50 "localhost:8795/reload?page=dev/model.html%3Fid%3D$id%26x%3D" >/dev/null; curl -s -m 20 localhost:8795/js --data-binary @hole.js; echo
