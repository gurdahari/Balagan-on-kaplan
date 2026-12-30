#!/bin/bash
# copies the finished game (without developer pages) into an empty folder: tools/publish/stage.sh <target>; the modules are put into a few files (RAW=1: left as they are)
set -e; [ -n "$1" ] || { echo "usage: stage.sh <target folder>"; exit 1; }; D="$(cd "$(dirname "$0")/../.." && pwd)"; mkdir -p "$1"; T="$(cd "$1" && pwd)"; cd "$D/game"
[ -z "$(ls -A "$T")" ] || [ -f "$T/.stage" ] || { echo "$T is not empty and was not made by this script"; exit 1; }
find "$T" -mindepth 1 -delete; touch "$T/.stage"; tar --exclude=./dev --exclude='*.tmp*' --exclude='.*.swp' --exclude='./assets/*/_*' -cf - . | tar -xf - -C "$T"; cp "$D/CREDITS.md" "$T/CREDITS.txt"; python3 "$D/tools/publish/pack_sounds.py" "$T"; "${PY:-python3}" "$D/tools/publish/squeeze.py" "$T"; [ -n "$RAW" ] || node "$D/tools/publish/bundle.mjs" "$T"; echo "$(find "$T" -type f | wc -l) files, $(du -sm "$T" | cut -f1) MB"
