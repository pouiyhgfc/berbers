#!/usr/bin/env python3
"""
maak_zinnen.py — genereert nieuwe oefenzinnen op basis van bron/nieuw/zinpatronen.md
met uitsluitend gecontroleerde vormen uit bron/nieuw/.

Harde regels:
  1. Geen enkele Tarifit-vorm wordt verzonnen of aangepast. Alle vormen worden opgezocht
     in bron/nieuw/ (woorden.csv, naamwoorden.csv, bijvoeglijk.csv, vervoegingen.csv,
     werkwoorden.csv, zinnen.csv).
  2. Elke nieuwe zin wordt gecontroleerd: elk Tarifit-token moet voorkomen in bron/nieuw/
     of in een boekzin (enige boekregel: na losse copula `t` mag `ṯ...` als `t...`).
     Anders wordt de zin weggegooid.
  3. Dubbele zinnen (case-insensitive, whitespace genormaliseerd) worden weggegooid.
  4. Bestaande 1886 rijen uit bron/nieuw/zinnen.csv blijven ongewijzigd behouden;
     uitvoer gaat naar assets/zinnen/zinnen.csv (UTF-8, LF).

Draaien:
  python3 _project/scripts/maak_zinnen.py
  python3 _project/scripts/maak_zinnen.py --steekproef 30
"""
from __future__ import annotations

import argparse
import collections
import csv
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gemeen import BRON_NIEUW_DIR, REPO_ROOT, ZINNEN_CSV, lees_csv  # noqa: E402

ROOT = REPO_ROOT
BRON_NIEUW = BRON_NIEUW_DIR
OUT_CSV = ZINNEN_CSV

OUT_HEADER = ["tarifit", "nl", "en", "gloss", "hoofdstuk", "les", "bron", "tags"]
_TOKEN_SPLIT_RE = re.compile(r"[\s,?!.…«»„“”\"\[\]()]+")


# ---------------------------------------------------------------------------
# Data laden & woordenschat bouwen
# ---------------------------------------------------------------------------

def load_csv(name: str) -> list[dict]:
    return lees_csv(BRON_NIEUW / name)


def build_vocab(woorden, naamw, bijv, verv, werkw, boek_rows) -> set[str]:
    vocab: set[str] = set()

    def add(val: str) -> None:
        if not val or val.strip() in ("", "—", "-"):
            return
        for part in re.split(r"[\s/;~(),?!.…«»„“”\"\[\]]+", val):
            tok = part.strip("-")
            if tok:
                low = tok.lower()
                vocab.add(low)
                for sub in low.split("-"):
                    if sub:
                        vocab.add(sub)

    for r in woorden:
        for c in ("tarifit", "andere_versies", "meervoud", "vrouwelijk"):
            add(r.get(c) or "")
    for r in naamw:
        for c in ("Enkelvoud", "Meervoud", "Na voorzetsel (ev)", "Na voorzetsel (mv)"):
            add(r.get(c) or "")
    for r in bijv:
        for c in (
            "Mannelijk (ev)", "Vrouwelijk (ev)", "Mannelijk (mv)", "Vrouwelijk (mv)",
            "Na voorzetsel (m ev)", "Na voorzetsel (v ev)", "Na voorzetsel (v mv)",
        ):
            add(r.get(c) or "")
    for r in verv:
        for c in ("Basis", "ik", "jij", "hij", "zij (ev)", "wij", "jullie (m)", "jullie (v)", "zij (m)", "zij (v)"):
            add(r.get(c) or "")
    for r in werkw:
        for c in (
            "Basis", "Verleden", "Verleden na waa (niet)", "Nu / steeds",
            "Nu na waa (niet)", "Zelfstandig naamwoord", "Tweede vorm in het boek",
        ):
            add(r.get(c) or "")
    for r in boek_rows:
        add(r.get("tarifit") or "")
    return vocab


def zin_is_geldig(tarifit: str, vocab: set[str]) -> bool:
    parts = [p.strip("-") for p in _TOKEN_SPLIT_RE.split(tarifit) if p.strip("-")]
    if not parts:
        return False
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
            # Boekregel (uit bron/nieuw/zinnen.csv): na copula `t` assimileert begin-`ṯ` tot `t`
            elif prev_low == "t" and low.startswith("t") and ("ṯ" + low[1:]) in vocab:
                ok = True
        if not ok:
            return False
        prev_low = low
    return True


def koppel(vorm: str) -> str:
    """Boekregel (grammatica.md): `ḏ` + `ṯ` wordt `t t`; voor andere letters blijft het `ḏ`."""
    if vorm.startswith("ṯ"):
        return "t t" + vorm[1:]
    return "ḏ " + vorm


MEERVOUD_LICHAAM = "billen|hersenen|hersens"
HET_EXTRA = {"lichaam"}
DEEL = "op|mee|uit|binnen|aan|toe|terug|voorbij|door|langs|om|neer|af|in|weg|vast|tegen"


def poets(tar: str, nl: str, en: str) -> tuple[str, str]:
    """Herstelt vaste taalfouten in de NL/EN-vertaling van een sjabloonzin."""
    nl = re.sub(r"\been (mijn|jouw) ", r"\1 ", nl)
    en = re.sub(r"\ban? (my|your) ", r"\1 ", en)
    nl = re.sub(rf"\been (grote )?({MEERVOUD_LICHAAM})\b", r"\1\2", nl)
    en = re.sub(r"\ban? (big )?(buttocks|brains)\b", r"\1\2", en)
    nl = re.sub(rf"^dit is mijn ({MEERVOUD_LICHAAM})$", r"dit zijn mijn \1", nl)
    en = re.sub(r"^this is my (buttocks|brains)$", r"these are my \1", en)
    m = re.match(r"^(.*)een grote (\w+)$", nl)
    if m and (m[2] in HET_WOORDEN or m[2] in HET_EXTRA):
        nl = f"{m[1]}een groot {m[2]}"
    nl = nl.replace("een groot haar", "groot haar")  # massawoord
    en = re.sub(r"\ba big hair\b", "big hair", en)
    nl = re.sub(rf"^ik (\w+) ({DEEL}) elke dag$", r"ik \1 elke dag \2", nl)
    if "ḇaḇa" in re.split(r"[\s?!.]+", tar):
        nl = re.sub(r"\b(de|een) vader\b", "mijn vader", nl)
        en = re.sub(r"\b(the|a) father\b", "my father", en)
    return nl, en


# ---------------------------------------------------------------------------
# Nederlands & Engels opmaak-/vervoegingshulpen
# ---------------------------------------------------------------------------

def schoon_glos(raw: str) -> str:
    """Pak de eerste betekenis vóór ',' of ';' en strip haakjes-opmerkingen."""
    s = (raw or "").strip()
    if not s:
        return ""
    s = re.sub(r"\([^)]*\)", "", s)
    s = re.split(r"[;,]", s)[0].strip()
    s = re.sub(r"\s+", " ", s)
    return s


def strip_lidwoord_nl(s: str) -> str:
    return re.sub(r"^(de|het|een)\s+", "", s.strip(), flags=re.I)


def strip_lidwoord_en(s: str) -> str:
    return re.sub(r"^(the|a|an)\s+", "", s.strip(), flags=re.I)


def strip_to_en(s: str) -> str:
    return re.sub(r"^to\s+", "", s.strip(), flags=re.I)


def en_a_an(word: str) -> str:
    w = strip_lidwoord_en(word)
    if not w:
        return ""
    if w.lower().startswith(("a", "e", "i", "o", "u")) and not w.lower().startswith(("uni", "eu")):
        return f"an {w}"
    return f"a {w}"


# Bekende Nederlandse onzijdige ('het') naamwoorden voor 'dit' i.p.v. 'deze'
HET_WOORDEN = {
    "meisje", "huis", "brood", "kind", "boek", "raam", "glas", "dorp", "land",
    "paard", "schaap", "oog", "oor", "hoofd", "hart", "been", "gezicht", "bed",
    "bord", "mes", "geld", "water", "zout", "vlees", "haar", "bloed", "leven",
    "werk", "woord", "jaar", "uur", "deel", "stuk", "ding", "dier", "beest",
    "nest", "bos", "veld", "dak", "blad", "ei", "bot", "vuur", "licht", "weer",
    "zand", "hout", "goud", "zilver", "ijzer", "leer", "stof", "pakje", "bootje",
    "tentje", "mandje", "glaasje", "steentje", "kamertje", "raampje", "handje",
    "vogeltje", "baardje", "kooltje", "broodje", "verhaal", "sprookje", "raadsel",
    "gelach", "gepraat", "nieuws", "recht", "einde", "begin", "midden", "feest",
    "lied", "nummer", "spoor", "pad", "verleden", "huwelijk", "geheim", "probleem",
    "voorbeeld", "antwoord", "nummer", "gereedschap", "materiaal", "kledingstuk",
    "hemd", "shirt", "vest", "pak", "kussen", "laken", "kleed", "tapijt", "slot",
    "touw", "wiel", "voertuig", "schip", "vliegtuig", "ziekenhuis", "kantoor",
    "restaurant", "café", "hotel", "station", "strand", "meer", "eiland", "dal",
    "feestmaal", "ontbijt", "avondeten", "eten", "drinken", "fruit", "voedsel",
    "graan", "kaf", "meel", "zweet", "pus", "snot", "spuug", "vuil", "lawaai",
    "geluid", "gevaar", "ongeluk", "geluk", "verdriet", "verstand", "geduld",
    "respect", "fatsoen", "wisselgeld", "bezoek", "gesprek", "gebruik", "gebed",
    "vasten", "offer", "kwaad", "goede", "hartje", "voetje", "gezichtje",
    "armpje", "beentje", "oortje", "oogje", "neusje", "mondje", "buikje",
    "speltje", "zakdoekje", "handdoekje", "hondje", "katje", "kalfje", "veulen",
    "kuiken", "konijn", "zwijn", "rund", "hert", "insect", "spook", "monster",
    "volk", "leger", "rijk", "gezin", "huishouden", "ambacht", "beroep",
    "recept", "medicijn", "gif", "metaal", "plastic", "papier", "karton", "touwtje",
}

def nl_deze_dit(nl_noun: str) -> str:
    w = nl_noun.strip().lower()
    if w in HET_WOORDEN or w.endswith(("je", "tje", "pje", "kje")):
        return f"dit {nl_noun}"
    return f"deze {nl_noun}"


def nl_de_het(nl_noun: str) -> str:
    w = nl_noun.strip()
    low = w.lower()
    if w[0].isupper():
        return w
    if low in HET_WOORDEN or low.endswith(("je", "tje", "pje", "kje")):
        return f"het {w}"
    return f"de {w}"


def en_the(en_noun: str) -> str:
    w = strip_lidwoord_en(en_noun.strip())
    if not w or w[0].isupper():
        return w
    return f"the {w}"


# Ontelbare woorden / mass nouns (geen 'een' in NL/EN bij 'ik zag' / 'breng me' / 'ik heb')
ONTELBAAR_NL = {
    "water", "melk", "karnemelk", "thee", "koffie", "sap", "cola", "frisdrank",
    "wijn", "bier", "soep", "olie", "olijfolie", "honing", "boter", "kaas",
    "vlees", "vis", "brood", "rijst", "suiker", "zout", "meel", "bloem", "tarwe",
    "gerst", "mais", "couscous", "kaf", "deeg", "griesmeel", "zand", "aarde",
    "grond", "klei", "stof", "modder", "slijk", "rook", "vuur", "lucht", "regen",
    "sneeuw", "hagel", "mist", "wind", "licht", "schaduw", "warmte", "kou",
    "goud", "zilver", "ijzer", "koper", "hout", "wol", "katoen", "zijde", "doek",
    "plastic", "papier", "geld", "wisselgeld", "bloed", "pus", "etter", "snot",
    "zweet", "speeksel", "haar", "huid", "liefde", "haat", "vrede", "oorlog",
    "rust", "slaap", "honger", "dorst", "pijn", "koorts", "ziekte", "gezondheid",
    "kracht", "macht", "moed", "angst", "woede", "verdriet", "geluk", "hoop",
    "tijd", "werk", "hulp", "recht", "nieuws", "muziek", "gelach", "gepraat",
    "verstand", "geduld", "aandacht", "schoonheid", "tederheid", "zachtheid",
    "corruptie", "ontucht", "kwaad", "slechtheid", "genade", "goedheid", "zonde",
    "religie", "islam", "geloof", "gastvrijheid", "armoede", "rijkdom", "fortuin",
    "kleding", "kleren", "eten", "drinken", "voedsel", "fruit", "groente",
    "kruiden", "specerijen", "peper", "henna", "zeep", "azijn", "petroleum",
    "benzine", "gas", "elektriciteit", "internet", "jeugd", "kindertijd",
    "mensen", "kinderen", "woorden", "liederen", "liedjes", "bloemen", "planten",
    "bomen", "dieren", "jongeren", "voorouders", "broers", "zussen", "dagen",
    "misdaden", "zakken", "tanden", "ogen", "handen", "voeten", "spullen",
    "kleren", "geur", "stank", "smaak", "stem", "bevolking", "overheid",
    "gemeenschap", "slagveld", "vroeger", "verleden", "honger", "dorst",
    "buiten", "binnen", "beneden", "boven", "ochtend", "middag", "namiddag",
    "avond", "nacht", "winter", "zomer", "lente", "herfst", "barbecue",
    "chocola", "erwtensoep", "spuug", "mest", "stro", "gras", "hooi",
    "tabak", "hasj", "kif", "gif", "medicijn", "saus", "jam", "yoghurt",
    "room", "vet", "spek", "gehakt", "pasta", "graan", "zaad", "peper",
    "kaneel", "munt", "peterselie", "knoflook", "gember", "saffraan", "noot",
    "linzen", "bonen", "erwten", "kikkererwten", "amandelen", "walnoten",
    "dadels", "rozijnen", "olijven", "vijgen", "druiven", "aardbeien", "kersen",
    "bessen", "abrikozen", "perziken", "pruimen", "munt", "kruid", "onrijpe tarwe",
    "grof gemalen tarwe", "zachte tarwe", "espartogras", "eten", "avondeten",
}

def nl_obj(nl_noun: str) -> str:
    """Geeft 'een <woord>' voor enkelvoudige telbare zelfstandige naamwoorden, anders '<woord>'."""
    w = nl_noun.strip()
    low = w.lower()
    if low in ONTELBAAR_NL or low.endswith(("en", "ren", "len", "nen", "men")) and low in ONTELBAAR_NL:
        return w
    # Laat eigennamen / meervouden / woorden op 'heid'/'tie'/'schap' zonder 'een'
    if w[0].isupper() or low.endswith(("heid", "schap", "tie", "ingen", "ing", "taal")):
        return w
    if low.endswith(("s", "en")) and low not in {
        "kippen", "vliegen",
    } and low in {
        "mensen", "kinderen", "broers", "zussen", "woorden", "liederen", "liedjes",
        "bloemen", "planten", "bomen", "jongeren", "voorouders", "dagen", "misdaden",
        "zakken", "kleren", "spullen", "kruiden", "specerijen", "bonen", "erwten",
        "linzen", "olijven", "dadels", "druiven", "vijgen", "amandelen", "aardappelen",
        "wortelen", "kikkererwten", "rozijnen",
    }:
        return w
    return f"een {w}"


def en_obj(en_noun: str) -> str:
    w = strip_lidwoord_en(en_noun.strip())
    low = w.lower()
    uncount_en = {
        "water", "milk", "buttermilk", "tea", "coffee", "juice", "cola", "soda",
        "wine", "beer", "soup", "oil", "olive oil", "honey", "butter", "cheese",
        "meat", "fish", "bread", "rice", "sugar", "salt", "flour", "wheat",
        "barley", "corn", "maize", "couscous", "chaff", "dough", "sand", "earth",
        "soil", "clay", "dust", "mud", "smoke", "fire", "air", "rain", "snow",
        "hail", "fog", "wind", "light", "shadow", "shade", "heat", "cold", "gold",
        "silver", "iron", "copper", "wood", "wool", "cotton", "silk", "cloth",
        "fabric", "plastic", "paper", "money", "change", "blood", "pus", "snot",
        "sweat", "saliva", "hair", "skin", "love", "hate", "peace", "war", "rest",
        "sleep", "hunger", "thirst", "pain", "fever", "illness", "health",
        "strength", "power", "courage", "fear", "anger", "sorrow", "happiness",
        "hope", "time", "work", "help", "law", "news", "music", "laughter",
        "chatter", "talk", "mind", "patience", "attention", "beauty", "tenderness",
        "corruption", "fornication", "evil", "wickedness", "mercy", "goodness",
        "sin", "religion", "islam", "faith", "hospitality", "poverty", "wealth",
        "fortune", "clothing", "clothes", "food", "drink", "fruit", "vegetables",
        "spices", "pepper", "henna", "soap", "vinegar", "petroleum", "gas",
        "internet", "youth", "childhood", "people", "children", "words", "songs",
        "flowers", "plants", "trees", "animals", "ancestors", "brothers", "days",
        "crimes", "pockets", "smell", "taste", "voice", "morning", "afternoon",
        "evening", "night", "winter", "summer", "spring", "autumn", "chocolate",
        "mint", "parsley", "garlic", "ginger", "saffron", "grass", "hay", "straw",
        "tobacco", "poison", "sauce", "cream", "fat", "pasta", "grain", "seed",
        "lentils", "beans", "peas", "chickpeas", "almonds", "dates", "raisins",
        "olives", "figs", "grapes", "grass", "soft wheat", "esparto grass",
        "dinner", "lunch", "breakfast", "chance", "barbecue",
    }
    if not w or w[0].isupper() or low in uncount_en or low.endswith(("ness", "tion", "ment", "ing", "hood", "ity")):
        return w
    if low.endswith("s") and not low.endswith(("ss", "us", "is", "bus", "gas", "lens")):
        return w
    return en_a_an(w)


# Fix voor 31 Engelse werkwoordsglossen die in de oude lijst als -ing (gerund) stonden
EN_INF_FIX: dict[str, str] = {
    "drinks": "drink",
    "tanning": "tan",
    "mooring": "moor",
    "shivering": "shiver",
    "snoring": "snore",
    "dancing": "dance",
    "roasting": "roast",
    "tamping": "tamp",
    "walking around": "walk around",
    "steaming": "steam",
    "baking": "bake",
    "flashing": "flash",
    "stirring or mixing": "stir",
    "burning": "burn",
    "smoking": "smoke",
    "calling each other": "call each other",
    "hitting each other": "hit each other",
    "parking": "park",
    "rowing": "row",
    "cutting": "cut",
    "plowing": "plow",
    "sewing": "sew",
    "weaving": "weave",
    "painting": "paint",
    "sweeping": "sweep",
    "washing": "wash",
    "cleaning": "clean",
    "cooking": "cook",
    "drinking": "drink",
    "eating": "eat",
    "running": "run",
    "walking": "walk",
    "talking": "talk",
    "speaking": "speak",
    "singing": "sing",
    "crying": "cry",
    "laughing": "laugh",
    "sleeping": "sleep",
    "reading": "read",
    "writing": "write",
    "driving": "drive",
    "flying": "fly",
    "swimming": "swim",
    "hunting": "hunt",
    "fishing": "fish",
    "shopping": "shop",
    "fighting": "fight",
    "working": "work",
    "playing": "play",
    "standing": "stand",
    "sitting": "sit",
    "lying": "lie",
    "waiting": "wait",
    "falling": "fall",
    "jumping": "jump",
    "climbing": "climb",
    "killing": "kill",
    "stealing": "steal",
    "winning": "win",
    "losing": "lose",
    "buying": "buy",
    "selling": "sell",
    "building": "build",
    "making": "make",
    "breaking": "break",
    "opening": "open",
    "closing": "close",
    "throwing": "throw",
    "catching": "catch",
    "pushing": "push",
    "pulling": "pull",
    "holding": "hold",
    "carrying": "carry",
    "giving": "give",
    "taking": "take",
    "seeing": "see",
    "hearing": "hear",
    "smelling": "smell",
    "tasting": "taste",
    "touching": "touch",
    "feeling": "feel",
    "thinking": "think",
    "knowing": "know",
    "learning": "learn",
    "teaching": "teach",
    "praying": "pray",
    "fasting": "fast",
    "traveling": "travel",
    "visiting": "visit",
    "helping": "help",
    "saving": "save",
    "hiding": "hide",
    "looking": "look",
    "watching": "watch",
    "listening": "listen",
    "calling": "call",
    "asking": "ask",
    "answering": "answer",
    "telling": "tell",
    "saying": "say",
    "shouting": "shout",
    "screaming": "scream",
    "yelling": "yell",
    "whispering": "whisper",
    "chewing": "chew",
    "licking": "lick",
    "biting": "bite",
    "swallowing": "swallow",
    "vomiting": "vomit",
    "spitting": "spit",
    "coughing": "cough",
    "sneezing": "sneeze",
    "yawning": "yawn",
    "sweating": "sweat",
    "bleeding": "bleed",
    "breathing": "breathe",
    "kneeling": "kneel",
    "bowing": "bow",
    "bending": "bend",
    "stretching": "stretch",
    "rolling": "roll",
    "turning": "turn",
    "shaking": "shake",
    "pouring": "pour",
    "filling": "fill",
    "emptying": "empty",
    "digging": "dig",
    "planting": "plant",
    "watering": "water",
    "harvesting": "harvest",
    "grinding": "grind",
    "kneading": "knead",
    "frying": "fry",
    "boiling": "boil",
    "stirring": "stir",
    "mixing": "mix",
    "peeling": "peel",
    "chopping": "chop",
    "slicing": "slice",
    "beating": "beat",
    "kicking": "kick",
    "slapping": "slap",
    "kissing": "kiss",
    "hugging": "hug",
    "scratching": "scratch",
    "rubbing": "rub",
    "wiping": "wipe",
    "ironing": "iron",
    "folding": "fold",
    "hanging": "hang",
    "drying": "dry",
    "braiding": "braid",
    "combing": "comb",
    "shaving": "shave",
    "shearing": "shear",
    "milking": "milk",
    "spinning": "spin",
    "knitting": "knit",
    "tying": "tie",
    "untying": "untie",
    "wrapping": "wrap",
    "packing": "pack",
    "unpacking": "unpack",
    "lifting": "lift",
    "dropping": "drop",
    "picking": "pick",
    "planting": "plant",
    "reaping": "reap",
    "sowing": "sow",
    "threshing": "thresh",
    "winnowing": "winnow",
    "chasing": "chase",
    "barking": "bark",
    "buzzing": "buzz",
    "shining": "shine",
    "raining": "rain",
    "blowing": "blow",
    "freezing": "freeze",
    "melting": "melt",
    "flowing": "flow",
    "dripping": "drip",
    "leaking": "leak",
    "floating": "float",
    "sinking": "sink",
    "drowning": "drown",
    "burning": "burn",
    "glowing": "glow",
    "creeping": "creep",
    "crawling": "crawl",
    "skipping": "skip",
    "dancing": "dance",
}


def nl_zonder_hoofdletter(s: str) -> str:
    if not s:
        return s
    keep = {
        "God", "Allah", "Rif", "Nador", "Melilla", "Marokko", "Nederland", "Spanje",
        "Duitsland", "Frankrijk", "Algerije", "Europa", "Afrika", "Berber", "Berbers",
        "Tarifit", "Arabier", "Arabisch", "Arabische", "Spaans", "Spaanse", "Spanjaard",
        "Duits", "Duitse", "Frans", "Franse", "Nederlands", "Nederlandse", "Islam",
        "Koran", "Ramadan", "Oordeelsdag", "Iqeřɛiyen", "Nunja", "Zeghanghane", "YouTube",
        "Apache", "Kalasjnikov",
    }
    first = re.split(r"[\s-]", s)[0]
    if first in keep:
        return s
    return s[0].lower() + s[1:]


# Compacte tabel van Nederlandse onregelmatige werkwoorden: inf -> (pres_1sg, voltooid_deelwoord, hulpww)
STERKE_WW: dict[str, tuple[str, str, str]] = {
    "eten": ("eet", "gegeten", "heb"),
    "drinken": ("drink", "gedronken", "heb"),
    "slapen": ("slaap", "geslapen", "heb"),
    "lopen": ("loop", "gelopen", "heb"),
    "gaan": ("ga", "gegaan", "ben"),
    "komen": ("kom", "gekomen", "ben"),
    "blijven": ("blijf", "gebleven", "ben"),
    "zijn": ("ben", "geweest", "ben"),
    "worden": ("word", "geworden", "ben"),
    "hebben": ("heb", "gehad", "heb"),
    "geven": ("geef", "gegeven", "heb"),
    "nemen": ("neem", "genomen", "heb"),
    "zien": ("zie", "gezien", "heb"),
    "kijken": ("kijk", "gekeken", "heb"),
    "lezen": ("lees", "gelezen", "heb"),
    "schrijven": ("schrijf", "geschreven", "heb"),
    "spreken": ("spreek", "gesproken", "heb"),
    "zeggen": ("zeg", "gezegd", "heb"),
    "vragen": ("vraag", "gevraagd", "heb"),
    "kopen": ("koop", "gekocht", "heb"),
    "verkopen": ("verkoop", "verkocht", "heb"),
    "vinden": ("vind", "gevonden", "heb"),
    "zoeken": ("zoek", "gezocht", "heb"),
    "brengen": ("breng", "gebracht", "heb"),
    "weten": ("weet", "geweten", "heb"),
    "denken": ("denk", "gedacht", "heb"),
    "doen": ("doe", "gedaan", "heb"),
    "staan": ("sta", "gestaan", "heb"),
    "zitten": ("zit", "gezeten", "heb"),
    "liggen": ("lig", "gelegen", "heb"),
    "vallen": ("val", "gevallen", "ben"),
    "rijden": ("rijd", "gereden", "heb"),
    "lachen": ("lach", "gelachen", "heb"),
    "beginnen": ("begin", "begonnen", "ben"),
    "vergeten": ("vergeet", "vergeten", "ben"),
    "verliezen": ("verlies", "verloren", "heb"),
    "sluiten": ("sluit", "gesloten", "heb"),
    "breken": ("breek", "gebroken", "heb"),
    "snijden": ("snijd", "gesneden", "heb"),
    "steken": ("steek", "gestoken", "heb"),
    "trekken": ("trek", "getrokken", "heb"),
    "dragen": ("draag", "gedragen", "heb"),
    "wassen": ("was", "gewassen", "heb"),
    "helpen": ("help", "geholpen", "heb"),
    "roepen": ("roep", "geroepen", "heb"),
    "zingen": ("zing", "gezongen", "heb"),
    "vechten": ("vecht", "gevochten", "heb"),
    "slaan": ("sla", "geslagen", "heb"),
    "stelen": ("steel", "gestolen", "heb"),
    "vangen": ("vang", "gevangen", "heb"),
    "binden": ("bind", "gebonden", "heb"),
    "vliegen": ("vlieg", "gevlogen", "heb"),
    "zwemmen": ("zwem", "gezwommen", "heb"),
    "klimmen": ("klim", "geklommen", "heb"),
    "springen": ("spring", "gesprongen", "heb"),
    "stijgen": ("stijg", "gestegen", "ben"),
    "zinken": ("zink", "gezonken", "ben"),
    "sterven": ("sterf", "gestorven", "ben"),
    "vluchten": ("vlucht", "gevlucht", "ben"),
    "groeien": ("groei", "gegroeid", "ben"),
    "smelten": ("smelt", "gesmolten", "ben"),
    "hangen": ("hang", "gehangen", "heb"),
    "houden": ("houd", "gehouden", "heb"),
    "laten": ("laat", "gelaten", "heb"),
    "kiezen": ("kies", "gekozen", "heb"),
    "bieden": ("bied", "geboden", "heb"),
    "schieten": ("schiet", "geschoten", "heb"),
    "gieten": ("giet", "gegoten", "heb"),
    "wegen": ("weeg", "gewogen", "heb"),
    "buigen": ("buig", "gebogen", "heb"),
    "kruipen": ("kruip", "gekropen", "heb"),
    "ruiken": ("ruik", "geroken", "heb"),
    "fluiten": ("fluit", "gefloten", "heb"),
    "spugen": ("spuug", "gespuugd", "heb"),
    "scheren": ("scheer", "geschoren", "heb"),
    "zweren": ("zweer", "gezworen", "heb"),
    "bakken": ("bak", "gebakken", "heb"),
    "malen": ("maal", "gemalen", "heb"),
    "spinnen": ("spin", "gesponnen", "heb"),
    "bidden": ("bid", "gebeden", "heb"),
    "meten": ("meet", "gemeten", "heb"),
    "treden": ("treed", "getreden", "heb"),
    "duiken": ("duik", "gedoken", "heb"),
    "glijden": ("glijd", "gegleden", "ben"),
    "lijden": ("lijd", "geleden", "heb"),
    "prijzen": ("prijs", "geprezen", "heb"),
    "wijzen": ("wijs", "gewezen", "heb"),
    "drijven": ("drijf", "gedreven", "heb"),
    "wrijven": ("wrijf", "gewreven", "heb"),
    "bergen": ("berg", "geborgen", "heb"),
    "dwingen": ("dwing", "gedwongen", "heb"),
    "dringen": ("dring", "gedrongen", "heb"),
    "krijgen": ("krijg", "gekregen", "heb"),
    "zwijgen": ("zwijg", "gezwegen", "heb"),
    "strijken": ("strijk", "gestreken", "heb"),
    "verdwijnen": ("verdwijn", "verdwenen", "ben"),
    "verschijnen": ("verschijn", "verschenen", "ben"),
    "bevelen": ("beveel", "bevolen", "heb"),
    "genezen": ("genees", "genezen", "ben"),
    "stelen": ("steel", "gestolen", "heb"),
    "zenden": ("zend", "gezonden", "heb"),
    "vriezen": ("vries", "gevroren", "heb"),
    "bevriezen": ("bevries", "bevroren", "ben"),
    "verdrinken": ("verdrink", "verdronken", "ben"),
    "schenden": ("schend", "geschonden", "heb"),
    "blazen": ("blaas", "geblazen", "heb"),
    "raden": ("raad", "geraden", "heb"),
    "graven": ("graaf", "gegraven", "heb"),
    "dragen": ("draag", "gedragen", "heb"),
    "varen": ("vaar", "gevaren", "heb"),
    "slaan": ("sla", "geslagen", "heb"),
    "sturen": ("stuur", "gestuurd", "heb"),
    "horen": ("hoor", "gehoord", "heb"),
    "leren": ("leer", "geleerd", "heb"),
    "maken": ("maak", "gemaakt", "heb"),
    "spelen": ("speel", "gespeeld", "heb"),
    "wonen": ("woon", "gewoond", "heb"),
    "koken": ("kook", "gekookt", "heb"),
    "praten": ("praat", "gepraat", "heb"),
    "werken": ("werk", "gewerkt", "heb"),
    "kennen": ("ken", "gekend", "heb"),
    "noemen": ("noem", "genoemd", "heb"),
    "tellen": ("tel", "geteld", "heb"),
    "zetten": ("zet", "gezet", "heb"),
    "leggen": ("leg", "gelegd", "heb"),
    "rennen": ("ren", "gerend", "heb"),
    "huilen": ("huil", "gehuild", "heb"),
    "dromen": ("droom", "gedroomd", "heb"),
    "wonen": ("woon", "gewoond", "heb"),
    "begrijpen": ("begrijp", "begrepen", "heb"),
    "antwoorden": ("antwoord", "geantwoord", "heb"),
    "vertellen": ("vertel", "verteld", "heb"),
    "vergeten": ("vergeet", "vergeten", "ben"),
    "vertrekken": ("vertrek", "vertrokken", "ben"),
    "aankomen": ("kom aan", "aangekomen", "ben"),
    "binnengaan": ("ga binnen", "binnengegaan", "ben"),
    "uitgaan": ("ga uit", "uitgegaan", "ben"),
    "opstaan": ("sta op", "opgestaan", "ben"),
    "uitstappen": ("stap uit", "uitgestapt", "ben"),
    "instappen": ("stap in", "ingestapt", "ben"),
    "opstappen": ("stap op", "opgestapt", "ben"),
    "terugkeren": ("keer terug", "teruggekeerd", "ben"),
    "teruggeven": ("geef terug", "teruggegeven", "heb"),
    "meenemen": ("neem mee", "meegenomen", "heb"),
    "weghalen": ("haal weg", "weggehaald", "heb"),
    "langsgaan": ("ga langs", "langsgegaan", "ben"),
    "omdraaien": ("draai om", "omgedraaid", "heb"),
    "doorgaan": ("ga door", "doorgegaan", "ben"),
    "voorgaan": ("ga voor", "voorgegaan", "ben"),
    "voorbijgaan": ("ga voorbij", "voorbijgegaan", "ben"),
    "afmaken": ("maak af", "afgemaakt", "heb"),
    "neerzetten": ("zet neer", "neergezet", "heb"),
    "inpakken": ("pak in", "ingepakt", "heb"),
    "uitpakken": ("pak uit", "uitgepakt", "heb"),
    "inwikkelen": ("wikkel in", "ingewikkeld", "heb"),
    "opwarmen": ("warm op", "opgewarmd", "heb"),
    "aansteken": ("steek aan", "aangestoken", "heb"),
    "uitdoen": ("doe uit", "uitgedaan", "heb"),
    "aandoen": ("doe aan", "aangedaan", "heb"),
    "opvoeden": ("voed op", "opgevoed", "heb"),
    "optillen": ("til op", "opgetild", "heb"),
    "schoonmaken": ("maak schoon", "schoongemaakt", "heb"),
    "opnemen": ("neem op", "opgenomen", "heb"),
    "uitleggen": ("leg uit", "uitgelegd", "heb"),
    "afvegen": ("veeg af", "afgeveegd", "heb"),
    "tegenkomen": ("kom tegen", "tegengekomen", "ben"),
    "binnenlaten": ("laat binnen", "binnengelaten", "heb"),
    "uitlaten": ("laat uit", "uitgelaten", "heb"),
    "achterlaten": ("laat achter", "achtergelaten", "heb"),
    "vastbinden": ("bind vast", "vastgebonden", "heb"),
    "voltooien": ("voltooi", "voltooid", "heb"),
    "verwijderen": ("verwijder", "verwijderd", "heb"),
    "bezoeken": ("bezoek", "bezocht", "heb"),
    "verzamelen": ("verzamel", "verzameld", "heb"),
    "veranderen": ("verander", "veranderd", "heb"),
    "verbergen": ("verberg", "verborgen", "heb"),
    "beschermen": ("bescherm", "beschermd", "heb"),
    "betalen": ("betaal", "betaald", "heb"),
    "bereiken": ("bereik", "bereikt", "heb"),
    "bewegen": ("beweeg", "bewogen", "heb"),
    "bewaken": ("bewaak", "bewaakt", "heb"),
    "genezen": ("genees", "genezen", "ben"),
    "geloven": ("geloof", "geloofd", "heb"),
    "gebeuren": ("gebeur", "gebeurd", "ben"),
    "ontmoeten": ("ontmoet", "ontmoet", "heb"),
    "ontbijten": ("ontbijt", "ontbeten", "heb"),
    "overnachten": ("overnacht", "overnacht", "heb"),
    "herinneren": ("herinner", "herinnerd", "heb"),
    "herkennen": ("herken", "herkend", "heb"),
    "vergeven": ("vergeef", "vergeven", "heb"),
    "verhuizen": ("verhuis", "verhuisd", "ben"),
    "vertrouwen": ("vertrouw", "vertrouwd", "heb"),
    "verdwalen": ("verdwaal", "verdwaald", "ben"),
    "verbranden": ("verbrand", "verbrand", "heb"),
    "verzoenen": ("verzoen", "verzoend", "heb"),
    "verminderen": ("verminder", "verminderd", "heb"),
    "verspillen": ("verspil", "verspild", "heb"),
    "verstoppen": ("verstop", "verstopt", "heb"),
    "verpesten": ("verpest", "verpest", "heb"),
    "verlaten": ("verlaat", "verlaten", "heb"),
    "verwonden": ("verwond", "verwond", "heb"),
    "toestaan": ("sta toe", "toegestaan", "heb"),
    "toenemen": ("neem toe", "toegenomen", "ben"),
    "stollen": ("stol", "gestold", "ben"),
    "kneden": ("kneed", "gekneed", "heb"),
    "gisten": ("gist", "gegist", "heb"),
    "trouwen": ("trouw", "getrouwd", "ben"),
    "slachten": ("slacht", "geslacht", "heb"),
    "feesten": ("feest", "gefeest", "heb"),
    "wachten": ("wacht", "gewacht", "heb"),
    "rusten": ("rust", "gerust", "heb"),
    "hoesten": ("hoest", "gehoest", "heb"),
    "proesten": ("proest", "geproest", "heb"),
    "zweten": ("zweet", "gezweet", "heb"),
    "stikken": ("stik", "gestikt", "ben"),
    "dansen": ("dans", "gedanst", "heb"),
    "zorgen": ("zorg", "gezorgd", "heb"),
    "stoppen": ("stop", "gestopt", "ben"),
    "reizen": ("reis", "gereisd", "heb"),
    "kosten": ("kost", "gekost", "heb"),
    "morsen": ("mors", "gemorst", "heb"),
    "groeten": ("groet", "gegroet", "heb"),
    "storen": ("stoor", "gestoord", "heb"),
    "zaaien": ("zaai", "gezaaid", "heb"),
    "oogsten": ("oogst", "geoogst", "heb"),
    "maaien": ("maai", "gemaaid", "heb"),
    "ploegen": ("ploeg", "geploegd", "heb"),
    "vlechten": ("vlecht", "gevlochten", "heb"),
    "blaffen": ("blaf", "geblaft", "heb"),
    "schreeuwen": ("schreeuw", "geschreeuwd", "heb"),
    "huwen": ("huw", "gehuwd", "ben"),
    "buren": ("buur", "gebuurd", "heb"),
    "wandelen": ("wandel", "gewandeld", "heb"),
    "rekenen": ("reken", "gerekend", "heb"),
    "tekenen": ("teken", "getekend", "heb"),
    "fotograferen": ("fotografeer", "gefotografeerd", "heb"),
    "studeren": ("studeer", "gestudeerd", "heb"),
    "proberen": ("probeer", "geprobeerd", "heb"),
    "passeren": ("passeer", "gepasseerd", "ben"),
    "excuseren": ("excuseer", "geëxcuseerd", "heb"),
    "roosteren": ("rooster", "geroosterd", "heb"),
    "onderhandelen": ("onderhandel", "onderhandeld", "heb"),
    "vergezellen": ("vergezel", "vergezeld", "heb"),
    "samenbrengen": ("breng samen", "samengebracht", "heb"),
    "opgroeien": ("groei op", "opgegroeid", "ben"),
    "terugvinden": ("vind terug", "teruggevonden", "heb"),
    "uitnodigen": ("nodig uit", "uitgenodigd", "heb"),
    "opstijgen": ("stijg op", "opgestegen", "ben"),
    "neerdalen": ("daal neer", "neergedaald", "ben"),
    "openmaken": ("maak open", "opengemaakt", "heb"),
    "dichtdoen": ("doe dicht", "dichtgedaan", "heb"),
    "overbrengen": ("breng over", "overgebracht", "heb"),
    "overhandigen": ("overhandig", "overhandigd", "heb"),
    "overslaan": ("sla over", "overgeslagen", "heb"),
    "vastzetten": ("zet vast", "vastgezet", "heb"),
    "vastzitten": ("zit vast", "vastgezeten", "heb"),
    "stappen": ("stap", "gestapt", "heb"),
    "trappen": ("trap", "getrapt", "heb"),
    "strikken": ("strik", "gestrikt", "heb"),
    "kloppen": ("klop", "geklopt", "heb"),
    "snurken": ("snurk", "gesnurkt", "heb"),
    "gapen": ("gaap", "gegaapt", "heb"),
    "niezen": ("nies", "geniesd", "heb"),
    "knippen": ("knip", "geknipt", "heb"),
    "naaien": ("naai", "genaaid", "heb"),
    "verven": ("verf", "geverfd", "heb"),
    "vegen": ("veeg", "geveegd", "heb"),
    "wannen": ("wan", "gewand", "heb"),
    "dorsen": ("dors", "gedorst", "heb"),
    "voeden": ("voed", "gevoed", "heb"),
    "delen": ("deel", "gedeeld", "heb"),
    "ruilen": ("ruil", "geruild", "heb"),
    "bouwen": ("bouw", "gebouwd", "heb"),
    "leiden": ("leid", "geleid", "heb"),
    "heersen": ("heers", "geheerst", "heb"),
    "regelen": ("regel", "geregeld", "heb"),
    "volgen": ("volg", "gevolgd", "heb"),
    "vouwen": ("vouw", "gevouwen", "heb"),
    "stampen": ("stamp", "gestampt", "heb"),
    "splijten": ("splijt", "gespleten", "heb"),
    "redden": ("red", "gered", "heb"),
    "rollen": ("rol", "gerold", "heb"),
    "scheuren": ("scheur", "gescheurd", "heb"),
    "beperken": ("beperk", "beperkt", "heb"),
    "smeken": ("smeek", "gesmeekt", "heb"),
    "weerhouden": ("weerhoud", "weerhouden", "heb"),
    "oplossen": ("los op", "opgelost", "heb"),
    "bederven": ("bederf", "bedorven", "heb"),
    "kalmeren": ("kalmeer", "gekalmeerd", "heb"),
    "gluren": ("gluur", "gegluurd", "heb"),
    "doven": ("doof", "gedoofd", "heb"),
    "persen": ("pers", "geperst", "heb"),
    "draaien": ("draai", "gedraaid", "heb"),
    "druppelen": ("druppel", "gedruppeld", "heb"),
    "kaarden": ("kaard", "gekaard", "heb"),
    "drogen": ("droog", "gedroogd", "heb"),
    "bezoeken": ("bezoek", "bezocht", "heb"),
    "repareren": ("repareer", "gerepareerd", "heb"),
    "strafen": ("straf", "gestraft", "heb"),
    "straffen": ("straf", "gestraft", "heb"),
    "verwijten": ("verwijt", "verweten", "heb"),
    "bidden": ("bid", "gebeden", "heb"),
    "vasten": ("vast", "gevast", "heb"),
    "pissen": ("pis", "gepist", "heb"),
    "poepen": ("poep", "gepoept", "heb"),
    "braken": ("braak", "gebraakt", "heb"),
    "slikken": ("slik", "geslikt", "heb"),
    "kauwen": ("kauw", "gekauwd", "heb"),
    "likken": ("lik", "gelikt", "heb"),
    "zuigen": ("zuig", "gezogen", "heb"),
    "bloeien": ("bloei", "gebloeid", "heb"),
    "schijnen": ("schijn", "geschenen", "heb"),
    "waaien": ("waai", "gewaaid", "heb"),
    "regenen": ("regen", "geregend", "heb"),
    "trouwen": ("trouw", "getrouwd", "ben"),
    "scheiden": ("scheid", "gescheiden", "ben"),
    "tellen": ("tel", "geteld", "heb"),
    "sparen": ("spaar", "gespaard", "heb"),
    "lenen": ("leen", "geleend", "heb"),
    "huren": ("huur", "gehuurd", "heb"),
    "zegenen": ("zegen", " gezegend".strip(), "heb"),
    "danken": ("dank", "gedankt", "heb"),
    "groeien": ("groei", "gegroeid", "ben"),
    "missen": ("mis", "gemist", "heb"),
    "haten": ("haat", "gehaat", "heb"),
    "kussen": ("kus", "gekust", "heb"),
    "troosten": ("troost", "getroost", "heb"),
    "steunen": ("steun", "gesteund", "heb"),
    "bouwen": ("bouw", "gebouwd", "heb"),
    "slopen": ("sloop", "gesloopt", "heb"),
    "grillen": ("gril", "gegrild", "heb"),
    "braden": ("braad", "gebraden", "heb"),
    "roeren": ("roer", "geroerd", "heb"),
    "schillen": ("schil", "geschil", "heb"),
    "raspen": ("rasp", "geraspt", "heb"),
    "plukken": ("pluk", "geplukt", "heb"),
    "snoeien": ("snoei", "gesnoeid", "heb"),
    "gieten": ("giet", "gegoten", "heb"),
    "spuiten": ("spuit", "gespoten", "heb"),
    "boren": ("boor", "geboord", "heb"),
    "zagen": ("zaag", "gezaagd", "heb"),
    "hameren": ("hamer", "gehamerd", "heb"),
    "lijmen": ("lijm", "gelijmd", "heb"),
    "schuren": ("schuur", "geschuurd", "heb"),
    "smeren": ("smeer", "gesmeerd", "heb"),
    "plakken": ("plak", "geplakt", "heb"),
    "vullen": ("vul", "gevuld", "heb"),
    "legen": ("leeg", "geleegd", "heb"),
    "wegen": ("weeg", "gewogen", "heb"),
    "meten": ("meet", "gemeten", "heb"),
    "passen": ("pas", "gepast", "heb"),
    "hopen": ("hoop", "gehoopt", "heb"),
    "wensen": ("wens", "gewensd", "heb"),
    "durven": ("durf", "gedurfd", "heb"),
    "willen": ("wil", "gewild", "heb"),
    "moeten": ("moet", "gemoeten", "heb"),
    "kunnen": ("kan", "gekund", "heb"),
    "mogen": ("mag", "gemogen", "heb"),
    "leven": ("leef", "geleefd", "heb"),
    "ademen": ("adem", "geademd", "heb"),
    "rusten": ("rust", "gerust", "heb"),
    "waken": ("waak", "gewaakt", "heb"),
    "voelen": ("voel", "gevoeld", "heb"),
    "schrikken": ("schrik", "geschrokken", "ben"),
    "blozen": ("bloos", "gebloosd", "heb"),
    "trillen": ("tril", "getrild", "heb"),
    "beven": ("beef", "gebeefd", "heb"),
    "knikken": ("knik", "geknikt", "heb"),
    "zwaaien": ("zwaai", "gezwaaid", "heb"),
    "wijzen": ("wijs", "gewezen", "heb"),
    "duwen": ("duw", "geduwd", "heb"),
    "gooi": ("gooi", "gegooid", "heb"),
    "gooien": ("gooi", "gegooid", "heb"),
    "smijten": ("smijt", "gesmeten", "heb"),
    "scheppen": ("schep", "geschept", "heb"),
    "schenken": ("schenk", "geschonken", "heb"),
    "krabben": ("krab", "gekrabd", "heb"),
    "aaien": ("aai", "geaaid", "heb"),
    "schoonmaken": ("maak schoon", "schoongemaakt", "heb"),
    "opruimen": ("ruim op", "opgeruimd", "heb"),
    "uitrusten": ("rust uit", "uitgerust", "heb"),
    "aankleden": ("kleed aan", "aangekleed", "heb"),
    "uitkleden": ("kleed uit", "uitgekleed", "heb"),
    "opzoeken": ("zoek op", "opgezocht", "heb"),
    "opschrijven": ("schrijf op", "opgeschreven", "heb"),
    "afspreken": ("spreek af", "afgesproken", "heb"),
    "toevoegen": ("voeg toe", "toegevoegd", "heb"),
    "samenvoegen": ("voeg samen", "samengevoegd", "heb"),
    "omkeren": ("keer om", "omgekeerd", "heb"),
    "terugkomen": ("kom terug", "teruggekomen", "ben"),
    "omhooggaan": ("ga omhoog", "omhooggegaan", "ben"),
    "omlaaggaaan": ("ga omlaag", "omlaaggegaan", "ben"),
    "verdwijnen": ("verdwijn", "verdwenen", "ben"),
    "verschijnen": ("verschijn", "verschenen", "ben"),
    "overlijden": ("overlijd", "overleden", "ben"),
    "bevallen": ("beval", "bevallen", "ben"),
    "baren": ("baar", "gebaard", "heb"),
    "verraden": ("verraad", "verraden", "heb"),
    "bedriegen": ("bedrieg", "bedrogen", "heb"),
    "lieg": ("lieg", "gelogen", "heb"),
    "liegen": ("lieg", "gelogen", "heb"),
    "vluchten": ("vlucht", "gevlucht", "ben"),
    "verhuizen": ("verhuis", "verhuisd", "ben"),
    "bezoeken": ("bezoek", "bezocht", "heb"),
    "proeven": ("proef", "geproefd", "heb"),
    "horen": ("hoor", "gehoord", "heb"),
    "voelen": ("voel", "gevoeld", "heb"),
    "dichten": ("dicht", "gedicht", "heb"),
    "storten": ("stort", "gestort", "heb"),
    "wachten": ("wacht", "gewacht", "heb"),
    "zoeken": ("zoek", "gezocht", "heb"),
    "verbergen": ("verberg", "verborgen", "heb"),
    "beschadigen": ("beschadig", "beschadigd", "heb"),
    "rekenen": ("reken", "gerekend", "heb"),
    "trouwen": ("trouw", "getrouwd", "ben"),
    "winnen": ("win", "gewonnen", "heb"),
    "verliezen": ("verlies", "verloren", "heb"),
    "verslaan": ("versla", "verslagen", "heb"),
    "botsen": ("bots", "gebotst", "ben"),
    "verzoenen": ("verzoen", "verzoend", "heb"),
    "knoeien": ("knoei", "geknoeid", "heb"),
    "schillen": ("schil", "geschild", "heb"),
}

# Handmatige lijst van schone telbare naamwoorden voor "{getal} n {mv_vb}"
# Sleutel = NL-glos (lowercase, geschoond), waarde = (nl_meervoud, en_plural)
# Elke Tarifit-vorm komt 100% uit naamwoorden.csv kolom `Na voorzetsel (mv)`.
TELBARE_MEERVOUDEN: dict[str, tuple[str, str]] = {
    "man": ("mannen", "men"),
    "vrouw": ("vrouwen", "women"),
    "jongen": ("jongens", "boys"),
    "meisje": ("meisjes", "girls"),
    "kind": ("kinderen", "children"),
    "broer": ("broers", "brothers"),
    "zus": ("zussen", "sisters"),
    "dochter": ("dochters", "daughters"),
    "mens": ("mensen", "people"),
    "huis": ("huizen", "houses"),
    "deur": ("deuren", "doors"),
    "weg": ("wegen", "roads"),
    "pad": ("paden", "paths"),
    "land": ("landen", "countries"),
    "stad": ("steden", "cities"),
    "dorp": ("dorpen", "villages"),
    "winkel": ("winkels", "shops"),
    "moskee": ("moskeeën", "mosques"),
    "dokter": ("dokters", "doctors"),
    "boerin": ("boerinnen", "female farmers"),
    "bruid": ("bruiden", "brides"),
    "hond": ("honden", "dogs"),
    "vogel": ("vogels", "birds"),
    "koe": ("koeien", "cows"),
    "geit": ("geiten", "goats"),
    "ezel": ("ezels", "donkeys"),
    "kip": ("kippen", "chickens"),
    "schaap": ("schapen", "sheep"),
    "paard": ("paarden", "horses"),
    "leeuw": ("leeuwen", "lions"),
    "slang": ("slangen", "snakes"),
    "vlieg": ("vliegen", "flies"),
    "mier": ("mieren", "ants"),
    "kikker": ("kikkers", "frogs"),
    "worm": ("wormen", "worms"),
    "schorpioen": ("schorpioenen", "scorpions"),
    "jakhals": ("jakhalzen", "jackals"),
    "ram": ("rammen", "rams"),
    "egel": ("egels", "hedgehogs"),
    "hyena": ("hyena's", "hyenas"),
    "ei": ("eieren", "eggs"),
    "boom": ("bomen", "trees"),
    "ster": ("sterren", "stars"),
    "steen": ("stenen", "stones"),
    "blad": ("bladeren", "leaves"),
    "veld": ("velden", "fields"),
    "dak": ("daken", "roofs"),
    "hoek": ("hoeken", "corners"),
    "mand": ("manden", "baskets"),
    "lepel": ("lepels", "spoons"),
    "ring": ("ringen", "rings"),
    "schoen": ("schoenen", "shoes"),
    "zak": ("zakken", "bags"),
    "naald": ("naalden", "needles"),
    "tand": ("tanden", "teeth"),
    "oog": ("ogen", "eyes"),
    "hand": ("handen", "hands"),
    "hart": ("harten", "hearts"),
    "gezicht": ("gezichten", "faces"),
    "bot": ("botten", "bones"),
    "tong": ("tongen", "tongues"),
    "nek": ("nekken", "necks"),
    "huid": ("huiden", "skins"),
    "buik": ("buiken", "bellies"),
    "lever": ("levers", "livers"),
    "baard": ("baarden", "beards"),
    "wenkbrauw": ("wenkbrauwen", "eyebrows"),
    "pink": ("pinken", "pinkies"),
    "voorhoofd": ("voorhoofden", "foreheads"),
    "naam": ("namen", "names"),
    "woord": ("woorden", "words"),
    "verhaal": ("verhalen", "stories"),
    "keer": ("keren", "times"),
    "dag": ("dagen", "days"),
    "parel": ("parels", "pearls"),
    "grot": ("grotten", "caves"),
    "waterput": ("waterputten", "wells"),
    "waterbron": ("waterbronnen", "water springs"),
    "bootje": ("bootjes", "small boats"),
    "tentje": ("tentjes", "small tents"),
    "mandje": ("mandjes", "small baskets"),
    "djellaba": ("djellaba's", "djellabas"),
    "vijgenboom": ("vijgenbomen", "fig trees"),
    "slagersmes": ("slagersmessen", "butcher knives"),
    "hoofddoek": ("hoofddoeken", "headscarves"),
    "schaal": ("schalen", "bowls"),
    "vleugel": ("vleugels", "wings"),
    "hoorn": ("hoorns", "horns"),
    "staart": ("staarten", "tails"),
    "wimper": ("wimpers", "eyelashes"),
    "kleinzoon": ("kleinzonen", "grandsons"),
    "stiefzoon": ("stiefzonen", "stepsons"),
    "stiefdochter": ("stiefdochters", "stepdaughters"),
    "moslim": ("moslims", "Muslims"),
    "schoonvader": ("schoonvaders", "fathers-in-law"),
    "reus": ("reuzen", "giants"),
    "bruiloft": ("bruiloften", "weddings"),
}

# Dranken binnen thema 'eten & drinken'
DRANK_WOORDEN = {
    "water", "melk", "karnemelk", "thee", "koffie", "sap", "cola", "frisdrank",
    "drankje", "wijn", "bier", "gefermenteerde drank",
}

# Niet-eetbare woorden binnen thema 'eten & drinken' (overslaan bij 'xseɣ aḏ cceɣ ...')
NIET_ETEN = {
    "ontbijt", "lunch", "diner", "avondeten", "eten", "maaltijd", "restaurant",
    "café", "honger", "dorst", "vork", "mes", "lepel", "bord", "glas", "pan",
    "koekenpan", "kleine koekenpan", "kookpan", "couscouspan", "kruiden", "zout",
    "olie", "olijfolie", "azijn", "bovenste deel van de couscouspan",
    "halve dirham", "keuken", "oven", "theepot", "kom", "schaal",
    "grote houten couscousschaal",
}

# Thema-groepen voor naamwoord-patronen
DINGEN_THEMAS = {
    "kleding & sieraad",
    "gereedschap & materiaal",
    "huis & huishouden",
    "handel & geld",
    "muziek & kunst",
    "taal & school & communicatie",
    "vervoer & reizen",
}

MENSEN_THEMAS = {
    "familie & mensen",
    "werk & beroep & ambacht",
    "samenleving & volken",
}

ZICHTBAAR_THEMAS = {
    "dieren",
    "natuur & weer",
    "landbouw & veeteelt & visserij",
    "overig",
}


def nl_ww_vormen(nl_raw: str) -> tuple[str, str, str, str] | None:
    """Geeft (inf, pres_1sg, aux, vd) voor eenvoudige enkelvoudige NL-werkwoorden."""
    s = schoon_glos(nl_raw).lower()
    if not s or " " in s:
        return None
    if s in STERKE_WW:
        p1, vd, aux = STERKE_WW[s]
        return (s, p1, aux, vd)
    return None


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--steekproef", type=int, default=30, help="Aantal willekeurige nieuwe zinnen om te tonen")
    args = parser.parse_args()

    bestaand = load_csv("zinnen.csv")
    woorden = load_csv("woorden.csv")
    woorden_by_id = {r["id"]: r for r in woorden}
    en_map = {r["key"]: r["en"].strip() for r in load_csv("woorden-en.csv")}
    naamw = load_csv("naamwoorden.csv")
    bijv = load_csv("bijvoeglijk.csv")
    verv = load_csv("vervoegingen.csv")
    werkw = load_csv("werkwoorden.csv")

    boek_rows = [r for r in bestaand if r.get("bron") != "gemaakt (patroon)"]
    vocab = build_vocab(woorden, naamw, bijv, verv, werkw, boek_rows)

    # Indexen voor snelle lookup
    nw_idx: dict[str, dict] = {}
    for r in naamw:
        for p in re.split(r"\s*[~/]\s*", r["Enkelvoud"]):
            if p.strip():
                nw_idx.setdefault(p.strip().lower(), r)

    verv_idx: dict[str, dict[str, dict]] = {}
    for r in verv:
        verv_idx.setdefault(r["Basis"].strip().lower(), {})[r["Tijd"].strip()] = r

    bijv_idx: dict[str, dict] = {}
    for r in bijv:
        for p in re.split(r"\s*[~/]\s*", r["Mannelijk (ev)"]):
            if p.strip():
                bijv_idx.setdefault(p.strip().lower(), r)

    # Anker-naamwoorden uit woorden.csv (NOOIT hardcoded Tarifit)
    def w(wid: str) -> tuple[str, str, str]:
        r = woorden_by_id[wid]
        nl = nl_zonder_hoofdletter(schoon_glos(r["nl"]))
        en = strip_lidwoord_en(schoon_glos(en_map.get(wid, "")))
        return r["tarifit"].strip(), nl, en

    m_man = w("w0031")       # man
    m_jongen = w("w0120")    # jongen
    m_brood = w("w0111")     # brood
    m_weg = w("w0047")       # weg
    v_vrouw = w("w1523")     # vrouw
    v_meisje = w("w1490")    # meisje
    v_huis = w("w1462")      # huis
    v_auto = w("w1765")      # auto

    # Getallen 2..9 uit woorden.csv op id (NOOIT hardcoded Tarifit)
    getal_ids = [
        ("w1705", "twee", "two"),
        ("w1714", "drie", "three"),
        ("w0008", "vier", "four"),
        ("w1872", "vijf", "five"),
        ("w1323", "zes", "six"),
        ("w1305", "zeven", "seven"),
        ("w1703", "acht", "eight"),
        ("w1626", "negen", "nine"),
    ]
    getallen = [(woorden_by_id[gid]["tarifit"].strip(), nl, en, gid) for gid, nl, en in getal_ids]

    # Output-rijen en duplicate-tracking
    out_rows: list[dict] = list(bestaand)
    gezien: set[str] = set()
    zin_count_by_wid: collections.Counter[str] = collections.Counter()
    for r in bestaand:
        gezien.add(" ".join(r["tarifit"].strip().lower().split()))
        for t in (r.get("tags") or "").split(";"):
            t = t.strip()
            if t.startswith("woord:"):
                zin_count_by_wid[t.split(":", 1)[1]] += 1

    nieuwe: list[dict] = []
    verworpen_token = 0
    verworpen_dup = 0

    def try_add(tarifit: str, nl: str, en: str, wids: list[str]) -> bool:
        nonlocal verworpen_token, verworpen_dup
        tar = " ".join(tarifit.strip().split())
        nl = " ".join(nl.strip().split())
        en = " ".join(en.strip().split())
        if not tar or not nl:
            return False
        nl, en = poets(tar, nl, en)
        key = tar.lower()
        if key in gezien:
            verworpen_dup += 1
            return False
        if not zin_is_geldig(tar, vocab):
            verworpen_token += 1
            return False
        gezien.add(key)
        tags = ";".join(["gemaakt"] + [f"woord:{wid}" for wid in wids])
        row = {
            "tarifit": tar,
            "nl": nl,
            "en": en,
            "gloss": "",
            "hoofdstuk": "",
            "les": "",
            "bron": "gemaakt (patroon)",
            "tags": tags,
        }
        out_rows.append(row)
        nieuwe.append(row)
        for wid in wids:
            zin_count_by_wid[wid] += 1
        return True

    # ------------------------------------------------------------------
    # 1. Naamwoorden (deel 1 t/m 5 eerst)
    # ------------------------------------------------------------------
    def deel_rang(d: str) -> int:
        if d and d[0].isdigit():
            return int(d[0])
        return 9

    naamwoorden_lijst = [
        r for r in woorden
        if r["woordsoort"] == "naamwoord" and deel_rang(r["deel"]) in (1, 2, 3, 4, 5)
    ]
    naamwoorden_lijst.sort(key=lambda r: (deel_rang(r["deel"]), int(r["volgorde"] or 9999)))

    for r in naamwoorden_lijst:
        wid = r["id"]
        if wid == "w1064":  # nnec = "jouw", geen zelfstandig naamwoord
            continue
        tar = r["tarifit"].strip()
        if " " in tar or "(" in tar or not tar:
            continue
        nl_clean = nl_zonder_hoofdletter(strip_lidwoord_nl(schoon_glos(r["nl"])))
        en_clean = strip_lidwoord_en(schoon_glos(en_map.get(wid, "")))
        if not nl_clean or not en_clean:
            continue
        nw = nw_idx.get(tar.lower())
        geslacht = (nw.get("Geslacht") or "").strip() if nw else ""
        vb_ev = (nw.get("Na voorzetsel (ev)") or "").strip() if nw else ""
        thema = r["thema"].strip()

        kandidaten: list[tuple[str, str, str]] = []
        nl_o = nl_obj(nl_clean)
        en_o = en_obj(en_clean)
        is_mijn = nl_clean.lower().startswith("mijn ") or "(mijn)" in r["nl"].lower()
        if thema == "eten & drinken":
            if nl_clean.lower() in DRANK_WOORDEN:
                kandidaten.extend([
                    (f"xseɣ aḏ sweɣ {tar}", f"ik wil {nl_clean} drinken", f"I want to drink {en_clean}"),
                    (f"awi-d {tar}!", f"breng me {nl_clean}!", f"bring me {en_clean}!"),
                    (f"sɣiɣ {tar}", f"ik heb {nl_clean} gekocht", f"I bought {en_clean}"),
                ])
            elif nl_clean.lower() not in NIET_ETEN:
                kandidaten.extend([
                    (f"xseɣ aḏ cceɣ {tar}", f"ik wil {nl_o} eten", f"I want to eat {en_o}"),
                    (f"sɣiɣ {tar}", f"ik heb {nl_o} gekocht", f"I bought {en_o}"),
                    (f"awi-d {tar}!", f"breng me {nl_o}!", f"bring me {en_o}!"),
                ])
            else:
                kandidaten.extend([
                    (f"sɣiɣ {tar}", f"ik heb {nl_o} gekocht", f"I bought {en_o}"),
                    (f"ẓṛiɣ {tar}", f"ik zag {nl_o}", f"I saw {en_o}"),
                ])
        elif thema == "plaats & richting & geografie":
            if vb_ev:
                kandidaten.append((f"ṛuḥeɣ ɣaa {vb_ev}", f"ik ging naar {nl_clean}", f"I went to {en_clean}"))
            kandidaten.append((f"ẓṛiɣ {tar}", f"ik zag {nl_o}", f"I saw {en_o}"))
            if geslacht == "m":
                kandidaten.append((f"mani yeǧa {tar}?", f"waar is {nl_de_het(nl_clean)}?", f"where is {en_the(en_clean)}?"))
        elif thema == "lichaam":
            if nl_clean.lower() not in {"geur", "stank", "stem", "pijn", "ziekte", "kracht", "zweet", "snot", "pus", "bloed"}:
                kandidaten.append((f"aqqa {tar} inu", f"dit is mijn {nl_clean}", f"this is my {en_clean}"))
                if geslacht == "m":
                    kandidaten.append((f"ɣaas {tar} ḏ ameqqṛan", f"hij heeft een grote {nl_clean}", f"he has a big {en_clean}"))
                elif geslacht == "v":
                    kandidaten.append((f"ɣaas {tar} t tameqqṛant", f"hij heeft een grote {nl_clean}", f"he has a big {en_clean}"))
            kandidaten.append((f"ẓṛiɣ {tar}", f"ik zag {nl_o}", f"I saw {en_o}"))
        elif thema in DINGEN_THEMAS:
            kandidaten.extend([
                (f"sɣiɣ {tar}", f"ik heb {nl_o} gekocht", f"I bought {en_o}"),
                (f"awi-d {tar}!", f"breng me {nl_o}!", f"bring me {en_o}!"),
                (f"ɣari {tar}", f"ik heb {nl_o}", f"I have {en_o}"),
            ])
            if geslacht == "m":
                kandidaten.append((f"mani yeǧa {tar}?", f"waar is {nl_de_het(nl_clean)}?", f"where is {en_the(en_clean)}?"))
        elif thema in MENSEN_THEMAS:
            if not is_mijn:
                if geslacht == "m":
                    kandidaten.append((f"netta ḏ {tar}", f"hij is {nl_o}", f"he is {en_o}"))
                    kandidaten.append((f"mani yeǧa {tar}?", f"waar is {nl_de_het(nl_clean)}?", f"where is {en_the(en_clean)}?"))
                elif geslacht == "v":
                    kandidaten.append((f"nettaṯ {koppel(tar)}", f"zij is {nl_o}", f"she is {en_o}"))
            kandidaten.append((f"ẓṛiɣ {tar}", f"ik zag {nl_o}", f"I saw {en_o}"))
            if not is_mijn:
                kandidaten.append((f"ɣari {tar}", f"ik heb {nl_o}", f"I have {en_o}"))
        elif thema in ZICHTBAAR_THEMAS:
            if nl_clean.lower() in {"kracht", "macht", "schoonheid", "geluk", "ongeluk", "gevaar", "tijd", "rust", "vrede"}:
                kandidaten.append((f"ɣari {tar}", f"ik heb {nl_o}", f"I have {en_o}"))
            else:
                kandidaten.append((f"ẓṛiɣ {tar}", f"ik zag {nl_o}", f"I saw {en_o}"))
                if thema != "dieren":
                    kandidaten.append((f"awi-d {tar}!", f"breng me {nl_o}!", f"bring me {en_o}!"))
                if geslacht == "m":
                    kandidaten.append((f"mani yeǧa {tar}?", f"waar is {nl_de_het(nl_clean)}?", f"where is {en_the(en_clean)}?"))
        elif thema in ("gezondheid", "gevoel & denken"):
            kandidaten.extend([
                (f"ɣari {tar}", f"ik heb {nl_o}", f"I have {en_o}"),
            ])
        elif thema in ("tijd", "religie & leven-dood", "eigenschappen & kleuren", "getallen & hoeveelheid"):
            # Sla abstracte tijd-/religie-woorden over voor "ik zag ..."
            continue
        else:
            kandidaten.extend([
                (f"ẓṛiɣ {tar}", f"ik zag {nl_o}", f"I saw {en_o}"),
                (f"ɣari {tar}", f"ik heb {nl_o}", f"I have {en_o}"),
            ])

        # Voeg tot doel >= 2 zinnen per woord (en max 2 extra per naamwoord om balans te houden)
        added = 0
        for t_s, nl_s, en_s in kandidaten:
            if zin_count_by_wid[wid] >= 2 and added >= 1:
                break
            if added >= 2:
                break
            if try_add(t_s, nl_s, en_s, [wid]):
                added += 1

    # ------------------------------------------------------------------
    # 2. Werkwoorden (3 zinnen per werkwoord: verleden, nu, toekomst)
    # ------------------------------------------------------------------
    werkwoorden_lijst = [r for r in woorden if r["woordsoort"] == "werkwoord"]
    werkwoorden_lijst.sort(key=lambda r: (deel_rang(r["deel"]), int(r["volgorde"] or 9999)))

    for r in werkwoorden_lijst:
        wid = r["id"]
        tar = r["tarifit"].strip().lower()
        tijden = verv_idx.get(tar)
        if not tijden:
            continue
        nl_ww = nl_ww_vormen(r["nl"])
        en_raw = strip_to_en(schoon_glos(en_map.get(wid, "")))
        if not en_raw:
            continue
        en_inf = en_raw[0].lower() + en_raw[1:] if len(en_raw) > 1 and en_raw[1].islower() else en_raw
        en_inf = EN_INF_FIX.get(en_inf, en_inf)
        if en_inf.lower().endswith("ing") and " " not in en_inf and en_inf.lower() not in {"bring", "sing", "ring"}:
            # Sla onvertaalde Engelse -ing vormen over voor persoonsvormen
            continue

        # Altijd veilig: toekomst ("xseɣ aḏ ..." & "ṯiwecca aḏ ...")
        nl_inf = nl_zonder_hoofdletter(schoon_glos(r["nl"]))
        if nl_inf.lower().startswith(("laten ", "doen ", "zich ")) or nl_inf.lower() in {"moeten", "kunnen", "mogen", "willen"}:
            continue
        tok = tijden.get("na aḏ / a (toekomst)")
        nu = tijden.get("nu / steeds")
        verl = tijden.get("verleden")

        if verl and nl_ww:
            _inf, _p1, aux, vd = nl_ww
            try_add(
                f"mayemmi {verl['jij']}?",
                f"waarom {aux} je {vd}?",
                f"why did you {en_inf}?",
                [wid],
            )
        if nu and nl_ww:
            _inf, p1, _aux, _vd = nl_ww
            try_add(
                f"{nu['ik']} kuř nhaa",
                f"ik {p1} elke dag",
                f"I {en_inf} every day",
                [wid],
            )
        if tok and nl_inf:
            try_add(
                f"xseɣ aḏ {tok['ik']}",
                f"ik wil {nl_inf}",
                f"I want to {en_inf}",
                [wid],
            )
            try_add(
                f"ṯiwecca aḏ {tok['ik']}",
                f"morgen ga ik {nl_inf}",
                f"tomorrow I will {en_inf}",
                [wid],
            )

    # ------------------------------------------------------------------
    # 3. Bijvoeglijke naamwoorden (mannelijk + vrouwelijk)
    # ------------------------------------------------------------------
    bijv_woorden = [r for r in woorden if r["woordsoort"] == "bijv. naamwoord"]
    bijv_woorden.sort(key=lambda r: (deel_rang(r["deel"]), int(r["volgorde"] or 9999)))

    m_anchors = [m_man, m_jongen, m_brood, m_weg]
    v_anchors = [v_vrouw, v_meisje, v_huis, v_auto]
    kleur_woorden = {"wit", "rood", "zwart", "groen", "blauw", "geel", "bruin", "grijs", "schoon", "vuil", "nieuw", "oud", "groot", "klein", "duur", "goedkoop"}

    for idx, r in enumerate(bijv_woorden):
        wid = r["id"]
        tar = r["tarifit"].strip()
        br = bijv_idx.get(tar.lower())
        if not br:
            continue
        m_form = br["Mannelijk (ev)"].strip()
        v_form = br["Vrouwelijk (ev)"].strip()
        nl_b = nl_zonder_hoofdletter(schoon_glos(r["nl"]))
        en_b = schoon_glos(en_map.get(wid, "")).lower()
        if not m_form or not v_form or not nl_b or not en_b:
            continue

        if nl_b in kleur_woorden:
            xm, xm_nl, xm_en = m_brood if nl_b in {"wit", "zwart", "duur", "goedkoop"} else m_weg
            xv, xv_nl, xv_en = v_huis if nl_b in {"groot", "klein", "nieuw", "oud", "wit", "schoon", "vuil"} else v_auto
        else:
            xm, xm_nl, xm_en = m_man if idx % 2 == 0 else m_jongen
            xv, xv_nl, xv_en = v_vrouw if idx % 2 == 0 else v_meisje

        try_add(
            f"{xm}-a ḏ {m_form}",
            f"{nl_deze_dit(xm_nl)} is {nl_b}",
            f"this {xm_en} is {en_b}",
            [wid],
        )
        try_add(
            f"{xv}-a {koppel(v_form)}",
            f"{nl_deze_dit(xv_nl)} is {nl_b}",
            f"this {xv_en} is {en_b}",
            [wid],
        )

    # ------------------------------------------------------------------
    # 4. Getallen 2–9 met meervoud (expliciete 'Na voorzetsel (mv)')
    # ------------------------------------------------------------------
    mv_kandidaten: list[tuple[str, str, str, str]] = []  # (vb_mv, nl_mv, en_pl, nw_wid)
    tar_to_wid = {r["tarifit"].strip().lower(): r["id"] for r in woorden if r["woordsoort"] == "naamwoord"}
    for nr in naamw:
        vb_mv = (nr.get("Na voorzetsel (mv)") or "").strip()
        if not vb_mv or " " in vb_mv:
            continue
        nl_sg = nl_zonder_hoofdletter(strip_lidwoord_nl(schoon_glos(nr["Nederlands"]))).lower()
        if nl_sg not in TELBARE_MEERVOUDEN:
            continue
        nl_mv, en_pl = TELBARE_MEERVOUDEN[nl_sg]
        sg_key = nr["Enkelvoud"].split("~")[0].strip().lower()
        nw_wid = tar_to_wid.get(sg_key, "")
        mv_kandidaten.append((vb_mv, nl_mv, en_pl, nw_wid))

    # Roteer door de getallen 2..9 zodat alle getallen én veel zelfstandige naamwoorden aan bod komen
    for i, (vb_mv, nl_mv, en_pl, nw_wid) in enumerate(mv_kandidaten):
        for offset in (0, 3):
            g_tar, g_nl, g_en, g_id = getallen[(i + offset) % len(getallen)]
            wids = [g_id] + ([nw_wid] if nw_wid else [])
            try_add(
                f"{g_tar} n {vb_mv}",
                f"{g_nl} {nl_mv}",
                f"{g_en} {en_pl}",
                wids,
            )

    # Schrijf assets/zinnen/zinnen.csv (UTF-8, LF)
    OUT_CSV.parent.mkdir(parents=True, exist_ok=True)
    with OUT_CSV.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=OUT_HEADER, quoting=csv.QUOTE_MINIMAL, lineterminator="\n")
        writer.writeheader()
        writer.writerows(out_rows)

    # Rapport
    bestaand_gemaakt = len(bestaand) - len(boek_rows)
    print(f"geschreven: {OUT_CSV.relative_to(ROOT)}")
    print(f"  boekzinnen:              {len(boek_rows)}")
    print(f"  bestaande gemaakt:       {bestaand_gemaakt}")
    print(f"  nieuw gegenereerd:       {len(nieuwe)}")
    print(f"  verworpen (onbekend):    {verworpen_token}")
    print(f"  verworpen (duplicaat):   {verworpen_dup}")
    print(f"  TOTAAL zinnen:           {len(out_rows)}")

    # Dekkingsrapport deel 1..5
    print("\nDekking per deel (doel: >= 2 zinnen per woord):")
    for d_prefix in ("1 Basis", "2 Mensen", "3 Elke dag", "4 Buiten", "5 Verder praten"):
        subset = [r for r in woorden if r["deel"] == d_prefix]
        gehaald = sum(1 for r in subset if zin_count_by_wid[r["id"]] >= 2)
        een = sum(1 for r in subset if zin_count_by_wid[r["id"]] == 1)
        nul = sum(1 for r in subset if zin_count_by_wid[r["id"]] == 0)
        print(f"  {d_prefix:16s}: {gehaald:3d}/{len(subset):3d} >= 2  (1 zin: {een:2d}, 0 zinnen: {nul:2d})")

    # Steekproef voor NL-controle
    n_sample = min(args.steekproef, len(nieuwe))
    if n_sample > 0:
        rng = random.Random(42)
        print(f"\nSteekproef ({n_sample} willekeurige nieuw gemaakte zinnen):")
        for row in rng.sample(nieuwe, n_sample):
            print(f"  {row['tarifit']}  |  NL: {row['nl']}  |  EN: {row['en']}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
