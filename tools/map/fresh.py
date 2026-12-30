#!/usr/bin/env python3
"""Which businesses of the map were not checked for more than 60 days (or never)?
usage: fresh.py [days] [--street NAME] [--n 40] [--today 2027-03-01] [--all]
  days    default 60          --street  only streets whose name contains NAME (Hebrew, as in places_list.tsv)
  --n     lines to print      --today   counts from another day      --all   also the ones that are fresh
Reads places_list.tsv (written by places.py), places_fix.json and malls.tsv (what the malls and the market list themselves, with floors) next to it. Nearest to Habima Square first, old checks before "never".
What you find goes into the tables of places_fix.json (one row per line, with source and day), then places.py and quarters.py."""
import csv, datetime, json, math, os, sys
D = os.path.dirname(os.path.abspath(__file__)); A = sys.argv[1:]
if '-h' in A or '--help' in A: sys.exit(__doc__)
opt = lambda k, d: A[A.index(k)+1] if k in A else d
days = int(A[0]) if A and A[0].isdigit() else 60; now = datetime.date.fromisoformat(opt('--today', datetime.date.today().isoformat())); n = int(opt('--n', 40)); st = opt('--street', '')
age = lambda s: (now-datetime.date.fromisoformat(s)).days if s else None
L = [p for p in csv.DictReader(open(os.path.join(D, 'places_list.tsv'), encoding='utf8'), delimiter='\t') if st in p['street']]
for p in L: p['age'] = age(p['checked']); p['d'] = math.hypot(float(p['x'])+690, float(p['y'])-10)      # Habima Square in map metres
old = [p for p in L if p['age'] is not None and p['age'] > days]; never = [p for p in L if p['age'] is None]; unk = [p for p in L if p['state'] == 'unknown']
print('%s: %d businesses, %d checked in the last %d days, %d older, %d never; "unknown" after a check: %d' % (now, len(L), len(L)-len(old)-len(never), days, len(old), len(never), len(unk)))
S = {}
for p in old+never: S[p['street'] or '-'] = S.get(p['street'] or '-', 0)+1
print('open work by street: '+', '.join('%s %d' % q for q in sorted(S.items(), key=lambda q: -q[1])[:14]))
row = lambda p: print('  %-22s %-4s %-28s %-9s %-8s %s' % (p['street'][:22], p['no'], (p['he'] or p['en'])[:28], p['kind'], p['state'] or '-', 'never checked' if p['age'] is None else 'checked %s, %d days ago' % (p['checked'], p['age'])))
W = sorted(old, key=lambda p: p['d'])+sorted(never, key=lambda p: (p['d']//150, -float(p['trust'])))+(sorted([p for p in L if p not in old and p not in never], key=lambda p: p['d']) if '--all' in A else [])
for p in W[:n]: row(p)
if len(W) > n: print('  ... and %d more (--n %d)' % (len(W)-n, len(W)))
M = {}
for p in csv.DictReader(open(os.path.join(D, 'malls.tsv'), encoding='utf8'), delimiter='\t'): M.setdefault(p['mall'], []).append(age(p['checked']))
if not st: print('malls (malls.tsv): '+', '.join('%s %d shops, %d days ago%s' % (k, len(v), max(v), ' !' if max(v) > days else '') for k, v in M.items()))
F = json.load(open(os.path.join(D, 'places_fix.json'), encoding='utf8'))      # places that were taken off or moved can come back: the same rule for the tables
T = [(k, r) for k in ('closed', 'moved', 'rename') for r in F.get(k, []) if st in r[0] and age(r[-1]) > days]
if T: print('rows of places_fix.json older than %d days:' % days)
for k, r in T[:n]: print('  %-7s %s %s %s (%s)' % (k, r[0], r[1], r[2], r[-1]))
P = [(k, v) for k, v in F.get('sources', {}).items() if 'itself' in v[2]]      # lists of the malls, the market and the chains: read these first
if P and (T or old or '--all' in A or not st): print('lists to read first: '+'; '.join('%s %s (%s)' % (v[2].split(',')[0], v[0], v[1]) for k, v in P))
