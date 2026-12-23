"""Controleert proefzinnen-2.csv: boekzin bestaat, precies één woord gewisseld,
elk woord staat in bron/nieuw/, zin is nieuw. Gebruik: python3 check_proefzinnen.py"""
import csv, glob, re, sys, unicodedata
from pathlib import Path
R = Path(__file__).resolve().parents[2]
def n(s): return unicodedata.normalize('NFC', s).strip().rstrip('.?!').strip()
boek = {n(r['tarifit']): r['nl'] for r in csv.DictReader(open(R/'bron/nieuw/zinnen.csv', encoding='utf-8'))}
woorden = set()
for f in glob.glob(str(R/'bron/nieuw/*.csv')) + glob.glob(str(R/'bron/nieuw/*.md')):
    woorden |= set(re.findall(r"[^\s,;:.?!()\[\]\"|/*`]+", unicodedata.normalize('NFC', open(f, encoding='utf-8').read())))
# Na 'waa' (niet) hebben sommige werkwoorden een andere stam: die gewone vorm mag dan niet voorkomen.
anders = {r['Basis']: r['Verleden na waa (niet)'] for r in csv.DictReader(open(R/'bron/nieuw/werkwoorden.csv', encoding='utf-8'))
          if r['Verleden'] != r['Verleden na waa (niet)']}
# Vormen die de 'na waa'-stam al bevatten (zoals swiɣ) zijn goed.
gewoon = {v for r in csv.DictReader(open(R/'bron/nieuw/vervoegingen.csv', encoding='utf-8'))
          if r['Basis'] in anders and r['Tijd'] == 'verleden'
          for k, v in r.items() if k not in ('Nederlands', 'Basis', 'Tijd') and anders[r['Basis']] not in v}
fout = 0
eerder = {n(r['tarifit']) for r in csv.DictReader(open(R/'_project/zinlab/proefzinnen.csv', encoding='utf-8'))}
for r in csv.DictReader(open(R/'_project/zinlab/proefzinnen-2.csv', encoding='utf-8')):
    z, b = n(r['tarifit']), n(r['boekzin'])
    a, c = b.split(), z.split()
    wissel = [y for x, y in zip(a, c) if x != y]
    mis = [w for w in c if w not in woorden and not all(d in woorden for d in w.split('-'))
           and re.sub(r'-(enni|nni)$', '', w) not in woorden]  # -enni = 'die/dat' (grammatica)
    probleem = [t for t, ja in (('boekzin onbekend', b not in boek), ('niet precies 1 wissel', len(a) != len(c) or len(wissel) != 1),
                ('staat al in boek', z in boek), ('gewone vorm na waa', 'waa' in c and any(w.split('-')[-1] in gewoon for w in c)), ('al in ronde 1', z in eerder), (f'niet in bron: {mis}', bool(mis))) if ja]
    if probleem: fout += 1; print(r['nr'], z, probleem)
print('fouten:', fout); sys.exit(1 if fout else 0)
