# WIJZIGINGEN — hoe je iets aanpast zonder de boel uit sync te halen

> Verwijs naar dit bestand bij elke inhoudelijke wijziging. Het zegt per soort wijziging wat je
> bewerkt en hoe alles up-to-date blijft. `CLAUDE.md` is de passieve achtergrondregel die altijd
> meedraait; dit is het actieve recept dat je per wijziging aanroept.

## Voor de agent (lees dit als dit bestand wordt aangeroepen)
1. Bewerk **alleen de canonieke bron** (tabel hieronder). Bewerk **nooit** `_ai/*.md` — gegenereerd.
2. Verzin of wijzig **nooit** een Tarifit-woord. Alleen bestaande vormen; ontbreekt iets, vraag het.
3. Draai na de wijziging **`make build`** en **`make check`**.
4. Faalt `make check`, **fix de bron** (niet het gegenereerde bestand) en draai opnieuw.
5. Commit pas als `make check` slaagt.

## Canonieke bron per wijziging
| Wijzigen… | Bewerk dit | Regenereert | Sync-let-op |
|---|---|---|---|
| Een **woord** | `assets/woordenlijst/woordenlijst.csv` | `_ai/woordenlijst.md`, `_ai/index.md` | NL+EN in één bestand → automatisch synchroon |
| Een **les** | `nl/cursus.html` **én** `en/course.html` | `_ai/cursus.md`, `_ai/index.md` | Tarifit in beide identiek; alleen uitleg-taal verschilt |
| **Grammatica** | `nl/uitleg.html` **én** `en/grammar.html` | `_ai/grammatica.md`, `_ai/index.md` | idem |
| **Oefeningen** | `assets/oefeningen/exercises-nl.json` **én** `-en.json` | (niets) | beide talen gelijk opbouwen |
| Een **zin** | `assets/zinnen/zinnen.csv` | `_ai/zinnen.md`, `_ai/index.md` | NL+EN in één bestand → automatisch synchroon |

## Concreet
- **Woord:** pas de rij in `woordenlijst.csv` aan (kolommen `tarifit, nl, en, cefr, woordsoort,
  tags`). De Tarifit-vorm staat in kolom `tarifit` — uit een bestaande/eigen lijst, nooit verzonnen.
  `make build` → `make check` → commit.
- **Les / grammatica:** pas NL én EN aan; Tarifit-voorbeelden in beide exact gelijk. `make build` →
  `make check`. De round-trip-check faalt als een Tarifit-token uit de HTML niet in de gegenereerde
  markdown terugkomt; de pariteitscheck waarschuwt als NL/EN uit elkaar lopen. → commit.
- **Oefening:** pas `exercises-nl.json` en `exercises-en.json` allebei aan, test de oefenpagina,
  commit.
- **Zin:** een zin komt letterlijk uit het boek of uit een geverifieerde bron; noteer de vindplaats
  in `bron`. Verzin nooit een zin, ook niet "als voorbeeld". `make build` → `make check` → commit.
  De site (`zinnen.html`, "Uit het boek"-blokken in `cursus.html`) leest `zinnen.csv` runtime uit
  — een nieuwe rij pushen is genoeg, geen HTML-wijziging nodig.

## Spellingharmonisatie zinnenbank (2026-07-19)
`assets/zinnen/zinnen.csv` kwam uit boek-OCR en week op 205 tokens (376 zinnen) af van de
learntarifit-schrijfwijze in `woordenlijst.csv` (ontbrekende diakrieten: `r`→`ř`, `t`→`ṯ`,
`d`→`ḏ`, `h`→`ḥ`, `s`→`ṣ`, `z`→`ẓ`, `g`→`ɣ`, `c`→`ǧ`). Gedetecteerd met
`_project/scripts/check_spelling_zinnen.py`, per patroon beoordeeld door Idries, toegepast met
`_project/scripts/apply_spelling_zinnen.py --apply`. Rapporten (audit-trail):
`_project/rapporten/spelling-kandidaten.csv` (beoordeeld, alle 205 op `status=ja`),
`spelling-ambigu.csv` (10 dubbelzinnige tokens, 9 met de hand opgelost, `ɛri` bewust ongewijzigd),
`onbekende-tokens.csv` (werklijst voor woordenlijst-uitbreiding, apart traject).

## Bekende afwijking (pariteit)
`make parity` staat op *waarschuwen* omdat er nog één bewust/onbedoeld verschil is: het token `uyi`
(AS-vorm van `aɣi` "milk") staat alleen in `en/grammar.html`, niet in `nl/uitleg.html`. Los je dit op
(voeg het NL-voorbeeld toe of haal het EN-voorbeeld weg), zet dan `PARITY_MODE = "strict"` in
`_project/scripts/check_parity.py` zodat de check voortaan hard faalt bij elk NL/EN-verschil.

## Waarom dit standhoudt, ook bij iemand anders
- Elk gegenereerd bestand begint met "NIET met de hand bewerken".
- Bewerkt iemand tóch een `_ai/`-bestand, dan regenereert de pre-commit hook het en **faalt de
  commit** (`git diff --exit-code _ai/`).
- `CLAUDE.md` zorgt dat elke Claude Code-sessie deze regels automatisch meekrijgt.
- De GitHub-workflow `check-generated.yml` draait dezelfde `make check` bij elke push/PR.

## Revamp fase 0 (2026-12-19)
- `CLAUDE.md` bijgewerkt met de regels uit `plan/REVAMP-ANTIGRAVITY.md` (`bron/nieuw/` is de enige canonieke Tarifit-bron).
- Verwijzing naar het huidige plan (`plan/REVAMP-ANTIGRAVITY.md`) toegevoegd aan `CLAUDE.md`; oudere plannen gelden niet meer.
- Dode link op de Engelse cursuspagina's (`woordenlijst.html` → `wordlist.html`) gefixt in `_project/scripts/bouw_cursus.py`.
- `_project/scripts/check_links.py` herschreven met BeautifulSoup voor de huidige 8-blokkenstructuur en alle gepubliceerde HTML-pagina's.
- Tabel `Stand` in `plan/REVAMP-ANTIGRAVITY.md` bijgewerkt: fase 0 staat op `klaar`.

## Revamp fase 1 (2026-12-19)
- `{{oefeningen}}` leeggemaakt in `_project/scripts/bouw_cursus.py`, zodat geen enkele lespagina nog oefenblokken krijgt.
- Scripttag voor `assets/cursus/cursus.js` verwijderd uit `bron/sjablonen/pagina-nl.html` en `pagina-en.html`.
- Menulink naar `oefeningen.html` / `exercises.html` verwijderd uit alle 14 handmatige NL- en EN-pagina's.
- `nl/oefeningen.html`, `en/exercises.html` en `assets/oefeningen/*.json` verplaatst naar `_project/archief/oefeningen/` (niets gewist).
- Cursuspagina's opnieuw gebouwd, gecontroleerd (0 dode links) en tabel `Stand` bijgewerkt: fase 1 staat op `klaar`.

## Revamp fase 2 (2026-12-19)
- `_project/scripts/zet_woordenlijst.py` gebouwd en gedraaid: `assets/woordenlijst/woordenlijst.csv` bevat nu 1985 woorden uit `bron/nieuw/woorden.csv` + 31 `alleen_oude_site`-rijen (2016 totaal) met kolommen `andere_versies`, `meervoud`, `vrouwelijk` en `id`.
- Engelse vertalingen (zonder Tarifit) verzameld in `bron/nieuw/woorden-en.csv` (1399 hergebruikt uit de oude lijst, 617 aangevuld; 0 lege cellen).
- `_project/scripts/check_woordenlijst_migratie.py` toegevoegd: 0 onverwacht ontbrekende oude woorden.
- `nl/woordenlijst.html`, `en/wordlist.html` en `assets/js/tarifit-search.js` bijgewerkt: subregels voor andere versies/meervoud/vrouwelijk, zoeken op alle vormen, nieuwe `J`-rubriek, bijgewerkte filters en werkende niveau-knoppen.
- `check_bronnen.py`, `_bron_data.py` en `gen_woordenlijst_md.py` aangepast op de 11-koloms CSV; tabel `Stand` bijgewerkt naar `klaar`.

## Revamp fase 3 (2026-12-19)
- `_project/archief/zinnen-oud.csv` bewaard als archief; `assets/zinnen/zinnen.csv` vervangen en uitgebreid via `_project/scripts/maak_zinnen.py` (1208 boekzinnen + 678 bestaande gemaakte + 2426 nieuw gegenereerde zinnen = 4312 totaal).
- Alle nieuwe zinnen zijn gebouwd uit `bron/nieuw/zinpatronen.md` met alleen vormen uit `bron/nieuw/` en gecontroleerd door de token- en duplicaatvalidator in `maak_zinnen.py`.
- `nl/zinnen.html` en `en/zinnen.html` uitgebreid met het label `"gemaakt, niet uit het boek"` / `"generated, not from the book"`, filter *Alle / Alleen boek / Alleen gemaakt* en paginering per 200 zinnen.
- `check_zinnen.py`, `check_spelling_zinnen.py`, `bouw_cursus.py`, `gen_zinnen_md.py` en `check_bronnen.py` aangepast op de nieuwe spelling en gemaakte zinnen.
- Tabel `Stand` in `plan/REVAMP-ANTIGRAVITY.md` bijgewerkt: fase 3 staat op `klaar`.

## Revamp fase 4 (2026-12-19)
- `bron/nieuw/grammatica.md` (18 hoofdstukken in gewone taal) vertaald naar `bron/nieuw/grammatica-en.md` met identieke structuur en 838 byte-gelijke Tarifit-fragmenten.
- `_project/scripts/bouw_grammatica.py` gebouwd en gedraaid: genereert `nl/uitleg.html` en `en/grammar.html` in de stijl van de site (oude pagina's bewaard in `_project/archief/`).
- `_project/scripts/_grammatica_ankers.py` toegevoegd om oude `sN-M`-ankers en boek-§-nummers te mappen naar `h1`..`h18`; aangesloten in `bouw_cursus.py`, `check_bronnen.py` en `check_zinnen.py`.
- `check_parity.py` op `strict`-modus gezet: alle 9 NL/EN-paren (inclusief `uitleg ↔ grammar`) zijn nu exact gelijk.
- `gen_grammatica_md.py` schrijft LF; tabel `Stand` in `plan/REVAMP-ANTIGRAVITY.md` bijgewerkt naar `klaar`.

## Revamp fase 5, blok 1 (2026-12-19)
- `_manifest.py`, `_bron_data.py`, `bouw_cursus.py`, `check_bronnen.py`, `check_dekking.py` en `styles.css` uitgebreid voor Engelse titels/doelen, expliciete kernwoorden (met `ook`/`mv`/`vr`), `gemaakt`-zinnen met badge en ontdubbelde verdieping.
- Lessen 01–05 (`bron/lessen/01-begroeten.md` t/m `05-familie.md`) herschreven in gewone taal met spelling uit `bron/nieuw/`, 9–15 kernwoorden en 12–15 voorbeeldzinnen (boekzinnen eerst, daarna gemaakte); les 04 is nu `status: af`.
- Engelse versies aangemaakt in `bron/lessen/en/01.md` t/m `05.md` met identieke Tarifit-tokens voor strikte pariteit.
- `plan/VRAGEN.md` aangemaakt met open punten uit blok 1 (begroetingen, `ari`/`aři` en drie patroonfoutjes in gemaakte familiezinnen).
- Tabel `Stand` in `plan/REVAMP-ANTIGRAVITY.md` bijgewerkt naar `blok 1/8 klaar`.

## Revamp fase 5, blok 2 (2026-12-19)
- Lessen 06–10 (`bron/lessen/06-vervoeging.md` t/m `10-aqqa-tyir.md`) herschreven in gewone taal (aansluitend op hoofdstuk 9, 10 en 12 van `bron/nieuw/grammatica.md`), zonder onverklaarde vaktermen en met spelling uit `bron/nieuw/`.
- Per les 10–11 kernwoorden (inclusief `ook:`/`mv:`) en 14–15 voorbeeldzinnen (boekzinnen eerst, daarna `gemaakt`), met de overige boekzinnen ontdubbeld in het inklapblok **Verdieping**.
- Engelse versies aangemaakt in `bron/lessen/en/06.md` t/m `10.md` met Engelse titels/doelen in de frontmatter en identieke Tarifit-tokens voor strikte pariteit.
- `plan/VRAGEN.md` aangevuld met 3 punten uit blok 2 (`p105-01` `uɣaṛṛaf`, `uḍaabbi`/`uḍḍaabbi` & `řexḏenni`/`řexdenni`, en Engelse `"drinks"`-typo bij `w1434`).
- Tabel `Stand` in `plan/REVAMP-ANTIGRAVITY.md` bijgewerkt naar `blok 2/8 klaar`.

## Revamp fase 5, blok 3 (2026-12-19)
- `_project/scripts/_bron_data.py` uitgebreid zodat ook 2-woord `gemaakt`-zinnen (telwoord + meervoud) via `wXXXX+wYYYY` in lessen gebruikt kunnen worden.
- Lessen 11–18 (`bron/lessen/11-mannelijk-vrouwelijk.md` t/m `18-hoeveelheden.md`) herschreven in gewone taal (hoofdstuk 4, 5, 6, 7 en 15 van `bron/nieuw/grammatica.md`) met nieuwe spelling, 10–12 kernwoorden en 13–15 hoofdzinnen; les 15 is nu `status: af`.
- Engelse versies aangemaakt in `bron/lessen/en/11.md` t/m `18.md` met Engelse titels/doelen en identieke Tarifit-tokens voor strikte pariteit.
- `plan/VRAGEN.md` aangevuld met punten uit blok 3 (`aṭṭas`/`aṭṭaṣ`, `ṯasṗanyut`/`ṯaṣṗanyut`, en patroonfoutjes `w1064` en `w0796:2`).
- Tabel `Stand` in `plan/REVAMP-ANTIGRAVITY.md` bijgewerkt naar `blok 3/8 klaar`.

## Revamp fase 5, blok 4 (2026-12-19)
- `_bron_data.py` en `check_bronnen.py` uitgebreid met woord-id-opzoeking in `kernwoorden` zodat homografen (`w0675` `ḥedd`, `w0634` `ɣaa`, `w0294` `awaan i`, `w1734` `ṭṭaaf i`) precies juist getoond worden.
- Lessen 19–24 (`bron/lessen/19-vso.md` t/m `24-voorzetsels-2.md`) herschreven in gewone taal (hoofdstuk 3, 11, 12, 14 en 16 van `bron/nieuw/grammatica.md`) met nieuwe spelling, 10–13 kernwoorden en 15 hoofdzinnen per les (overige boekzinnen ontdubbeld in **Verdieping**).
- Engelse versies aangemaakt in `bron/lessen/en/19.md` t/m `24.md` met Engelse titels/doelen en identieke Tarifit-tokens voor strikte pariteit.
- `plan/VRAGEN.md` aangevuld met punten uit blok 4 (voorzetsel `s` in `woorden.csv`, `ṯxeḏmecṯ`/`ṯaxeḏmecṯ` en `nhaṛ-a`/`nhaa`).
- Tabel `Stand` in `plan/REVAMP-ANTIGRAVITY.md` bijgewerkt naar `blok 4/8 klaar`.

## Revamp fase 5, blok 5 (2026-12-19)
- Lessen 25–26 (`bron/lessen/25-object-suffixen.md` en `26-fronting.md`) herschreven in gewone taal (aansluitend op hoofdstuk 13 van `bron/nieuw/grammatica.md`), zonder onverklaarde vaktermen en met spelling uit `bron/nieuw/`.
- Beide lessen hebben 15 hoofdzinnen (les 25: 12 boek + 3 `gemaakt`-zinnen met `d`; les 26: 15 boekzinnen) en 11–12 kernwoorden (inclusief `w1119` = `qḇeř` "voor (tijd)"), met de overige boekzinnen ontdubbeld in **Verdieping**.
- Engelse versies aangemaakt in `bron/lessen/en/25.md` en `26.md` met Engelse titels/doelen en identieke Tarifit-tokens voor strikte pariteit.
- `plan/VRAGEN.md` aangevuld met punten uit blok 5 (`p65-03`, `p66-06`/`p66-07` en `p73-05`).
- Tabel `Stand` in `plan/REVAMP-ANTIGRAVITY.md` bijgewerkt naar `blok 5/8 klaar`.

## Revamp fase 5, blok 6 (2026-12-19)
- Lessen 27–31 (`bron/lessen/27-en-of-maar.md` t/m `31-cleft.md`) herschreven in gewone taal (hoofdstuk 17 van `bron/nieuw/grammatica.md`), zonder onverklaarde vaktermen en met spelling uit `bron/nieuw/`.
- Per les 14–15 hoofdzinnen (boekzinnen eerst, daarna `gemaakt`), 10–13 kernwoorden (inclusief `w0162` `amen` en `w1119` `qḇeř`) en overige boekzinnen ontdubbeld in **Verdieping**.
- Engelse versies aangemaakt in `bron/lessen/en/27.md` t/m `31.md` met Engelse titels/doelen en identieke Tarifit-tokens voor strikte pariteit.
- `plan/VRAGEN.md` aangevuld met punten uit blok 6 (`tajaa`/`ttajaa`, `aɣrum`/`aɣṛum`, `ṯewwaaṯ`/`ṯawwuaṯ`).
- Tabel `Stand` in `plan/REVAMP-ANTIGRAVITY.md` bijgewerkt naar `blok 6/8 klaar`.

## Revamp fase 5, blok 7 (2026-12-19)
- Lessen 32–35 (`bron/lessen/32-causatief.md` t/m `35-geminatie.md`) herschreven in gewone taal (hoofdstuk 9 en 2 van `bron/nieuw/grammatica.md`), zonder onverklaarde vaktermen en met spelling uit `bron/nieuw/`.
- Oude OCR- en spelfouten in de uitleg hersteld (o.a. `iaḍ`/`ssiaḍ`, `ssiḏef`, `aqḇuc`, `ṭṭumuḇin-nni`, `yeddakkʷař`, `yemřec`/`imeǧec`, `ẓṛixṯ`, `t tamɣaaṯ`, `ḏegg ifri`, `ḏeggʷ funas`).
- Per les 15 hoofdzinnen (lessen 32 en 34 met `gemaakt`-zinnen; lessen 33 en 35 met boekzinnen), 11–12 kernwoorden en overige boekzinnen ontdubbeld in **Verdieping** (les 34 toont alle 14 boekzinnen + 1 `gemaakt` direct).
- Engelse versies aangemaakt in `bron/lessen/en/32.md` t/m `35.md` met Engelse titels/doelen en identieke Tarifit-tokens voor strikte pariteit.
- `plan/VRAGEN.md` aangevuld met spelling- en vertaalpunten uit blok 7 (`sekkaa`/`ssekkaa`, `nɣ`/`neɣ`, `nẓum`/`zum`, `yeŋwa`/`yeŋʷa`, `p24-01`, `p54-06`, `p54-10`) en tabel `Stand` bijgewerkt naar `blok 7/8 klaar`.

## Revamp fase 5, blok 8 (2026-12-19)
- Lessen 36–38 (`bron/lessen/36-dialogen.md` t/m `38-izran.md`) herschreven in gewone taal (hoofdstuk 18 van `bron/nieuw/grammatica.md`), met de bestaande weergaves `dialoog`, `leesregels` en `couplet` behouden.
- Oude spelling en OCR-fouten in de uitleg hersteld (`ḏ wenni netta`, `Am neccin am waṭṭas n yewḏan mammec i ɛeqřeɣ`, `tuɣa xminni i ɣa ṛaḥeɣ aḏ ṭṭṣeɣ ḏeggʷ xxam`, `kkiɣ sadu wuaṯu ḥesḇeɣ ṯifray nnes`, `bismillah a neḇḏa, bismillah a nenṭeq`, `mařa ṯṛuḥeḏ Aliman aabbi waa ḏac-isemmeḥ`).
- Per les 13 gerichte kernwoorden gekozen (inclusief `w0632` `ɣaa`, `w1928` `ɛafak` en `w1934` `ɛaweḏ`); les 37 is nu `status: af` (alle 38 lessen zijn `af` en vertaald naar het Engels).
- Engelse versies aangemaakt in `bron/lessen/en/36.md` t/m `38.md` met Engelse titels/doelen en identieke Tarifit-tokens voor strikte pariteit.
- `plan/VRAGEN.md` aangevuld met punten uit blok 8 (`nenṭeq`/`nḍeq`, `aṛebbi`/`aabbi`, `waṭṭas`/`aṭṭaṣ` en de splitsing les 37 vs. `lezen.html`) en tabel `Stand` bijgewerkt naar `klaar` (fase 5 compleet).

## Revamp fase 6a (2026-12-19)
- Oude plannen/notities (`PLAN-HERSTRUCTURERING.md`, `TODO-TAALCHECK.md`, `INVENTARIS.md`, 10 oude plannen in `plan/`), losse werkbestanden in `_project/` (`_handoff.md`, `_boek-tekst.txt`, `_classify-overrides.csv`, `_oefeningen-blocks.txt`, `generated/`) en 20 eenmalige scripts uit `_project/scripts/` verplaatst naar `_project/archief/` (niets gewist).
- Gedeelde module `_project/scripts/gemeen.py` aangemaakt (paden, `lees_csv`, `parse_tags`, `normaliseer_tarifit`, `tar_tokens`, `tarifit_tokens`) en aangesloten in 8 actieve scripts zonder gedragswijziging.
- `Makefile` opgeruimd met 12 werkende doelen en één regel uitleg per doel (inclusief `grammatica`, `woordenlijst`, `zinnen-maken` en `links`).
- Aantal actieve bestanden (excl. `.git/`, `__pycache__/`, `_project/archief/`): van **245** naar **198** (root `.md`: 5 → 2; `plan/`: 12 → 2; `_project/scripts/`: 40 → 21; `_project/generated/`: 11 → 0).
- Alle 13 scripts + `_ai/`-driftcheck slagen met nul diff in `nl/`, `en/`, `assets/`, `styles.css` en `_ai/`; 6 voor/na-schermafbeeldingen vergeleken (4 exact byte-identiek, `zinnen` 0,0% diff, `index` zelfde afmeting met max 11/255 compositing-verschil). Tabel `Stand` bijgewerkt naar `sessie 6a klaar`.

> Werk je met een oude kopie? `git pull` eerst. De waarheid staat in de canonieke bronnen hierboven.
