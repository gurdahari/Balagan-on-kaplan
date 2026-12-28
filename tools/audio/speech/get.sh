#!/bin/bash
# get.sh repo dir file... : resumable downloads from the model hub into the scratchpad
r=$1; d=$2; shift 2
for f in "$@"; do mkdir -p "$d/$(dirname "$f")"; for t in 1 2 3 4; do curl -sSL -C - --retry 5 --retry-delay 3 -o "$d/$f" "https://huggingface.co/$r/resolve/main/$(python3 -I -c 'import sys,urllib.parse;print(urllib.parse.quote(sys.argv[1]))' "$f")" && break; sleep 4; done; ls -la "$d/$f" | awk '{print $5,$9}'; done
echo "finished $r"
