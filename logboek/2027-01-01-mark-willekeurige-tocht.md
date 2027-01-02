# Proef: willekeurige tocht op basis van je eisen

**Wie:** Mark (met Claude) · **Datum:** 2027-01-01 · **Branch/PR:** `feature/willekeurige-tocht` (#71, hoort bij #70)

## Gedaan
- Nieuwe losse proefpagina `proef/willekeurige-tocht/`, eerst voor het Stubaital en nu voor de hele Alpen. Je vult je eisen in, drukt op "Verras me met een tocht" en krijgt elke keer een andere tocht. `index.html` en `schets/` zijn niet veranderd.
- **Drie keuzes:** *Huttentocht* (T2 tot T6), *Combinatie* (van hut naar hut met 1 of meer toppen: T voor de looproutes, graad voor de toppen) en *Bergbeklimmen* (één vaste hut, elke dag een andere top boven de 3000 m).
- **Graad van de toppen:** F, PD of AD, zoals Camptocamp die geeft. Toppen zonder graad doen niet mee. Dit kan nu in de hele Alpen: 368 toppen (Frankrijk 204, Zwitserland 108, Italië 76, Oostenrijk 12; een top op de grens telt bij beide landen), 2.778 topdagen vanuit een hut. Een topdag duurt hoogstens 11 uur. Controle: `bergtest.js`.
- **Paarse lijnen:** alleen de stukken van Camptocamp in de gekozen tocht. Alle routes tegelijk tonen was te druk.
- **Nieuwe opzet, schets in `proef/tocht-op-maat/`:** vijf vragen in gewone taal (dagen, waar, wanneer, wat past bij jou, auto of trein). Dan de tocht die het best past met twee alternatieven, per dag uitgewerkt met hut, prijs, links, waarschuwingen en GPX. Past er niets, dan laat hij één wens los en zegt welke. Gebruikt de zoeker en data van de eerste proef. Met "Verras me" krijg je steeds een willekeurige tocht die bij de antwoorden past. Toppen zitten er nog niet in. Controle: `maattest.js`.
- **Eisen:** waar (hele Alpen, een land, een regio, wat op de kaart te zien is, of een beginplaats), aantal dagen (2 tot 9), terug bij het startpunt of maakt niet uit, hoogste bustijd, uren per dag, niveau, gletsjer en klettersteig. Past er niets, dan doet de pagina voorstellen.
- **`zoek.js`:** maakt kettingen van hutten uit `routes.json` en gooit weg wat niet aan de eisen voldoet. De rest krijgt een score:
  - meer punten voor een rondje of hoefijzer, ruimte binnen de lijn, gelijke dagen en lopen hoog in de bergen;
  - minder punten voor een stuk dubbel, een zware eerste dag, lang in de bus, overstappen, asfalt, hutten in lage heuvels en hutten die alleen op aanvraag slaapplaatsen hebben.
- **Echt in de bergen, bij elk niveau:** van elke route is gemeten hoeveel er door een dorp, een lage weide of de dalbodem gaat, ook in hoge dalen tot 2000 m (`dalmasker.py`). De grenzen staan bij `BERG` en `BERG5` in `zoek.js`. Bij T2 tot T4 hoogstens 1,2 km dal per dag tussen hutten, 3 km op de eerste en laatste dag, en 4 km dal plus asfalt in een tocht van 5 dagen. Bij T5 en T6 mag een dag tussen hutten 2,2 km dal hebben en de eerste en laatste dag 3,2 km, maar in totaal hoogstens 3,5 km. Dalen boven 1500 m tellen alleen mee binnen 1,5 km van een dorp of gehucht, dus een leeg gletsjerdal niet. Ook km onder 1500 m zijn begrensd. Wat binnen die grenzen valt, kost nog punten.
- **Niveau bepaalt de hele tocht:** techniek, uren, hoogtemeters en hoogte samen (`NIV` in `zoek.js`). Kies je een niveau, dan gaan de uren per dag mee; die kun je daarna zelf aanpassen. Gemeten bij de beste tochten, per dag:

  | Niveau | Uren | Omhoog | Hoogste punt van de tocht |
  |---|---|---|---|
  | T2 | ca. 3,4 | ca. 445 m | ca. 2300 tot 2600 m |
  | T3 | ca. 4,3 | ca. 570 m | ca. 2650 m (minstens 2000) |
  | T4 | ca. 5,0 | ca. 700 m | ca. 2720 m (minstens 2400) |
  | T5 | ca. 6,4 | ca. 920 m | ca. 3300 m (minstens 2900) |

- **T5 is alpineren:** gletsjers en klettersteigen gaan vanzelf aan (je kunt ze uitzetten). Minstens de helft van de dagen tussen de hutten duurt 7 tot 10 uur. Bij de tocht staat op welke dagen een gletsjer of klettersteig zit en welke uitrusting je nodig hebt. Minstens de helft van de dagen is T4 of zwaarder, met minstens één dag T5, en je slaapt gemiddeld op minstens 1900 m. Een pad wordt nooit zwaarder dan de gekozen T.
- **T6 is een eigen keuze:** boven de 3000 m, minstens één dag T6 en minstens 40% van de dagen T5 of zwaarder. Ongeveer even lang en hoog als T5, maar technischer. Bij de dag staat een waarschuwing.
- **Bivak:** bij T5 en T6 kun je "Bivak mag" aanzetten (staat standaard uit). Bij die nacht staat dat er niemand is en dat je eten en een slaapzak meeneemt. De eerste en laatste nacht zijn nog altijd in een gewone hut, want van bivakken is de weg uit het dal niet berekend.
- **Camptocamp:** 2.369 routes met een lijn opgehaald in de hele Alpen, binnen 8 km van een hut boven 1300 m. Dat gaf 590 verbindingen tussen hutten (`camptocamp.py`, rekent per blok). Alleen *routes* gebruikt (ODbL en CC BY-SA), geen *outings* (CC BY-NC-ND). Bij de tocht staat de bron met een link per dag.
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

- Door de strenge grenzen is er minder keuze. T5 van 3 dagen kan maar in een paar gebieden en T6 van 5 dagen is er in 7 startgebieden (8 met bivak), T5 van 5 dagen in 9 (11 met bivak). In Frankrijk vonden we 21 T6-tochten van 4 tot 7 dagen, 34 met bivak; T5 lukt daar alleen met bivak (2). Daar ontbreken veel gletsjerroutes in OpenStreetMap, en rond de Mont Blanc loopt het begin of eind te lang door het dal.
- In Oostenrijk staan weinig routes met een lijn op Camptocamp (12 toppen). Daar is een andere bron nodig. De gewone huttenkaart kent deze routes nog niet.
- De lijnen van Camptocamp zijn door gebruikers getekend en automatisch aan elkaar gekoppeld. Ze zijn niet stuk voor stuk nagekeken.

## Besloten
- Mark: gebruikers kiezen zelf of ze terug willen komen bij het startpunt. Met de bus terug mag, maar niet te lang.
- Mark: eerst een issue (#70, prioriteit midden), dan testen in een aparte branch die Victor niet in de weg zit.
- Mark: de proef in het Stubaital ziet er goed uit, dus uitbreiden naar de hele Alpen.
- Mark: een tocht moet echt in de bergen liggen, bij elk niveau. De T is een indicatie van hoe zwaar de tocht is, geen bovengrens.
- Mark: het verschil tussen de niveaus moet groot zijn. T5 is echt alpineren: gletsjers en klettersteigen horen er vanzelf bij, en een dag duurt doorgaans 7 tot 10 uur.
- Mark: T5 nog strenger, en echt op het dal letten.
- Mark: T6 als eigen keuze, bivak als keuze bij T5 en T6, en routes van Camptocamp toevoegen.
- Mark: T5 en T6 zijn beklimmingen van bergen. Huttentocht en bergbeklimmen worden aparte keuzes, met Combinatie ertussenin.
- Mark: niet alle paarse lijnen tegelijk, T5 en T6 terug bij Huttentocht. De opzet gaat terug naar de tekentafel, want het moet bruikbaar zijn voor gebruikers. Tot dan niet verder bouwen.
- Mark: het moet voor iedereen zijn, onervaren en ervaren. Je moet snel een kant-en-klare route krijgen op basis van wat je wilt.

## Voor de volgende keer
- Score bijstellen met wat Mark en Victor vinden, en daarna echte bustijden uit dienstregelingen (#70).
