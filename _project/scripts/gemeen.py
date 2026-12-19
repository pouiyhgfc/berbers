"""
Gedeelde paden, CSV-lezers en Tarifit-normalisatie voor de actieve Python-scripts.
"""
from __future__ import annotations

import csv
import sys
import unicodedata
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
ASSETS_DIR = REPO_ROOT / "assets"
BRON_DIR = REPO_ROOT / "bron"
BRON_NIEUW_DIR = BRON_DIR / "nieuw"
ZINNEN_CSV = ASSETS_DIR / "zinnen" / "zinnen.csv"
WOORDENLIJST_CSV = ASSETS_DIR / "woordenlijst" / "woordenlijst.csv"
MORFEMEN_CSV = BRON_DIR / "morfemen.csv"

# Edge-leestekens die we van de RAND van een token strippen in HTML/markdown round-trips.
# Bewust geen '(' ')' '/' '-' : die zitten binnenin echte Tarifit-vormen.
EDGE_PUNCT_HTML = '"“”„‘’,.;:?!…·→—–~[]'

# Randtekens voor losse token-extractie uit cursusproza/zinnen.
TOKEN_RANDTEKENS = '.,;:!?()«»„“”"\'-…'


def lees_csv(
    pad: Path,
    *,
    verplicht: set[str] | None = None,
    vereist: bool = True,
) -> list[dict]:
    """Lees een UTF-8 CSV (met of zonder BOM) als lijst dicts op kolomnaam."""
    if not pad.exists():
        if vereist:
            sys.exit(f"FOUT: {pad} ontbreekt")
        return []
    with pad.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if verplicht:
            ontbreekt = verplicht - set(reader.fieldnames or [])
            if ontbreekt:
                sys.exit(f"FOUT: {pad} mist verplichte kolom(men): {sorted(ontbreekt)}")
        return list(reader)


def parse_tags(tags: str) -> dict[str, str]:
    """Parseer ';'-gescheiden key:value tags naar een dict."""
    out: dict[str, str] = {}
    for part in tags.split(";"):
        part = part.strip()
        if not part or ":" not in part:
            continue
        k, _, v = part.partition(":")
        out[k.strip()] = v.strip()
    return out


def normaliseer_tarifit(tekst: str) -> str:
    """Normaliseer Unicode naar NFC en strip omringende witruimte."""
    return unicodedata.normalize("NFC", tekst).strip()


def _strip_edges(token: str) -> str:
    return token.strip(EDGE_PUNCT_HTML)


def tar_tokens(text: str) -> set[str]:
    """
    Canonieke Tarifit-tokenverzameling voor HTML/markdown round-trip en NL/EN-pariteit.
    Splitst op whitespace, normaliseert Unicode (NFC) en stript rand-leestekens.
    """
    tokens: set[str] = set()
    for raw in text.split():
        tok = _strip_edges(unicodedata.normalize("NFC", raw))
        if tok and any(ch.isalpha() for ch in tok):
            tokens.add(tok)
    return tokens


# '[' en ']' zijn redactionele groeperingshaken om frasen heen (zinnen.csv markeert er
# bijzinnen mee) — geen onderdeel van de Tarifit-vorm, dus splitsen. Zelfde keuze als in
# _gen_common.py, dat ze al van de tokenrand stript.
TAR_SPLIT_CHARS = ' \t\n.,;:!?()«»„“”[]'


def tarifit_tokens(tekst: str) -> list[str]:
    """Splits een zin in losse Tarifit-tokens (exacte semantiek van _bron_data.py)."""
    tokens: list[str] = []
    huidig: list[str] = []
    for ch in tekst:
        if ch in TAR_SPLIT_CHARS:
            if huidig:
                tokens.append("".join(huidig))
                huidig = []
        else:
            huidig.append(ch)
    if huidig:
        tokens.append("".join(huidig))
    return [t.strip("-") for t in tokens if t.strip("-")]
