#!/usr/bin/env python3
"""
zet_woordenlijst.py — bouwt assets/woordenlijst/woordenlijst.csv uit:
  - bron/nieuw/woorden.csv (1985 gecontroleerde woorden)
  - bron/nieuw/oude-site-woorden.csv (31 woorden van de oude site, met kolom `besluit`)
  - bron/nieuw/woorden-en.csv (Engelse vertalingen op key/id, zonder Tarifit)

Harde regel: elke Tarifit-vorm wordt LETTERLIJK overgenomen uit bron/nieuw/.
Schrijft UTF-8 met LF-regeleindes conform .gitattributes.
"""
from __future__ import annotations

import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
NIEUW_CSV = ROOT / "bron" / "nieuw" / "woorden.csv"
OUDE_EXTRA_CSV = ROOT / "bron" / "nieuw" / "oude-site-woorden.csv"
EN_CSV = ROOT / "bron" / "nieuw" / "woorden-en.csv"
OUT_CSV = ROOT / "assets" / "woordenlijst" / "woordenlijst.csv"

OUT_HEADER = [
    "tarifit",
    "nl",
    "en",
    "cefr",
    "woordsoort",
    "thema",
    "tags",
    "andere_versies",
    "meervoud",
    "vrouwelijk",
    "id",
]


def slug(waarde: str) -> str:
    s = (waarde or "").strip().lower()
    s = re.sub(r"[\s&.]+", "_", s)
    s = re.sub(r"_+", "_", s)
    return s.strip("_")


def load_en_map() -> dict[str, str]:
    if not EN_CSV.exists():
        sys.exit(f"FOUT: {EN_CSV} ontbreekt")
    out: dict[str, str] = {}
    with EN_CSV.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if not {"key", "en"} <= set(reader.fieldnames or []):
            sys.exit(f"FOUT: {EN_CSV} mist kolommen key/en (gevonden: {reader.fieldnames})")
        for row in reader:
            k = (row.get("key") or "").strip()
            v = (row.get("en") or "").strip()
            if k:
                out[k] = v
    return out


def main() -> int:
    for pad in (NIEUW_CSV, OUDE_EXTRA_CSV, EN_CSV):
        if not pad.exists():
            sys.exit(f"FOUT: bronbestand ontbreekt: {pad}")

    en_map = load_en_map()
    out_rows: list[list[str]] = []
    missing_en: list[str] = []

    n_nieuw = 0
    with NIEUW_CSV.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            wid = row["id"]
            en = en_map.get(wid, "").strip()
            if not en:
                missing_en.append(f"{wid} ({row['nl']})")
            cefr = row["niveau"].strip()
            ws = row["woordsoort"]
            thema = row["thema"]
            tags = (
                f"tarifit::cefr::{cefr} "
                f"tarifit::woordsoort::{slug(ws)} "
                f"tarifit::thema::{slug(thema)}"
            )
            out_rows.append([
                row["tarifit"],
                row["nl"],
                en,
                cefr,
                ws,
                thema,
                tags,
                row["andere_versies"],
                row["meervoud"],
                row["vrouwelijk"],
                wid,
            ])
            n_nieuw += 1

    n_extra = 0
    n_skipped = 0
    with OUDE_EXTRA_CSV.open(encoding="utf-8-sig", newline="") as f:
        for i, row in enumerate(csv.DictReader(f), start=1):
            besluit = (row.get("besluit") or "").strip().lower()
            if besluit.startswith("zelfde als ") or besluit in {"weg", "verwijderen", "skip"}:
                n_skipped += 1
                continue
            key = f"oud:{i:02d}"
            en = en_map.get(key, "").strip()
            if not en:
                missing_en.append(f"{key} ({row['nl']})")
            cefr = row["cefr"].strip()
            tags = f"alleen_oude_site tarifit::cefr::{cefr}"
            out_rows.append([
                row["oud_tarifit"],
                row["nl"],
                en,
                cefr,
                row["woordsoort"],
                row["thema"],
                tags,
                "",
                "",
                "",
                "",
            ])
            n_extra += 1

    if missing_en:
        print(f"FOUT: {len(missing_en)} ontbrekende/lege Engelse vertaling(en):", file=sys.stderr)
        for item in missing_en[:20]:
            print(f"  - {item}", file=sys.stderr)
        return 1

    OUT_CSV.parent.mkdir(parents=True, exist_ok=True)
    with OUT_CSV.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, quoting=csv.QUOTE_MINIMAL, lineterminator="\n")
        writer.writerow(OUT_HEADER)
        writer.writerows(out_rows)

    print(
        f"geschreven: {OUT_CSV.relative_to(ROOT)} — "
        f"{n_nieuw} nieuwe woorden + {n_extra} alleen_oude_site "
        f"(overgeslagen door besluit: {n_skipped}) = {len(out_rows)} rijen totaal"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
