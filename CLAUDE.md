# CLAUDE.md — Tarifit-cursus (berbers)

Statische, tweetalige (NL/EN) taalcursus. Geen buildstap voor de site zelf: Python-scripts maken
de pagina's en CSV's, Vercel publiceert `main` direct. Huidig plan: `plan/REVAMP-ANTIGRAVITY.md`.
Open vragen voor Idries: `plan/VRAGEN.md`.
**Lees eerst `plan/BEVINDINGEN.md`** en voeg na elke stap daar een regel toe.

## Hardste regel
1. **Typ nooit zelf Tarifit.** Elk Tarifit-woord komt letterlijk uit `bron/nieuw/`. Op de site staan nu alleen
   boekzinnen; nieuwe zinnen pas na de proef uit `plan/ZINNEN-PLAN.md`. Ontbreekt een vorm of
   twijfel je: zet het in `plan/VRAGEN.md`, gok nooit.
   Uitzondering (goedgekeurd door Idries): Claude mag in `_project/zinlab/` proefzinnen samenstellen
   uit vormen in `bron/nieuw/`.
2. **Wel toegestaan:** HTML, CSS, JS, Python, Nederlandse uitleg, vertalen NL → EN.
3. Andere versies van een woord (`andere_versies`, gescheiden door ` / `) mogen nooit wegvallen.

## Waar staat wat
| Inhoud | Bron (bewerk hier) | Gemaakt door | Uitvoer (niet met de hand bewerken) |
|---|---|---|---|
| Woorden | `bron/nieuw/woorden.csv`, `woorden-en.csv`, `oude-site-woorden.csv` | `zet_woordenlijst.py` | `assets/woordenlijst/woordenlijst.csv` |
| Vormen | `bron/nieuw/vervoegingen.csv`, `werkwoorden.csv`, `naamwoorden.csv`, `bijvoeglijk.csv` | — | gebruikt door de scripts |
| Zinnen | alleen boekzinnen; `bron/nieuw/zinnen.csv` is de kopie van de bron | — | `assets/zinnen/zinnen.csv` |
| Grammatica | `bron/nieuw/grammatica.md`, `grammatica-en.md` | `bouw_grammatica.py` | `nl/uitleg.html`, `en/grammar.html` |
| Lessen (38) | `bron/lessen/*.md`, `bron/lessen/en/*.md`, `bron/kaarten/`, `bron/selecties/` | `bouw_cursus.py` | `nl|en/blok-*.html`, `cursus/course.html`, `lezen.html`, `kaarten.html` |
| Menu + voettekst | `_project/scripts/menu.py` | `menu.py` | kop en voet van alle pagina's in `nl/` en `en/` |
| Paginasjabloon | `bron/sjablonen/pagina-{nl,en}.html` | `bouw_cursus.py` | lespagina's |
| AI-context | alles hierboven | `gen_*_md.py` | `_ai/*.md` |

Met de hand gemaakte pagina's (alleen de inhoud, niet kop/voet): `index.html` (taalkeuze),
`nl|en/index.html`, `woordenlijst`/`wordlist`, `zinnen`, `boek`/`book`, `woord-inzenden`/`suggest-word`.
De eerder gemaakte zinnen staan bewaard in `_project/archief/zinnen-gemaakt.csv`.

## Commando's
| Commando | Wat |
|---|---|
| `make woordenlijst` | woordenlijst-CSV opnieuw maken |
| `make grammatica` | grammatica-pagina's opnieuw maken (+ menu) |
| `make cursus` | ankers + lespagina's + menu opnieuw maken |
| `make menu` | alleen menu en voettekst op alle pagina's |
| `make check` | alles opnieuw maken + controles (pariteit NL/EN strikt, zinnen, cursus, links); faalt als `_ai/` achterloopt |

Zonder `python3`: `make check PYTHON=python`.

## Werkwijze
1. Bewerk de bron, nooit de uitvoer.
2. Draai het passende `make`-commando en daarna `make check`.
3. Commit en push naar `main` pas als `make check` slaagt (Vercel zet het meteen live).
   Bij grotere klussen eerst een tag `voor-<klus>`, zodat alles terug te draaien is.
4. Zet in een paar regels in `WIJZIGINGEN.md` wat er veranderd is.

## Mappen
- Root, `nl/`, `en/`, `assets/` = de gepubliceerde site. JS in `assets/js/` (gewone globals, geen modules).
- `bron/` = alle bronnen. `bron/nieuw/` is de canonieke Tarifit-bron.
- `_ai/` = gegenereerde AI-context. `_project/` = scripts, rapporten, archief; nooit op de site
  (`.vercelignore`). Gedeelde scripthulp in `_project/scripts/gemeen.py`.
- Gearchiveerd (niet meer gebruikt): oude plannen, eenmalige scripts en de oefenopdrachten in
  `_project/archief/`.
- Oude ankerlinks `cursus.html#les-NN` worden in de browser omgeleid naar `blok-N.html#les-NN`
  (`OUD_NAAR_NIEUW` in `bouw_cursus.py`); dat kan niet via `vercel.json`.
