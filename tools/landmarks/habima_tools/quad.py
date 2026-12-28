"""python quad.py out frame  "cam8" "cam8" ... -> contact sheet of up to 4 pictures"""
import sys, subprocess; from PIL import Image
out, fr = sys.argv[1:3]; L = []; city = ['-c'] if '-c' in sys.argv else []
for i, c in enumerate([a for a in sys.argv[3:] if a != '-c']): r = subprocess.run(['python3', 'sh.py', f'shots/_q{i}.png', fr, *c.split(), *city], capture_output=True, text=True); print(r.stdout.strip()[-60:], r.stderr[-300:]); L.append(Image.open(f'shots/_q{i}.png').convert('RGB'))
w, h = L[0].size; n = len(L); c = Image.new('RGB', (w*(2 if n > 1 else 1), h*((n+1)//2)))
for i, a in enumerate(L): c.paste(a, ((i % 2)*w, (i//2)*h))
c.save(out)
