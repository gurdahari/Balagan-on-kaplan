#!/bin/bash
# stage the game and add the source backup
cd /home/user/balagan; S=/tmp/claude-0/s/565722510795/scratchpad; tools/publish/stage.sh build/web 2>&1 | tail -1; rm -f $S/backup/*; tar --exclude=.git --exclude=./build --exclude=./game/assets --exclude=node_modules --exclude=__pycache__ -cf - . | xz -T4 -6 > $S/backup/src.tar.xz; mkdir -p build/web/backup; base64 -w 0 $S/backup/src.tar.xz > build/web/backup/source.txt
cat > build/web/backup/README.txt <<R
Backup of the whole project "Balagan on Kaplan" ($(date -u +%F' '%H:%M) UTC, commit $(git rev-parse --short HEAD)).
source.txt = base64 of src.tar.xz (sha256 $(sha256sum $S/backup/src.tar.xz | cut -d' ' -f1)): all code, build tools, documents. Start reading at docs/PLAN.md.
Restore:
1. base64 -d source.txt > src.tar.xz; mkdir balagan; tar -xJf src.tar.xz -C balagan
2. Copy the folder "assets" of this published game to balagan/game/assets
3. python3 balagan/tools/publish/unsqueeze.py balagan/game      (turns the small packs back into plain packs)
4. Short sounds are inside assets/audio/sfx.pack.json as base64 mp3 files.
R
ls -la build/web/backup | tail -2
