"""Builds game/assets/landmarks/azrieli.pack.json: python azrieli.py [stage ...]   stages: towers shell bridges roof mall (default: all)
Modules: azrieli_plan (real outlines, levels) - azrieli_towers - azrieli_shell (street walls, arcades, glass hall) - azrieli_bridges - azrieli_doors (entrances) - azrieli_roof - azrieli_rooms (plan of the shops)
azrieli_mall (floors, openings, walls, moving stairs) - azrieli_fit (furniture, food court, cinema) - azrieli_walk (paths, zones); shared: kit, furniture, shops, bake."""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from azrieli_plan import *
import azrieli_towers, azrieli_shell, azrieli_bridges, azrieli_mall, azrieli_fit, azrieli_doors, azrieli_roof, azrieli_walk, bake
def build(stages, light=True):
    m = Model('azrieli', 540., 185., H0, replaces=['az_round', 'az_tri', 'az_square', 'az_podium'], seed=5)
    if 'towers' in stages: azrieli_towers.towers(m)
    if 'shell' in stages: azrieli_shell.shell(m)
    if 'bridges' in stages: azrieli_bridges.bridges(m)
    if 'mall' in stages: azrieli_mall.mall(m); azrieli_fit.furnish(m); azrieli_doors.doors(m)
    if 'roof' in stages: azrieli_roof.roof(m)
    if 'mall' in stages: azrieli_walk.walk(m)
    if 'mall' in stages and light: bake.light(m)
    return m
if __name__ == '__main__':
    t = time.time(); A = [a for a in sys.argv[1:] if a[0] != '-']; out = [a[5:] for a in sys.argv[1:] if a.startswith('-out=')]; m = build(A or ['towers', 'shell', 'bridges', 'roof', 'mall'], '-dark' not in sys.argv)
    m.save(os.path.join(OUT, (out[0] if out else 'azrieli')+'.pack.json')); print(round(time.time()-t, 1), 's')
    if not out: register('azrieli')
