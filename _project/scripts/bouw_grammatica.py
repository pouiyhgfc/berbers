#!/usr/bin/env python3
"""
bouw_grammatica.py — zet bron/nieuw/grammatica.md (NL) en bron/nieuw/grammatica-en.md (EN)
om naar nl/uitleg.html en en/grammar.html in dezelfde stijl als de rest van de site.

Harde eisen:
  - Elke Tarifit-vorm wordt LETTERLIJK overgenomen uit `bron/nieuw/grammatica.md`.
  - Controleert vóór het schrijven dat NL en EN exact evenveel hoofdstukken (18),
    exact evenveel subkoppen per hoofdstuk, en exact dezelfde `...`-fragmenten hebben.
  - Controleert HTML-tagbalans.
  - Schrijft UTF-8 met LF-regeleindes.
"""
from __future__ import annotations

import html
import html.parser
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
NL_SRC = ROOT / "bron" / "nieuw" / "grammatica.md"
EN_SRC = ROOT / "bron" / "nieuw" / "grammatica-en.md"
NL_OUT = ROOT / "nl" / "uitleg.html"
EN_OUT = ROOT / "en" / "grammar.html"

VOID_ELEMENTS = {
    "area", "base", "br", "col", "embed", "hr", "img", "input",
    "link", "meta", "param", "source", "track", "wbr",
}

_BACKTICK_RE = re.compile(r"`([^`\n]+)`")
_DEL_RE = re.compile(r"~~(.+?)~~")
_STRONG_RE = re.compile(r"\*\*(.+?)\*\*(?!\*)")
_EM_RE = re.compile(r"(?<!\*)\*([^*\n]+)\*(?!\*)")


def parse_doc(md: str) -> tuple[str, list[str], list[dict]]:
    """Geeft (hoofdtitel, intro_regels, [{num, titel, regels}])."""
    lines = md.splitlines()
    title = ""
    intro: list[str] = []
    chapters: list[dict] = []
    current: dict | None = None

    for line in lines:
        if line.startswith("# ") and not title:
            title = line[2:].strip()
            continue
        m_chap = re.match(r"^##\s+(\d+)\.\s+(.*)$", line)
        if m_chap:
            if current is not None:
                chapters.append(current)
            current = {
                "num": int(m_chap.group(1)),
                "titel": m_chap.group(2).strip(),
                "regels": [],
            }
            continue
        if line.strip() == "---":
            continue
        if current is None:
            intro.append(line)
        else:
            current["regels"].append(line)

    if current is not None:
        chapters.append(current)
    return title, intro, chapters


def check_parity_md(nl_md: str, en_md: str, nl_chaps: list[dict], en_chaps: list[dict]) -> None:
    if len(nl_chaps) != len(en_chaps):
        sys.exit(f"FOUT: aantal hoofdstukken verschilt (NL={len(nl_chaps)}, EN={len(en_chaps)})")
    for nc, ec in zip(nl_chaps, en_chaps):
        ns = sum(1 for r in nc["regels"] if r.startswith("### "))
        es = sum(1 for r in ec["regels"] if r.startswith("### "))
        if nc["num"] != ec["num"] or ns != es:
            sys.exit(
                f"FOUT: structuur verschilt bij hoofdstuk {nc['num']} vs {ec['num']} "
                f"(subkoppen NL={ns}, EN={es})"
            )
    nl_bt = _BACKTICK_RE.findall(nl_md)
    en_bt = _BACKTICK_RE.findall(en_md)
    if nl_bt != en_bt:
        for i, (a, b) in enumerate(zip(nl_bt, en_bt)):
            if a != b:
                sys.exit(f"FOUT: backtick-verschil #{i}: NL={a!r} vs EN={b!r}")
        sys.exit(f"FOUT: backtick-aantal verschilt (NL={len(nl_bt)}, EN={len(en_bt)})")
    nl_del = _DEL_RE.findall(nl_md)
    en_del = _DEL_RE.findall(en_md)
    if nl_del != en_del:
        sys.exit(f"FOUT: strikethrough-verschil: NL={nl_del!r} vs EN={en_del!r}")
    print(f"pariteit bron-md OK: {len(nl_chaps)} hoofdstukken, {len(nl_bt)} Tarifit-fragmenten identiek")


def inline_md(text: str) -> str:
    """`x` -> <span class="tar">x</span>, ~~x~~ -> <del>x</del>, **x** -> <strong>, *x* -> <em>."""
    parked: list[str] = []

    def _park(m: re.Match) -> str:
        parked.append(m.group(1))
        return f"\x00{len(parked) - 1}\x00"

    text = _BACKTICK_RE.sub(_park, text)
    text = _DEL_RE.sub(lambda m: f"<del>{html.escape(m.group(1), quote=False)}</del>", text)
    text = html.escape(text, quote=False)
    # Restore <del>...</del> we just inserted before escaping
    text = text.replace("&lt;del&gt;", "<del>").replace("&lt;/del&gt;", "</del>")
    text = _STRONG_RE.sub(r"<strong>\1</strong>", text)
    text = _EM_RE.sub(r"<em>\1</em>", text)

    def _restore(m: re.Match) -> str:
        val = html.escape(parked[int(m.group(1))], quote=False)
        return f'<span class="tar">{val}</span>'

    return re.sub(r"\x00(\d+)\x00", _restore, text)


def split_blocks(lines: list[str]) -> list[list[str]]:
    blocks: list[list[str]] = []
    cur: list[str] = []
    for line in lines:
        if line.strip() == "":
            if cur:
                blocks.append(cur)
                cur = []
        else:
            cur.append(line)
    if cur:
        blocks.append(cur)
    return blocks


def render_table(block: list[str]) -> str:
    rows = [[c.strip() for c in ln.strip().strip("|").split("|")] for ln in block]
    if len(rows) >= 2 and all(set(c) <= set("-: ") for c in rows[1]):
        header, data = rows[0], rows[2:]
    else:
        header, data = None, rows
    parts = ['<div class="tabelwrapper">', "<table>"]
    if header is not None:
        parts.append("<thead><tr>" + "".join(f"<th>{inline_md(c)}</th>" for c in header) + "</tr></thead>")
    parts.append("<tbody>")
    for r in data:
        parts.append("<tr>" + "".join(f"<td>{inline_md(c)}</td>" for c in r) + "</tr>")
    parts.append("</tbody></table>")
    parts.append("</div>")
    return "\n".join(parts)


def render_blocks(lines: list[str], chap_num: int | None = None) -> str:
    out: list[str] = []
    sub_idx = 0
    for block in split_blocks(lines):
        if len(block) == 1 and block[0].startswith("### "):
            sub_idx += 1
            sub_title = block[0][4:].strip()
            aid = f' id="h{chap_num}-{sub_idx}"' if chap_num is not None else ""
            out.append(f"<h2{aid}>{inline_md(sub_title)}</h2>")
        elif all(ln.lstrip().startswith(">") for ln in block):
            inner = " ".join(ln.lstrip().lstrip(">").strip() for ln in block)
            out.append(f'<div class="box tip"><p style="margin: 0;">{inline_md(inner)}</p></div>')
        elif all(ln.lstrip().startswith("|") for ln in block):
            out.append(render_table(block))
        elif all(ln.lstrip().startswith("- ") for ln in block):
            items = "".join(f"<li>{inline_md(ln.lstrip()[2:].strip())}</li>" for ln in block)
            out.append(f"<ul>{items}</ul>")
        elif all(re.match(r"^\d+\.\s", ln.lstrip()) for ln in block):
            parts_ol = [re.sub(r"^\d+\.\s*", "", ln.lstrip()) for ln in block]
            items = "".join(f"<li>{inline_md(p)}</li>" for p in parts_ol)
            out.append(f"<ol>{items}</ol>")
        else:
            joined = " ".join(ln.strip() for ln in block)
            out.append(f"<p>{inline_md(joined)}</p>")
    return "\n\n".join(out)


class _TagBalansChecker(html.parser.HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.stack: list[str] = []
        self.fouten: list[str] = []

    def handle_starttag(self, tag: str, attrs) -> None:
        if tag not in VOID_ELEMENTS:
            self.stack.append(tag)

    def handle_endtag(self, tag: str) -> None:
        if tag in VOID_ELEMENTS:
            return
        if tag not in self.stack:
            self.fouten.append(f"</{tag}> zonder openende tag")
            return
        while self.stack and self.stack[-1] != tag:
            self.fouten.append(f"onafgesloten tag: <{self.stack.pop()}>")
        if self.stack:
            self.stack.pop()


def check_html(label: str, html_text: str) -> None:
    checker = _TagBalansChecker()
    checker.feed(html_text)
    checker.close()
    for rest in reversed(checker.stack):
        checker.fouten.append(f"onafgesloten tag: <{rest}>")
    if checker.fouten:
        sys.exit(f"FOUT [{label}]: ongeldige HTML — " + "; ".join(checker.fouten))


PAGE_TEMPLATE = """<!DOCTYPE html>
<html lang="{lang}">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
  <title>{page_title}</title>
  <link rel="stylesheet" href="/styles.css?v=7">
</head>
<body>
  <header class="topbar">
    <div class="topbar-inner">
      <a href="index.html" class="brand" aria-label="{brand_aria}">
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
      <nav class="topnav" aria-label="{nav_aria}">
{nav_links}
        <span class="lang-switch" role="group" aria-label="Language">
          <a href="/nl/uitleg.html"{nl_active} hreflang="nl">NL</a>
          <span class="lang-sep" aria-hidden="true">/</span>
          <a href="/en/grammar.html"{en_active} hreflang="en">EN</a>
        </span>
      </nav>
    </div>
  </header>

  <div class="app">
    <aside class="sidebar" id="sidebar">
      <button class="sidebar-toggle" id="sidebar-toggle" aria-expanded="false" aria-controls="sidebar-nav">
        <span class="sidebar-toggle-label">{jump_label}</span>
        <span class="sidebar-toggle-arrow" aria-hidden="true">▾</span>
      </button>
      <div class="sidebar-nav" id="sidebar-nav">
        <div class="sidebar-title">{toc_title}</div>
        <div class="sidebar-section">
{sidebar_links}
        </div>
      </div><!-- /.sidebar-nav -->
    </aside>
    <main class="content">
      <div class="eyebrow">{eyebrow}</div>
      <h1>{main_title}</h1>
{intro_html}

{sections_html}
    </main>
  </div>

  <footer>
    <p>{footer_text}</p>
    <p style="margin-top: 0.5rem; font-size: 0.9rem; color: var(--text-light);">
      {feedback_label} <a href="#" onclick="window.location.href = 'mai' + 'lto:' + 'Idriesti' + '@' + 'outlook.com'; return false;" style="color: inherit; text-decoration: underline;">Idriesti@outlook.com</a>
    </p>
  </footer>

  <script>
    // Highlight active sidebar link based on scroll
    const links = document.querySelectorAll('.sidebar a');
    const sections = document.querySelectorAll('.content section');

    const observer = new IntersectionObserver((entries) => {{
      entries.forEach(e => {{
        if (e.isIntersecting) {{
          links.forEach(l => l.classList.remove('active'));
          const link = document.querySelector(`.sidebar a[href="#${{e.target.id}}"]`);
          if (link) link.classList.add('active');
        }}
      }});
    }}, {{ rootMargin: '-100px 0px -60% 0px' }});

    sections.forEach(s => observer.observe(s));

    // Mobile sidebar toggle
    const sidebar = document.getElementById('sidebar');
    const toggle = document.getElementById('sidebar-toggle');
    const nav = document.getElementById('sidebar-nav');
    function isMobile() {{ return window.innerWidth <= 900; }}
    toggle.addEventListener('click', () => {{
      const open = sidebar.classList.toggle('is-open');
      toggle.setAttribute('aria-expanded', String(open));
    }});
    nav.querySelectorAll('a').forEach(a => {{
      a.addEventListener('click', () => {{
        if (isMobile()) {{
          sidebar.classList.remove('is-open');
          toggle.setAttribute('aria-expanded', 'false');
        }}
      }});
    }});
  </script>

  <script>
    // Preserve anchor when switching languages
    document.querySelectorAll('.lang-switch a').forEach(function(a) {{
      a.addEventListener('click', function(e) {{
        if (window.location.hash) {{
          e.preventDefault();
          window.location.href = a.getAttribute('href') + window.location.hash;
        }}
      }});
    }});
  </script>
</body>
</html>
"""


def build_page(lang: str, title: str, intro: list[str], chapters: list[dict]) -> str:
    is_nl = lang == "nl"
    chap_word = "Hoofdstuk" if is_nl else "Chapter"
    sidebar_links = "\n".join(
        f'          <a href="#h{c["num"]}"><span class="num">{c["num"]}</span> {html.escape(c["titel"], quote=False)}</a>'
        for c in chapters
    )
    intro_html = render_blocks(intro, chap_num=None)
    sections = []
    for c in chapters:
        body = render_blocks(c["regels"], chap_num=c["num"])
        sections.append(
            f'<section id="h{c["num"]}">\n'
            f'<h1>{chap_word} {c["num"]} — {html.escape(c["titel"], quote=False)}</h1>\n\n'
            f"{body}\n"
            f"</section>"
        )
    if is_nl:
        nav_links = (
            '        <a href="cursus.html">Cursus</a>\n'
            '        <a href="uitleg.html" class="active">Uitleg</a>\n'
            '        <a href="woordenlijst.html">Woordenlijst</a>\n'
            '        <a href="zinnen.html">Zinnen</a>\n'
            '        <a href="woord-inzenden.html" class="nav-quiet">Woord voorstellen</a>\n'
            '        <a href="boek.html">Het boek</a>'
        )
        return PAGE_TEMPLATE.format(
            lang="nl",
            page_title="Grammatica · Tarifit Cursus",
            brand_aria="Tarifit — naar home",
            nav_aria="Hoofdmenu",
            nav_links=nav_links,
            nl_active=' class="active"',
            en_active="",
            jump_label="Naar hoofdstuk springen",
            toc_title="Inhoud",
            sidebar_links=sidebar_links,
            eyebrow="grammatica",
            main_title=html.escape(title, quote=False),
            intro_html=intro_html,
            sections_html="\n\n".join(sections),
            footer_text="Gebaseerd op Mourigh &amp; Kossmann (2019). Schrijfwijze volgens learntarifit.",
            feedback_label="Vragen of opmerkingen?",
        )
    nav_links = (
        '        <a href="course.html">Course</a>\n'
        '        <a href="grammar.html" class="active">Grammar</a>\n'
        '        <a href="wordlist.html">Wordlist</a>\n'
        '        <a href="zinnen.html">Sentences</a>\n'
        '        <a href="suggest-word.html" class="nav-quiet">Suggest a word</a>\n'
        '        <a href="book.html">The book</a>'
    )
    return PAGE_TEMPLATE.format(
        lang="en",
        page_title="Grammar · Tarifit Course",
        brand_aria="Tarifit — home",
        nav_aria="Main menu",
        nav_links=nav_links,
        nl_active="",
        en_active=' class="active"',
        jump_label="Jump to chapter",
        toc_title="Contents",
        sidebar_links=sidebar_links,
        eyebrow="grammar",
        main_title=html.escape(title, quote=False),
        intro_html=intro_html,
        sections_html="\n\n".join(sections),
        footer_text="Based on Mourigh &amp; Kossmann (2019). Spelling according to learntarifit.",
        feedback_label="Questions or feedback?",
    )


def main() -> int:
    for pad in (NL_SRC, EN_SRC):
        if not pad.exists():
            sys.exit(f"FOUT: bronbestand ontbreekt: {pad}")
    nl_md = NL_SRC.read_text(encoding="utf-8")
    en_md = EN_SRC.read_text(encoding="utf-8")
    nl_title, nl_intro, nl_chaps = parse_doc(nl_md)
    en_title, en_intro, en_chaps = parse_doc(en_md)
    check_parity_md(nl_md, en_md, nl_chaps, en_chaps)

    nl_html = build_page("nl", nl_title, nl_intro, nl_chaps)
    en_html = build_page("en", en_title, en_intro, en_chaps)
    check_html("nl/uitleg.html", nl_html)
    check_html("en/grammar.html", en_html)

    with NL_OUT.open("w", encoding="utf-8", newline="\n") as f:
        f.write(nl_html)
    with EN_OUT.open("w", encoding="utf-8", newline="\n") as f:
        f.write(en_html)
    print(f"geschreven: {NL_OUT.relative_to(ROOT)} ({len(nl_chaps)} hoofdstukken)")
    print(f"geschreven: {EN_OUT.relative_to(ROOT)} ({len(en_chaps)} hoofdstukken)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
