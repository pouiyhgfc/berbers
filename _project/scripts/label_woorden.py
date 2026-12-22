"""
Stap 1 van plan/ZINNEN-PLAN.md: geef elk naamwoord en werkwoord een betekenislabel.

Leest bron/nieuw/woorden.csv, schrijft _project/zinlab/woordlabels.csv.
De labels zijn door AI toegekend op de Nederlandse betekenis (niet door een spreker).
Uitzonderingen staan hieronder als woord-id's (w0036 = 36); pas ze hier aan.
"""
from __future__ import annotations

import csv

from gemeen import BRON_NIEUW_DIR, REPO_ROOT, lees_csv

UIT = REPO_ROOT / "_project" / "zinlab" / "woordlabels.csv"


def ids(tekst: str) -> set[int]:
    return {int(x) for x in tekst.split()}


# Naamwoorden: standaardlabel per thema.
THEMA = {
    "dieren": "dier", "eigenschappen & kleuren": "abstract", "eten & drinken": "eten",
    "familie & mensen": "persoon", "functiewoorden": "abstract", "gereedschap & materiaal": "ding",
    "getallen & hoeveelheid": "hoeveelheid", "gevoel & denken": "gevoel", "gezondheid": "kwaal",
    "handel & geld": "abstract", "handelingen": "abstract", "huis & huishouden": "ding",
    "kleding & sieraad": "kleding", "landbouw & veeteelt & visserij": "ding", "lichaam": "lichaam",
    "muziek & kunst": "ding", "natuur & weer": "natuur", "overig": "abstract",
    "plaats & richting & geografie": "plek", "religie & leven-dood": "abstract",
    "samenleving & volken": "persoon", "taal & school & communicatie": "abstract", "tijd": "tijd",
    "vervoer & reizen": "voertuig", "werk & beroep & ambacht": "persoon",
}

# Uitzonderingen op het themalabel.
ANDERS = {
    "dierdeel": "60 93 142 185 201 254 311 709 1211 1667",
    "drinken": "108 109 149 289 399 400 464 831 908 931 971 1261",
    "stof_eten": "11 21 116 1179 1188 1439 1469 1946 1947 519 520 1528",
    "gerei": "105 332 606 721 937 1156 1231 1238 1246 1254 1478 1569 1585 1595 1692 1693 1696 1700 1746",
    "plek": "259 206 207 779 1247 1524 1563 427 794 314 850 1155 1162 1187 1289 1462 1537 1656 1616 "
            "402 553 377 1344 574 1426 1642 865 946 1106 1237 1262 1335 1384 880 903 85 514 723 735 "
            "1160 1161 1149 1210 1213 1529 1551 847 1171 1245 1549 1532 885 963 191 1456 441 1641 847",
    "vast_deel": "144 429 548 879 889 1102 1104 1113 1227 1232 1489 1573 1574 1594 1948 1721 1338 "
                 "307 1688 1204 1223 205",
    "ding": "90 92 381 1665 1736 612 531 599 604 845 1095 1183 416 351 1352 1359 1508 1757 240 245 257 "
            "812 852 1024 1619 1663 1753 1754 1791 1073 1081 1105 1196 1475 1534 1458 808 1727 934 537 "
            "446 99 419 1527 372 404 594 746 810 848 861 875 887 961 962 1094 1103 1150 1189 1493 1582 "
            "339 807 1230 1264 1645 1157 1192 1817 191 827 844 866 801 811 886 521 1356 1431 1455 1470 "
            "1510 1651 1728 901 800 765 1678 1501 1190 1177",
    "voertuig": "210 209 832 ",
    "persoon": "4 250 894 188 262 272 462 799 1531 1559 169 173 266 854 1283 1520 1800 1969 570 436 "
               "73 79 1576 291 1180 38 195 158 159 916 1145 368 950 897 ",
    "abstract": "1186 523 1731 1811 1813 1153 189 1203 1214 1650 1743 1789 300 "
                "48 104 163 170 190 248 358 413 437 506 525 590 611 658 661 743 855 874 882 883 928 929 933 "
                "1032 1173 1250 1258 1578 1691 1749 1752 1518 1168 ",
    "taal": "919 1473 1506 ",
    "media": "843 1903 859 ",
    "verhaal_woord": "296 474 507 518 764 769 774 918 926 1194 1217 1266 1638 1639 1640 1742 524 1027 1170 1201 ",
    "geluid": "1226 1228 1365",
    "gevoel": "568 1148",
}

NIET_OEFENEN = ids("40 221 741 780 805 924 1168 832 1366 856 862 863 1544 1588 786 1972 589 367 389 1905 884 1518")

# Werkwoorden: wat kan er als lijdend voorwerp achter. Niet genoemd = geen voorwerp.
VOORWERP = {
    "eten": "433 482 517 585 628 1124 1134 1392 620 1120",
    "drinken": "1434 689",
    "vloeistof": "575 814 1326 319",
    "ding": "3 7 13 29 33 34 35 53 87 303 322 388 391 423 471 480 485 547 558 561 582 643 655 657 775 804 "
            "824 828 1009 1034 1043 1069 1131 1132 1130 1121 1122 1294 1310 1312 1314 1353 1363 1364 1369 1371 "
            "1380 1382 1415 1419 1423 1747 1762 1835 1869 1876 1883 1890 1923 1941 1956 1958 539 535 536 649 "
            "656 635 637 1101 1325",
    "persoon": "18 98 147 298 301 499 505 532 556 564 625 665 694 784 825 995 1005 1045 1089 1096 1290 1292 "
               "1304 1309 1316 1348 1351 1367 1383 1386 1389 1408 1410 1412 1413 1418 1421 1424 1425 1429 1437 "
               "1615 1852 1853 1864 1922 1936 1940 1949 1964 617 670 538 783 1020 1038 1340 580 1346",
    "iets": "10 12 16 22 30 52 161 244 317 405 497 544 587 619 624 632 671 681 692 775 791 815 1037 "
            "1039 1088 1118 1135 1242 1295 1300 1320 1321 1330 1370 1375 1387 1391 1395 1397 1398 1399 1427 "
            "1733 1866 1868 1888 1900 1904 1910 1934 1952 1959 1962 1979 1982 386 387 393 1229 1315 1778",
}

# Werkwoorden die niet in "ik wil ..." of "morgen ga ik ..." passen (overkomt je, of is een toestand).
NIET_GEWILD = ids(
    "14 20 27 28 80 121 252 267 268 335 361 426 484 562 563 571 578 583 586 595 613 623 647 667 685 687 "
    "688 726 734 751 759 793 795 803 979 992 993 994 996 1008 1036 1087 1120 1299 1302 1303 1368 1388 "
    "1443 1446 1612 1735 1745 1762 1768 1776 1777 1781 1780 1835 1849 1851 1855 1863 1875 1877 1880 1884 "
    "1911 1942 1960 1961 1974 1975 1815 1833 1001")


def getal(wid: str) -> int:
    return int(wid.lstrip("w0") or 0)


def los(tabel: dict[str, str]) -> dict[int, str]:
    return {int(i): label for label, rij in tabel.items() for i in rij.split()}


def main() -> None:
    anders = los(ANDERS)
    voorwerp: dict[int, list[str]] = {}
    for soort, rij in VOORWERP.items():
        for i in rij.split():
            voorwerp.setdefault(int(i), []).append(soort)

    uit = []
    for r in lees_csv(BRON_NIEUW_DIR / "woorden.csv"):
        soort, n = r["woordsoort"], getal(r["id"])
        label, kan_achter, gewild = "", "", ""
        if soort == "naamwoord":
            label = anders.get(n) or THEMA.get(r["thema"], "abstract")
        elif soort == "werkwoord":
            kan_achter = "|".join(voorwerp.get(n, [])) or "geen"
            gewild = "0" if n in NIET_GEWILD else "1"
        else:
            continue
        uit.append({
            "id": r["id"], "tarifit": r["tarifit"], "nl": r["nl"], "woordsoort": soort,
            "label": label, "kan_achter": kan_achter, "gewild": gewild,
            "niet_oefenen": "1" if n in NIET_OEFENEN else "",
        })

    UIT.parent.mkdir(parents=True, exist_ok=True)
    with UIT.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(uit[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(uit)
    print(f"{len(uit)} woorden gelabeld -> {UIT.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
