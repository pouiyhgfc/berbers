#!/usr/bin/env python3
"""
check_woordenlijst_migratie.py — controleert dat elk Tarifit-woord uit de oude
woordenlijst nog terug te vinden is in bron/nieuw/woorden.csv (tarifit, andere_versies,
oude_spelling, meervoud, vrouwelijk) of in bron/nieuw/oude-site-woorden.csv, én dat
assets/woordenlijst/woordenlijst.csv compleet is en geen lege EN-vertalingen bevat.

Vergelijkt zonder puntjes/streepjes/diakrieten, en met š = c, ž = j.
Geeft exit-code 0 als 0 woorden onverwacht ontbreken en de nieuwe lijst compleet is.
"""
from __future__ import annotations

import csv
import io
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUD_ARCHIVE = ROOT / "_project" / "archief" / "woordenlijst-oud.csv"
NIEUW_CSV = ROOT / "bron" / "nieuw" / "woorden.csv"
OUDE_EXTRA_CSV = ROOT / "bron" / "nieuw" / "oude-site-woorden.csv"
SITE_CSV = ROOT / "assets" / "woordenlijst" / "woordenlijst.csv"


def norm(s: str) -> str:
    s = re.sub(r"\(\d+\)", "", (s or "").strip().lower())
    s = (
        s.replace("š", "c")
        .replace("ž", "j")
        .replace("ǧ", "j")
        .replace("č", "c")
        .replace("ʷ", "w")
        .replace("ŋ", "n")
    )
    s = unicodedata.normalize("NFD", s)
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn")
    for a, b in (
        ("ř", "r"),
        ("ḏ", "d"),
        ("ṯ", "t"),
        ("ḇ", "b"),
        ("ḵ", "k"),
        ("ḍ", "d"),
        ("ṣ", "s"),
        ("ṭ", "t"),
        ("ẓ", "z"),
        ("ṛ", "r"),
        ("ḥ", "h"),
        ("ḷ", "l"),
        ("ṃ", "m"),
        ("ṗ", "p"),
    ):
        s = s.replace(a, b)
    s = re.sub(r"[.\-–—'’()]", "", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def load_old_rows() -> list[dict]:
    if OUD_ARCHIVE.exists():
        with OUD_ARCHIVE.open(encoding="utf-8-sig", newline="") as f:
            return list(csv.DictReader(f))
    # Fallback via git tag voor-fase-2
    res = subprocess.run(
        ["git", "show", "voor-fase-2:assets/woordenlijst/woordenlijst.csv"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    if res.returncode != 0:
        sys.exit("FOUT: kon oude woordenlijst niet lezen uit archief of tag voor-fase-2")
    return list(csv.DictReader(io.StringIO(res.stdout)))


def main() -> int:
    old_rows = load_old_rows()
    with NIEUW_CSV.open(encoding="utf-8-sig", newline="") as f:
        nieuw_rows = list(csv.DictReader(f))
    with OUDE_EXTRA_CSV.open(encoding="utf-8-sig", newline="") as f:
        extra_rows = list(csv.DictReader(f))
    with SITE_CSV.open(encoding="utf-8-sig", newline="") as f:
        site_rows = list(csv.DictReader(f))

    # Opzoekset uit bron/nieuw/woorden.csv
    nieuw_norms: set[str] = set()
    for r in nieuw_rows:
        for col in ("tarifit", "andere_versies", "oude_spelling", "meervoud", "vrouwelijk"):
            val = (r.get(col) or "").strip()
            if not val:
                continue
            nieuw_norms.add(norm(val))
            for part in re.split(r"\s*[/;~]\s*", val):
                np = norm(part)
                if np:
                    nieuw_norms.add(np)

    # Opzoekset uit bron/nieuw/oude-site-woorden.csv
    extra_norms: set[str] = set()
    actieve_extra: list[dict] = []
    for r in extra_rows:
        val = (r.get("oud_tarifit") or "").strip()
        extra_norms.add(norm(val))
        for part in re.split(r"\s*[/;~]\s*", val):
            np = norm(part)
            if np:
                extra_norms.add(np)
        besluit = (r.get("besluit") or "").strip().lower()
        if not (besluit.startswith("zelfde als ") or besluit in {"weg", "verwijderen", "skip"}):
            actieve_extra.append(r)

    # 1. Controleer elk oud Tarifit-woord
    in_extra = 0
    unexpected: list[tuple[str, str]] = []
    for r in old_rows:
        raw = (r.get("tarifit") or "").strip()
        parts = [p.strip() for p in raw.split("/") if p.strip()]
        found = norm(raw) in nieuw_norms or (parts and all(norm(p) in nieuw_norms for p in parts))
        if not found:
            if norm(raw) in extra_norms:
                in_extra += 1
            else:
                unexpected.append((raw, r.get("nl", "")))

    # 2. Controleer volledigheid van assets/woordenlijst/woordenlijst.csv
    fouten: list[str] = []
    nieuw_ids = {r["id"] for r in nieuw_rows}
    site_ids = {r.get("id", "") for r in site_rows if r.get("id", "")}
    ontbrekende_ids = sorted(nieuw_ids - site_ids)
    if ontbrekende_ids:
        fouten.append(f"{len(ontbrekende_ids)} ontbrekende id(s) uit woorden.csv: {ontbrekende_ids[:10]}")

    site_old_tagged = [
        r for r in site_rows if "alleen_oude_site" in (r.get("tags") or "").split()
    ]
    if len(site_old_tagged) != len(actieve_extra):
        fouten.append(
            f"aantal alleen_oude_site-rijen is {len(site_old_tagged)}, verwacht {len(actieve_extra)}"
        )

    lege_en = [r.get("id") or r.get("tarifit") for r in site_rows if not (r.get("en") or "").strip()]
    if lege_en:
        fouten.append(f"{len(lege_en)} rij(en) met lege Engelse vertaling: {lege_en[:10]}")

    if unexpected:
        print(f"FOUT: {len(unexpected)} onverwacht ontbrekende oude woorden:")
        for tar, nl in unexpected:
            print(f"  - {tar!r} ({nl})")
        return 1

    if fouten:
        print("FOUT in assets/woordenlijst/woordenlijst.csv:")
        for msg in fouten:
            print(f"  - {msg}")
        return 1

    print(
        f"OK — oude rijen gecontroleerd: {len(old_rows)} · "
        f"in oude-site-woorden.csv: {in_extra} · "
        f"onverwacht ontbrekend: 0"
    )
    print(
        f"OK — site-lijst: {len(site_rows)} rijen "
        f"({len(site_ids)} nieuw + {len(site_old_tagged)} alleen_oude_site), 0 lege EN-cellen"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
