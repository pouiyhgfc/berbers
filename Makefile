# Makefile — Tarifit-cursus: bouw, controleer en regenereer alle bronnen en _ai/.
#
#   make build         regenereert alle _ai/*.md uit de canonieke bronnen (na bouw)
#   make check         draait build, parity, zinnen, check-cursus, links en _ai/-driftcheck
#   make parity        vergelijkt Tarifit-tokens NL ↔ EN in strict-modus (check_parity.py)
#   make zinnen        valideert assets/zinnen/zinnen.csv tegen grammatica en bron/nieuw/ (check_zinnen.py)
#   make ankers        zet ontbrekende ankers in nl/uitleg.html en en/grammar.html (gen_ankers.py)
#   make bouw          bouwt nl/en blok-1..8.html, lezen.html, kaarten.html en overzicht (bouw_cursus.py)
#   make grammatica    bouwt nl/uitleg.html en en/grammar.html uit bron/nieuw/grammatica.md (bouw_grammatica.py)
#   make woordenlijst  bouwt assets/woordenlijst/woordenlijst.csv uit bron/nieuw/woorden.csv (zet_woordenlijst.py)
#   make zinnen-maken  vult gemaakte zinnen aan in assets/zinnen/zinnen.csv (maak_zinnen.py)
#   make cursus        draait ankers en bouw
#   make check-cursus  draait cursus, check_bronnen.py, check_register.py en check_dekking.py
#   make links         controleert alle interne links op de site (check_links.py)
#
# PYTHON is overschrijfbaar:  make build PYTHON=python   (op systemen zonder `python3`-binary)

PYTHON ?= python3
SCRIPTS := _project/scripts

.PHONY: menu build check parity zinnen ankers bouw grammatica woordenlijst zinnen-maken cursus check-cursus links

build: bouw
	$(PYTHON) $(SCRIPTS)/gen_woordenlijst_md.py
	$(PYTHON) $(SCRIPTS)/gen_cursus_md.py
	$(PYTHON) $(SCRIPTS)/gen_grammatica_md.py
	$(PYTHON) $(SCRIPTS)/gen_zinnen_md.py
	$(PYTHON) $(SCRIPTS)/gen_index_md.py

check: build parity zinnen check-cursus links
	@git diff --exit-code _ai/ || (echo "FOUT: _ai/ liep achter op de bron. Commit de regeneratie mee." && exit 1)

parity:
	$(PYTHON) $(SCRIPTS)/check_parity.py

zinnen:
	$(PYTHON) $(SCRIPTS)/check_zinnen.py

ankers:
	$(PYTHON) $(SCRIPTS)/gen_ankers.py

bouw:
	$(PYTHON) $(SCRIPTS)/bouw_cursus.py
	$(PYTHON) $(SCRIPTS)/menu.py

grammatica:
	$(PYTHON) $(SCRIPTS)/bouw_grammatica.py
	$(PYTHON) $(SCRIPTS)/menu.py

woordenlijst:
	$(PYTHON) $(SCRIPTS)/zet_woordenlijst.py

zinnen-maken:
	$(PYTHON) $(SCRIPTS)/maak_zinnen.py

cursus: ankers bouw

check-cursus: cursus
	$(PYTHON) $(SCRIPTS)/check_bronnen.py
	$(PYTHON) $(SCRIPTS)/check_register.py
	$(PYTHON) $(SCRIPTS)/check_dekking.py

links:
	$(PYTHON) $(SCRIPTS)/check_links.py

# menu en voettekst op alle pagina's uit één bron (_project/scripts/menu.py)
menu:
	$(PYTHON) $(SCRIPTS)/menu.py
