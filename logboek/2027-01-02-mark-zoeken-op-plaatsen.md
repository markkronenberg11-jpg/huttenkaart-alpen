# Zoeken op steden en dorpen in de schets

**Wie:** Mark (met Claude) · **Datum:** 2027-01-02 · **Branch:** `feature/schets-plaatsen-zoeken`

## Gedaan
- Het zoekveld op de kaart van de schets vindt nu ook steden, dorpen, stadsdelen en gehuchten: ongeveer 55.000 plaatsen in de Alpen, plus de grote steden aan de rand (München, Milaan, Zürich).
- Achter elke plaats staat wat het is en waar hij ligt ("dorp · Tirol"), omdat veel namen vaker voorkomen.
- Kies je een plaats, dan gaat de kaart erheen en staat er een rode speld. Je kunt daar meteen een tocht beginnen. Ben je al met een tocht bezig, dan gaat alleen de kaart erheen.
- Andere talen en schrijfwijzen werken ook: Milaan, Brixen, "Sankt Anton" en "St. Anton". Kleine tikfouten mogen.
- Hutten en toppen blijven vindbaar: hoogstens 4 van de 8 resultaten zijn plaatsen, zolang er genoeg hutten en toppen passen.
- Nieuw bestand `places.json` (2 MB, ingepakt 0,7 MB), pas geladen als je in het zoekveld klikt. Gemaakt met `tools/pipeline/places.py` uit OpenStreetMap.
- Duitsland en Slovenië zitten er al in, dus #76 hoeft hier niets voor te doen.
- Nieuwe test: `tools/tests/plaatstest.js`.

## Voorstellen en open vragen
- De echte kaart zoekt nog alleen op hutten en toppen. `places.json` kan daar ook gebruikt worden.

## Voor de volgende keer
- `places.json` toevoegen aan de bestandenlijst in `CLAUDE.md`, in een eigen pull request met akkoord van allebei.
