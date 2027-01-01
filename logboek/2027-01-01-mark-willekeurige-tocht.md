# Proef: willekeurige tocht op basis van je eisen

**Wie:** Mark (met Claude) · **Datum:** 2027-01-01 · **Branch/PR:** `feature/willekeurige-tocht` (#71, hoort bij #70)

## Gedaan
- Nieuwe losse proefpagina `proef/willekeurige-tocht/`, eerst voor het Stubaital en nu voor de hele Alpen. Je vult je eisen in, drukt op "Verras me met een tocht" en krijgt elke keer een andere tocht. `index.html` en `schets/` zijn niet veranderd.
- **Eisen:** waar (hele Alpen, een land, een regio, wat op de kaart te zien is, of een beginplaats), aantal dagen (2 tot 9), terug bij het startpunt of maakt niet uit, hoogste bustijd, uren per dag, hoogste T, gletsjer en klettersteig. Past er niets, dan doet de pagina voorstellen.
- **`zoek.js`:** maakt kettingen van hutten uit `routes.json` en gooit weg wat niet aan de eisen voldoet. De rest krijgt een score:
  - meer punten voor een rondje of hoefijzer, ruimte binnen de lijn, gelijke dagen en lopen hoog in de bergen;
  - minder punten voor een stuk dubbel, een zware eerste dag, lang in de bus, overstappen, asfalt, hutten in lage heuvels en hutten die alleen op aanvraag slaapplaatsen hebben.
- **Dal naar hut:** 4026 beginpunten (bushaltes, stations en parkeerplaatsen) met bijna 16.000 wegen naar 2929 hutten. Een parkeerplaats komt erbij als die duidelijk dichterbij ligt dan de bus.
- **Bus:** uit OpenStreetMap weten we of twee haltes een rechtstreekse lijn hebben. De reistijd is geschat op de afstand over de weg (30 km/u plus 5 minuten, en 20 minuten extra zonder rechtstreekse lijn). Taxi's en pendelbusjes tellen niet.
- **Data:** `proef/willekeurige-tocht/d/`, 22 MB in 138 vakken. De pagina laadt alleen de vakken rond de tocht.
- **Controle:** de Stubaier Höhenweg komt op plek 9 van 893. Van de 8 kant-en-klare tochten kan de zoeker er 5 maken. De andere drie:
  - Alta Via 1 duurt langer dan de grens van 9 dagen;
  - de Venediger Höhenweg eindigt bij een hut die verder dan 6 uur van het dal ligt;
  - bij de Lechtaler Höhenweg lopen sommige dagen te lang over hetzelfde pad.
- **Testen:** `node tools/tochtplanner/test.js` (zoeken) en `paginatest.js` (computer en telefoon). Data opnieuw maken: zie de uitleg bovenin `tools/tochtplanner/haltes.py`.

## Voorstellen en open vragen
- **Slapen:** in Italië, Zwitserland en Frankrijk is nog niet nagekeken of je in elke hut echt kunt slapen. Dat staat dan bij de dag.
- In Duitsland zijn nog geen tochten, omdat daar te weinig hutten in de data staan.
- De planner kijkt nog niet naar openingstijden; die staan alleen bij de dag.
- `stijl.js` is een kopie van `schets/stijl.js`. Verandert de kaartstijl, dan moet die hier ook mee.
- Victor: dit raakt aan "Tocht vinden" in de schets en aan #27. Waar moet het later komen?

## Besloten
- Mark: gebruikers kiezen zelf of ze terug willen komen bij het startpunt. Met de bus terug mag, maar niet te lang.
- Mark: eerst een issue (#70, prioriteit midden), dan testen in een aparte branch die Victor niet in de weg zit.
- Mark: de proef in het Stubaital ziet er goed uit, dus uitbreiden naar de hele Alpen.

## Voor de volgende keer
- Score bijstellen met wat Mark en Victor vinden, en daarna echte bustijden uit dienstregelingen (#70).
