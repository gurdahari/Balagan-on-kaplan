"""Builds game/assets/landmarks/azrieli.pack.json: python azrieli.py [stage ...]   stages: towers shell bridges roof mall (default: all)"""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from azrieli_plan import *
import azrieli_towers, azrieli_shell, azrieli_bridges
def build(stages):
    m = Model('azrieli', 540., 185., H0, replaces=['az_round', 'az_tri', 'az_square', 'az_podium'], seed=5)
    if 'towers' in stages: azrieli_towers.towers(m)
    if 'shell' in stages: azrieli_shell.shell(m)
    if 'bridges' in stages: azrieli_bridges.bridges(m)
    return m
if __name__ == '__main__':
    t = time.time(); m = build(sys.argv[1:] or ['towers', 'shell', 'bridges', 'roof', 'mall']); m.save(os.path.join(OUT, 'azrieli.pack.json')); register('azrieli'); print(round(time.time()-t, 1), 's')
