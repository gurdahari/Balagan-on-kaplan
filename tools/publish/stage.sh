#!/bin/bash
# copies the finished game (without developer pages) into an empty folder: tools/publish/stage.sh <target>
set -e; T="$1"; [ -n "$T" ] || { echo "usage: stage.sh <target folder>"; exit 1; }; cd "$(dirname "$0")/../../game"; mkdir -p "$T"
[ -z "$(ls -A "$T")" ] || [ -f "$T/.stage" ] || { echo "$T is not empty and was not made by this script"; exit 1; }
find "$T" -mindepth 1 -delete; touch "$T/.stage"; tar --exclude=./dev --exclude='*.tmp*' --exclude='.*.swp' -cf - . | tar -xf - -C "$T"; python3 "$(dirname "$0")/../tools/publish/pack_sounds.py" "$T" 2>/dev/null || python3 ../tools/publish/pack_sounds.py "$T"; echo "$(find "$T" -type f | wc -l) files, $(du -sm "$T" | cut -f1) MB"
