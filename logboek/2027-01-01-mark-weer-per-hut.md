# Weerbericht per hut

**Wie:** Mark (met Claude) · **Datum:** 2027-01-01 · **Branch:** `feature/weer-per-hut` (issue #3)

## Gedaan
- In het hutpaneel staat een klein weerbericht voor 7 dagen: weerbeeld, hoogste en laagste temperatuur, en regen (mm) of verse sneeuw (cm). Tik op een dag voor de kans op neerslag, windstoten en de nulgradengrens midden op de dag.
- De nulgradengrens staat er alleen bij als hij duidelijk boven de hut ligt. Bij vorst tot in het dal geeft Open-Meteo de hoogte van de grond in het weermodel, en dat is te hoog. Dan staat er "de hele dag vorst".
- Gecontroleerd met echte gegevens voor de Franz-Senn-Hütte, naast de verwachting van MET Norway.
- De gegevens komen van Open-Meteo, zonder sleutel. De hoogte van de hut gaat mee, zodat de temperatuur voor de hut geldt en niet voor het dal. Het weer wordt pas opgehaald als je een hut opent en een uur onthouden.
- Is Open-Meteo niet bereikbaar, dan staat er een korte melding met een knop om het opnieuw te proberen.
- Test met nagebootste antwoorden: `tools/tests/weertest.js`.

## Goed om te weten
- Open-Meteo is gratis voor niet-commercieel gebruik (geen advertenties of abonnementen), tot 10.000 aanvragen per dag per internetadres. De link naar Open-Meteo moet bij het weer blijven staan.

## Voor de volgende keer
- `CLAUDE.md` bijwerken (weer uit de ideeënlijst) in een eigen pull request, met akkoord van allebei.
