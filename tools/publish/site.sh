#!/bin/bash
# writes the open web page of the game into a clone of the site repository (GitHub Pages serves its main branch):
#   tools/publish/site.sh <clone of gurdahari/gta-tel-aviv>   then commit and push there
# The page is the same build as everywhere (stage.sh) plus what is in tools/publish/site/: words and picture for shared links, icon, "add to home screen".
set -e; C="$1"; [ -d "$C/.git" ] || { echo "usage: site.sh <clone of the site repository>"; exit 1; }; C="$(cd "$C" && pwd)"; D="$(cd "$(dirname "$0")/../.." && pwd)"; B="$D/build/site"
grep -q 'gta-tel-aviv' "$C/.git/config" || { echo "$C is not the site repository"; exit 1; }
"$D/tools/publish/stage.sh" "$B"; find "$C" -mindepth 1 -maxdepth 1 ! -name .git -exec rm -rf {} +; tar --exclude=./.stage -C "$B" -cf - . | tar -xf - -C "$C"
cp "$D"/tools/publish/site/* "$C/"; rm "$C/head.html"; touch "$C/.nojekyll"
python3 - "$C/index.html" "$D/tools/publish/site/head.html" <<'P'
import sys,re
p,h=sys.argv[1:]; s=open(p,encoding='utf8').read(); s,n=re.subn(r'<meta name="claude:search"[^>]*>\n','',s); a='<link rel="stylesheet" href="css/game.css">'; assert n==1 and s.count(a)==1
open(p,'w',encoding='utf8').write(s.replace(a,open(h,encoding='utf8').read()+a))
P
python3 "$D/tools/publish/files.py" "$C" # last: the list by which the programs for Windows and Mac load the game (tools/desktop)
echo "$(find "$C" -path "$C/.git" -prune -o -type f -print | wc -l) files in $C"
