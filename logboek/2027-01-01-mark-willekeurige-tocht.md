# Proef: willekeurige tocht op basis van je eisen

**Wie:** Mark (met Claude) · **Datum:** 2027-01-01 · **Branch/PR:** `feature/willekeurige-tocht` (#71, hoort bij #70)

## Gedaan
- Nieuwe losse proefpagina `proef/willekeurige-tocht/`, eerst voor het Stubaital en nu voor de hele Alpen. Je vult je eisen in, drukt op "Verras me met een tocht" en krijgt elke keer een andere tocht. `index.html` en `schets/` zijn niet veranderd.
- **Eisen:** waar (hele Alpen, een land, een regio, wat op de kaart te zien is, of een beginplaats), aantal dagen (2 tot 9), terug bij het startpunt of maakt niet uit, hoogste bustijd, uren per dag, niveau (T2 tot T5), gletsjer en klettersteig. Past er niets, dan doet de pagina voorstellen.
- **`zoek.js`:** maakt kettingen van hutten uit `routes.json` en gooit weg wat niet aan de eisen voldoet. De rest krijgt een score:
  - meer punten voor een rondje of hoefijzer, ruimte binnen de lijn, gelijke dagen en lopen hoog in de bergen;
  - minder punten voor een stuk dubbel, een zware eerste dag, lang in de bus, overstappen, asfalt, hutten in lage heuvels en hutten die alleen op aanvraag slaapplaatsen hebben.
- **Echt in de bergen, bij elk niveau:** van elke route is gemeten hoeveel er door een dorp, een lage weide of de dalbodem gaat (`dalmasker.py`). Tussen hutten mag dat hoogstens 1,5 km per dag zijn, op de eerste en laatste dag hoogstens 4 km, en in totaal 4,5 km (bij 6 dagen of meer 0,8 km per dag). Je slaapt op minstens 1300 m en gemiddeld op minstens 1550 m. Wat binnen die grenzen valt, kost nog punten.
- **Niveau als richtpunt:** T4 geeft minstens twee dagen T4 (bij minder dan 5 dagen één), T5 minstens één dag T5 en samen met T4 minstens 40% van de dagen. Zwaarder dan het gekozen niveau wordt het nooit. Gemiddeld per dag: T2 1,9; T3 2,5; T4 3,0; T5 3,2.
- **Dal naar hut:** 5037 beginpunten (bushaltes, stations en parkeerplaatsen) met ruim 17.000 wegen naar 2652 hutten. Bij elke hut horen ook de twee dichtstbijzijnde parkeerplaatsen, want die liggen vaak hoger dan de bus.
- **Bus:** uit OpenStreetMap weten we of twee haltes een rechtstreekse lijn hebben. De reistijd is geschat op de afstand over de weg (30 km/u plus 5 minuten, en 20 minuten extra zonder rechtstreekse lijn). Taxi's en pendelbusjes tellen niet.
- **Data:** `proef/willekeurige-tocht/d/`, 23 MB in 138 vakken. In `index.json` staat per vak of er bij elk niveau tochten zijn (`rang.js`), zodat de pagina daar het eerst zoekt. De pagina laadt alleen de vakken rond de tocht.
- **Controle:** de Stubaier Höhenweg komt op plek 9 van 77. Van de 8 kant-en-klare tochten kan de zoeker er 4 maken, waarvan 2 alleen zonder eis aan de busterugreis. Bij de Berliner Höhenweg is niet uitgezocht waarom hij nu afvalt (vermoedelijk te veel dal aan het begin of eind). De andere drie:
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

- In Frankrijk komt er met T5 en zonder gletsjer of klettersteig geen tocht van 5 dagen uit. Dan doet de pagina voorstellen.

## Besloten
- Mark: gebruikers kiezen zelf of ze terug willen komen bij het startpunt. Met de bus terug mag, maar niet te lang.
- Mark: eerst een issue (#70, prioriteit midden), dan testen in een aparte branch die Victor niet in de weg zit.
- Mark: de proef in het Stubaital ziet er goed uit, dus uitbreiden naar de hele Alpen.
- Mark: een tocht moet echt in de bergen liggen, bij elk niveau. De T is een indicatie van hoe zwaar de tocht is, geen bovengrens.

## Voor de volgende keer
- Score bijstellen met wat Mark en Victor vinden, en daarna echte bustijden uit dienstregelingen (#70).
