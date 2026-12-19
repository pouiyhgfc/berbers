"""
Gedeelde mapping van oude boek-§-ankers (sN-M) naar de nieuwe hoofdstukken (h1..h18)
uit bron/nieuw/grammatica.md / nl/uitleg.html / en/grammar.html.

Gebruikt door:
  - bouw_cursus.py (links in de kop van elke les)
  - check_bronnen.py (valideert grammatica:-ankers in lesmanifests)
  - check_zinnen.py (valideert boek-§-nummers in zinnen.csv kolom `hoofdstuk`)
"""
from __future__ import annotations

OUD_ANKER_NAAR_NIEUW: dict[str, str] = {
    # Hoofdstuk 2 (oud) -> h2 (Letters en klanken)
    "s2-2": "h2", "s2-3": "h2", "s2-4": "h2", "s2-5": "h2",
    "s2-6": "h2", "s2-7": "h2", "s2-8": "h2",
    # Hoofdstuk 3 (oud) -> h4 (Naamwoord) / h5 (Verbonden vorm)
    "s3-2": "h4", "s3-3": "h4", "s3-4": "h5", "s3-7": "h4",
    # Hoofdstuk 4 (oud) -> h9 (Werkwoord: persoon/afleiding) / h10 (tijd/aspect)
    "s4-1": "h9", "s4-2": "h9", "s4-3": "h10",
    # Hoofdstuk 5 (oud) -> h8 (Losse vnw.) / h6 (Bezit, familie)
    "s5-1": "h8", "s5-2": "h6", "s5-3": "h6",
    # Hoofdstuk 6 (oud) -> h6 (Deze, die)
    "s6-1": "h6",
    # Hoofdstuk 7 (oud) -> h10 (aḏ/toekomst) / h13 (Korte woordjes / fronting)
    "s7-1": "h10", "s7-2": "h13", "s7-3": "h13",
    # Hoofdstuk 8 (oud) -> h10 (qa, tuɣa) / h12 (aqqa, zijn en hebben)
    "s8-1": "h10", "s8-2": "h10", "s8-3": "h12", "s8-4": "h12", "s8-5": "h12",
    # Hoofdstuk 9 (oud) -> h14 (Voorzetsels)
    "s9-1": "h14", "s9-2": "h14",
    # Hoofdstuk 10 (oud) -> h15 (Tellen en hoeveelheden)
    "s10-1": "h15", "s10-3": "h15",
    # Hoofdstuk 11 (oud) -> h4 (Naamwoordgroep) / h7 (Bijvoeglijke naamwoorden)
    "s11-1": "h4", "s11-2": "h7",
    # Hoofdstuk 12 (oud) -> h16 (Vragen stellen)
    "s12-1": "h16", "s12-2": "h16", "s12-3": "h16", "s12-4": "h16",
    # Hoofdstuk 13 (oud) -> h10 (Aspect) / h12 (Zijn) / h11 (Ontkenning)
    "s13-1": "h10", "s13-3": "h10", "s13-4": "h12", "s13-5": "h11",
    # Hoofdstuk 14 (oud) -> h3 (Zo zit een zin in elkaar)
    "s14-1": "h3", "s14-2": "h3", "s14-3": "h3",
    # Hoofdstuk 15 (oud) -> h17 (Relatieven, cleft) / h16 (Vraagwoord-vragen)
    "s15-1": "h17", "s15-2": "h17", "s15-3": "h17", "s15-4": "h16",
    # Hoofdstuk 16 (oud) -> h17 (Willen, kunnen, beginnen)
    "s16-1": "h17",
    # Hoofdstuk 17 (oud) -> h17 (Zinnen aan elkaar maken)
    "s17-1": "h17", "s17-2": "h17",
    # Hoofdstuk 18 (oud) -> h18 (Zelf een zin bouwen)
    "s18-1": "h18", "s18-2": "h18",
}


def map_anker(anker: str) -> str:
    return OUD_ANKER_NAAR_NIEUW.get(anker, anker)


def anker_label(anker: str, taal: str) -> str:
    prefix = "Hoofdstuk" if taal == "nl" else "Chapter"
    if anker.startswith("h"):
        rest = anker[1:]
        if rest.isdigit():
            return f"{prefix} {rest}"
        if "-" in rest:
            return f"{prefix} {rest.replace('-', '.')}"
    if anker.startswith("s"):
        return f"§{anker[1:].replace('-', '.')}"
    return anker
