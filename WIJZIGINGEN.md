# WIJZIGINGEN — recept en logboek

**Recept:** welke bron je bewerkt en welk commando je daarna draait, staat in `CLAUDE.md`
(tabel "Waar staat wat" en "Commando's"). Kort: bewerk de bron, draai het `make`-commando,
dan `make check`, en push pas naar `main` als dat slaagt. Typ nooit zelf Tarifit.

Hieronder het logboek: per klus een paar regels over wat er veranderd is.

## Woorden gelabeld en boekzinnen ontleed
- `label_woorden.py` en `ontleed_zinnen.py`; uitvoer in `_project/zinlab/`. De site is niet veranderd.
- `test_zinnen.py`: verstoptest op de boekzinnen (uitslag in `_project/zinlab/test.md`).
- 40 proefzinnen voor een spreker in `_project/zinlab/proefzinnen.csv` (met de hand samengesteld uit de lijsten, niet op de site).
- Proefzinnen zelf nagelopen tegen boek en grammatica (nr. 18 en 22 aangepast); niet door een spreker.
- `plan/BEVINDINGEN.md` toegevoegd: vast logboek van bevindingen, gelezen en aangevuld bij elke stap.
- Ronde 2: 40 proefzinnen (één woord gewisseld in een boekzin) met controlescript; niet op de site.
- Ronde 3: 20 proefzinnen van nieuwe zinsoorten; controle ook op de vorm na een voorzetsel.

## Spellingharmonisatie zinnenbank (2026-07-19)
`assets/zinnen/zinnen.csv` kwam uit boek-OCR en week op 205 tokens (376 zinnen) af van de
learntarifit-schrijfwijze in `woordenlijst.csv` (ontbrekende diakrieten: `r`→`ř`, `t`→`ṯ`,
`d`→`ḏ`, `h`→`ḥ`, `s`→`ṣ`, `z`→`ẓ`, `g`→`ɣ`, `c`→`ǧ`). Gedetecteerd met
`_project/scripts/check_spelling_zinnen.py`, per patroon beoordeeld door Idries, toegepast met
`_project/scripts/apply_spelling_zinnen.py --apply`. Rapporten (audit-trail):
`_project/rapporten/spelling-kandidaten.csv` (beoordeeld, alle 205 op `status=ja`),
`spelling-ambigu.csv` (10 dubbelzinnige tokens, 9 met de hand opgelost, `ɛri` bewust ongewijzigd),
`onbekende-tokens.csv` (werklijst voor woordenlijst-uitbreiding, apart traject).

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

## Revamp fase 6b (2026-12-19)
- `styles.css`: 88 ongebruikte regels weg (oude oefenopdrachten, kruislinks, ongebruikte thema's); 1817 → 1458 regels. Geen dubbele selectors meer.
- `assets/cursus/cursus.js` (oefenmotor, nergens meer geladen) naar `_project/archief/oefeningen/`; oefeningen-header uit `vercel.json`. Overige JS-functies worden allemaal gebruikt.
- Nieuw `_project/scripts/menu.py`: één bron voor menu en voettekst op alle 36 pagina's, met de juiste actieve knop en NL/EN-wissel per pagina. Draait mee in `make bouw`, `make grammatica` en `make menu`. Sjablonen bevatten nu alleen een lege kop/voet.
- Zichtbaar verschil: op de startpagina licht "Cursus" niet meer ten onrechte op; woordenlijst, zinnen en boek hebben de gewone voettekst i.p.v. een ontwikkelaarsnotitie. Voor/na-schermafbeeldingen van 10 pagina's (desktop + telefoon) verder gelijk.
- `CLAUDE.md` en dit bestand herschreven naar de huidige werkwijze. Bestanden buiten het archief: 198 → 198 (één script erbij, één gearchiveerd). `make check` en `check_links.py` slagen.

## Fase 7 — Eindcontrole
- `make check` en `check_links.py` zonder fouten; alle 34.272 Tarifit-woorden vergeleken met `bron/nieuw/` (uitzonderingen staan in `plan/VRAGEN.md`).
- Vaste fouten in `maak_zinnen.py` hersteld (koppelwoord `ḏ`/`t t`, Nederlandse en Engelse vertalingen) en `haar` in `woorden-en.csv`.
- Zinnenpagina past nu op een telefoon (360 px); alle 37 pagina's nagekeken.
- Open: onzinnige sjabloonzinnen, wacht op keuze van Idries.

## Gemaakte zinnen verwijderd
- Alle 3102 gemaakte zinnen weg van de site en uit de lessen; kopie in `_project/archief/zinnen-gemaakt.csv`.
- `maak_zinnen.py` naar het archief; woordcontrole leest nu ook de vormtabellen in `bron/nieuw/`.

## Woordenlijst nagelezen tegen het boek
- Alle pagina's 190-218 opnieuw gelezen en twijfels nagekeken in de rest van het boek en in de open lijst van Kossmann (WOLD, CC BY 4.0, https://wold.clld.org/vocabulary/6).
- Verkeerde Engelse vertalingen verbeterd; dubbelzinnige Nederlandse betekenissen verduidelijkt.
- "duif" is "druif" geworden (`w0083`); duif zelf toegevoegd (`w1985`, bron WOLD).
- Vervoeging van "laten huilen", meervouden, ff-teken en woordsoorten van de oude site hersteld.

## Groeten en islamitische termen uit de woordenlijst
- 37 woorden weggelaten via `bron/besluiten/woorden-weglaten.txt`; twee regels `ɛafak` samengevoegd.
