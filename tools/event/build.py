"""Builds game/assets/event/event.pack.json (docs/EVENT_KIT.md):  python tools/event/build.py [item ...]   (with names: writes only these to /tmp/event_part.pack.json for a look)"""
import sys
from stages import *
import stages, street
def table():
    G = {**vars(stages), **vars(street)}; return [(n, G[n], f, m) for n, f, m in street.ITEMS if n in G]
if __name__ == '__main__':
    K = Kit(); only = sys.argv[1:]
    for n, f, far, m in table():
        if not only or n in only: K.build(n, f, far, **m)
    if not only: K.write()
    elif only[0] != 'dry': K.write('/tmp/event_part.pack.json')
