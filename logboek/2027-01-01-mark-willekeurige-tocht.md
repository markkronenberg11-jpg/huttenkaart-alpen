# Proef: willekeurige tocht op basis van je eisen

**Wie:** Mark (met Claude) · **Datum:** 2027-01-01 · **Branch/PR:** `feature/willekeurige-tocht` (hoort bij #70)

## Gedaan
- Nieuwe losse proefpagina `proef/willekeurige-tocht/` voor het Stubaital. Je vult je eisen in, drukt op "Verras me met een tocht" en krijgt elke keer een andere tocht. `index.html` en `schets/` zijn niet veranderd.
- **Eisen:** aantal dagen (2 tot 9), terug bij het startpunt of maakt niet uit, hoogste bustijd, uren per dag, hoogste T, gletsjer, klettersteig en beginplaats. Past er niets, dan laat de pagina zien welke ene wijziging wel een tocht geeft.
- **`zoek.js`:** maakt kettingen van hutten uit `routes.json` en gooit weg wat niet aan de eisen voldoet. Een dag mag langs hooguit twee andere hutten lopen. De rest krijgt een score:
  - meer punten voor een rondje of hoefijzer, ruimte binnen de lijn, gelijke dagen en lopen boven 1900 m;
  - minder punten voor een stuk dubbel, een zware eerste dag, lang in de bus, asfalt en hutten die alleen op aanvraag slaapplaatsen hebben.
- **Slapen** kan alleen in hutten die volgens `info.json` slaapplaatsen hebben, of waarvan we niets weten. Almen zonder slaapplaats, onbemande hutten en "onbekend" tellen alleen als punt onderweg.
- **Dal naar hut** stond nog niet in de data. `tools/tochtplanner/dal.js` berekent die stukken vanaf 14 bushaltes in het dal, met het padennet van `router.js`.
- **Controle:** de Stubaier Höhenweg komt op plek 7 van 813 tochten van 9 dagen (tot T4, 2,5 tot 7 uur per dag). Eén tocht is nagerekend op de echte kaart en gaf vrijwel dezelfde tijden.
- **Testen:** `node tools/tochtplanner/test.js` (zoeken) en `paginatest.js` (pagina op computer en telefoon). De achtergrond is een plaatje, gemaakt met `tools/tochtplanner/kaart.js`.

## Voorstellen en open vragen
- Bustijden zijn geschat op afstand (30 km/u plus 5 minuten). De stap met echte dienstregelingen staat in #70.
- De punten van de score zijn een eerste keuze. Mark kijkt welke tochten hij echt zou lopen.
- De planner kijkt nog niet naar openingstijden; die staan alleen bij de dag.
- Victor: dit raakt aan "Tocht vinden" in de schets en aan #27. Waar moet het later komen?

## Besloten
- Mark: gebruikers kiezen zelf of ze terug willen komen bij het startpunt. Met de bus terug mag, maar niet te lang.
- Mark: eerst een issue (#70, prioriteit midden), dan testen in een aparte branch die Victor niet in de weg zit.

## Voor de volgende keer
- Score bijstellen met Marks oordeel, daarna een groter gebied en echte bustijden.
