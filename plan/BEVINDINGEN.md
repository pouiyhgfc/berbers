# Bevindingen

Lees dit vóór je iets aan de zinnen doet, zodat niets dubbel wordt uitgezocht.

**Zo houd je het bij:** na elke stap onderaan één regel toevoegen. Oude regels niet herschrijven.
Klopt er een niet meer, schrijf dan een nieuwe regel met "vervangt B…". Alleen wat nog geldt telt.

## Log
| Nr | Datum | Bevinding of besluit | Bewijs |
|---|---|---|---|
| B1 | 2026-12-22 | Zinnen uit sjablonen waren onlogisch en zijn van de site gehaald. Niet opnieuw zo maken. | `plan/ZINNEN-PLAN.md` |
| B2 | 2026-12-23 | Een statistisch systeem leert uit 1208 boekzinnen geen zinsbouw. Niet opnieuw proberen met alleen deze zinnen. | `_project/zinlab/test.md` |
| B3 | 2026-12-23 | Idries keurde goed: Claude stelt zelf proefzinnen samen, minder maar nauwkeuriger. Niet op de site zonder zijn ja. Vervangt voor proefzinnen "alleen met een script". | gesprek |
| B4 | 2026-12-23 | Er is geen spreker beschikbaar. Claude controleert zelf; dat zegt niets over hoe natuurlijk het klinkt. | gesprek |
| B5 | 2026-12-23 | 40 proefzinnen nagelopen: 17 "Zo in het boek", 23 "Volgens de regels". | `_project/zinlab/proefzinnen.csv` |
| B6 | 2026-12-23 | "Spelen met iemand" met `akeḏ` staat niet in het boek. Niet gebruiken. | `bron/nieuw/zinnen.csv` |
| B7 | 2026-12-23 | `yeqqim` = bleef / ging zitten, niet "zat". `yeqqim itiraa` = begon te spelen. | `bron/nieuw/zinnen.csv` |
| B8 | 2026-12-23 | Idries wil de 17 "Zo in het boek"-zinnen niet op de site. Op de site blijven alleen boekzinnen. | gesprek |
| B9 | 2026-12-24 | Na `waa` hebben sommige werkwoorden een andere stam (`ṭṭeṣ` → `ṭṭiṣ`, `ssen` → `ssin`, `ẓṛa` → `ẓṛi`). Altijd de kolom "Verleden na waa (niet)" nakijken. | `bron/nieuw/werkwoorden.csv` |
| B10 | 2026-12-24 | Ronde 2: 40 zinnen, elk een boekzin met precies één woord gewisseld. Controle: `python3 _project/scripts/check_proefzinnen.py` (0 fouten). | `_project/zinlab/proefzinnen-2.csv` |
| B11 | 2026-12-24 | Alle 80 zinnen (ronde 1 en 2) nagekeken op de vorm na een voorzetsel en op man/vrouw bij het werkwoord: geen fouten. | controlescript + nalezen |
| B12 | 2026-12-24 | Ronde 3: 20 zinnen van nieuwe soorten (vragen, "als", "de … die", opdracht, "niet"): 0 fouten in de controle. Meer zinnen van een al geteste soort voegt weinig toe. | `_project/zinlab/proefzinnen-3.csv` |
| B13 | 2026-12-29 | u.tarifiyt.com (pagina van een vriend) bevat de onderwerpen van de betaalde uTalk-cursus Tarifit: woorden niet overnemen, ook niet in bron/. | cursusnamen vergeleken met https://utalk.com/store/berber |
| B14 | 2026-12-30 | Export van u.tarifiyt.com (B13) alleen vergeleken met de woordenlijst; niets overgenomen. Na te kijken in eigen lijst: w0083 "duif" is waarschijnlijk "druif", w0067 en w0118 hebben het ligatuurteken voor ff, en de 31 rijen `alleen_oude_site` hebben vaak een verkeerde woordsoort. | `bron/nieuw/woorden.csv`, `assets/woordenlijst/woordenlijst.csv` |
| B15 | 2026-12-30 | Idries doet niets met de export van u.tarifiyt.com. Niet opnieuw vergelijken of voorstellen. De mogelijke fouten in de eigen lijst uit B14 staan nog open. | besluit Idries |
| B16 | 2026-12-30 | Open woordenlijst van Kossmann (WOLD, vocabulary 6, Tarifiyt): bevestigt dat w0083 druif is en niet duif, geeft een ander woord voor duif, en is bruikbaar als controlebron. Nog niets overgenomen. | https://wold.clld.org/vocabulary/6 ; data: github lexibank/wold |
| B17 | 2026-12-30 | Alle 29 pagina's van de woordenlijst (p. 190-218) opnieuw regel voor regel nagelezen: de Tarifit-vormen kloppen. Niet nog eens doen. Fouten zaten in de vertalingen (Engels automatisch uit het Nederlands) en in woorden die niet in het boek staan. | tak `woordenlijst-controle` |
| B18 | 2026-12-30 | De woordenlijst in het boek heeft zelf drukfouten; de grammatica gaat voor. Voorbeeld: p. 212 `ṯiřefṯ`, maar p. 40 en 45 `ṯiřeft` met de regel erbij. | scans p. 40, 45, 46, 59 |
| B19 | 2026-12-30 | Idries wil geen islamitische termen, geen dubbele groeten en geen algemene (Arabische) groeten in de woordenlijst. Ze blijven wel in de boekdialogen en de lestekst staan. Niet opnieuw toevoegen. | `bron/besluiten/woorden-weglaten.txt` |

## Werkwijze voor nieuwe zinnen
1. Begin bij een boekzin en wijk zo min mogelijk af.
2. Elk woord moet in `bron/nieuw/` staan en de zin mag nog niet in het boek staan.
3. Nalopen op logica en vorm, daarna markeren: "Zo in het boek" of "Volgens de regels".

## Open
- Geen.
