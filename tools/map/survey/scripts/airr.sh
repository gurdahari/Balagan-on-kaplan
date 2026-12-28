#!/bin/bash
# airr.sh name x0 y0 x1 y1 [rot] : zoom 21 aerial crop, optionally rotated by 90 degrees (north to the left) for north-south streets
cd /tmp/claude-0/s/565722510795/scratchpad/survey/py; P=/tmp/claude-0/s/565722510795/scratchpad/work/venv/bin/python
nice $P air.py ../sheets/$1.jpg $2 $3 $4 $5 1560 21 | tail -1
[ -n "$6" ] && $P -c "
from PIL import Image
p='../sheets/$1.jpg'; im=Image.open(p).rotate(90,expand=True); im.save(p,quality=87); print(im.size)"
exit 0
