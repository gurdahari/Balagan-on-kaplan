#!/bin/bash
# syntax check of every module of the game, four side by side
cd /home/user/balagan; D=/tmp/claude-0/s/565722510795/scratchpad/agents/main/chk
xargs -P4 -I{} sh -c 'f="'$D'/$(echo "{}" | tr "/" "_").mjs"; cp "{}" "$f"; node --check "$f" 2>&1 | head -4' < /tmp/claude-0/s/565722510795/scratchpad/agents/main/files.txt
grep -rln "^<<<<<<< \|^>>>>>>> " game docs tools --include=*.js --include=*.md --include=*.css --include=*.mjs --include=*.py | head
echo "checked $(wc -l < /tmp/claude-0/s/565722510795/scratchpad/agents/main/files.txt) files"
