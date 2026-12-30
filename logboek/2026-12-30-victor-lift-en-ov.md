# 2026-12-30 · Victor · Liften en openbaar vervoer in de tochtplanner

## Wat gedaan

Een eerste stap voor issue #5 (bus, trein en bergbanen), in de echte kaart (`index.html`, `router.js`).

- **Liften in de routeplanner:**
  - In de tochtplanner staat nu een vinkje "Liften gebruiken". Het staat standaard uit en wordt bewaard in localStorage `hk4-tl`.
  - Staat het aan, dan gebruikt `router.js` gondels, kabelbanen en stoeltjesliften uit de laag `aerial` in `o/`. Sleepliften en goederenliften doen niet mee.
  - **Rijtijd:** 6 minuten wachten plus de lengte gedeeld door de snelheid: 5 m/s voor een gondel of kabelbaan, 2,5 m/s voor een stoeltjeslift. Een lift mag omhoog en omlaag.
  - **Lift samenstellen:** de stukken van één lift liggen in verschillende tegels en worden samengevoegd. De twee verste punten zijn de stations. Ligt een station aan de rand van het geladen gebied, dan doet de lift niet mee.
  - **Station en pad:** elk station wordt met een kort stuk lopen (hoogstens 200 m) verbonden met elk stuk padennet in de buurt. Anders hangt een station soms aan een los stukje pad.
  - Het geldt alleen voor stukken die over de paden berekend worden (eigen route, vrije punten, "Altijd de snelste weg"). Standaardroutes tussen hutten blijven zoals ze zijn.
  - **In de etappe:** km, ↑ en ↓ zijn alleen het lopen. De rijtijd telt mee in de tijd. De etappe krijgt het label "met lift" en een regel met de naam van de lift, omhoog of omlaag, en de tijd.
  - Op de kaart is de lift gestippeld (laag `t-lift`).
- **Terug naar het dal:**
  - Als de tocht bij een hut eindigt, zoekt de knop naar dorpen en gehuchten binnen 8 km. Dat gebeurt met het nieuwe `PathRouter.places`, op basis van de laag `place` van OpenFreeMap.
  - Hij rekent de 6 dichtstbijzijnde uit, met liften als die aanstaan, en voegt de snelste toe als laatste dag ("terug naar het dal").
- **Met bus of trein:** onder de tocht staan links naar de reisplanner van Google Maps (`travelmode=transit`, zonder sleutel). Eén link gaat naar het begin; als het eind ergens anders ligt, gaat een tweede van het eind terug naar het begin. We rekenen zelf geen dienstregeling uit.
- **Kleur:** de gele melding in de tochtplanner had in donkere modus lichte tekst; die is nu donker.
- **Getest in headless Firefox:**
  - Neustift → Elferhütte zonder liften: 7,1 km. Met liften: 1,7 km lopen plus de Panoramabahn Elfer.
  - Terug naar het dal gaat naar Neustift im Stubaital, 0:50 uur met de lift.
  - Een kant-en-klare tocht zonder liften werkt nog zoals eerst.

## Voorstellen en open vragen

- **CLAUDE.md:** daar moeten de nieuwe localStorage-sleutel `hk4-tl`, `PathRouter.places` en de laag `t-lift` bij. Dat kan alleen in een eigen pull request, met akkoord van allebei.
- **Bus- en treinhaltes** staan nog niet op de kaart. Dat is de volgende stap voor #5.
- **Rijtijden zijn geschat.** Er staat niet bij of een lift in de zomer rijdt; de tekst onder de links zegt dat je dat zelf moet nakijken.

## Besluiten

- Victor koos: liften in de planner en een link naar de reisplanner, nog zonder haltes. De link gaat naar Google Maps.
