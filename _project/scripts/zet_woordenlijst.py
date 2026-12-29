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

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gemeen import BRON_NIEUW_DIR, REPO_ROOT, WOORDENLIJST_CSV, lees_csv  # noqa: E402

ROOT = REPO_ROOT
NIEUW_CSV = BRON_NIEUW_DIR / "woorden.csv"
OUDE_EXTRA_CSV = BRON_NIEUW_DIR / "oude-site-woorden.csv"
EN_CSV = BRON_NIEUW_DIR / "woorden-en.csv"
OUT_CSV = WOORDENLIJST_CSV
WEGLATEN = REPO_ROOT / "bron" / "besluiten" / "woorden-weglaten.txt"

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
    out: dict[str, str] = {}
    for row in lees_csv(EN_CSV, verplicht={"key", "en"}):
        k = (row.get("key") or "").strip()
        v = (row.get("en") or "").strip()
        if k:
            out[k] = v
    return out


def laad_weglaten() -> set[str]:
    """Id's die niet op de site komen (besluit staat in het bestand zelf)."""
    if not WEGLATEN.exists():
        return set()
    regels = WEGLATEN.read_text(encoding="utf-8").splitlines()
    return {r.split("#")[0].strip() for r in regels} - {""}


def main() -> int:
    for pad in (NIEUW_CSV, OUDE_EXTRA_CSV, EN_CSV):
        if not pad.exists():
            sys.exit(f"FOUT: bronbestand ontbreekt: {pad}")

    en_map = load_en_map()
    out_rows: list[list[str]] = []
    missing_en: list[str] = []

    weglaten = laad_weglaten()
    n_nieuw = 0
    for row in lees_csv(NIEUW_CSV):
        wid = row["id"]
        if wid in weglaten:
            weglaten.discard(wid)
            continue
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

    if weglaten:
        sys.exit(f"FOUT: onbekende id in {WEGLATEN.name}: {sorted(weglaten)}")

    n_extra = 0
    n_skipped = 0
    for i, row in enumerate(lees_csv(OUDE_EXTRA_CSV), start=1):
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
