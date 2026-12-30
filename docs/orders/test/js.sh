#!/bin/bash
# js.sh <code>: runs code in the joined game, without the noise of missing voice files
timeout ${T:-50} curl -s localhost:8790/js -d "$1" | grep -v "^error: Failed to load" | grep -v '^$' | cut -c1-${N:-600}
