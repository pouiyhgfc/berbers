"""
Valideert alle interne links en de lesstructuur van de gepubliceerde site.

Controleert:
  1. Alle gepubliceerde HTML-pagina's (index.html, nl/*.html, en/*.html):
     - Elke interne <a href>, <link href>, <script src> en <img src> verwijst naar een
       bestaand bestand.
     - Bij een #fragment in een link naar een .html-bestand bestaat dat id= in het doelbestand.
       Uitzondering: client-side redirect-hashes cursus.html#les-NN en course.html#les-NN
       (worden door het inline redirect-script doorgestuurd naar blok-N.html#les-NN).
  2. Cursus- en lesstructuur (NL en EN: blok-1.html t/m blok-8.html):
     - Elke lessectie (<section class="lesson">) heeft een <h2 id="les-NN">.
     - NL en EN hebben elk een aaneengesloten keten 01..N zonder gaten of duplicaten,
       en de lesnummers tussen NL en EN zijn identiek.
     - De .lesson-nav-links binnen elk blok wijzen naar de directe vorige/volgende les
       in datzelfde blok (eerste heeft geen vorige, laatste geen volgende).

Geen wijzigingen aan site-bestanden. Print een Nederlandse samenvatting en geeft
exit-code 0 als er geen problemen zijn, anders exit-code 1.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[2]

PROBLEMS: list[str] = []
EXTERNAL_PREFIXES = ("http://", "https://", "mailto:", "javascript:", "data:")
REDIRECT_LES_HASH_RE = re.compile(r"^les-\d{2}$")
REDIRECT_PAGES = {"cursus.html", "course.html"}


def problem(msg: str) -> None:
    PROBLEMS.append(msg)


def parse_html(path: Path) -> BeautifulSoup:
    return BeautifulSoup(path.read_text(encoding="utf-8"), "html.parser")


def collect_pages() -> list[Path]:
    pages: list[Path] = []
    root_index = ROOT / "index.html"
    if root_index.exists():
        pages.append(root_index)
    for lang_dir in ("nl", "en"):
        d = ROOT / lang_dir
        if d.exists():
            pages.extend(sorted(d.glob("*.html")))
    return pages


def check_links(pages: list[Path]) -> None:
    soups: dict[Path, BeautifulSoup] = {}
    ids_cache: dict[Path, set[str]] = {}

    for p in pages:
        resolved = p.resolve()
        soup = parse_html(p)
        soups[resolved] = soup
        ids_cache[resolved] = {str(el.get("id")) for el in soup.find_all(id=True)}

    def get_ids(target: Path) -> set[str]:
        if target not in ids_cache:
            soup = parse_html(target)
            ids_cache[target] = {str(el.get("id")) for el in soup.find_all(id=True)}
        return ids_cache[target]

    for p in pages:
        rel_src = p.resolve().relative_to(ROOT.resolve())
        soup = soups[p.resolve()]
        for tag, attr in (("a", "href"), ("link", "href"), ("script", "src"), ("img", "src")):
            for el in soup.find_all(tag):
                url = el.get(attr)
                if not url or not isinstance(url, str):
                    continue
                if url.startswith(EXTERNAL_PREFIXES) or url == "#":
                    continue

                path_part, _, frag = url.partition("#")
                path_part = path_part.split("?", 1)[0]

                if not path_part:
                    target = p.resolve()
                elif path_part.startswith("/"):
                    target = (ROOT / path_part.lstrip("/")).resolve()
                    if target.is_dir():
                        target = target / "index.html"
                else:
                    target = (p.parent / path_part).resolve()

                if not target.exists():
                    problem(f"[LINK] {rel_src}: {tag}[{attr}]=\"{url}\" — doelbestand bestaat niet")
                    continue

                if frag and target.suffix == ".html":
                    if target.name in REDIRECT_PAGES and REDIRECT_LES_HASH_RE.match(frag):
                        continue
                    if frag not in get_ids(target):
                        rel_target = target.relative_to(ROOT.resolve())
                        problem(
                            f"[ANKER] {rel_src}: {tag}[{attr}]=\"{url}\" — "
                            f"anker #{frag} bestaat niet in {rel_target}"
                        )


def check_blokken(lang: str) -> set[str]:
    label = lang.upper()
    lang_dir = ROOT / lang
    blok_files = sorted(
        lang_dir.glob("blok-*.html"),
        key=lambda p: int(p.stem.split("-")[1]),
    )
    if not blok_files:
        problem(f"[{label}] Geen blok-*.html bestanden gevonden in {lang}/")
        return set()

    alle_nummers: list[str] = []
    gezien: set[str] = set()

    for blok_path in blok_files:
        soup = parse_html(blok_path)
        sections = soup.find_all("section", class_="lesson")
        blok_nums: list[str] = []
        section_by_num: dict[str, BeautifulSoup] = {}

        for sec in sections:
            h2 = sec.find("h2", id=re.compile(r"^les-\d+$"))
            if not h2:
                problem(f"[{label}] {blok_path.name}: <section class='lesson'> zonder <h2 id='les-NN'>")
                continue
            num = str(h2["id"]).removeprefix("les-")
            if num in gezien:
                problem(f"[{label}] {blok_path.name}: dubbel lesnummer les-{num}")
            gezien.add(num)
            alle_nummers.append(num)
            blok_nums.append(num)
            section_by_num[num] = sec

        for idx, num in enumerate(blok_nums):
            sec = section_by_num[num]
            nav = sec.find("div", class_="lesson-nav")
            expected_prev = f"#les-{blok_nums[idx - 1]}" if idx > 0 else None
            expected_next = f"#les-{blok_nums[idx + 1]}" if idx + 1 < len(blok_nums) else None

            prev_links: list[str] = []
            next_links: list[str] = []
            if nav:
                for a in nav.find_all("a", href=True):
                    href = str(a["href"])
                    classes = a.get("class") or []
                    if "next" in classes:
                        next_links.append(href)
                    else:
                        prev_links.append(href)

            if len(prev_links) > 1:
                problem(f"[{label}] {blok_path.name} les-{num}: {len(prev_links)} vorige-links gevonden")
            if len(next_links) > 1:
                problem(f"[{label}] {blok_path.name} les-{num}: {len(next_links)} volgende-links gevonden")

            actual_prev = prev_links[0] if prev_links else None
            actual_next = next_links[0] if next_links else None

            if actual_prev != expected_prev:
                problem(
                    f"[{label}] {blok_path.name} les-{num}: "
                    f"vorige-link is {actual_prev!r}, verwacht {expected_prev!r}"
                )
            if actual_next != expected_next:
                problem(
                    f"[{label}] {blok_path.name} les-{num}: "
                    f"volgende-link is {actual_next!r}, verwacht {expected_next!r}"
                )

    if not alle_nummers:
        problem(f"[{label}] Geen enkele lessectie gevonden in {lang}/blok-*.html")
        return set()

    n_max = max(int(n) for n in alle_nummers)
    expected = {f"{i:02d}" for i in range(1, n_max + 1)}
    missing = expected - gezien
    extra = gezien - expected
    if missing:
        problem(f"[{label}] Ontbrekende lesnummers in de keten: {sorted(missing)}")
    if extra:
        problem(f"[{label}] Onverwachte lesnummers in de keten: {sorted(extra)}")

    return gezien


def main() -> None:
    pages = collect_pages()
    check_links(pages)

    nl_lessons = check_blokken("nl")
    en_lessons = check_blokken("en")

    if nl_lessons and en_lessons and nl_lessons != en_lessons:
        only_nl = sorted(nl_lessons - en_lessons)
        only_en = sorted(en_lessons - nl_lessons)
        if only_nl:
            problem(f"[NL/EN] Lessen alleen in NL: {only_nl}")
        if only_en:
            problem(f"[NL/EN] Lessen alleen in EN: {only_en}")

    print(
        f"Gecontroleerd: {len(pages)} pagina's · "
        f"NL: {len(nl_lessons)} lessen · EN: {len(en_lessons)} lessen"
    )

    if PROBLEMS:
        print(f"\n{len(PROBLEMS)} PROBLEEM/PROBLEMEN GEVONDEN:\n")
        for p in PROBLEMS:
            print(f"  - {p}")
        sys.exit(1)

    print("Geen problemen gevonden.")
    sys.exit(0)


if __name__ == "__main__":
    main()
