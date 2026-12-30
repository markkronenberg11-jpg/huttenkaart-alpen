# 2026-12-30 · Victor · Schets: vrije routes, liften, dal en bus/trein

## Wat gedaan

Victor besloot dat de schets voortaan de echte kaart volgt, en nooit andersom. In deze branch komen de vrije routes van Mark (#54) en de liften, het dal en bus/trein (#62) in de tochtplanner van de schets (`schets/index.html`). De schets gebruikt daarvoor `../router.js`.

- **Punten:** een plek op de kaart, een station van een lift of een dorp in het dal wordt een punt `@lat,lon`.
  - Punten staan in `S.pts` (localStorage `schets3`) en in `D.huts`, maar niet-opsombaar. De lijsten van hutten, de filters en de tellingen zien ze dus niet.
  - Bij een punt slaap je niet; je loopt door.
- **Etappe over de paden:** zo'n etappe is `[-1, 0, doorlopen, etappe]` in `plan`. De etappe zelf staat erin, met geometrie, km, ↑, ↓, tijd, T en eventueel een lift, omdat `router.js` hem in de browser uitrekent. De functie is `padLeg`.
- **Tocht vanaf hier:** klik op een lege plek op de kaart, zonder open tocht, en kies "Tocht vanaf hier". Het begin komt op het dichtstbijzijnde pad, met de naam van het dorp in de buurt.
- **Plek aanklikken:** met een open tocht gaat de tocht over de paden naar die plek.
- **Hut aanklikken:** de hut is geen keuze en er is ook geen weg over standaardroutes? Dan rekent de planner over de paden. In de pop-up staat nu ook de knop **Over de paden**.
- **Slepen** (met de muis): sleep de lijn van je tocht naar een ander pad. Er komt een wit punt bij en de route gaat daarlangs.
- **Punt weghalen:** klik op een wit punt; de twee stukken ernaast worden één stuk.
- **Liften:** standaard loop je, zoals op de echte kaart.
  - **Klik op de lift:** je loopt naar het dichtstbijzijnde station en gaat met de lift naar het andere.
  - **Voorstel:** onder de tocht staat "Sneller met de lift naar X" als een lift minstens een kwartier scheelt, met de knop **Met de lift**.
  - Op de kaart is de lift gestippeld. In het paneel en het tochtoverzicht staan de naam en de rijtijd erbij.
- **Terug naar het dal:** de snelste weg over de paden naar een dorp binnen 8 km.
- **Bus en trein:** links naar de reisplanner van Google Maps, in het paneel en in het tochtoverzicht.
- **Lift in het hoogteprofiel** (op verzoek van Victor):
  - Het stuk met de lift is een lichtblauw vlak, met een gestippelde kabel van station naar station en de tekst "Lift: naam (soort)".
  - In de legenda staat "lift" als de tocht een lift heeft.
  - De lift heeft in `s` de nieuwe code 30: geen moeilijkheid en niet geschat. Daardoor kleurt de kaart de stukken lopen ook op de goede plek.
- "1 dagen" is nu "1 dag" op drie plekken.
- **Getest in headless Firefox (met een nieuw testprofiel, omdat localStorage in het oude kapot was):**
  - Begin in Neustift en Elferhütte over de paden: 7,1 km, 4:20 uur.
  - Het voorstel Met de lift geeft 1:05 uur met de Panoramabahn Elfer.
  - Een klik op de lift op de kaart werkt.
  - Terug naar het dal werkt.
  - Een punt erbij door slepen, en weer weghalen, werken.
  - Na herladen staat alles er nog.
  - Gewone planning met standaardroutes (Franz-Senn-Hütte → Starkenburger Hütte) werkt zoals eerst.

## Voorstellen en open vragen

- **Slepen op de telefoon:** werkt nog niet. Op de echte kaart tik je eerst op de lijn en versleep je dan het witte punt.
- **Hoogteprofiel:** het profiel van een dag met een lift telt de lift mee in de afstand, maar de km in de cijfers zijn alleen het lopen.

## Besluiten

- De schets volgt de echte kaart: wijzigingen in de kaart of de tochtplanner van `index.html` komen ook in de schets. Andersom niet.
