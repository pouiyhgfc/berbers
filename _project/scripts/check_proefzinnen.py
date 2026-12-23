"""Controleert proefzinnen-2.csv en later: boekzin bestaat, precies één woord gewisseld,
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
# Vorm van het naamwoord na een voorzetsel (grammatica hoofdstuk 5).
vrij, verbonden = set(), set()
for r in csv.DictReader(open(R/'bron/nieuw/naamwoorden.csv', encoding='utf-8')):
    for a, b in (('Enkelvoud', 'Na voorzetsel (ev)'), ('Meervoud', 'Na voorzetsel (mv)')):
        if r[a] and r[b] and r[a] != r[b]: vrij.add(r[a]); verbonden.add(r[b])
def vorm_fout(c):
    for voor, w in zip(c, c[1:]):
        s = re.sub(r'-(enni|nni|a)$', '', w)
        if voor in {'x', 'i', 'ḏi', 's', 'zi', 'n', 'ijj', 'ijjen', 'yijj'} and s in vrij - verbonden: return True
        if voor in {'ař', 'mbřa', 'ḇřa'} and s in verbonden - vrij: return True
    return False
for f in sorted(glob.glob(str(R/'_project/zinlab/proefzinnen-*.csv'))):
  for r in csv.DictReader(open(f, encoding='utf-8')):
    z, b = n(r['tarifit']), n(r['boekzin'])
    a, c = b.split(), z.split()
    wissel = [y for x, y in zip(a, c) if x != y]
    mis = [w for w in c if w not in woorden and not all(d in woorden for d in w.split('-'))
           and re.sub(r'-(enni|nni)$', '', w) not in woorden]  # -enni = 'die/dat' (grammatica)
    probleem = [t for t, ja in (('boekzin onbekend', b not in boek), ('niet precies 1 wissel', len(a) != len(c) or len(wissel) != 1),
                ('staat al in boek', z in boek), ('gewone vorm na waa', any(x == 'waa' and y.split('-')[-1] in gewoon for x, y in zip(c, c[1:]))),
                ('verkeerde vorm na voorzetsel', vorm_fout(c)), ('al in ronde 1', z in eerder), (f'niet in bron: {mis}', bool(mis))) if ja]
    if probleem: fout += 1; print(Path(f).name, r['nr'], z, probleem)
    eerder.add(z)
print('fouten:', fout); sys.exit(1 if fout else 0)
