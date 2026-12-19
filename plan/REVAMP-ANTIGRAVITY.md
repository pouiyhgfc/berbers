# Revamp van de cursus — plan voor Antigravity

Doel: de cursus gebruikt overal de nieuwe, gecontroleerde woorden, vormen, zinnen en grammatica. De oefenopdrachten gaan eruit, de uitleg wordt duidelijker, er komen veel meer zinnen bij en de code wordt opgeruimd.

## Stand

| Fase | Wat | Sessies | Status |
|---|---|---|---|
| 0 | Veilig beginnen, regels bijwerken | 1 | klaar |
| 1 | Oefenopdrachten eruit | 1 | klaar |
| 2 | Nieuwe woordenlijst op de site | 1 | klaar |
| 3 | Nieuwe zinnen erin + zinnenmaker | 2 | klaar |
| 4 | Nieuwe grammatica-pagina | 1–2 | klaar |
| 5 | Lessen herschrijven, per blok | 8 | klaar |
| 6 | Code opruimen | 2 | sessie 6a klaar |
| 7 | Eindcontrole | 1 | open |

Werk de kolom Status bij aan het eind van elke sessie.

## Het nieuwe bronmateriaal (`bron/nieuw/`)

Alles hierin is gecontroleerd tegen het boek (Mourigh & Kossmann). Dit is vanaf nu de enige bron voor Tarifit.

| Bestand | Inhoud |
|---|---|
| `woorden.csv` | 1985 woorden met id, andere versies, Nederlands, woordsoort, meervoud (+ of het uit het boek komt), vrouwelijke vorm, thema, niveau, de leervolgorde (`deel`, `stap`, `volgorde`) en je oude spelling (`oude_spelling`) |
| `vervoegingen.csv` | alle werkwoorden vervoegd: verleden, verleden na waa, nu, toekomst, voor ik/jij/hij/zij/wij/jullie/zij |
| `werkwoorden.csv` | per werkwoord de hoofdvormen |
| `naamwoorden.csv` | enkelvoud, meervoud, geslacht en de verbonden vorm (na voorzetsel) |
| `bijvoeglijk.csv` | mannelijk, vrouwelijk, meervoud en verbonden vormen |
| `zinnen.csv` | 1208 boekzinnen (spelling verbeterd) + 678 gemaakte zinnen (`bron` = `gemaakt (patroon)`). Zelfde kolommen als `assets/zinnen/zinnen.csv` |
| `grammatica.md` | de grammatica in gewone taal, 18 hoofdstukken |
| `zinpatronen.md` | de patronen waarmee nieuwe zinnen gemaakt mogen worden |
| `oude-site-woorden.csv` | 31 woorden van de huidige site die in de nieuwe lijst ontbreken of anders gespeld zijn |

Andere versies van een woord staan in `andere_versies`, gescheiden door ` / `. Ze zijn allemaal goed en mogen nergens wegvallen.

## Vaste regels voor elke sessie

1. **Typ nooit zelf Tarifit.** Elk Tarifit-woord komt letterlijk uit een bestand in `bron/nieuw/`. Nieuwe zinnen maak je alleen met een script dat `zinpatronen.md` invult met vormen uit die bestanden.
2. **Jij mag wel:** HTML, CSS, JS en Python schrijven, Nederlandse uitleg schrijven en Nederlands naar Engels vertalen.
3. **Eén fase per sessie, direct op `main`.** Zet vóór je begint een tag `voor-fase-N` (bij fase 5: `voor-fase-5-blok-B`), zodat alles terug te draaien is. Commit en push pas naar `main` als `make check` en `check_links.py` slagen. Vercel zet `main` meteen live, dus push nooit iets half afs.
4. **NL en EN samen.** De Tarifit-tekst is op beide pagina's gelijk, alleen de uitleg verschilt. `make parity` bewaakt dit.
5. **Gegenereerde bestanden niet met de hand bewerken** (`nl/blok-*.html`, `lezen.html`, `cursus.html`, `_ai/*.md`). Pas de bron aan en draai `make cursus` en `make build`.
6. **Stop bij twijfel.** Klopt iets niet met de bestanden, schrijf het in `plan/VRAGEN.md` en ga door met de rest.
7. **Zuinig.** Lees grote bestanden niet helemaal: zoek met een script of grep.
8. Aan het eind: `make check`, de tabel Stand bijwerken en in 5 regels in `WIJZIGINGEN.md` zetten wat er veranderd is.

---

## Fase 0 — Veilig beginnen

- Vervang in `CLAUDE.md` de "Hardste regel" door regel 1 en 2 hierboven, en noem `bron/nieuw/` als canonieke bron.
- Zet een regel in `CLAUDE.md` dat dit plan (`plan/REVAMP-ANTIGRAVITY.md`) het huidige plan is. Oudere plannen in `plan/` gelden niet meer.

**Klaar als:** `CLAUDE.md` is bijgewerkt en `make check` loopt zoals voorheen.

## Fase 1 — Oefenopdrachten eruit

- In `_project/scripts/bouw_cursus.py`: maak `{{oefeningen}}` overal leeg (regel ~425).
- Haal de link naar `oefeningen.html` / `exercises.html` uit het menu van alle pagina's en uit `bron/sjablonen/`.
- Verplaats `nl/oefeningen.html`, `en/exercises.html` en `assets/oefeningen/` naar `_project/archief/oefeningen/` (niet wissen).
- Laad `assets/cursus/cursus.js` alleen nog als iets anders dan de oefeningen het nodig heeft. Anders weg uit de sjablonen.
- `make cursus`, dan `python3 _project/scripts/check_links.py`: geen dode links.

**Klaar als:** geen enkele pagina toont nog oefenopdrachten en er zijn geen dode links.

## Fase 2 — Nieuwe woordenlijst op de site

- Schrijf `_project/scripts/zet_woordenlijst.py`. Dat maakt van `bron/nieuw/woorden.csv` het bestand `assets/woordenlijst/woordenlijst.csv`. Houd de kolommen die de site al gebruikt (`tarifit,nl,en,cefr,woordsoort,thema,tags`). `cefr` = `niveau`. Voeg toe: `andere_versies`, `meervoud`, `vrouwelijk`, `id`.
- Kolom `en`: vertaal het Nederlands naar het Engels. Alleen die kolom, nooit Tarifit.
- Laat `nl/woordenlijst.html` en `en/...` ook andere versies, meervoud en vrouwelijk tonen, klein onder het woord.
- **Oude site-woorden:** `bron/nieuw/oude-site-woorden.csv` bevat 31 woorden uit de huidige site-lijst die niet (of in een andere spelling) in `woorden.csv` staan. Gooi ze niet weg. Zet ze voorlopig als extra rijen in de site-lijst met tag `alleen_oude_site`, letterlijk overgenomen. Idries vult de kolom `besluit` in (bijvoorbeeld "zelfde als w0123" of "houden"); verwerk dat zodra het er staat.
- **Controle-script:** elk Tarifit-woord uit de oude lijst moet nog te vinden zijn in `tarifit` of `andere_versies` van de nieuwe, of in `oude_spelling`. Vergelijk zonder puntjes en streepjes, en met š = c, ž = j. Druk de woorden af die ontbreken. Dat mogen alleen de woorden uit `oude-site-woorden.csv` zijn.
- `make build` zodat `_ai/woordenlijst.md` meegaat.

**Klaar als:** de woordenlijstpagina 1985 woorden toont en het controle-script 0 meldt.

## Fase 3 — Zinnen (2 sessies)

**Sessie 3a: nieuwe zinnen erin**

- Vervang `assets/zinnen/zinnen.csv` door `bron/nieuw/zinnen.csv`. De kolom `les` wordt daarna opnieuw gevuld door `make cursus`.
- Laat op de zinnenpagina bij gemaakte zinnen een klein label zien: "gemaakt, niet uit het boek". Maak een filter: alle / alleen boek / alleen gemaakt.
- Pas `check_zinnen.py` en `check_spelling_zinnen.py` aan op de nieuwe spelling uit `woorden.csv`.

**Sessie 3b: zinnenmaker**

- Schrijf `_project/scripts/maak_zinnen.py`. Het vult de patronen uit `zinpatronen.md` in met vormen uit `bron/nieuw/`:
  - naamwoorden: per thema het passende patroon (eten → "ik wil … eten", plaatsen → "ik ging naar …" met de verbonden vorm);
  - werkwoorden: 3 zinnen per werkwoord (verleden, nu, toekomst) uit `vervoegingen.csv`;
  - bijvoeglijk: "deze … is …" met een passend naamwoord, mannelijk én vrouwelijk;
  - getallen 2–9 met een meervoud.
- **Doel:** elk woord uit deel 1 t/m 5 (`deel` in `woorden.csv`) heeft minstens 2 zinnen. Begin met deel 1.
- **Controle in het script:** elk Tarifit-woord in een nieuwe zin moet voorkomen in `bron/nieuw/` of in een boekzin. Anders wordt de zin weggegooid. Dubbele zinnen worden ook weggegooid.
- Het Nederlands bij de zin komt uit het patroon. Lees 30 willekeurige nieuwe zinnen na op goed Nederlands.
- Nieuwe zinnen krijgen `bron` = `gemaakt (patroon)` en tag `gemaakt;woord:<id>`.

**Klaar als:** het script zonder fouten loopt, `zinnen.csv` duidelijk groter is (verwacht 4000+) en `make check` slaagt.

## Fase 4 — Grammatica-pagina

- Zet `bron/nieuw/grammatica.md` om naar `nl/uitleg.html` (zelfde opmaak als de rest van de site).
- De lessen verwijzen naar ankers zoals `s18-2`. Maak een tabel oud anker → nieuw hoofdstuk en laat `bouw_cursus.py` die gebruiken. Geen enkele les mag naar een anker wijzen dat niet meer bestaat (`check_bronnen.py`).
- `en/grammar.html`: vertaal de uitleg, de Tarifit blijft precies gelijk.

**Klaar als:** `make check-cursus` geen kapotte ankers meldt en `make parity` NL en EN gelijk vindt.

## Fase 5 — Lessen herschrijven (1 sessie per blok, 8 blokken)

Per les in `bron/lessen/NN-*.md` van het blok:

1. **Spelling:** zet elk Tarifit-woord in de les gelijk aan `woorden.csv` (bijvoorbeeld `s-salamu slikum` wordt `s-salamu ɛlikum`). Vind je een woord niet, schrijf het in `plan/VRAGEN.md`.
2. **Uitleg:** herschrijf in gewone taal met `bron/nieuw/grammatica.md`. Per onderdeel één kort voorbeeld en één zin waarom. Geen vaktermen zonder uitleg. Niet langer dan nu.
3. **Woorden:** zet de belangrijkste woorden van de les uit `woorden.csv` erbij, met meervoud en vrouwelijke vorm waar die er is.
4. **Zinnen:** laat de les meer zinnen tonen uit de nieuwe `zinnen.csv`: eerst boekzinnen, dan gemaakte. Richtlijn: 8–15 per les.
5. Engels: `bron/lessen/en/NN-*.md` op dezelfde manier bijwerken.
6. `make cursus` en de pagina's van het blok bekijken.

Doe blok 1 eerst en laat Idries het op de testversie bekijken voordat je aan blok 2 begint.

**Klaar als:** alle 38 lessen bijgewerkt zijn en `plan/VRAGEN.md` alleen nog vragen bevat die Idries moet beantwoorden.

## Fase 6 — Code opruimen (2 sessies)

Doel: een kleine, overzichtelijke map waarin alleen staat wat de site en de bouwscripts echt gebruiken. De site moet er daarna precies hetzelfde uitzien.

**Regels voor opruimen**
- Wis niets dat nog gebruikt wordt. Zoek eerst met grep of een bestand ergens genoemd wordt (HTML, JS, Python, Makefile, `vercel.json`).
- Twijfel je, verplaats het naar `_project/archief/` in plaats van het te wissen.
- Maak vóór en na het opruimen schermafbeeldingen van 6 pagina's (start, één les, woordenlijst, zinnen, uitleg, kaarten) en vergelijk ze. Ze moeten gelijk zijn.

**Sessie 6a: mappen en scripts**
- Oude plannen en notities (`PLAN-HERSTRUCTURERING.md`, `TODO-TAALCHECK.md`, `INVENTARIS.md`, alles in `plan/` behalve dit plan en `VRAGEN.md`, `_project/_handoff.md`) naar `_project/archief/`.
- Eenmalige scripts in `_project/scripts/` (bijvoorbeeld de `_*.py`-bestanden, `_fix_*`, `recon_*`, `apply_spelling_*`, `convert_*`) naar `_project/archief/scripts/`, tenzij de Makefile of een ander script ze gebruikt.
- Gedeelde code van de scripts (CSV lezen, Tarifit normaliseren) in één bestand `_project/scripts/gemeen.py`.
- `Makefile`: alleen doelen die nog werken, met één regel uitleg per doel.

**Sessie 6b: website-code**
- `styles.css`: dubbele en ongebruikte regels weg.
- JS in `assets/js/` en `assets/cursus/`: ongebruikte functies en bestanden weg. Dezelfde code op meerdere plekken samenvoegen.
- Pagina's die nergens meer gelinkt zijn: archiveren. Pagina's voor woord-inzenden alleen houden als ze werken.
- Kopteksten en menu's van alle pagina's uit één sjabloon (`bron/sjablonen/`).
- `CLAUDE.md` bijwerken: korte uitleg van de mappen, de bronbestanden en de make-commando's. Een nieuwe sessie moet hiermee meteen kunnen beginnen.

**Klaar als:** de schermafbeeldingen gelijk zijn, `make check` en `check_links.py` slagen, en de map duidelijk kleiner is (zet het aantal bestanden voor en na in `WIJZIGINGEN.md`).

## Fase 7 — Eindcontrole

- `make check` en `check_links.py` zonder fouten.
- Zoek in alle pagina's naar Tarifit-woorden die niet in `bron/nieuw/` staan (script). Moet 0 zijn, of op `plan/VRAGEN.md` staan.
- Bekijk de site op een telefoonscherm.
- Laat Idries `plan/VRAGEN.md` doorlopen.

---

## Startprompt per sessie (kopieer naar Antigravity)

> Haal de laatste versie van `main` op. Lees `CLAUDE.md` en `plan/REVAMP-ANTIGRAVITY.md`. Voer fase **N** uit, en alleen die fase. Houd je aan de vaste regels, vooral: typ nooit zelf Tarifit. Zet eerst tag `voor-fase-N`. Draai aan het eind `make check` en `check_links.py`, werk de tabel Stand bij en schrijf 5 regels in `WIJZIGINGEN.md`. Push pas naar `main` als alles slaagt. Zet vragen in `plan/VRAGEN.md`. Stop daarna en vertel me in gewone taal wat ik op de site moet bekijken.

Voor fase 5 vervang je "fase **N**" door "fase 5, blok **B**" en de tag door `voor-fase-5-blok-B`.
