# Tarifit: leer de taal van het Rif

Gratis taalcursus Tarifit (Riffijns Berbers), in het Nederlands en het Engels.

**[Open de cursus](https://v0-new-project-bk078htkckn.vercel.app)**

*Free course in Tarifit (Riffian Berber), available in Dutch and English. The notes below are in Dutch.*

## Wat staat erop?

- **Cursus:** 38 lessen in 8 blokken, met kaarten en leesteksten
- **Woordenlijst:** ruim 2.000 regels, met andere versies van een woord ernaast
- **Zinnen:** ruim 1.200 zinnen uit het boek
- **Grammatica:** korte uitleg in gewone taal
- **Boek:** de bron als pdf
- **Woord inzenden:** mis je een woord, dan kun je het doorgeven

## Hoe werkt het?

De site is gewone HTML, CSS en JavaScript. Python-scripts maken de pagina's uit de bronbestanden in `bron/`. Alles wat op `main` komt, zet Vercel meteen online.

```
make cursus     # lespagina's opnieuw maken
make check      # alles opnieuw maken en controleren
```

Pas altijd de bron aan en nooit de gemaakte pagina's.

| Map | Inhoud |
|---|---|
| `nl/`, `en/`, `assets/` | de site |
| `bron/` | woorden, zinnen, lessen en grammatica |
| `_project/` | scripts, rapporten en archief |
| `plan/` | plannen, bevindingen en open vragen |

Meer uitleg over de bestanden en de werkwijze staat in [CLAUDE.md](CLAUDE.md).
