"""Builds vehicles (mesh + baked AO + LOD + metadata) into scratch pickles: build_vehicle.py sedan hatch ...
pack_vehicles.py merges the pickles into the game file.  Needs Blender's python module (bpy) + numpy, scipy, shapely."""
import os, sys, time, pickle
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
for p in filter(None, os.environ.get('BALAGAN_PYLIB', '/tmp/claude-0/s/565722510795/scratchpad/work/venv/lib/python3.13/site-packages').split(':')): sys.path.append(p)
BLD = os.environ.get('BALAGAN_VEH_BUILD', '/tmp/claude-0/s/565722510795/scratchpad/veh/build')


def save(name, meshes, parts, meta):
    os.makedirs(BLD, exist_ok=True)
    pickle.dump({'meshes': {k: v.arrays() for k, v in meshes.items() if v.tris}, 'parts': parts, 'meta': meta}, open(os.path.join(BLD, name + '.pkl'), 'wb'))


def load(name): return pickle.load(open(os.path.join(BLD, name + '.pkl'), 'rb'))


def main(names, ao=True):
    import registry
    for n in names:
        t = time.time(); meshes, parts, meta = registry.build(n, ao); save(n, meshes, parts, meta)
        tr = {k: m.tris for k, m in meshes.items()}; print(n, round(time.time() - t, 1), 's  total', sum(v for k, v in tr.items() if k != 'lod' and not k.startswith('wheel')), tr)


if __name__ == '__main__': main([a for a in sys.argv[1:] if not a.startswith('-')], '-noao' not in sys.argv)
