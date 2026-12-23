# Test: leren van de ene zin, keuren van de andere

Gemaakt door `_project/scripts/test_zinnen.py`. Niet met de hand bewerken.

De 1208 boekzinnen zijn in 6 delen verdeeld. Elk deel is één keer verstopt (ca. 200 zinnen) terwijl
het systeem van de andere delen leerde. Een goed systeem keurt echte zinnen vaak goed en kapotte
zinnen zelden.

## Proef 1: past het soort woord? (203 stukjes, zoals "met" + lichaamsdeel)

| Wat het systeem weet | Echt goedgekeurd | Willekeurig woord toch goedgekeurd |
|---|---|---|
| Alleen wat in de andere boekzinnen stond | 48% | 22% |
| Boekzinnen en de labels "wat kan achter dit werkwoord" | 52% | 24% |

## Proef 2: klopt de woordvolgorde? (480 helemaal herkende zinnen van 3 woorden of meer)

| Zin | Goedgekeurd |
|---|---|
| Echte boekzin | 39% |
| Twee buurwoorden verwisseld | 15% |
| Alle woorden door elkaar | 13% |

Let op: een willekeurig woord of een andere volgorde is soms toch een goede zin, dus de rechterkolom
hoeft niet 0% te zijn. Niets hiervan is door een spreker gecontroleerd.
