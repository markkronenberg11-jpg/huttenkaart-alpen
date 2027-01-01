# Schets: met de bus terug, en langs de weg lopen

**Wie:** Victor (met Claude) · **Datum:** 2027-01-01 · **Branch/PR:** `feature/schets-openbaar-vervoer`

## Gedaan
- **Bushaltes en stations op de kaart** (vanaf zoom 13), uit de laag `poi` van OpenFreeMap. Ze hebben een eigen pictogram (groen voor de bus, paars voor de trein), een schakelaar in de filters ("Bushaltes en stations") en een plek in de legenda.
  - Met de muis erop zie je de naam.
  - Klik je erop met een open tocht, dan loop je erheen en wordt de halte het eindpunt.
  - Klik je erop zonder tocht, dan kun je er een tocht beginnen ("Kom je met de bus?").
- **Terug naar het dal** (Heen en terug, bij het bewerken). De knop **Naar een bushalte of station** zoekt de haltes binnen 8 km en rekent ernaartoe.
  - Je ziet de vier die je het snelst bereikt, met looptijd, km, omlaag, hoeveel langs de weg en of er een tunnel in zit. Eén klik voegt het stuk toe.
  - "Naar het dorp" (het oude "Route naar het dal") blijft.
- **Met de bus terug naar je auto.** Eindigt de tocht bij een halte, dan opent een link de reisplanner van Google Maps met de bus of trein van die halte naar je parkeerplaats, of naar het begin als er geen P is. Staat de auto op minder dan 300 m, dan staat er "Je auto staat vlakbij". Dit staat zowel bij het bewerken als bij het bekijken.
- **Langs de weg lopen.** De router vermeed wegen sterk: een tertiaire weg telde ×2,2 en een primaire ×4, en tunnels deden niet mee.
  - Van de bushalte Breitlahner naar Ginzling werd dat 16 km over de bergen, terwijl het langs de weg 4,8 km is.
  - `router.js` heeft nu een optie `weg` (alleen de schets gebruikt die): wegen tellen ×1,05 tot ×1,6, en een tunnel van een gewone weg mag mee (×1,5).
  - De schets toont bij zo'n stuk "x km langs de weg", en een waarschuwing bij een tunnel.
  - **De echte kaart rekent zonder deze optie precies als eerst** (gecontroleerd: Breitlahner → Ginzling geeft daar nog 16,35 km).
- `router.js` heeft ook `stops(punt, km)`, die bushaltes en stations zoekt in de OpenFreeMap-tegels van z14.
- **Getest** in headless Firefox. Vanaf de Berliner Hütte:
  - De vier haltes zijn Abzw. Gh Breitlahner (3:05 uur, 9,1 km, langs de Alpenrose), Kaserleralm, Abzw. Gh Rosshag en Gh Leitenhof.
  - Na het kiezen eindigt de tocht bij de halte, met een buslink naar de P in Mayrhofen.
  - Op de kaart klikken op de halte Stausee loopt erheen, met een waarschuwing voor de tunnels.
  - De andere 71 controles slagen nog.

- **Tweede ronde** (Victor):
  - **P's en haltes alleen als je ze nodig hebt:** zolang je nog geen route hebt, of als je een parkeerplaats aangeeft (`nodig()`). De filterschakelaars werken daarbovenop.
  - **Voorgestelde haltes op de kaart:** genummerd (1–4, net als in de lijst), met de looproute erheen als stippellijn. De kaart zoomt erop in, en je kiest ze ook met een klik op de kaart.
  - **Waar de bus rijdt:** eindigt de tocht bij een halte, dan haalt de schets uit OpenStreetMap (Overpass API, open en zonder sleutel) de lijnen op die daar stoppen. Hij neemt de lijn die daarna het dichtst bij je auto komt, of bij het begin.
  - Op de kaart staat het stuk van instappen tot uitstappen, met een bordje "Uitstappen: …" en een stippellijn naar je auto. In het paneel staat bijvoorbeeld: "Bus 4102 (Schlegeis, Stausee – Mayrhofen, Bahnhof): instappen bij Abzw. Gh Breitlahner, uitstappen bij Mayrhofen, Umfahrungsstraße Spar, dan 420 m lopen naar je auto."
  - Er is geen dienstregeling; daarvoor blijft de link naar Google Maps.
  - **Uitstaphalte op looptijd:** de schets nam eerst de halte die hemelsbreed het dichtst bij je doel lag. Bij Finkenberg was dat Abzw. Hochsteg, maar dat is 2,8 km lopen, omdat je de kloof van de Tuxbach over moet. Nu rekent de schets voor de vijf dichtstbijzijnde haltes langs de lijn de wandeling uit (langs de weg mag) en neemt de snelste: Mayrhofen Stillupklamm, 2,1 km (1:00 uur). Die wandeling staat op de kaart.
  - Overpass wordt alleen gevraagd als een tocht bij een halte eindigt, één keer per halte en bestemming.

## Voorstellen en open vragen
- Moet de echte kaart ook langs de weg mogen lopen (optie `weg` in `router.js`)? Zie issue #73.
- Er is geen dienstregeling: de link gaat naar Google Maps. Een open bron met dienstregelingen zonder sleutel heb ik niet gevonden.
- Bushaltes komen uit de OpenFreeMap-tegels. Bij ver uitzoomen laat OpenFreeMap er minder zien, daarom pas vanaf zoom 13.

## Voor de volgende keer
- Ook aan het begin een halte voorstellen ("Met de bus naar het begin").
