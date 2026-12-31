#!/usr/bin/env python3
"""The opposite of squeeze.py: turns the small packs of a published game back into the plain packs that the tools read.
usage: unsqueeze.py <game folder>"""
import glob, json, os, sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')]
from pack import read_pack, write_pack
def one(p):
    if 'z' in json.load(open(p)): write_pack(p, *read_pack(p))
if __name__ == '__main__':
    for p in glob.glob(os.path.join(sys.argv[1], 'assets/**/*.pack.json'), recursive=True):
        if not p.endswith('sfx.pack.json'): one(p); print(p)
