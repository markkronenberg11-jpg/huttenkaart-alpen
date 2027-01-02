# Paden die niet doorlopen aangevuld met de officiële kaart (Oostenrijk)

**Wie:** Mark (met Claude) · **Datum:** 2027-01-02 · **Branch/PR:** `feature/gaten-in-paden`

## Gedaan
- Boven de Clarahütte hield het pad over de Zunagl steeds op. In OpenStreetMap staan alleen losse stukjes; de officiële kaart van Oostenrijk (basemap.at, CC BY 4.0) heeft het hele pad. De ontbrekende stukken komen nu daarvandaan: het pad loopt door van de hut tot het meer bij de Schinagl.
- Hetzelfde in heel Oostenrijk: 419 stukken, samen 143 km. Het meeste in Tirol (170 stukken, 65 km).
- Een deel van de stukken eindigt nog op een los stukje pad (in Tirol ongeveer een derde): daar sluit ook het officiële pad niet verder aan.
- Geen nieuwe stukken over gletsjers: paden die bij een gletsjer eindigen zijn overgeslagen.
- Er is niets weggehaald. Een stuk komt er alleen bij als het aan beide kanten op een bekend pad aansluit en minstens één kant nu doodliep.
- De nieuwe stukken hebben moeilijkheid "onbekend": de officiële kaart geeft die niet. De planner kan ze gebruiken.
- Bronvermelding basemap.at toegevoegd aan de kaart, de uitleg en de schets.
- Scripts: `tools/pipeline/doodlopend_lees.py` en `doodlopend_kies.py` (plekken zoeken), `gaten_gip.py` (officiële paden, per deelstaat), `gaten_dubbel.py` (dubbele stukken bij de grenzen eruit), `gaten_tegels.py` (in `o/` zetten). Draai ze opnieuw als `o/` opnieuw gemaakt is.

## Voorstellen en open vragen
- Over gletsjers heeft de officiële kaart ongeveer 85 km aan lijnen die bij ons ontbreken of anders lopen. Niet overgenomen: ijs verandert en de lijnen kunnen oud zijn.
- Andere landen hebben een eigen bron nodig; nog niet uitgezocht.
- Het pad aan de westkant van de Isel, boven de Clarahütte, houdt ook op de officiële kaart niet stand: daar staat het niet op. Het is blijven staan zoals het was.
- Routes tussen hutten en beklimmingen zijn niet opnieuw berekend met deze paden (zie ook #57).

## Besloten
- Mark: paden niet weghalen, maar in andere bronnen opzoeken waar ze lopen.
- Mark: heel Oostenrijk aanvullen en live zetten.
