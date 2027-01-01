# Proef: willekeurige tocht op basis van je eisen

**Wie:** Mark (met Claude) · **Datum:** 2027-01-01 · **Branch/PR:** `feature/willekeurige-tocht` (#71, hoort bij #70)

## Gedaan
- Nieuwe losse proefpagina `proef/willekeurige-tocht/`, eerst voor het Stubaital en nu voor de hele Alpen. Je vult je eisen in, drukt op "Verras me met een tocht" en krijgt elke keer een andere tocht. `index.html` en `schets/` zijn niet veranderd.
- **Eisen:** waar (hele Alpen, een land, een regio, wat op de kaart te zien is, of een beginplaats), aantal dagen (2 tot 9), terug bij het startpunt of maakt niet uit, hoogste bustijd, uren per dag, niveau (T2 tot T6), gletsjer en klettersteig. Past er niets, dan doet de pagina voorstellen.
- **`zoek.js`:** maakt kettingen van hutten uit `routes.json` en gooit weg wat niet aan de eisen voldoet. De rest krijgt een score:
  - meer punten voor een rondje of hoefijzer, ruimte binnen de lijn, gelijke dagen en lopen hoog in de bergen;
  - minder punten voor een stuk dubbel, een zware eerste dag, lang in de bus, overstappen, asfalt, hutten in lage heuvels en hutten die alleen op aanvraag slaapplaatsen hebben.
- **Echt in de bergen, bij elk niveau:** van elke route is gemeten hoeveel er door een dorp, een lage weide of de dalbodem gaat, ook in hoge dalen tot 2000 m (`dalmasker.py`). De grenzen staan bij `BERG` en `BERG5` in `zoek.js`. Bij T2 tot T4 hoogstens 1,2 km dal per dag tussen hutten, 3 km op de eerste en laatste dag, en 4 km dal plus asfalt in een tocht van 5 dagen. Bij T5 is dat 1,2, 2,5 en 3,5 km. Ook km onder 1500 m zijn begrensd. Wat binnen die grenzen valt, kost nog punten.
- **Niveau bepaalt de hele tocht:** techniek, uren, hoogtemeters en hoogte samen (`NIV` in `zoek.js`). Kies je een niveau, dan gaan de uren per dag mee; die kun je daarna zelf aanpassen. Gemeten bij de beste tochten, per dag:

  | Niveau | Uren | Omhoog | Hoogste punt van de tocht |
  |---|---|---|---|
  | T2 | ca. 3,4 | ca. 445 m | ca. 2300 tot 2600 m |
  | T3 | ca. 4,3 | ca. 570 m | ca. 2650 m (minstens 2000) |
  | T4 | ca. 5,0 | ca. 700 m | ca. 2720 m (minstens 2400) |
  | T5 | ca. 6,4 | ca. 920 m | ca. 3300 m (minstens 2900) |

- **T5 is alpineren:** gletsjers en klettersteigen gaan vanzelf aan (je kunt ze uitzetten). Minstens de helft van de dagen tussen de hutten duurt 7 tot 10 uur. Bij de tocht staat op welke dagen een gletsjer of klettersteig zit en welke uitrusting je nodig hebt. Minstens de helft van de dagen is T4 of zwaarder, met minstens één dag T5, en je slaapt gemiddeld op minstens 1900 m. Een pad wordt nooit zwaarder dan de gekozen T.
- **T6 is een eigen keuze:** boven de 3000 m, minstens één dag T6 en minstens 40% van de dagen T5 of zwaarder. Ongeveer even lang en hoog als T5, maar technischer. Bij de dag staat een waarschuwing.
- **Dal naar hut:** 5037 beginpunten (bushaltes, stations en parkeerplaatsen) met ruim 17.000 wegen naar 2652 hutten. Bij elke hut horen ook de twee dichtstbijzijnde parkeerplaatsen, want die liggen vaak hoger dan de bus.
- **Bus:** uit OpenStreetMap weten we of twee haltes een rechtstreekse lijn hebben. De reistijd is geschat op de afstand over de weg (30 km/u plus 5 minuten, en 20 minuten extra zonder rechtstreekse lijn). Taxi's en pendelbusjes tellen niet.
- **Data:** `proef/willekeurige-tocht/d/`, 23 MB in 138 vakken. In `index.json` staat per vak of er bij elk niveau tochten zijn (`rang.js`), zodat de pagina daar het eerst zoekt. De pagina laadt alleen de vakken rond de tocht.
- **Controle:** de Stubaier Höhenweg begint midden in Neustift en valt daarom af door de strenge grens voor het dal. Zonder die grens komt hij op plek 18 van 65. Van de 8 kant-en-klare tochten kan de zoeker er 4 maken, waarvan 2 alleen zonder eis aan de busterugreis. Bij de Berliner Höhenweg is niet uitgezocht waarom hij nu afvalt (vermoedelijk te veel dal aan het begin of eind). De andere drie:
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

- Door de strenge grenzen is er minder keuze. T5 van 3 dagen kan maar in een paar gebieden en T6 van 5 dagen in 5 startgebieden (in Frankrijk alleen rond La Grave, in Zwitserland geen). T5 van 5 dagen vonden we in 7 startgebieden, niet in Frankrijk. Daar ontbreken veel gletsjerroutes in OpenStreetMap, en rond de Mont Blanc loopt het begin of eind te lang door het dal.
- Voorstel: gletsjerroutes aanvullen uit Camptocamp. De lijnen van *routes* vallen daar onder ODbL, net als OpenStreetMap; *outings* niet (die zijn CC BY-NC-ND). In een steekproef van 30 routes hadden er 9 een lijn.
- Voorstel: bij T5 ook in bivakken slapen. In een proef gaf dat bij 5 dagen ongeveer twee keer zoveel tochten (210 in plaats van 104), ook in Frankrijk. Dan doet de pagina voorstellen.

## Besloten
- Mark: gebruikers kiezen zelf of ze terug willen komen bij het startpunt. Met de bus terug mag, maar niet te lang.
- Mark: eerst een issue (#70, prioriteit midden), dan testen in een aparte branch die Victor niet in de weg zit.
- Mark: de proef in het Stubaital ziet er goed uit, dus uitbreiden naar de hele Alpen.
- Mark: een tocht moet echt in de bergen liggen, bij elk niveau. De T is een indicatie van hoe zwaar de tocht is, geen bovengrens.
- Mark: het verschil tussen de niveaus moet groot zijn. T5 is echt alpineren: gletsjers en klettersteigen horen er vanzelf bij, en een dag duurt doorgaans 7 tot 10 uur.
- Mark: T5 nog strenger, en echt op het dal letten.

## Voor de volgende keer
- Score bijstellen met wat Mark en Victor vinden, en daarna echte bustijden uit dienstregelingen (#70).
