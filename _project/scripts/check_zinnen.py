"""
Validator: assets/zinnen/zinnen.csv  — aangehaakt op `make check` (target `zinnen`).

Controleert de canonieke zinnen-CSV tegen `_ai/grammatica.md`, `bron/nieuw/` en zichzelf.
Faalt hard (exit 1) bij fouten die de zinnenbank onbruikbaar of onbetrouwbaar maken;
waarschuwt (exit 0) bij zaken die legitiem kunnen zijn maar aandacht verdienen.

Faalt (exitcode 1) bij:
  - een `hoofdstuk`-waarde die niet als `## Hoofdstuk`- of `### X.Y`-kop in
    `_ai/grammatica.md` voorkomt;
  - een `tarifit`-cel die een niet-geëscapete `|` bevat;
  - een dubbele `id:`-tag in de `tags`-kolom;
  - een gemaakte zin zonder niet-lege `nl` of zonder tag `gemaakt`;
  - een dubbele `tarifit`-zin onder gemaakte zinnen.

Waarschuwt (exitcode 0) bij:
  - een duplicaat onder boekzinnen (zelfde `tarifit`-zin twee keer);
  - een token in een gemaakte zin dat niet in `bron/nieuw/` of in boekzinnen voorkomt;
  - boekzinnen zonder `hoofdstuk` of zonder `gloss`.

Draaien:  python _project/scripts/check_zinnen.py
"""

from __future__ import annotations

import csv
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _grammatica_ankers import OUD_ANKER_NAAR_NIEUW  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
CSV_PATH = ROOT / "assets/zinnen/zinnen.csv"
GRAMMATICA_MD = ROOT / "_ai/grammatica.md"
BRON_NIEUW = ROOT / "bron/nieuw"

_HOOFDSTUK_KOP_RE = re.compile(r"^#{2,3}\s+Hoofdstuk\s+(\d+)\b", re.MULTILINE)
_SECTIE_KOP_RE = re.compile(r"^###\s+(\d+\.\d+)\b", re.MULTILINE)
_ID_TAG_RE = re.compile(r"id:([^;]+)")
_UNESCAPED_PIPE_RE = re.compile(r"(?<!\\)\|")
_TOKEN_SPLIT_RE = re.compile(r"[\s,?!.…«»„“”\"\[\]()]+")


def geldige_hoofdstukken() -> set[str]:
    if not GRAMMATICA_MD.exists():
        sys.exit(f"FOUT: {GRAMMATICA_MD.relative_to(ROOT)} ontbreekt — draai eerst `make build`.")
    text = GRAMMATICA_MD.read_text(encoding="utf-8")
    hoofdstuk_nums = set(_HOOFDSTUK_KOP_RE.findall(text))
    geldig = set(hoofdstuk_nums)
    geldig |= set(_SECTIE_KOP_RE.findall(text))
    # Oude boek-§-nummers in zinnen.csv blijven geldig zolang ze mappen naar een bestaand hoofdstuk
    for oud_anker, nieuw_anker in OUD_ANKER_NAAR_NIEUW.items():
        if nieuw_anker.startswith("h") and nieuw_anker[1:] in hoofdstuk_nums and oud_anker.startswith("s"):
            geldig.add(oud_anker[1:].replace("-", "."))
    return geldig


def is_gemaakt_row(row: dict) -> bool:
    bron = (row.get("bron") or "").strip().lower()
    tags = {t.strip() for t in (row.get("tags") or "").split(";") if t.strip()}
    return "gemaakt" in bron or "gemaakt" in tags


def load_rows() -> list[dict]:
    if not CSV_PATH.exists():
        print(f"  LET OP: {CSV_PATH.relative_to(ROOT)} bestaat nog niet — niets te checken.")
        return []
    rows: list[dict] = []
    with open(CSV_PATH, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for i, row in enumerate(reader, start=2):
            tarifit = (row.get("tarifit") or "").strip()
            nl = (row.get("nl") or "").strip()
            en = (row.get("en") or "").strip()
            if not tarifit and not nl and not en:
                continue
            if tarifit == "tarifit":
                continue
            row["_regel"] = i
            rows.append(row)
    return rows


def load_bron_nieuw_vocab(boek_rows: list[dict]) -> set[str]:
    vocab: set[str] = set()

    def add_forms(s: str) -> None:
        if not s or s.strip() in ("", "—", "-"):
            return
        for part in re.split(r"[\s/;~(),?!.…«»„“”\"\[\]]+", s):
            tok = part.strip("-")
            if tok:
                low = tok.lower()
                vocab.add(low)
                for sub in low.split("-"):
                    if sub:
                        vocab.add(sub)

    bronnen = [
        ("woorden.csv", ("tarifit", "andere_versies", "meervoud", "vrouwelijk")),
        ("naamwoorden.csv", ("Enkelvoud", "Meervoud", "Na voorzetsel (ev)", "Na voorzetsel (mv)")),
        (
            "bijvoeglijk.csv",
            (
                "Mannelijk (ev)", "Vrouwelijk (ev)", "Mannelijk (mv)", "Vrouwelijk (mv)",
                "Na voorzetsel (m ev)", "Na voorzetsel (v ev)", "Na voorzetsel (v mv)",
            ),
        ),
        (
            "vervoegingen.csv",
            ("Basis", "ik", "jij", "hij", "zij (ev)", "wij", "jullie (m)", "jullie (v)", "zij (m)", "zij (v)"),
        ),
        (
            "werkwoorden.csv",
            (
                "Basis", "Verleden", "Verleden na waa (niet)", "Nu / steeds",
                "Nu na waa (niet)", "Zelfstandig naamwoord", "Tweede vorm in het boek",
            ),
        ),
    ]
    for fname, cols in bronnen:
        pad = BRON_NIEUW / fname
        if not pad.exists():
            continue
        with pad.open(encoding="utf-8-sig", newline="") as f:
            for r in csv.DictReader(f):
                for c in cols:
                    add_forms(r.get(c) or "")

    for row in boek_rows:
        add_forms(row.get("tarifit") or "")

    return vocab


def unknown_tokens_in_sentence(tarifit: str, vocab: set[str]) -> list[str]:
    parts = [p.strip("-") for p in _TOKEN_SPLIT_RE.split(tarifit) if p.strip("-")]
    unknown: list[str] = []
    prev_low = ""
    for tok in parts:
        low = tok.lower()
        ok = False
        if low in vocab:
            ok = True
        else:
            subs = [s for s in low.split("-") if s]
            if subs and all(s in vocab for s in subs):
                ok = True
            # Boekregel: na copula `t` assimileert begin-`ṯ` tot `t` (bv. `t tameqqṛant`)
            elif prev_low == "t" and low.startswith("t") and ("ṯ" + low[1:]) in vocab:
                ok = True
        if not ok:
            unknown.append(tok)
        prev_low = low
    return unknown


def main() -> None:
    rows = load_rows()
    geldig = geldige_hoofdstukken()
    boek_rows = [r for r in rows if not is_gemaakt_row(r)]
    gemaakt_rows = [r for r in rows if is_gemaakt_row(r)]
    vocab = load_bron_nieuw_vocab(boek_rows)

    fouten: list[str] = []
    waarschuwingen: list[str] = []

    boek_tarifit_regels: dict[str, list[int]] = {}
    gemaakt_tarifit_regels: dict[str, list[int]] = {}
    id_regels: dict[str, list[int]] = {}
    onbekend_in_gemaakt: dict[str, int] = {}
    n_boek_zonder_hoofdstuk = 0
    n_boek_zonder_gloss = 0
    hoofdstuk_totaal: set[str] = set()

    for row in rows:
        regel = row["_regel"]
        tarifit = (row.get("tarifit") or "").strip()
        gemaakt = is_gemaakt_row(row)
        hoofdstukken = [h.strip() for h in (row.get("hoofdstuk") or "").split(";") if h.strip()]
        tags = {t.strip() for t in (row.get("tags") or "").split(";") if t.strip()}

        if _UNESCAPED_PIPE_RE.search(tarifit):
            fouten.append(f"regel {regel}: niet-geëscapete '|' in tarifit-cel: `{tarifit}`")

        for h in hoofdstukken:
            hoofdstuk_totaal.add(h)
            if h not in geldig:
                fouten.append(
                    f"regel {regel}: hoofdstuk '{h}' komt niet voor als kop in "
                    f"{GRAMMATICA_MD.relative_to(ROOT)}"
                )

        if gemaakt:
            if not (row.get("nl") or "").strip():
                fouten.append(f"regel {regel}: gemaakte zin mist Nederlandse vertaling: `{tarifit}`")
            if "gemaakt" not in tags:
                fouten.append(f"regel {regel}: gemaakte zin mist tag 'gemaakt': `{tarifit}`")
            key = " ".join(tarifit.lower().split())
            gemaakt_tarifit_regels.setdefault(key, []).append(regel)
            if vocab:
                for tok in unknown_tokens_in_sentence(tarifit, vocab):
                    onbekend_in_gemaakt[tok] = onbekend_in_gemaakt.get(tok, 0) + 1
        else:
            if not hoofdstukken:
                n_boek_zonder_hoofdstuk += 1
            if not (row.get("gloss") or "").strip():
                n_boek_zonder_gloss += 1
            boek_tarifit_regels.setdefault(tarifit, []).append(regel)

        m = _ID_TAG_RE.search(row.get("tags") or "")
        if m:
            zid = m.group(1).strip()
            id_regels.setdefault(zid, []).append(regel)

    for zid, regels in id_regels.items():
        if len(regels) > 1:
            fouten.append(f"dubbele id '{zid}' op regels {regels}")

    for key, regels in gemaakt_tarifit_regels.items():
        if len(regels) > 1:
            fouten.append(f"dubbele gemaakte zin op regels {regels}: `{key}`")

    for tarifit, regels in boek_tarifit_regels.items():
        if len(regels) > 1:
            waarschuwingen.append(f"duplicaat-boekzin op regels {regels}: `{tarifit}`")
    if n_boek_zonder_hoofdstuk:
        waarschuwingen.append(f"{n_boek_zonder_hoofdstuk} boekzin(nen) zonder hoofdstuk")
    if n_boek_zonder_gloss:
        waarschuwingen.append(f"{n_boek_zonder_gloss} boekzin(nen) zonder gloss")
    if onbekend_in_gemaakt:
        voorbeeld = ", ".join(
            f"{tok} ({n}x)" for tok, n in sorted(onbekend_in_gemaakt.items(), key=lambda kv: -kv[1])[:15]
        )
        waarschuwingen.append(
            f"{len(onbekend_in_gemaakt)} uniek(e) token(s) in gemaakte zinnen niet direct in bron/nieuw/: {voorbeeld}"
        )

    print(
        f"{len(rows)} zinnen ({len(boek_rows)} boek · {len(gemaakt_rows)} gemaakt) · "
        f"{len(hoofdstuk_totaal)} hoofdstukken · {n_boek_zonder_gloss} boekzinnen zonder gloss"
    )

    if waarschuwingen:
        print("\nWAARSCHUWINGEN:")
        for w in waarschuwingen:
            print(f"  - {w}")

    if fouten:
        print("\nFOUTEN:")
        for f in fouten:
            print(f"  - {f}")
        sys.exit(f"\nFOUT: check_zinnen.py vond {len(fouten)} fout(en) — zie hierboven.")


if __name__ == "__main__":
    main()
