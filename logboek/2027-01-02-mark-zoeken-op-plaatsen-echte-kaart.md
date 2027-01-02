# Zoeken op steden en dorpen op de echte kaart

**Wie:** Mark (met Claude) · **Datum:** 2027-01-02 · **Branch:** `feature/kaart-plaatsen-zoeken`

## Gedaan
- De echte kaart zoekt nu net als de schets op hutten, toppen, steden, dorpen, stadsdelen en gehuchten, ook in Liechtenstein.
- Kies je een plaats, dan gaat de kaart erheen met een venstertje met de naam en de knop "Route vanaf hier". Ben je al een tocht aan het plannen, dan komt er alleen een speld.
- Een hut of top kiezen werkt zoals voorheen (openen, of toevoegen aan je tocht).
- Het zoeken staat nu in een eigen bestand, `zoek.js`, dat de echte kaart en de schets allebei gebruiken. In de schets verandert er niets voor bezoekers.
- De oude keuzelijst (`#names`) is weg; de tests wachten nu op `data-klaar` bij het zoekveld.
- Nieuwe test: `tools/tests/plaatskaart.js`.

## Voor de volgende keer
- `zoek.js` en `places.json` toevoegen aan de bestandenlijst in `CLAUDE.md`, in een eigen pull request met akkoord van allebei.
