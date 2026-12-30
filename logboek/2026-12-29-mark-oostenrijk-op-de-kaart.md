# Oostenrijkse hutten: nagekeken gegevens op de kaart

**Wie:** Mark (met Claude) · **Datum:** 2026-12-29 · **Branch/PR:** `feature/kaart-oostenrijk`

## Gedaan
- Nieuw bestand `info.json` met wat in de tabellen van Oostenrijk staat (branch `feature/hutten-tabellen`): soort hut, openingsmaanden, prijs, reserveren en contact, winterruimte, opmerking, bron en datum. `huts.json` en `prices.json` zijn niet aangepast.
- `index.html` leest `info.json` en laat die gegevens voorgaan op `huts.json`. Hutten zonder gegevens in `info.json`, dus alle andere landen, blijven zoals ze waren.
- Hutten met het label onbemand krijgen het grijze icoon en vallen onder het filter "Bivakken (onbemand) tonen".
- Bij hutten zonder slaapplaats staat geen richtprijs meer, maar "Je kunt hier niet slapen."
- Nieuwe vrije foto's in `img/`, met maker, licentie en bron in `info.json`.
- Scripts: `tools/tabellen/naar_kaart.py` maakt `info.json`, `tools/tabellen/kaart_fotos.py` haalt de foto's op.

## Voorstellen en open vragen
- `CLAUDE.md` noemt `info.json` nog niet. Dat moet in een eigen pull request met akkoord van allebei.
- Een filter op soort hut kan hierna.

## Voor de volgende keer
- Na een wijziging in de tabellen: `python3 tools/tabellen/naar_kaart.py <map tabellen> <map van de site> AT`.
