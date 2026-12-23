#!/usr/bin/env python3
"""Test: verstop telkens een zesde van de boekzinnen (ca. 200), leer van de rest, en kijk of het
systeem de echte zinnen goedkeurt en expres kapotte zinnen afkeurt.

Draai eerst label_woorden.py en ontleed_zinnen.py. Uitvoer: _project/zinlab/test.md en
test_afgekeurd.csv.
"""
import csv
import random
from collections import Counter

from gemeen import REPO_ROOT

LAB = REPO_ROOT / "_project" / "zinlab"
DELEN, ZAAD, NEPPEN = 6, 1, 20


def lees(naam):
    with (LAB / naam).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def stukken(zin):
    """Combinaties (woord ervoor, rol, soort zelfstandig naamwoord) in één zin."""
    for a, b in zip(zin, zin[1:]):
        if b["soort"] == "ZN" and b["label"] and a["zeker"] == "1" and a["soort"] in ("WW", "VZ"):
            rol = "na voorzetsel"
            if a["soort"] == "WW":
                rol = {"verbonden": "onderwerp", "vrij": "voorwerp"}.get(b["staat"], "onduidelijk")
            yield a, rol, b["label"]


def merk(r):
    """Grammaticaal merkteken van een woord, voor de volgorde."""
    if r["soort"] == "WW":
        return "WW " + r["vorm"].split(";")[0]
    if r["soort"] == "ZN":
        return "ZN " + r["staat"]
    if r["soort"] in ("BN", "NAAM", "TEL"):
        return r["soort"]
    return r["lemma"]


def paren(rij):
    rij = ["<begin>", *rij, "<einde>"]
    return list(zip(rij, rij[1:]))


def main():
    zinnen = {}
    for r in lees("ontleed.csv"):
        zinnen.setdefault(int(r["zin"]), []).append(r)
    labels = lees("woordlabels.csv")
    # soorten zelfstandige naamwoorden in de verhouding van de woordenlijst
    soortbak = [w["label"] for w in labels if w["woordsoort"] == "naamwoord" and w["label"]]
    woordsoorten_ww = {}
    for w in labels:
        if w["woordsoort"] == "werkwoord" and w["kan_achter"]:
            woordsoorten_ww[w["tarifit"].split(",")[0].strip().lower()] = w["kan_achter"]

    # gelijke zinnen horen in hetzelfde deel
    sleutels = sorted({" ".join(r["token"] for r in z) for z in zinnen.values()})
    random.Random(ZAAD).shuffle(sleutels)
    deel_van = {s: i % DELEN for i, s in enumerate(sleutels)}
    deel = {n: deel_van[" ".join(r["token"] for r in z)] for n, z in zinnen.items()}

    kans = random.Random(ZAAD)
    tel = Counter()
    afgekeurd = []
    for d in range(DELEN):
        leren = [z for n, z in zinnen.items() if deel[n] != d]
        verstopt = [(n, z) for n, z in zinnen.items() if deel[n] == d]

        bekend = {(a["lemma"], rol, lab) for z in leren for a, rol, lab in stukken(z)}
        volgorde = {p for z in leren if all(r["soort"] != "?" for r in z)
                    for p in paren([merk(r) for r in z])}

        for n, zin in verstopt:
            # proef 1: past het soort woord?
            for a, rol, lab in stukken(zin):
                lijst = woordsoorten_ww.get(a["lemma"], "") if rol == "voorwerp" else ""
                nep = [kans.choice(soortbak) for _ in range(NEPPEN)]
                tel["stuk"] += 1
                tel["stuk_boek"] += (a["lemma"], rol, lab) in bekend
                tel["stuk_beide"] += (a["lemma"], rol, lab) in bekend or lab in lijst.split("|")
                tel["nep"] += NEPPEN
                tel["nep_boek"] += sum((a["lemma"], rol, x) in bekend for x in nep)
                tel["nep_beide"] += sum((a["lemma"], rol, x) in bekend or x in lijst.split("|") for x in nep)

            # proef 2: klopt de woordvolgorde?
            if len(zin) < 3 or any(r["soort"] == "?" for r in zin):
                continue
            echt = [merk(r) for r in zin]
            nieuw = [p for p in paren(echt) if p not in volgorde]
            tel["zin"] += 1
            tel["zin_goed"] += not nieuw
            if nieuw:
                afgekeurd.append([n, " ".join(r["token"] for r in zin), " + ".join(nieuw[0])])
            for _ in range(NEPPEN):
                door_elkaar = echt[:]
                for _ in range(20):
                    kans.shuffle(door_elkaar)
                    if door_elkaar != echt:
                        break
                verwisseld = [i for i in range(len(echt) - 1) if echt[i] != echt[i + 1]]
                buren = echt[:]
                if verwisseld:
                    i = kans.choice(verwisseld)
                    buren[i], buren[i + 1] = buren[i + 1], buren[i]
                if door_elkaar != echt:
                    tel["schud"] += 1
                    tel["schud_goed"] += all(p in volgorde for p in paren(door_elkaar))
                if buren != echt:
                    tel["buur"] += 1
                    tel["buur_goed"] += all(p in volgorde for p in paren(buren))

    def pct(a, b):
        return f"{100 * tel[a] / tel[b]:.0f}%"

    tekst = f"""# Test: leren van de ene zin, keuren van de andere

Gemaakt door `_project/scripts/test_zinnen.py`. Niet met de hand bewerken.

De 1208 boekzinnen zijn in {DELEN} delen verdeeld. Elk deel is één keer verstopt (ca. 200 zinnen) terwijl
het systeem van de andere delen leerde. Een goed systeem keurt echte zinnen vaak goed en kapotte
zinnen zelden.

## Proef 1: past het soort woord? ({tel['stuk']} stukjes, zoals "met" + lichaamsdeel)

| Wat het systeem weet | Echt goedgekeurd | Willekeurig woord toch goedgekeurd |
|---|---|---|
| Alleen wat in de andere boekzinnen stond | {pct('stuk_boek', 'stuk')} | {pct('nep_boek', 'nep')} |
| Boekzinnen en de labels "wat kan achter dit werkwoord" | {pct('stuk_beide', 'stuk')} | {pct('nep_beide', 'nep')} |

## Proef 2: klopt de woordvolgorde? ({tel['zin']} helemaal herkende zinnen van 3 woorden of meer)

| Zin | Goedgekeurd |
|---|---|
| Echte boekzin | {pct('zin_goed', 'zin')} |
| Twee buurwoorden verwisseld | {pct('buur_goed', 'buur')} |
| Alle woorden door elkaar | {pct('schud_goed', 'schud')} |

Let op: een willekeurig woord of een andere volgorde is soms toch een goede zin, dus de rechterkolom
hoeft niet 0% te zijn. Niets hiervan is door een spreker gecontroleerd.
"""
    (LAB / "test.md").write_text(tekst, encoding="utf-8")
    with (LAB / "test_afgekeurd.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["zin", "tarifit", "onbekende_overgang"])
        w.writerows(sorted(afgekeurd))
    print(tekst)
    print(dict(tel))


if __name__ == "__main__":
    main()
