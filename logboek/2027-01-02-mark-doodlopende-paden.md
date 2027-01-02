# Paden die niet doorlopen van de kaart

**Wie:** Mark (met Claude) · **Datum:** 2027-01-02 · **Branch/PR:** `fix/doodlopende-paden`

## Gedaan
- Boven de Clarahütte stonden gestippelde paden die niet doorliepen. Ze staan zo in OpenStreetMap: een pad dat in het veld nauwelijks te zien is en in een weide eindigt, en losse stukjes pad die nergens op aansluiten.
- Zulke paden zijn in de hele Alpen uit `o/` gehaald: 2924 stuks, samen ongeveer 610 km.
  - **Weg:** paden tot en met T3 met `trail_visibility` horrible of no die in het niets eindigen, en losse stukjes tot 300 m zonder aansluiting. Liep een aansluitend pad daardoor nergens meer heen, dan is dat weg tot de laatste splitsing.
  - **Blijft:** wat eindigt bij een top of pas, gebouw, water, bron, uitzichtpunt, gletsjer of vlak bij een andere weg, en alles vanaf T4.
- Routes tussen hutten, beklimmingen en hutten zijn niet veranderd. De planner ("Zelf kiezen over paden") gebruikt `o/` en kiest deze paden dus ook niet meer.
- Scripts: `tools/pipeline/doodlopend_lees.py` (per extract), `doodlopend_kies.py` en `doodlopend_tegels.py`. Draai ze opnieuw nadat `o/` opnieuw gemaakt is, anders komen de paden terug.

## Voorstellen en open vragen
- Slovenië en Liechtenstein zijn nog niet gedaan: daar is geen extract van en de Overpass-server reageerde niet.
- Duidelijk zichtbare paden die in OpenStreetMap doodlopen, staan er nog (bijvoorbeeld het pad op de Zunagl).
- 95 stukjes in de tegels waren niet terug te vinden en staan er nog.

## Besloten
- Geen ontbrekende stukken erbij tekenen: dan zou de kaart een pad tonen dat er niet is.

## Voor de volgende keer
- Slovenië en Liechtenstein alsnog doen.
