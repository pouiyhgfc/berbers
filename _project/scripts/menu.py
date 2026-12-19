"""Zet op elke pagina in nl/ en en/ dezelfde kop (menu) en voettekst.

Eén bron voor het menu: pas het hier aan en draai `make menu` (zit ook in `make cursus`).
De actieve menuknop en de NL/EN-wissel worden per pagina ingevuld.
Idempotent: twee keer draaien geeft hetzelfde resultaat.
"""
from __future__ import annotations
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

# NL-bestand -> EN-bestand (zelfde pagina in de andere taal)
PAREN = {
    "index.html": "index.html", "cursus.html": "course.html", "uitleg.html": "grammar.html",
    "woordenlijst.html": "wordlist.html", "zinnen.html": "zinnen.html", "boek.html": "book.html",
    "woord-inzenden.html": "suggest-word.html", "woord-inzenden-admin.html": "suggest-word-admin.html",
    "lezen.html": "lezen.html", "kaarten.html": "kaarten.html",
    **{f"blok-{n}.html": f"blok-{n}.html" for n in range(1, 9)},
}
NAAR_NL = {v: k for k, v in PAREN.items()}

MENU = {
    "nl": [("cursus.html", "Cursus", ""), ("uitleg.html", "Uitleg", ""), ("woordenlijst.html", "Woordenlijst", ""),
           ("zinnen.html", "Zinnen", ""), ("woord-inzenden.html", "Woord voorstellen", "nav-quiet"), ("boek.html", "Het boek", "")],
    "en": [("course.html", "Course", ""), ("grammar.html", "Grammar", ""), ("wordlist.html", "Wordlist", ""),
           ("zinnen.html", "Sentences", ""), ("suggest-word.html", "Suggest a word", "nav-quiet"), ("book.html", "The book", "")],
}
TEKST = {
    "nl": dict(home="Tarifit — naar home", menu="Hoofdmenu", bron="Gebaseerd op Mourigh &amp; Kossmann (2019). Schrijfwijze volgens learntarifit.", vraag="Vragen of opmerkingen?"),
    "en": dict(home="Tarifit — to home", menu="Main menu", bron="Based on Mourigh &amp; Kossmann (2019). Spelling according to learntarifit.", vraag="Questions or feedback?"),
}


def actief(nl_bestand: str) -> str | None:
    """Welke menuknop (NL-naam) hoort bij deze pagina."""
    if nl_bestand in ("cursus.html", "lezen.html", "kaarten.html") or nl_bestand.startswith("blok-"):
        return "cursus.html"
    if nl_bestand.startswith("woord-inzenden"):
        return "woord-inzenden.html"
    return nl_bestand if nl_bestand in ("uitleg.html", "woordenlijst.html", "zinnen.html", "boek.html") else None


def kop(taal: str, bestand: str) -> str:
    nl = bestand if taal == "nl" else NAAR_NL.get(bestand, "cursus.html")
    en = PAREN.get(nl, "course.html")
    act = actief(nl)
    act = act if taal == "nl" else (PAREN[act] if act else None)
    t = TEKST[taal]
    knoppen = []
    for href, label, cls in MENU[taal]:
        c = " ".join(x for x in (cls, "active" if href == act else "") if x)
        knoppen.append(f'        <a href="{href}"' + (f' class="{c}"' if c else "") + f">{label}</a>")
    nl_a = ' class="active"' if taal == "nl" else ""
    en_a = ' class="active"' if taal == "en" else ""
    return f'''<header class="topbar">
    <div class="topbar-inner">
      <a href="index.html" class="brand" aria-label="{t['home']}">
        <span class="brand-mark var-diamond" aria-hidden="true">
          <span class="lozenge"><span class="yaz">ⵣ</span></span>
        </span>
        <span class="brand-mark var-wordmark" aria-hidden="true">
          <span class="yaz-large">ⵣ</span>
        </span>
        <span class="brand-mark var-tile" aria-hidden="true">
          <span class="tile"></span>
        </span>
        <span class="brand-word">Tarif<span class="accent">it</span></span>
      </a>
      <nav class="topnav" aria-label="{t['menu']}">
{chr(10).join(knoppen)}
        <span class="lang-switch" role="group" aria-label="Language">
          <a href="/nl/{nl}"{nl_a} hreflang="nl">NL</a>
          <span class="lang-sep" aria-hidden="true">/</span>
          <a href="/en/{en}"{en_a} hreflang="en">EN</a>
        </span>
      </nav>
    </div>
  </header>'''


def voet(taal: str) -> str:
    t = TEKST[taal]
    return f'''<footer>
    <p>{t['bron']}</p>
    <p style="margin-top: 0.5rem; font-size: 0.9rem; color: var(--text-light);">
      {t['vraag']} <a href="#" onclick="window.location.href = 'mai' + 'lto:' + 'Idriesti' + '@' + 'outlook.com'; return false;" style="color: inherit; text-decoration: underline;">Idriesti@outlook.com</a>
    </p>
  </footer>'''


KOP_RE = re.compile(r'<header class="topbar">.*?</header>', re.S)
VOET_RE = re.compile(r"<footer>.*?</footer>", re.S)


def main() -> None:
    n = 0
    for taal in ("nl", "en"):
        for pad in sorted((ROOT / taal).glob("*.html")):
            s = oud = pad.read_text(encoding="utf-8")
            s, k = KOP_RE.subn(lambda _: kop(taal, pad.name), s, count=1)
            if pad.name != "index.html":  # de startpagina heeft een eigen voettekst
                s = VOET_RE.sub(lambda _: voet(taal), s, count=1)
            if k == 0:
                print(f"LET OP: geen menu gevonden in {taal}/{pad.name}")
            if s != oud:
                pad.write_text(s, encoding="utf-8")
                n += 1
    print(f"menu.py: {n} pagina's bijgewerkt")


if __name__ == "__main__":
    main()
