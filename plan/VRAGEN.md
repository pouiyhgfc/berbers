# Open vragen aan Idries

Hier staan punten die tijdens het herschrijven van de lessen opvielen en die jij het best kunt beoordelen.

## Eindcontrole (fase 7) — dit is het belangrijkste

1. **Gemaakte zinnen:** allemaal weggehaald (bewaard in `_project/archief/zinnen-gemaakt.csv`). Hoe we ze beter terugbrengen staat in `plan/ZINNEN-PLAN.md`.
2. **Vijf woorden niet letterlijk in de bron:** `tmazixt`, `ṯmazixṯ` (naam van de taal), `iqeṛɛiyen` (stamnaam), `ccel` en `tc` (uitleg van de schrijfwijze). Zo laten, tenzij jij een andere vorm wilt.

**Al opgelost in fase 7** (hoef je niets mee): `t` werd `ḏ` vóór woorden die niet met `ṯ` beginnen; "I drinks"; "een mijn moeder"; "ik sta op elke dag"; "een grote hart"; `ḇaḇa` = "mijn vader"; "ik zag een jouw"; "haar" stond in het Engels als "her"; de Engelse typfouten in p54-06, p54-10 en p65-03.

De rest hieronder is niet dringend. De spellingverschillen mogen zo blijven: boekzinnen volgen het boek, lessen volgen de woordenlijst.

## Fase 5, blok 1 (lessen 01–05)

1. **Begroetingsuitdrukkingen in `woorden.csv` (les 01):**
   `s-salamu ɛlikum`, `wa ɛlikum s-salam`, `l-ḥamdu li-lah` en `b-eslama` staan wel in `bron/nieuw/zinnen.csv` (`p168-04` t/m `p169-10`), maar niet als losse rijen in `bron/nieuw/woorden.csv`. Zo laten (alleen als zinnen) of later als losse uitdrukkingen toevoegen?

2. **`ari` in les 04 (`p27-04`):**
   Boekzin `p27-04` geeft `ari` = "ga omhoog!", terwijl `bron/nieuw/woorden.csv` `aři` ("omhoog gaan") en `ari` ("schrijven") onderscheidt. Laten staan zoals in het boek (`p27-04`)?

3. **Kleine patroonfoutjes in gemaakte zinnen (`assets/zinnen/zinnen.csv`, uit fase 3):**
   - `nettaṯ t ḥenna`, `nettaṯ t učma` en `nettaṯ t ɛenti` gebruiken `t` in plaats van `ḏ` (de regel `ḏ` + `ṯ` → `t t` geldt alleen voor woorden die met `ṯ` beginnen).
   - `ẓṛiɣ yemma` heeft als NL-vertaling "ik zag een mijn moeder" (EN: "I saw a my mother").
   - `netta ḏ ḇaḇa` en `mani yeǧa ḇaḇa?` vertalen `ḇaḇa` als "een/de vader", terwijl `ḇaḇa` eigenlijk "mijn vader" betekent.
   - In les 05 zijn deze zinnen bewust overgeslagen. Wil je dat we `maak_zinnen.py` hiervoor bijwerken (tussendoor of in fase 6)?

## Fase 5, blok 2 (lessen 06–10)

1. **`p105-01` vs. `p106-08` (les 07 / 09):**
   `p105-01` heeft `iɛemmaa uɣaṛṛaf s waman` met vertaling "hij vulde de kruik met water". De verbonden vorm `uɣaṛṛaf` staat normaal bij het onderwerp ("de kruik is vol", `p105-03`), terwijl `p106-08` `aɣaṛṛaf` gebruikt voor het lijdend voorwerp. Laten staan zoals in het boek, of later controleren?

2. **Kleine spellingverschillen tussen boekzin en `woorden.csv`:**
   - `uḍaabbi` (`p102-04`) tegenover `uḍḍaabbi` (`w1801`).
   - `řexḏenni` (oude les 09) tegenover `řexdenni` (`w1195`).
   - In de lesuitleg en kernwoorden volgen we `woorden.csv`. Welke vorm wil je overal aanhouden?

3. **Engels foutje in gemaakte zinnen bij `su` (`w1434`, `assets/zinnen/zinnen.csv`):**
   De Engelse vertalingen bevatten `"I drinks"` en `"why did you drinks?"`. In les 06 zijn ze bewust overgeslagen. Meenemen als we `maak_zinnen.py` bijwerken?

## Fase 5, blok 3 (lessen 11–18)

1. **Spellingverschillen tussen boekzinnen en `woorden.csv`:**
   - `aṭṭas` (`p89-02`, `p92-02`) tegenover `aṭṭaṣ` (`p89-09` en `w0292`).
   - `ṯasṗanyut` (`p35-02`) tegenover `ṯaṣṗanyut` (`w1564`).
   - In de uitleg en kernwoorden volgen we `woorden.csv`; in de boekzinnen blijft de boekvorm staan.

2. **Patroonfoutjes uit fase 3 in `assets/zinnen/zinnen.csv` (bewust overgeslagen in blok 3):**
   - `w1064`: `ẓṛiɣ nnec` ("ik zag een jouw") en `ɣari nnec` ("ik heb een jouw").
   - `w0796:2`: `ṯaddaaṯ-a t jjḏiḏ` gebruikt `t` in plaats van `ḏ` vóór `jjḏiḏ` (de regel `ḏ` + `ṯ` → `t t` geldt alleen als het volgende woord met `ṯ` begint).

## Fase 5, blok 4 (lessen 19–24)

1. **Voorzetsel `s` ("met") in `woorden.csv`:**
   `s` staat wel in `bron/morfemen.csv` en `bron/nieuw/grammatica.md` (hoofdstuk 14), maar heeft geen eigen rij in `bron/nieuw/woorden.csv`. Zo laten of later toevoegen?

2. **Spellingverschillen tussen boekzinnen en `woorden.csv`:**
   - `ṯxeḏmecṯ` (`p83-06`) tegenover `ṯaxeḏmecṯ` (`w1577`).
   - `nhaṛ-a` (`p118-12`, `p119-07`) tegenover `nhaa` (`w1050`).
   - In de uitleg en kernwoorden volgen we `woorden.csv`; in de boekzinnen blijft de boekvorm staan.

## Fase 5, blok 5 (lessen 25–26)

1. **Kleine typefouten in vertalingen in `assets/zinnen/zinnen.csv`:**
   - `p65-03`: Engelse vertaling heeft `"I has given"` in plaats van `"I gave / I have given"`.
   - `p66-06` en `p66-07`: in de uitleg staat `(as)` bij `-ac` / `ḏac` ("naar jou").

2. **Plaatsing van `p73-05`:**
   `waa gguan ca` ("zij zullen niet lopen") staat onder context `combination-of-preverbal-clitics` in de verdieping van les 25, maar gaat inhoudelijk vooral over ontkenning (les 22). Laten staan in de verdieping van les 25?

## Fase 5, blok 6 (lessen 27–31)

1. **Spellingverschillen tussen boekzinnen en `woorden.csv`:**
   - `tajaa` (`p124-03`, `p124-05`) tegenover `ttajaa` (`w1739`).
   - `aɣrum` (`p128-04`) tegenover `aɣṛum` (`w0111`).
   - `ṯewwaaṯ` (`p128-05`) tegenover `ṯawwuaṯ` (`w1574`).
   - In de uitleg en kernwoorden volgen we `woorden.csv`; in de boekzinnen blijft de boekvorm staan.

## Fase 5, blok 7 (lessen 32–35)

1. **Spellingverschillen tussen boekzinnen en `woorden.csv` / `grammatica.md`:**
   - `sekkaa` (`p53-04`) tegenover `ssekkaa` (`w1383`).
   - `nɣ` (`p53-09`) tegenover `neɣ` (`p55-01` en `w1045`).
   - `nẓum` (`p25-02`) tegenover `zum` (`w1920`).
   - `yeŋwa` (`p26-01`) tegenover `yeŋʷa` (`bron/nieuw/grammatica.md`, hoofdstuk 2).
   - In de kernwoorden volgen we `woorden.csv`; in de boekzinnen blijft de boekvorm staan.

2. **Kleine vertaal- en typefoutjes in `assets/zinnen/zinnen.csv`:**
   - `p24-01`: `yeddaa` is vertaald als "hij woont" ("he lives"), terwijl `ddaa` (`w0503`) "leven" betekent (en `zḏeɣ` "wonen").
   - `p54-06`: Engelse vertaling heeft `"to be fold"` in plaats van `"to be folded"`.
   - `p54-10`: Engelse vertaling heeft `"to be hid"` in plaats van `"to be hidden"`.

## Fase 5, blok 8 (lessen 36–38)

1. **Spellingverschillen tussen boekzinnen en `woorden.csv`:**
   - `nenṭeq` (`p164-05`) tegenover `nḍeq` (`w1037`).
   - `aṛebbi` (izran, p. 166) tegenover `aabbi` / `aṛṛebbi` (`w0004`).
   - `waṭṭas` / `aṭṭas` (`p134-01`, dialogen) tegenover `aṭṭaṣ` (`w0292`).
   - In de kernwoorden volgen we `woorden.csv`; in de boekzinnen blijft de boekvorm staan.

2. **Omvang en status van les 37 (`37-sprookje.md`):**
   - Les 37 is op `status: af` gezet (nu zijn alle 38 lessen `af`). De les toont pagina 134–141 (96 regels via `bron/besluiten/les-37-sprookje.txt`); de overige 294 regels blijven op `nl/lezen.html` en `en/lezen.html`. Wil je die verdeling zo houden?

## Ontleding boekzinnen
Vormen uit boekzinnen die in geen lijst staan (bovenaan de vaakst voorkomende):
`_project/zinlab/onbekend.csv`. Er is niets bij verzonnen.

## Woordenlijst nalezen (30 december 2026)
1. `ṯaɛraḇin` (`w1608`): p. 212 drukt het meervoud met een punt onder de r, het enkelvoud en `aɛraḇen` zonder. Niet aangepast.
2. `ɛafak`: opgelost, het boek gebruikt het op p. 172 als "dank je". Samengevoegd tot één regel (`w1927`).
3. `rented` (`w1810`) staat als andere versie van `uřa`; komt uit het oude deck, nergens anders gevonden. Navragen.
4. De 31 woorden `alleen_oude_site`: de meeste zijn een andere spelling van een woord dat al in de lijst staat. Alleen de woordsoort is verbeterd.
