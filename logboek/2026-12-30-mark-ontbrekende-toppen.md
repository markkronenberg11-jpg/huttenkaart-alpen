# Ontbrekende toppen op de kaart

**Wie:** Mark (met Claude) · **Datum:** 2026-12-30 · **Branch/PR:** `feature/ontbrekende-toppen`

## Gedaan
- 8.790 toppen boven 2500 m toegevoegd die nog niet op de kaart stonden, zoals de Rimpfischhorn. Tot nu toe stond een top er alleen op als er een pad vanaf een hut tot (bijna) op de top ligt.
- **Pad tot de top (165 toppen):** gewone beklimming. De Nadelhorn ontbrak omdat de Mischabelhütte twee keer in de gegevens staat (twee gebouwen) en de ene de route van de andere blokkeerde.
- **Pad houdt eerder op (6.076 toppen):** de route volgt het pad tot het einde en stopt daar, met de melding hoeveel meter er nog is tot de top. Eerst was dat een rechte stippellijn; die vond Mark niet goed en is weg.
- **Skitocht (764 toppen, 814 routes; 265 toppen vanaf een hut):** echte lijnen van swisstopo en de SAC, blauwgroen, met "skitour (winter)", de skischaal, een waarschuwing en een link naar de SAC. Vooral Zwitserland. Alleen regels met bron ©swisstopo; die van DAV/ÖAV/AVS, Petzl/Skitourenguru en topo.verlag zijn weggelaten tot duidelijk is of dat mag. Zonder hut aan de route begint hij bij het beginpunt van de skitour; zo'n route staat bij de top, maar niet in de tochtplanner.
- **Geen route (2.184 toppen):** de top is te zien (lichter rondje), met "Geen route bekend".
- In de tochtplanner werkt dit ook, vanaf een hut en vanaf een vrij punt.
- Nieuw veld `x` in `climbs.json`: meters zonder pad; het laatste lijnstuk van de geometrie is dat stuk en wordt niet getekend. Skitochten hebben `k` (ski-moeilijkheid) en `u` (nummers voor de SAC-link); `a` is leeg als de tocht niet bij een hut begint.
- Scripts: `tools/pipeline/missing_extract.py`, `missing_route.py`, `ski_routes.py`, `build_missing.py`. Controle: `tools/tests/toptest.js`.

## Voorstellen en open vragen
- `peaks.json` en `climbs.json` zijn samen ongeveer 0,5 MB groter over de lijn (was 1,4 MB) en laden bij de start. Dat hoort bij #41.
- Zomer en winter verschillen: bij 240 toppen boven 3000 m met allebei de lijnen loopt de laatste kilometer bij ongeveer de helft grotendeels gelijk, bij bijna 1 op de 5 echt anders.
- Toppen onder 2500 m die ontbreken (ongeveer 8.600) zijn niet toegevoegd.
- `peak_route.py` heeft de fout met dubbele hutgebouwen nog; bij een volgende volledige berekening daar ook oplossen.
- De bestandentabel in `CLAUDE.md` (aantallen, velden `x`, `k` en `u`) moet bijgewerkt worden in een eigen pull request.

## Besloten
- Mark: geen rechte strepen; skitochten waar die er zijn, duidelijk als skilijn aangegeven. Geen berekende lijnen over gletsjers.
- Mark: gaat pas live als Victor de pull request heeft goedgekeurd.

## Voor de volgende keer
- —
