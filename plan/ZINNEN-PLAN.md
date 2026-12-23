# Plan: oefenzinnen opnieuw, nu logisch

Stand: alle gemaakte zinnen zijn van de site. Er staan alleen nog de 1208 zinnen uit het boek.
De oude 3102 staan bewaard in `_project/archief/zinnen-gemaakt.csv`.

## Waarom ging het mis

| Oorzaak | Voorbeeld | Omvang (van 3102) |
|---|---|---|
| Elk werkwoord kreeg dezelfde 4 zinnetjes | "waarom ben je gebeurd?" | ± 1390 |
| Zelfstandige naamwoorden gekozen op thema, niet op betekenis | "breng me YouTube", "ik wil een glaasje eten" | ± 930 |
| Vertaling geplakt uit losse woorden | "zij is een loon", "een mijn moeder" | door alles heen |
| Niemand las de zinnen; de controle keek alleen of elk woord bestaat | | alles |
| Het doel was "meer zinnen", niet "goede zinnen" | | alles |

## Hoe het beter kan

Zo doen taalonderzoekers het ook (BLiMP, arxiv.org/abs/1912.00582): elk woord krijgt kenmerken,
en een zinspatroon mag alleen woorden met het juiste kenmerk gebruiken.

1. **Labels per woord.** Persoon, dier, eten, drinken, plek, ding dat je koopt, ding dat je
   kunt dragen. Bij werkwoorden: wat kan erachter komen. AI vult dit in het Nederlands in, jij
   bladert erdoor. Bestand: `_project/zinlab/woordlabels.csv`.
2. **Alleen patronen uit een echte boekzin.** We nemen de boekzin en wisselen één woord voor een
   woord met hetzelfde label. Voorbeeld uit het boek: `xseɣ aḏ cceɣ iseřman` ("ik wil vis eten").
   Daar mag alleen ander eten in.
3. **Weinig en nuttig.** Hooguit 2 zinnen per woord, eerst de makkelijke woorden (A1), en in een
   les alleen woorden die al behandeld zijn.
4. **Nederlands per patroon goed schrijven**, met de juiste de/het en enkelvoud/meervoud.
5. **Drie keer lezen voor iets online komt:** een tweede AI leest alleen het Nederlands ("zou een
   mens dit zeggen?"), daarna jij, daarna een spreker voor het Tarifit.

Vaste regel blijft: niemand typt zelf Tarifit, een script haalt elke vorm uit `bron/nieuw/`.

## Stand: labelen en ontleden gedaan

Cijfers in `_project/zinlab/rapport.md`. Labels in `_project/zinlab/woordlabels.csv` (door AI, niet
nagekeken). Belangrijk gevolg: van de 1208 boekzinnen hebben er 1067 een eigen patroon. Hele
zinspatronen leren kan dus niet. We leren kleine stukjes: welk soort woord het boek na een
werkwoord (voorwerp of onderwerp) en na een voorzetsel zet (`_project/zinlab/geleerd.csv`).

## Stand: verstoptest gedaan

Uitslag in `_project/zinlab/test.md`. Met 1208 zinnen leert het systeem te weinig: het keurt maar
ongeveer de helft van de echte woordcombinaties goed en 39% van de echte woordvolgordes. Met
grovere merktekens keurt het 89% van de echte zinnen goed, maar ook 76 tot 80% van de kapotte.

Besluit: het systeem verzint geen zinsbouw. Een nieuwe zin is altijd een echte boekzin waarin
precies één woord is vervangen door een woord met hetzelfde label en dezelfde vorm.

## De test (eerst klein)

1. 10 patronen, 4 zinnen per patroon = **40 zinnen**, in een lijstje met twee vakjes:
   "Nederlands logisch?" en "Tarifit goed?".
2. Jij vult het eerste vakje in, een spreker het tweede.
3. **Geslaagd** bij minstens 36 van de 40 goed op allebei. Dan breiden we uit.
4. Niet geslaagd: het foute patroon aanpassen of schrappen, en opnieuw testen.

Niets komt op de site voordat de test geslaagd is.

## Nog te beslissen

- Kan een spreker 40 zinnen nakijken?
- In de grammatica staan nog een paar voorbeelden met *(regel)*, en in je Anki-deck zitten ook
  gemaakte voorbeeldzinnen. Ook weghalen, of na de test vervangen?
