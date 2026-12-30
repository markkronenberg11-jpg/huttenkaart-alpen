# Ontbrekende toppen op de kaart

**Wie:** Mark (met Claude) · **Datum:** 2026-12-30 · **Branch/PR:** `feature/ontbrekende-toppen`

## Gedaan
- 8.790 toppen boven 2500 m toegevoegd die nog niet op de kaart stonden, zoals de Rimpfischhorn. Tot nu toe stond een top er alleen op als er een pad vanaf een hut tot (bijna) op de top ligt.
- **Pad tot de top (165 toppen):** gewone beklimming. De Nadelhorn ontbrak omdat de Mischabelhütte twee keer in de gegevens staat (twee gebouwen) en de ene de route van de andere blokkeerde.
- **Pad houdt eerder op (6.076 toppen):** de route volgt het pad tot het einde; het laatste stuk (hoogstens 1 km) is een zwarte stippellijn "geen pad bekend", met een waarschuwing. Dat stuk zit niet in de GPX.
- **Geen route (2.549 toppen):** de top is te zien (lichter rondje), met "Geen route bekend".
- In de tochtplanner werkt dit ook, vanaf een hut en vanaf een vrij punt.
- Nieuw veld `x` in `climbs.json`: meters zonder pad; het laatste lijnstuk van de geometrie is dat stuk.
- Scripts: `tools/pipeline/missing_extract.py`, `missing_route.py`, `build_missing.py`. Controle: `tools/tests/toptest.js`.

## Voorstellen en open vragen
- `peaks.json` en `climbs.json` zijn samen ongeveer 0,5 MB groter over de lijn (was 1,4 MB) en laden bij de start. Dat hoort bij #41.
- Skitourlijnen uit OpenStreetMap als winterroute toevoegen: besproken, nog niet gedaan.
- Toppen onder 2500 m die ontbreken (ongeveer 8.600) zijn niet toegevoegd.
- `peak_route.py` heeft de fout met dubbele hutgebouwen nog; bij een volgende volledige berekening daar ook oplossen.
- De bestandentabel in `CLAUDE.md` (aantallen, veld `x`) moet bijgewerkt worden in een eigen pull request.

## Besloten
- Mark: ontbrekende toppen tonen met een stippellijn voor het stuk zonder pad. Geen berekende lijnen over gletsjers.

## Voor de volgende keer
- —
