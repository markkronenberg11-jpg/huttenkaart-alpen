# Parkeerplaatsen op de kaart

**Wie:** Mark (met Claude) · **Datum:** 2026-12-30 · **Branch/PR:** `feature/parkeerplekken` (hoort bij #26)

## Gedaan
- Openbare parkeerplaatsen staan als kleine blauwe P op de kaart: vanaf zoom 11 de plekken binnen 300 m van een huttenroute, vanaf zoom 13 allemaal.
- Klik op een P: naam, gratis of betaald en aantal plekken (als OpenStreetMap dat weet), met de knop "Route vanaf hier". In de tochtplanner telt een P als punt van de route.
- Aan en uit te zetten bij Filters ("Parkeerplaatsen tonen") en opgenomen in de legenda.
- Nieuw bestand `parking.json` (1,3 MB, ongeveer 500 kB over de lijn). Het wordt pas opgehaald als je inzoomt, dus de start van de site wordt er niet trager van.
- Weggelaten: privéterreinen, parkeren langs de straat, en klantenparkings van winkels en hotels. Grote klantenparkings bij een liftstation staan er wel op, met "(voor bezoekers)" erachter.
- Scripts: `tools/pipeline/parking_extract.py` (per regio) en `build_parking.py`. Controle: `tools/tests/parktest.js`.

## Voorstellen en open vragen
- De tarieven zelf staan er niet bij; van de meeste plekken weet OpenStreetMap ook niet of ze gratis zijn.
- #26 blijft open: bij het begin van een tocht de dichtstbijzijnde parkeerplaats voorstellen kan hierop verder.
- `parking.json` moet nog in de bestandentabel van `CLAUDE.md` (eigen pull request, akkoord van allebei).

## Besloten
- —

## Voor de volgende keer
- Victor: de schets heeft een eigen `schets/parkeren.json` (snelste plek per hut); die is niet veranderd.
