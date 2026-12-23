"""
Stap 2 van plan/ZINNEN-PLAN.md: ontleed elke boekzin woord voor woord.

Alle Tarifit komt uit bron/nieuw/ (woordlijsten, vormtabellen en de tabellen in grammatica.md).
Schrijft in _project/zinlab/: ontleed.csv, patronen.csv, geleerd.csv, onbekend.csv en rapport.md.
Draai eerst label_woorden.py.
"""
from __future__ import annotations

import collections
import csv
import re
import unicodedata

from gemeen import BRON_NIEUW_DIR, REPO_ROOT, lees_csv

LAB = REPO_ROOT / "_project" / "zinlab"
SPLIT = re.compile(r"[^\s.,!?;:()\"'“”‘’…«»/\[\]<>*`|~]+")

# Grammaticahoofdstukken met tabellen vol korte woordjes.
TABELLEN = {"6": "BEZIT", "8": "VNW", "12": "HEBBEN", "13": "CL", "14": "VZ"}


def norm(s: str) -> str:
    return unicodedata.normalize("NFC", s.lower())


def woorden(s: str) -> list[str]:
    return [t.strip("-") for t in SPLIT.findall(norm(s or "")) if t.strip("-")]


def versies(cel: str) -> list[str]:
    return [v.strip() for v in re.split(r" / |,", cel or "") if v.strip()]


class Lexicon:
    def __init__(self) -> None:
        self.vormen: dict[str, list[dict]] = collections.defaultdict(list)
        self.achtervoegsels: dict[str, str] = {}

    def voeg(self, cel: str, soort: str, lemma: str, nl: str, vorm: str = "", label: str = "") -> None:
        for versie in versies(cel):
            delen = woorden(versie)
            if len(delen) != 1:
                continue
            a = {"soort": soort, "lemma": lemma, "nl": nl, "vorm": vorm, "label": label}
            if a not in self.vormen[delen[0]]:
                self.vormen[delen[0]].append(a)


def bouw_lexicon() -> Lexicon:
    lex = Lexicon()
    labels = lees_csv(LAB / "woordlabels.csv")
    zn = {norm(r["tarifit"]): r["label"] for r in labels if r["woordsoort"] == "naamwoord"}

    for r in lees_csv(BRON_NIEUW_DIR / "naamwoorden.csv"):
        lemma, label = r["Enkelvoud"], zn.get(norm(r["Enkelvoud"]), "")
        for kolom, vorm in (("Enkelvoud", "ev"), ("Meervoud", "mv"),
                            ("Na voorzetsel (ev)", "ev verbonden"), ("Na voorzetsel (mv)", "mv verbonden")):
            lex.voeg(r[kolom], "ZN", lemma, r["Nederlands"], vorm, label)

    for r in lees_csv(BRON_NIEUW_DIR / "vervoegingen.csv"):
        tijd = r["Tijd"].split(" (")[0]
        lex.voeg(r["Basis"], "WW", r["Basis"], r["Nederlands"], "gebiedend")
        for persoon in list(r)[3:]:
            lex.voeg(r[persoon], "WW", r["Basis"], r["Nederlands"], f"{tijd}; {persoon}")

    for r in lees_csv(BRON_NIEUW_DIR / "werkwoorden.csv"):
        for kolom, vorm in (("Basis", "gebiedend"), ("Verleden", "verleden; hij"),
                            ("Verleden na waa (niet)", "ontkend verleden"), ("Nu / steeds", "nu / steeds"),
                            ("Nu na waa (niet)", "ontkend nu"), ("Tweede vorm in het boek", "tweede vorm")):
            lex.voeg(r[kolom], "WW", r["Basis"], r["Nederlands"], vorm)
        lex.voeg(r["Zelfstandig naamwoord"], "ZN", r["Basis"], r["Nederlands"], "van werkwoord", "abstract")

    for r in lees_csv(BRON_NIEUW_DIR / "bijvoeglijk.csv"):
        for kolom in list(r)[1:]:
            lex.voeg(r[kolom], "BN", r["Mannelijk (ev)"], r["Nederlands"], kolom)

    korte = {"klein woord": "KW", "telwoord": "TEL", "uitdrukking": "UITDR", "naamwoord": "ZN",
             "werkwoord": "WW", "bijv. naamwoord": "BN"}
    for r in lees_csv(BRON_NIEUW_DIR / "woorden.csv"):
        soort = korte.get(r["woordsoort"], "KW")
        label = zn.get(norm(r["tarifit"]), "") if soort == "ZN" else ""
        for kolom in ("tarifit", "andere_versies", "meervoud", "vrouwelijk"):
            lex.voeg(r[kolom], soort, r["tarifit"], r["nl"], "", label)

    lees_grammatica(lex)
    for vorm, analyses in lex.vormen.items():  # d / id "hierheen" staat niet in een tabel
        for a in analyses:
            if a["soort"] == "KW" and "hierheen" in a["nl"] and len(vorm) <= 2:
                lex.achtervoegsels.setdefault(vorm, a["nl"])
    return lex


def lees_grammatica(lex: Lexicon) -> None:
    hoofdstuk = ""
    for regel in (BRON_NIEUW_DIR / "grammatica.md").read_text(encoding="utf-8").splitlines():
        kop = re.match(r"## (\d+)\.", regel)
        if kop:
            hoofdstuk = kop.group(1)
        if hoofdstuk not in TABELLEN or not regel.startswith("|"):
            continue
        cellen = [c.strip() for c in regel.strip("|").split("|")]
        betekenis = cellen[0] if "`" not in cellen[0] else ""
        for i, cel in enumerate(cellen):
            for vorm in re.findall(r"`([^`]+)`", cel):
                volgende = cellen[i + 1] if i + 1 < len(cellen) and "`" not in cellen[i + 1] else ""
                nl = betekenis or volgende
                soort = TABELLEN[hoofdstuk]
                lex.voeg(vorm, soort, vorm, nl)
                if "-" in vorm:  # bijv. ḇaḇa-s of -enni: het deel na het streepje is een achtervoegsel
                    lex.achtervoegsels.setdefault(woorden(vorm.split("-")[-1])[0], nl)
                if soort == "CL":
                    for deel in woorden(vorm):
                        lex.achtervoegsels.setdefault(deel, nl)


def kern(lex: Lexicon, deel: str) -> list[dict]:
    """Analyses van een woord zonder streepjes, inclusief de vaste klankregels uit de grammatica."""
    if deel in lex.vormen:
        return lex.vormen[deel]
    # wisselklinker aan het eind valt weg voor een voornaamwoordje; -aa wordt weer -r
    kandidaten = [deel + "a"] + ([deel[:-1] + "aa"] if deel.endswith("r") else [])
    if deel.endswith("y"):  # -i wordt -y voor een klinker
        kandidaten.append(deel[:-1] + "i")
    for k in kandidaten:
        ww = [a for a in lex.vormen.get(k, []) if a["soort"] == "WW"]
        if ww:
            return ww
    return []


def analyseer(lex: Lexicon, token: str) -> tuple[list[dict], list[str]]:
    """(analyses van de kern, lijst met voornaamwoordjes eromheen)."""
    direct = lex.vormen.get(token)
    if direct:
        return direct, []
    delen = [d for d in token.split("-") if d]
    if len(delen) < 2:
        return kern(lex, token), []
    for i, deel in enumerate(delen):
        rest = delen[:i] + delen[i + 1:]
        if deel in lex.achtervoegsels and i > 0:
            continue
        if all(x in lex.achtervoegsels for x in rest) and kern(lex, deel):
            return kern(lex, deel), rest
    return [], []


FUNCTIE = ("KW", "VNW", "CL", "VZ", "BEZIT", "HEBBEN", "TEL")


def nl_past(a: dict, zin_nl: str) -> bool:
    stammen = [w[:4] for w in re.findall(r"[a-zà-ÿ]{3,}", a["nl"].lower())
               if w not in ("zijn", "het", "een", "van", "iets", "iemand", "met")]
    return any(re.search(r"\b(ge|op|uit|aan|af|in)?" + re.escape(s), zin_nl) for s in stammen)


def kies(opties: list[dict], token: str, vorige: dict | None, zin_nl: str,
         voor_werkwoord: bool = False) -> tuple[dict, bool]:
    """Kies de waarschijnlijkste analyse; tweede waarde = zeker."""
    if voor_werkwoord and token in ("a", "ad"):  # a voor een werkwoord is de korte vorm van aḏ
        zullen = [a for a in opties if "zullen" in a["nl"]]
        if zullen:
            return zullen[0], True
    los_vnw = [a for a in opties if a["soort"] == "VNW"]
    if los_vnw:
        return los_vnw[0], True
    if len({(a["soort"], a["lemma"]) for a in opties}) == 1:
        return opties[0], True
    functie = [a for a in opties if a["soort"] in FUNCTIE]
    if functie and len(token) <= 3:
        return functie[0], False
    if vorige and vorige["lemma"] in ("aḏ", "a"):
        ww = [a for a in opties if a["soort"] == "WW" and "toekomst" in a["vorm"]]
        if ww:
            return ww[0], len({a["lemma"] for a in ww}) == 1
    if vorige and vorige["soort"] == "VZ":
        zn = [a for a in opties if a["soort"] == "ZN" and "verbonden" in a["vorm"]]
        if zn:
            return zn[0], len({a["lemma"] for a in zn}) == 1
    passend = [a for a in opties if nl_past(a, zin_nl)]
    if passend:
        return passend[0], len({(a["soort"], a["lemma"]) for a in passend}) == 1
    return opties[0], False


def main() -> None:
    lex = bouw_lexicon()
    zinnen = lees_csv(BRON_NIEUW_DIR / "zinnen.csv")
    namen = {t for z in zinnen for t in re.findall(r"(?<=\s)[A-ZṬḤḌṢẒƔƐḎṮṚ][^\s.,!?]+", z["tarifit"])}
    namen = {norm(n).strip("-") for n in namen}

    rijen, patronen, onbekend, geleerd = [], collections.Counter(), collections.Counter(), collections.Counter()
    voorbeeld: dict[str, str] = {}
    compleet = zeker_compleet = bijna = 0

    for nr, z in enumerate(zinnen, 1):
        tokens = woorden(z["tarifit"])
        zin_nl = z["nl"].lower()
        analyses: list[dict] = []
        for i, token in enumerate(tokens):
            volgende = tokens[i + 1] if i + 1 < len(tokens) else ""
            opties, extra = analyseer(lex, token)
            if token == "t" and volgende.startswith("t"):  # ḏ + ṯ wordt t t
                a, zeker = {"soort": "KW", "lemma": "ḏ", "nl": "is", "vorm": "voor ṯ", "label": ""}, True
            else:
                if not opties and token.startswith("t") and i and tokens[i - 1] == "t":
                    opties, extra = analyseer(lex, "ṯ" + token[1:])
                if opties:
                    voor_ww = any(x["soort"] == "WW" for x in analyseer(lex, volgende)[0])
                    a, zeker = kies(opties, token, analyses[-1] if analyses else None, zin_nl, voor_ww)
                elif token in namen:
                    a, zeker = {"soort": "NAAM", "lemma": token, "nl": "", "vorm": "", "label": "persoon"}, True
                else:
                    a, zeker = {"soort": "?", "lemma": "", "nl": "", "vorm": "", "label": ""}, False
                    onbekend[token] += 1
                    voorbeeld.setdefault("?" + token, z["tarifit"])
            staat = {("verbonden" in x["vorm"]) for x in opties if x["soort"] == "ZN" and x["lemma"] == a["lemma"]}
            a = dict(a, zeker=zeker, clitics=len(extra), staat=staat)
            analyses.append(a)
            rijen.append({
                "zin": nr, "plek": i + 1, "token": token, "soort": a["soort"], "lemma": a["lemma"],
                "betekenis": a["nl"], "vorm": a["vorm"], "label": a["label"],
                "voornaamwoordjes": " ".join(extra), "zeker": int(zeker),
                "staat": "" if a["soort"] != "ZN" else {(True,): "verbonden", (False,): "vrij"}.get(tuple(a["staat"]), "gelijk"),
            })

        fout = sum(a["soort"] == "?" for a in analyses)
        compleet += fout == 0
        bijna += fout == 1
        zeker_compleet += all(a["zeker"] for a in analyses)

        sjabloon = []
        for token, a in zip(tokens, analyses):
            if a["soort"] == "ZN":
                stuk = f"ZN:{a['label'] or '-'}" + (" (verb.)" if "verbonden" in a["vorm"] else "")
            elif a["soort"] == "WW":
                stuk = "WW:" + a["vorm"].split(";")[0]
            elif a["soort"] in ("BN", "NAAM", "TEL"):
                stuk = a["soort"]
            else:
                stuk = token
            sjabloon.append(f"[{stuk}{'+vnw' * a['clitics']}]")
        patroon = " ".join(sjabloon)
        patronen[patroon] += 1
        voorbeeld.setdefault(patroon, f"{z['tarifit']} = {z['nl']}")

        # wat volgt er in het boek op een werkwoord of voorzetsel?
        # Na een werkwoord: verbonden vorm = onderwerp, vrije vorm = voorwerp, gelijk = niet te zien.
        for a, b in zip(analyses, analyses[1:]):
            if b["soort"] == "ZN" and b["label"] and a["zeker"] and a["soort"] in ("WW", "VZ"):
                rol = "na voorzetsel"
                if a["soort"] == "WW":
                    rol = {(True,): "onderwerp", (False,): "voorwerp"}.get(tuple(b["staat"]), "onduidelijk")
                geleerd[(a["soort"], a["lemma"], a["nl"], rol, b["label"])] += 1

    schrijf("ontleed.csv", list(rijen[0]), [list(r.values()) for r in rijen])
    schrijf("patronen.csv", ["aantal", "patroon", "voorbeeld"],
            [[n, p, voorbeeld[p]] for p, n in patronen.most_common()])
    schrijf("geleerd.csv", ["soort", "woord", "betekenis", "rol", "label_erachter", "aantal"],
            [[*k, n] for k, n in sorted(geleerd.items(), key=lambda x: (x[0][0], x[0][1], x[0][3], -x[1]))])
    schrijf("onbekend.csv", ["token", "aantal", "voorbeeld"],
            [[t, n, voorbeeld["?" + t]] for t, n in onbekend.most_common()])

    totaal = len(rijen)
    herkend = sum(r["soort"] != "?" for r in rijen)
    zeker = sum(r["zeker"] for r in rijen)
    vaak = [(p, n) for p, n in patronen.most_common() if n >= 3]
    rapport = f"""# Ontleding van de boekzinnen

Gemaakt door `_project/scripts/ontleed_zinnen.py`. Niet met de hand bewerken.

| Meting | Aantal |
|---|---|
| Zinnen | {len(zinnen)} |
| Woorden | {totaal} |
| Woorden herkend | {herkend} ({100 * herkend / totaal:.0f}%) |
| Woorden met zekere ontleding | {zeker} ({100 * zeker / totaal:.0f}%) |
| Zinnen helemaal herkend | {compleet} |
| Zinnen met precies één onbekend woord | {bijna} |
| Zinnen waarin elk woord zeker is | {zeker_compleet} |
| Verschillende zinspatronen | {len(patronen)} |
| Patronen die 3 keer of vaker voorkomen | {len(vaak)}, samen {sum(n for _, n in vaak)} zinnen |

"Zeker" betekent: er is maar één uitleg mogelijk, of de Nederlandse vertaling wijst er één aan.
Het is niet door een mens of spreker gecontroleerd.
"""
    (LAB / "rapport.md").write_text(rapport, encoding="utf-8")
    print(rapport)


def schrijf(naam: str, kop: list[str], rijen: list[list]) -> None:
    with (LAB / naam).open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(kop)
        w.writerows(rijen)


if __name__ == "__main__":
    main()
