# Schets: wat de echte kaart kan, nu ook in de schets

**Wie:** Victor (met Claude) · **Datum:** 2027-01-01 · **Branch/PR:** `feature/schets-zoals-echte-kaart` (bouwt verder op `feature/schets-parkeerplaatsen`, #67)

## Gedaan
Victor vroeg om na te kijken welke functies de echte kaart (`index.html`) heeft en die in de schets (`schets/`) over te nemen.

- **Toppen en beklimmingen** (`../peaks.json`, `../climbs.json`, geometrie uit `../cg/`):
  - Rondjes vanaf zoom 9, lichter als er geen route bekend is. Met de muis erop: naam, hoogte en het aantal beklimmingen.
  - **Klik op een top:** de beklimmingen staan in het paneel Mijn tochten, op dezelfde plek als een aangeklikte hut, als er geen tocht open is (op verzoek van Victor, eerst was het een los venster). Die geven niet-passende beklimmingen gestippeld aan (volgens de filters voor moeilijkheid, gletsjer en klettersteig), met labels voor gletsjer, klettersteig, skitour en "pad stopt … m voor de top".
  - **Klik op een beklimming:** de lijn op de kaart en een hoogteprofiel, met de waarschuwing voor een skilijn of voor een pad dat stopt, en de knop **Tocht: hut → top**.
  - **Skilijn** (#66): het pad in de gewone kleur, de skilijn blauwgroen (op de kaart, in het profiel en in de legenda), met een link naar de SAC.
  - **Pad stopt voor de top:** dat stuk staat niet op de kaart. In het profiel is het lichtgrijs met "geen pad".
  - **In een tocht:** een top is een punt (id = top-id, `top:1` in `S.pts`). Op de kaart is het een bruin driehoekje. Vanaf een hut met een beklimming gebruikt de tocht die beklimming; terug naar die hut gaat over dezelfde beklimming. Anders rekent de planner tot waar het pad ophoudt, zoals `padEind` in de echte kaart.
  - In `s` van een etappe: code 40 = skilijn, 50 = geen pad (naast 30 = lift).
- **Opslaan, Link delen en GPX** in het tochtoverzicht (eerst gaven ze "werkt nog niet"):
  - **Link delen:** de link bevat dezelfde tochtcode als de echte kaart (`#deel=…`). Alleen in de schets komt er `&d=…` bij, voor etappes waar je doorloopt. Een voorgestelde tocht wordt `#voorbeeld=id`. Wie de link opent, krijgt de tocht in Mijn tochten.
  - **Opslaan** (bij een voorgestelde tocht): de tocht komt als eigen tocht in Mijn tochten, zodat je hem kunt aanpassen. Eigen tochten worden al vanzelf bewaard.
  - **GPX:** per dag een spoor, en hutten en toppen als waypoints. Het stuk zonder pad staat er niet in. Bij een skilijn staat een waarschuwing in de beschrijving.
- **Zoeken** naar een hut of top, in de kop van de kaartpagina. Het is een eigen keuzelijst (geen datalist): hoofdletters, accenten en kleine tikfouten maken niet uit ("rimpfishhorn" vindt de Rimpfischhorn), met pijltjes en Enter te kiezen. Op verzoek van Victor, die de Rimpfischhorn niet vond.
- **Luchtfoto en hellingshoek:** aan en uit met knoppen boven de zoomknoppen, met een legenda voor de hellingshoek. De lagen en het `slope://`-protocol staan in `schets/stijl.js`, overgenomen uit `index.html`.
- **Pop-ups met de muis** bij een route (hutten, T, km, ↑↓) en bij een gletsjer (jaar van de laatste bewerking in OpenStreetMap).
- **Filters → Verder:**
  - Nieuw filter: "Alleen hutten met foto".
  - Onder "Op de kaart": Huttenroutes, Bivakken en Parkeerplaatsen aan of uit. "Alle filters wissen" verandert die niet.
- **Hoogte van de hut** (filter, op verzoek van Victor): het bereik is nu 100 tot 4600 m, zodat alle hutten en bivakken erin vallen (190 tot 4554 m, de Capanna Margherita). Eerst was het 500 tot 3500 m, en vielen er 46 buiten, ook zonder filter. Staat een schuifje aan de rand, dan is er aan die kant geen grens ("alle hoogtes", "tot 3.500 m", "vanaf 2.500 m"). Opgeslagen filters met de oude randen 500 of 3500 worden omgezet.
- **Indeling van de kaart** (op verzoek van Victor):
  - "Een plek op de kaart" en een aangeklikte parkeerplaats staan in het paneel Mijn tochten, niet meer in een los venster.
  - De knoppen rechtsonder (Luchtfoto, Helling, zoom) en de legenda blijven op hun plek. Ze schuiven alleen opzij als een open paneel eroverheen zou vallen (functie `schuif`).
  - De legenda is iets doorzichtig, het i-knopje van de bronnen kleiner.
- **Tochtpaneel overzichtelijker** (Victor vond het rommelig):
  - De volgorde is nu: naam en totalen, dan **Volgende hut**, dan **Dag voor dag**, dan **Heen en terug** (parkeerplaats, route naar het dal, bus of trein), en onderaan **Tochtoverzicht**.
  - "Laatste etappe weg" is een knop "↶ Galtalm weghalen" direct onder Volgende hut, waar je kiest.
  - "Nog 4 hutten" heet nu "Toon nog 4 buurhutten". "Verder, onderweg doorlopen" heet nu "9 hutten verder weg, langs een hut onderweg", met uitleg.
- **Fijnere routelijnen** (Victor zag dat Innsbrucker Hütte → Bremer Hütte hoekig was):
  - De 843 routes in `schets/data.json` zijn door `tools/schets/build.py` vereenvoudigd, tot ongeveer een punt per 300 m. De schets neemt nu voor die routes de lijn uit `routes.json` (zoals de echte kaart), in de juiste richting.
  - De kleuren per stuk gaan naar verhouding mee. Innsbrucker → Bremer heeft nu 123 punten in plaats van 34.
  - `routes.json` zelf is ook licht vereenvoudigd (ongeveer 10 punten per km). Van dichtbij volgt de lijn het pad dus nog niet bocht voor bocht, net als op de echte kaart.
- **Routelijn over het pad** (Victor zag na het vorige stuk nog steeds een hoekige lijn):
  - Ook `routes.json` heeft maar ongeveer 10 punten per km.
  - Een standaardroute in je tocht wordt nu op de achtergrond opnieuw uitgerekend over de paden (`fijn()` met router.js). Dat gebeurt langs dezelfde route, in stukken van ongeveer 1,5 km, en verandert alleen de lijn: tijd, km en moeilijkheid blijven.
  - Wijkt de nieuwe lijn meer dan 120 m af, of is hij veel langer, dan blijft de oude. Innsbrucker → Bremer gaat zo van 123 naar ongeveer 1700 punten.
- **Dubbele hutten** (Victor zag de Magdeburger Hütte twee keer bij Volgende hut):
  - In `huts.json` staan 39 hutten twee keer. Het zijn twee OpenStreetMap-objecten, een punt en een gebouw, met dezelfde naam en vlak bij elkaar, elk met hun eigen routes.
  - De schets voegt bij het laden hutten met dezelfde naam op minder dan 150 m samen (36 stuks). Routes die daardoor dubbel zijn, doen niet meer mee, maar blijven in de lijst, zodat opgeslagen tochten blijven werken.
  - **Voorstel:** dit ook oplossen in de data van de echte kaart (`build_data3.py`), daar staan ze er ook dubbel in.
- **Tocht vanaf een P** (op verzoek van Victor):
  - Begin je een tocht met "Tocht vanaf hier" bij een parkeerplaats, dan is die P ook de parkeerplaats van de tocht, met naam en prijs (`pkn`). Het beginpunt heet naar de P.
  - "Heen en terug" staat dan al in het paneel voordat er een etappe is. Kies je later een P met "Verplaatsen", dan gaan naam en prijs mee.
- **Knoppen rechtsonder compacter** (Victor vond ze rommelig, vooral naast een open paneel):
  - Eén kolom van 42 px breed: een knop **Kaartlagen**, dan **+/−** samen in één knop, dan **Alles** als pictogram.
  - Kaartlagen opent een klein menu met schakelaars voor Luchtfoto en Hellingen, en is donker als er een laag aan staat. Het menu gaat dicht bij een klik ernaast of met Esc.
  - De kolom is ongeveer de helft zo hoog als eerst.
- **Inzoomen naast de panelen** (Victor: een geopende tocht viel onder Mijn tochten):
  - `padK` meet nu de open panelen en de legenda. De kaart zoomt in op het vrije deel: links van Mijn tochten, rechts van de filters en boven de legenda. Op een telefoon is dat boven het paneel.
  - Dat geldt voor alles wat inzoomt: tocht openen, beklimming, Alles.
- **Bekijken, bewerken, opslaan** (op verzoek van Victor):
  - Een tocht uit Mijn tochten open je eerst om te **bekijken** (`S.zien`). Je ziet naam, regio en land, dagen, km, uren, omhoog en omlaag, hoogste T, hoogste punt, prijs, gletsjer en klettersteig, en dag voor dag.
  - De knop **Bewerken** zet hem in bewerken, met een kopie (`S.kopie`). Daarna kies je **Opslaan**, of **Annuleren** om terug te gaan naar de kopie.
  - Een nieuwe tocht is eerst niet opgeslagen. Hij heeft **Opslaan** en **Weggooien**, en in de lijst staat "niet opgeslagen".
  - Het Tochtoverzicht toont alleen opgeslagen tochten (`ok`). Tochten die al bestonden, gelden als opgeslagen. Een ingelezen link en een voorgestelde tocht die je opslaat, zijn ook meteen opgeslagen.
- **Bronvermelding dicht bij het laden** (op verzoek van Victor): MapLibre klapt hem op een breed scherm vanzelf open. De schets klapt hem dicht; met het i-knopje gaat hij open.
- **Prijslijst van de hut** (`../prices.json`) in het venster "Alle gegevens", uitklapbaar.
- **Legenda:** gletsjer, skitour (winter) en klettersteig erbij.
- **Getest in headless Firefox** (computer en telefoon):
  - **Toppen:** Habicht (Stubai) met de Innsbrucker Hütte, heen en terug. Rimpfischhorn met skilijn. Habicht (Kaunertal) met "pad stopt".
  - **Opslaan, link en GPX:** een voorgestelde tocht opslaan; een link met een top inlezen; de GPX zonder het punt op de top.
  - **Zoeken:** Nadelhorn en Franz-Senn-Hütte.
  - **Pop-ups, lagen en filters:** pop-up bij een route en bij een gletsjer, luchtfoto en helling aan en uit, de schakelaars.
  - De parkeerplaatsen van #67 werken nog.
  - Geen fouten in de console.

## Niet overgenomen
- **3D:** de schets tekent hutten en tochten op een plat vlak boven de kaart. Als de kaart kantelt, kloppen die niet meer.
- **Kant-en-klare tochten (`classics.json`):** de schets heeft zijn eigen voorgestelde tochten.

## Voorstellen en open vragen
- Bij het bijpraten viel op dat de echte kaart in headless Firefox op "Kaart laden…" blijft staan. De tegels van het reliëf (`dem`) blijven daar steeds herladen. Dat gebeurt ook met een versie van vóór #66. Victor ziet het ook in zijn eigen browser; dat is nog niet opgelost.

## Besloten
- —

## Voor de volgende keer
- —
