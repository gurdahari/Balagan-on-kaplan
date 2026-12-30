#!/bin/bash
# The small ear of the game: tools/brain/ear/build.sh <work folder> [python with numpy and scipy]. Three minutes, one processor. The subjects and questions must have their numbers first (tools/brain/build.sh).
set -e
H=$(cd "$(dirname "$0")" && pwd); W=${1:?work folder}; PY=${2:-python3}
node --max-old-space-size=6000 "$H/samples.mjs" "$W" ${PER:-2600}
"$PY" -I "$H/train.py" "$W" "$H/../../../game/assets/brain/ear.json" n=${N:-16384} d=${D:-96} epochs=${EPOCHS:-5} show=${SHOW:-dev}
