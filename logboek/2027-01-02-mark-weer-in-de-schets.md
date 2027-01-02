# Weerbericht in de schets

**Wie:** Mark (met Claude) · **Datum:** 2027-01-02 · **Branch:** `feature/schets-weer`

## Gedaan
- Klik je in de schets op een hut, dan staat het weer voor 7 dagen meteen in het kaartje, onder de naam.
- Hetzelfde weer staat in het venster met alle gegevens van de hut, en in de melding bij een hut die niet bij je filters past.
- Maak je een tocht, dan staat er een blok "Weer" van de laatst gekozen hut. Je kunt het dichtklappen.
- Het weer staat nu in een eigen bestand, `weer.js`, dat de echte kaart en de schets allebei gebruiken. Op de echte kaart verandert er niets voor bezoekers.
- Op een smal scherm is de foto in het kaartje lager (100 in plaats van 150 pixels), zodat het weer in beeld komt.
- De dag die je aanklikt, blijft gekozen als het venster opnieuw getekend wordt. Eerst sprong hij terug naar de eerste dag als de prijslijst van de hut binnenkwam.
- Nieuwe test: `tools/tests/weerschets.js`.

## Voor de volgende keer
- `weer.js` toevoegen aan de bestandenlijst in `CLAUDE.md`, in een eigen pull request met akkoord van allebei.
