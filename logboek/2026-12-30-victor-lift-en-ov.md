# 2026-12-30 · Victor · Liften en openbaar vervoer in de tochtplanner

## Wat gedaan

Een eerste stap voor issue #5 (bus, trein en bergbanen), in de echte kaart (`index.html`, `router.js`).

- **Liften, op verzoek van Victor zonder vinkje:** de planner loopt standaard over de paden. Een lift neemt hij alleen als je daarvoor kiest.
  - **Klik op een lift** op de kaart (laag `o-aerial`, alleen gondel, kabelbaan, stoeltjeslift en gemengde lift). Je loopt dan van je laatste punt naar het dichtstbijzijnde station, en gaat met de lift naar het andere station. Daarna klik je waar je heen loopt.
  - **Voorstel bij een etappe:** na het tekenen rekent de planner per etappe zonder lift ook de weg met liften uit. Is die minstens een kwartier sneller, dan staat bij de tocht "Sneller met de lift naar X: …", met een knop **Met de lift**.
  - **Tochtcode:** nieuw teken `^`. `^@lat,lon` betekent: met de lift naar dit punt, het station. Een lift wordt dus `@dalstation|^@bergstation`. De naam, de soort en de rijtijd zoekt `PathRouter.liftsNear` op in de laag `aerial`.
  - **Rijtijd:** 6 minuten wachten plus de lengte gedeeld door de snelheid: 5 m/s voor een gondel of kabelbaan, 2,5 m/s voor een stoeltjeslift. Sleepliften en goederenliften doen niet mee.
  - **Lift samenstellen:** de stukken van één lift liggen in verschillende tegels en worden samengevoegd. De twee verste punten zijn de stations. Elk station wordt verbonden met elk stuk padennet binnen 200 m.
  - **In de etappe:** km, ↑ en ↓ zijn alleen het lopen. De rijtijd telt mee in de tijd. De etappe krijgt het label "met lift" en een regel met de naam van de lift.
  - Op de kaart is de lift gestippeld (laag `t-lift`). De stations zijn witte tussenpunten; klik je erop, dan haal je ze weg.
- **Terug naar het dal:**
  - Als de tocht bij een hut eindigt, zoekt de knop naar dorpen en gehuchten binnen 8 km. Dat gebeurt met het nieuwe `PathRouter.places`, op basis van de laag `place` van OpenFreeMap.
  - Hij rekent de 6 dichtstbijzijnde uit, met liften als die aanstaan, en voegt de snelste toe als laatste dag ("terug naar het dal").
- **Met bus of trein:** onder de tocht staan links naar de reisplanner van Google Maps (`travelmode=transit`, zonder sleutel). Eén link gaat naar het begin; als het eind ergens anders ligt, gaat een tweede van het eind terug naar het begin. We rekenen zelf geen dienstregeling uit.
- **Kleur:** de gele melding in de tochtplanner had in donkere modus lichte tekst; die is nu donker.
- **Getest in headless Firefox:**
  - Neustift → Elferhütte: eerst 7,1 km, 4:20 uur. Het voorstel noemt de Panoramabahn Elfer, 1:05 uur. Met de lift wordt het 1,7 km lopen plus de gondel.
  - Een klik op de Panoramabahn Elfer op de kaart geeft lopen naar het dalstation plus de gondel naar het bergstation (1771 m).
  - Een kant-en-klare tocht zonder liften werkt nog zoals eerst.

## Voorstellen en open vragen

- **CLAUDE.md:** daar moeten het teken `^` in de tochtcode, `PathRouter.places`, `PathRouter.liftsNear` en de laag `t-lift` bij. Dat kan alleen in een eigen pull request, met akkoord van allebei.
- **Bus- en treinhaltes** staan nog niet op de kaart. Dat is de volgende stap voor #5.
- **Rijtijden zijn geschat.** Er staat niet bij of een lift in de zomer rijdt; de tekst onder de links zegt dat je dat zelf moet nakijken.

## Besluiten

- Victor koos: liften in de planner en een link naar de reisplanner, nog zonder haltes. De link gaat naar Google Maps.
- Geen vinkje voor liften. Standaard loop je over de paden; een lift neem je door hem aan te klikken, of met het voorstel bij de etappe.
